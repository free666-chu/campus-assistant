"""只读诊断4：直接访问新版课程中间页 stucoursemiddle，看作业考试是否在那里。"""
import sys

import _paths  # noqa: E402
sys.path.insert(0, str(_paths.XUEXITONG_HOME))

from playwright.sync_api import sync_playwright  # noqa: E402

from xuexitong import config  # noqa: E402

NEW_HREF = "https://mooc1-2.chaoxing.com/mooc-ans/visit/stucoursemiddle?courseid=0&clazzid=0&vc=1&cpi=0&ismooc2=1&v=2"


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

    page.goto(NEW_HREF, wait_until="domcontentloaded")
    page.wait_for_timeout(6000)
    print("url:", page.url)
    print("frames:", [f.url for f in page.frames])
    body = page.inner_text("body")
    for kw in ("作业考试", "任务中心", "章节", "作业", "考试", "统计", "更多"):
        print(f"含「{kw}」:", kw in body)
    print("文本前800字:", body[:800].replace("\n", " "))

    context.close()
    pw.stop()


if __name__ == "__main__":
    main()
