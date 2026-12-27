"""端到端自测：新 scrape_courses + scrape_course_tasks 能否抓到作业。"""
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
    page.wait_for_timeout(2000)

    courses = scraper.scrape_courses(page)
    print(f"课程数: {len(courses)}")
    if courses:
        print("第一门课:", json.dumps({k: courses[0].get(k) for k in ("name", "courseid", "clazzid", "cpi")}, ensure_ascii=False))
        print("href:", courses[0].get("href"))

    # 挑 Python开发实训（有作业）
    target = next((c for c in courses if c.get("name") == "Python开发实训"), None) or (courses[0] if courses else None)
    if not target:
        print("无课程"); context.close(); pw.stop(); return
    print(f"\n抓取《{target['name']}》作业考试…")
    result = scraper.scrape_course_tasks(page, target)
    print("tab_found:", result.get("tab_found"), " note:", result.get("note"))
    print("任务数:", len(result.get("tasks", [])))
    for t in result.get("tasks", [])[:10]:
        print("  ", json.dumps(t, ensure_ascii=False))

    context.close()
    pw.stop()


if __name__ == "__main__":
    main()
