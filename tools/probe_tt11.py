"""只读诊断：用 JSON.stringify 返回字符串，dump 课表 table 结构。"""
import json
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

    s = page.evaluate("""() => {
        const tables = Array.from(document.querySelectorAll('table'));
        const info = tables.map((t, i) => ({
            i,
            rows: t.querySelectorAll('tr').length,
            cells: t.querySelectorAll('td,th').length,
            html: t.outerHTML.slice(0, 500)
        }));
        return JSON.stringify(info);
    }""")
    print("返回值类型:", type(s).__name__)
    if isinstance(s, str):
        for t in json.loads(s):
            print(f"\n=== table {t['i']} rows={t['rows']} cells={t['cells']} ===")
            print(t["html"])

    context.close()
    pw.stop()


if __name__ == "__main__":
    main()
