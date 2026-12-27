"""只读诊断：验证重写后的 scrape_timetable 能解析新版课表页。"""
import json
import sys

import _paths  # noqa: E402
sys.path.insert(0, str(_paths.XUEXITONG_HOME))

from playwright.sync_api import sync_playwright  # noqa: E402

from xuexitong import config, scraper  # noqa: E402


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
    page.goto(config.SPACE_URL, wait_until="domcontentloaded")
    page.wait_for_timeout(3000)

    print("s hash:", scraper._extract_s_hash(page))
    tt = scraper.scrape_timetable(page)
    print("学期:", tt.get("semester"), " 第", tt.get("week"), "周")
    print("天数:", len(tt.get("days", [])), " 课程块:", tt.get("blocks_count"))
    for d in tt.get("days", []):
        cs = d.get("courses", [])
        if cs:
            names = [f"{c.get('name')}@{c.get('room')}" for c in cs]
            print(f"  {d.get('weekday')} {d.get('date')}: {', '.join(names)}")
    print("period_times 示例:", list(tt.get("period_times", {}).items())[:4])

    context.close()
    pw.stop()


if __name__ == "__main__":
    main()
