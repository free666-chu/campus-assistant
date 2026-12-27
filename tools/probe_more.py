"""诊断：结课课程点「更多功能」看有没有作业/考试入口。"""
import sys

import _paths  # noqa: E402
sys.path.insert(0, str(_paths.XUEXITONG_HOME))

from playwright.sync_api import sync_playwright  # noqa: E402

from xuexitong import config  # noqa: E402

ENTRY = "https://mooc1-2.chaoxing.com/mooc-ans/visit/stucoursemiddle?courseid=0&clazzid=0&vc=1&cpi=0&ismooc2=1&v=2"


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
    page.goto(ENTRY, wait_until="domcontentloaded")
    page.wait_for_timeout(7000)

    try:
        page.get_by_text("更多功能", exact=False).first.click(timeout=5000)
        page.wait_for_timeout(3000)
    except Exception as e:  # noqa: BLE001
        print("点更多功能失败:", e)

    body = page.inner_text("body")
    print("点更多功能后含「作业」:", "作业" in body, " 「考试」:", "考试" in body, " 「任务」:", "任务" in body)
    print("文本前600字:", body[:600].replace("\n", " "))

    context.close()
    pw.stop()


if __name__ == "__main__":
    main()
