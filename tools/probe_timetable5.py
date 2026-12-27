"""只读诊断：访问新版课表页 kb.chaoxing.com/res/pc/curriculum/schedule.html 并看结构。"""
import sys

import _paths  # noqa: E402
sys.path.insert(0, str(_paths.XUEXITONG_HOME))

from playwright.sync_api import sync_playwright  # noqa: E402

from xuexitong import config  # noqa: E402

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
    page.wait_for_timeout(6000)

    print("最终 url:", page.url[:150])
    print("frames:", [f.url[:100] for f in page.frames])
    body = page.inner_text("body")
    for kw in ("周一", "周二", "周三", "课表", "星期", "第", "节", "@"):
        print(f"含「{kw}」:", kw in body)
    print("文本前1200字:", body[:1200].replace("\n", " "))

    context.close()
    pw.stop()


if __name__ == "__main__":
    main()
