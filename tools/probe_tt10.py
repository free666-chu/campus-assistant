"""只读诊断：确认 TIMETABLE_JS 是否因首尾空白/换行导致 evaluate 返回 None。"""
import sys

import _paths  # noqa: E402
sys.path.insert(0, str(_paths.XUEXITONG_HOME))

from playwright.sync_api import sync_playwright  # noqa: E402

from xuexitong import config, scraper  # noqa: E402

KB_URL = "https://kb.chaoxing.com/res/pc/curriculum/schedule.html?s=918856b08a6d7d1f1787aa1cfa621db3"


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
    page.goto(KB_URL, wait_until="domcontentloaded")
    page.wait_for_timeout(5000)

    print("TIMETABLE_JS 前 30 字符:", repr(scraper.TIMETABLE_JS[:30]))

    print("原始 evaluate:", page.evaluate(scraper.TIMETABLE_JS))
    try:
        r = page.evaluate(scraper.TIMETABLE_JS.strip())
        print("strip 后 evaluate:", r if r is None else "OK type=" + type(r).__name__)
        if r:
            print("  headers:", len(r.get("headers", [])), " blocks:", len(r.get("blocks", [])))
    except Exception as e:
        print("strip 后异常:", repr(e))

    context.close()
    pw.stop()


if __name__ == "__main__":
    main()
