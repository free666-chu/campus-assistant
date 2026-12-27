"""只读诊断5：新版 fanyav3 课程页点「章节」，看作业/考试/任务在哪。"""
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
    page.wait_for_timeout(6000)

    # 点「章节」
    try:
        page.get_by_text("章节", exact=True).first.click(timeout=5000)
        page.wait_for_timeout(5000)
    except Exception as e:  # noqa: BLE001
        print("点章节失败:", e)

    print("url:", page.url)
    print("frames:", [f.url for f in page.frames])
    body = page.inner_text("body")
    for kw in ("作业", "考试", "任务", "测验", "章节测验", "任务点", "章节作业", "截止"):
        print(f"含「{kw}」:", kw in body)
    print("文本前1500字:", body[:1500].replace("\n", " "))

    context.close()
    pw.stop()


if __name__ == "__main__":
    main()
