"""只读诊断：课表页 DOM 结构——是 table 还是 div 网格，课程块怎么组织。"""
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

    info = page.evaluate(
        """() => {
          const tables = document.querySelectorAll('table');
          const out = { tables: tables.length, sample: null, headers: [], cells: [] };
          if (tables.length) {
            const t = tables[tables.length - 1];
            out.sample = t.outerHTML.slice(0, 1500);
          }
          // 找「周一」元素及其父级结构
          const mon = Array.from(document.querySelectorAll('*')).find(e => (e.innerText||'').trim() === '周一 12-21');
          if (mon) {
            let n = mon;
            for (let i=0;i<4 && n;i++){ out.headers.push({tag:n.tagName, cls:(n.className||'').toString().slice(0,40)}); n = n.parentElement; }
          }
          // 找含 @ 的课程块元素及其结构
          const cb = Array.from(document.querySelectorAll('*')).find(e => (e.innerText||'').includes('@') && (e.innerText||'').length < 40 && e.children.length===0);
          if (cb) {
            let n = cb;
            for (let i=0;i<5 && n;i++){ out.cells.push({tag:n.tagName, cls:(n.className||'').toString().slice(0,40), txt:(n.innerText||'').slice(0,30)}); n = n.parentElement; }
          }
          return out;
        }"""
    )
    print(json.dumps(info, ensure_ascii=False, indent=2))

    context.close()
    pw.stop()


if __name__ == "__main__":
    main()
