"""只读诊断：确认 kb 页上 page.evaluate 行为。"""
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
    page.wait_for_timeout(5000)

    print("1+1 =", page.evaluate("1 + 1"))
    print("arrow 42 =", page.evaluate("() => 42"))
    print("arrow obj =", page.evaluate("() => ({a: 1})"))
    try:
        r = page.evaluate("() => { const t = document.querySelectorAll('table').length; return t; }")
        print("table count via arrow =", r)
    except Exception as e:
        print("table count err:", repr(e))

    context.close()
    pw.stop()


if __name__ == "__main__":
    main()
