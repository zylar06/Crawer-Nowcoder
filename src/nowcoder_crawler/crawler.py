import asyncio
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Optional

from playwright.async_api import Page, async_playwright

from .cookie_store import CookieBundle, default_cookie_file, load_cookie_bundle


@dataclass(frozen=True)
class CrawlResult:
    status: str
    total: int
    items: list[dict[str, Any]]
    error: Optional[str] = None


async def _extract_jobs_from_page(page: Page) -> list[dict[str, Any]]:
    try:
        await page.wait_for_selector(".recruitment-job-card.feed-job-card", timeout=8000)
    except Exception:
        pass

    return await page.evaluate(
        """() => {
        const cards = document.querySelectorAll('.recruitment-job-card.feed-job-card');
        const items = [];

        cards.forEach((card, index) => {
          const getText = (el) => (el && el.innerText) ? el.innerText.trim() : '';

          const topRow = card.querySelector('div.tw-flex.tw-justify-between');
          let title = '';
          let salary = '';
          if (topRow) {
            const divs = topRow.querySelectorAll('div');
            divs.forEach(d => {
              const t = getText(d);
              if (!t) return;
              if (d.className && d.className.includes('tw-text-[#ff561b]')) salary = t;
              else if (!title) title = t;
            });
          }

          const locationEl = card.querySelector('div.tag-item.tw-truncate') || card.querySelector('div.tag-item');
          const location = getText(locationEl);

          const companyNameEl = card.querySelector('span.company-name');
          const company_name = getText(companyNameEl);

          let company_logo = '';
          if (companyNameEl && companyNameEl.parentElement) {
            const img = companyNameEl.parentElement.querySelector('img');
            if (img && img.src) company_logo = img.src;
          }
          if (!company_logo) {
            const imgs = card.querySelectorAll('img');
            for (const img of imgs) {
              const src = img.src || '';
              if (!src) continue;
              if (src.includes('avatar') || src.includes('head')) continue;
              company_logo = src;
              break;
            }
          }

          const detail_url = card.href || '';

          if (title || company_name) {
            items.push({
              title: title || '未命名职位',
              company_name: company_name || '未知公司',
              salary,
              location,
              company_logo,
              detail_url,
              index
            });
          }
        });

        return items;
      }"""
    )


async def crawl_nowcoder(
    pages: int = 2,
    headless: bool = True,
    timeout_ms: int = 30000,
    url: str = "https://www.nowcoder.com/jobs/recommend/campus",
    cookie_file: Optional[Path] = None,
) -> CrawlResult:
    cookie_path = cookie_file or default_cookie_file()
    bundle: Optional[CookieBundle] = load_cookie_bundle(cookie_path)

    try:
        async with async_playwright() as p:
            browser = await p.webkit.launch(headless=headless, args=[])
            context = await browser.new_context(
                viewport={"width": 1920, "height": 1080},
                user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15",
            )
            if bundle and bundle.cookies:
                await context.add_cookies(bundle.cookies)

            page = await context.new_page()
            await page.goto(url, wait_until="domcontentloaded", timeout=timeout_ms)
            await asyncio.sleep(2)

            all_items: list[dict[str, Any]] = []
            last_seen = 0

            for i in range(1, pages + 1):
                items = await _extract_jobs_from_page(page)
                if items:
                    all_items = items

                await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                await asyncio.sleep(2)

                if len(all_items) <= last_seen:
                    break
                last_seen = len(all_items)

            await browser.close()
            return CrawlResult(status="success", total=len(all_items), items=all_items)
    except Exception as e:
        return CrawlResult(status="failed", total=0, items=[], error=str(e))


def save_result_json(output: Path, result: CrawlResult) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "status": result.status,
        "total": result.total,
        "items": result.items,
        "error": result.error,
        "saved_at": datetime.now().isoformat(),
    }
    output.write_text(json_dumps(payload), encoding="utf-8")


def json_dumps(obj: Any) -> str:
    import json

    return json.dumps(obj, ensure_ascii=False, indent=2)

