"""诊断：无头加载本机 PWA，看控制台错误和渲染结果。"""
import sys

import _paths  # noqa: E402
sys.path.insert(0, str(_paths.CAMPUS_ROOT))

from playwright.sync_api import sync_playwright  # noqa: E402


def main() -> None:
    pw = sync_playwright().start()
    browser = pw.chromium.launch(headless=True, channel="msedge")
    page = browser.new_page(viewport={"width": 400, "height": 800})
    errors = []
    page.on("console", lambda msg: errors.append(f"[{msg.type}] {msg.text}") if msg.type in ("error", "warning") else None)
    page.on("pageerror", lambda exc: errors.append(f"[pageerror] {exc}"))

    try:
        page.goto("http://127.0.0.1:8765/", wait_until="domcontentloaded", timeout=20000)
        page.wait_for_timeout(4000)
    except Exception as e:
        print("加载失败:", e)

    print("URL:", page.url)
    print("标题:", page.title())
    body = page.inner_text("body")
    print("\n=== 页面可见文本(前1500字) ===")
    print(body[:1500])

    print("\n=== 控制台错误/警告 ===")
    for e in errors[:30]:
        print("  ", e)

    # 检查关键元素是否渲染
    for sel in (".stat", ".tab", "#pane-overview", "#pane-xuexitong"):
        n = page.locator(sel).count()
        print(f"元素 {sel}: {n} 个")

    browser.close()
    pw.stop()


if __name__ == "__main__":
    main()
