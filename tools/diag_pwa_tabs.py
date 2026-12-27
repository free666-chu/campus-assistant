"""诊断：点击各标签页，验证课表/作业/活动渲染。"""
import sys

import _paths  # noqa: E402
sys.path.insert(0, str(_paths.CAMPUS_ROOT))

from playwright.sync_api import sync_playwright  # noqa: E402


def main() -> None:
    pw = sync_playwright().start()
    browser = pw.chromium.launch(headless=True, channel="msedge")
    page = browser.new_page(viewport={"width": 400, "height": 800})
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.goto("http://127.0.0.1:8765/", wait_until="domcontentloaded", timeout=20000)
    page.wait_for_timeout(3000)

    for tab in ("xuexitong", "dreamspace"):
        page.locator(f'.tab[data-tab="{tab}"]').click()
        page.wait_for_timeout(800)
        txt = page.locator(f'#pane-{tab}').inner_text()
        print(f"\n===== {tab} 标签页文本(前1200字) =====")
        print(txt[:1200])

    print("\n页面错误:", errors if errors else "无")
    browser.close()
    pw.stop()


if __name__ == "__main__":
    main()
