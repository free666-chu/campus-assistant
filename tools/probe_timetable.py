"""只读诊断：找新版课表位置（kb.chaoxing.com 或空间页）。"""
import sys

import _paths  # noqa: E402
sys.path.insert(0, str(_paths.XUEXITONG_HOME))

from playwright.sync_api import sync_playwright  # noqa: E402

from xuexitong import config  # noqa: E402


def main() -> None:
    pw = sync_playwright().start()
    context = pw.chromium.launch_persistent_context(
        user_data_dir=str(config.PROFILE_DIR),
        channel="msedge",
        headless=True,
        viewport={"width": 1500, "height": 950},
        locale="zh-CN",
        timezone_id="Asia/Shanghai",
    )
    page = context.pages[0] if context.pages else context.new_page()
    page.set_default_timeout(20000)

    for url in ("https://kb.chaoxing.com/", "https://kb.chaoxing.com/kb-web/curriculum/schedule"):
        try:
            page.goto(url, wait_until="domcontentloaded")
            page.wait_for_timeout(4000)
        except Exception as e:  # noqa: BLE001
            print(url, "goto err:", e)
            continue
        body = page.inner_text("body")
        print(f"\n=== {url} ===")
        print("最终 url:", page.url[:120])
        for kw in ("周一", "周二", "课表", "星期", "节"):
            print(f"  含「{kw}」:", kw in body)
        print("文本前500字:", body[:500].replace("\n", " "))

    context.close()
    pw.stop()


if __name__ == "__main__":
    main()
