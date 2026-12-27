"""诊断：跳过课程(大数据算法)的 studentcourse 旧版 frame 里有没有作业/考试。"""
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

    for i, f in enumerate(page.frames):
        url = f.url
        try:
            txt = f.inner_text("body")
        except Exception:
            txt = ""
        print(f"\n--- frame {i}: {url[:100]}")
        for kw in ("作业", "考试", "任务中心", "作业考试", "章节", "回到旧版", "更多功能"):
            if kw in txt:
                print(f"  含「{kw}」")
        print("  文本前300字:", txt.strip()[:300].replace("\n", " "))

    context.close()
    pw.stop()


if __name__ == "__main__":
    main()
