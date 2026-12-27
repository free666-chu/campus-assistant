"""只读诊断：用已登录的学习通 profile（无头）打开个人空间和一门课，看课程内容是否加载。"""
import sys

import _paths  # noqa: E402
sys.path.insert(0, str(_paths.XUEXITONG_HOME))

from playwright.sync_api import sync_playwright  # noqa: E402

from xuexitong import config  # noqa: E402

COURSE_HREF = "https://mooc1.chaoxing.com/mycourse/studentcourse?courseId=0&clazzid=0"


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

    # 1) 个人空间
    try:
        page.goto(config.SPACE_URL, wait_until="domcontentloaded")
    except Exception as e:  # noqa: BLE001
        print("space goto err:", e)
    page.wait_for_timeout(4000)
    body = page.inner_text("body")
    print("=== 个人空间 ===")
    print("url:", page.url)
    print("含「课程」:", "课程" in body, " 含「周一」:", "周一" in body)
    print("文本前300字:", body[:300].replace("\n", " "))

    # 2) 一门课
    try:
        page.goto(COURSE_HREF, wait_until="domcontentloaded")
    except Exception as e:  # noqa: BLE001
        print("course goto err:", e)
    page.wait_for_timeout(5000)
    body2 = page.inner_text("body")
    print("\n=== 课程页 ===")
    print("url:", page.url)
    print("frames:", [f.url for f in page.frames])
    print("含「作业考试」:", "作业考试" in body2, " 「任务中心」:", "任务中心" in body2, " 「章节」:", "章节" in body2)
    print("文本前600字:", body2[:600].replace("\n", " "))

    context.close()
    pw.stop()


if __name__ == "__main__":
    main()
