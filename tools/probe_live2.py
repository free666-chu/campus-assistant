"""只读诊断2：跟随学习通课程跳转链，看 burl(passport mooc.jsp) 最终去哪。"""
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

    try:
        page.goto(COURSE_HREF, wait_until="domcontentloaded")
    except Exception as e:  # noqa: BLE001
        print("goto err:", e)
    page.wait_for_timeout(8000)
    print("落地 url:", page.url)
    print("frames:", [f.url for f in page.frames])
    body = page.inner_text("body")
    print("含「作业考试」:", "作业考试" in body, "「任务中心」:", "任务中心" in body)

    # 若停在 space/index，尝试直接访问 burl（passport mooc.jsp）
    if "space/index.shtml" in page.url:
        import re
        m = re.search(r"burl=([^&]+)", page.url)
        if m:
            from urllib.parse import unquote
            burl = unquote(m.group(1))
            print("\n尝试访问 burl:", burl)
            try:
                page.goto(burl, wait_until="domcontentloaded")
            except Exception as e:  # noqa: BLE001
                print("burl goto err:", e)
            page.wait_for_timeout(8000)
            print("burl 落地 url:", page.url)
            print("frames:", [f.url for f in page.frames])
            body2 = page.inner_text("body")
            print("含「作业考试」:", "作业考试" in body2, "「任务中心」:", "任务中心" in body2, "「章节」:", "章节" in body2)
            print("文本前400字:", body2[:400].replace("\n", " "))

    context.close()
    pw.stop()


if __name__ == "__main__":
    main()
