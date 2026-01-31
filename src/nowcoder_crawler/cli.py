import argparse
from pathlib import Path

from .crawler import crawl_nowcoder, save_result_json
from .cookie_store import default_cookie_file
from .get_cookie import get_cookie


def cookie_main() -> None:
    parser = argparse.ArgumentParser(description="牛客网 Cookie 获取工具")
    parser.add_argument("--cookie-file", type=str, default=str(default_cookie_file()), help="Cookie 文件路径")
    args = parser.parse_args()
    get_cookie(Path(args.cookie_file))


def crawl_main() -> None:
    parser = argparse.ArgumentParser(description="牛客网招聘信息爬虫")
    parser.add_argument("--pages", type=int, default=2, help="滚动加载次数上限")
    parser.add_argument("--output", type=str, default="nowcoder_jobs.json", help="输出 JSON 文件路径")
    parser.add_argument("--gui", action="store_true", help="显示浏览器界面")
    parser.add_argument("--timeout", type=int, default=30000, help="页面超时时间(ms)")
    parser.add_argument("--url", type=str, default="https://www.nowcoder.com/jobs/recommend/campus", help="起始页面 URL")
    parser.add_argument("--cookie-file", type=str, default=str(default_cookie_file()), help="Cookie 文件路径")
    args = parser.parse_args()

    result = __run_crawl(
        pages=args.pages,
        headless=not args.gui,
        timeout_ms=args.timeout,
        url=args.url,
        cookie_file=Path(args.cookie_file),
    )
    save_result_json(Path(args.output), result)
    print(f"✅ 已保存: {args.output} (total={result.total}, status={result.status})")
    if result.error:
        print(f"❌ error: {result.error}")


def __run_crawl(*, pages: int, headless: bool, timeout_ms: int, url: str, cookie_file: Path):
    import asyncio

    return asyncio.run(
        crawl_nowcoder(
            pages=pages,
            headless=headless,
            timeout_ms=timeout_ms,
            url=url,
            cookie_file=cookie_file,
        )
    )

