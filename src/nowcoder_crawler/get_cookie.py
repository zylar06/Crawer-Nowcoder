import asyncio
from datetime import datetime
from pathlib import Path

from playwright.async_api import async_playwright

from .cookie_store import default_cookie_file, save_cookie_bundle


async def run_get_cookie(cookie_file: Path) -> None:
    print("=" * 60)
    print("牛客网 (Nowcoder) - Cookie 获取工具")
    print("=" * 60)
    print("1) 将启动浏览器并打开牛客网招聘页面")
    print("2) 请在浏览器中手动完成登录")
    print("3) 检测到登录后会自动保存 Cookie")
    print("4) 若未自动检测到，可按 Ctrl+C 强制保存")
    print("-" * 60)

    async with async_playwright() as p:
        browser = await p.webkit.launch(headless=False)
        context = await browser.new_context(
            viewport={"width": 1280, "height": 800},
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15",
        )
        page = await context.new_page()
        target_url = "https://www.nowcoder.com/jobs/recommend/campus"
        print(f"\n🚀 正在访问: {target_url}")
        await page.goto(target_url)

        start = datetime.now()
        while (datetime.now() - start).seconds < 300:
            try:
                indicators = [
                    ".nav-user-avatar",
                    ".nav-user-name",
                    "li.nav-item-user-hover",
                ]
                for selector in indicators:
                    if await page.query_selector(selector):
                        print(f"\n✅ 检测到登录标识: {selector}")
                        cookies = await context.cookies()
                        save_cookie_bundle(cookie_file, cookies=cookies, ttl_days=7)
                        print(f"💾 Cookie 已保存: {cookie_file}")
                        await browser.close()
                        return
            except Exception:
                pass

            await asyncio.sleep(2)
            print(".", end="", flush=True)

        cookies = await context.cookies()
        save_cookie_bundle(cookie_file, cookies=cookies, ttl_days=7)
        print(f"\n💾 Cookie 已保存(未确认登录): {cookie_file}")
        await browser.close()


def get_cookie(cookie_file: Path | None = None) -> None:
    asyncio.run(run_get_cookie(cookie_file or default_cookie_file()))

