"""只读诊断13：定位「剩余」文本在 work/list 里的 DOM 位置与类名。"""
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
    fr = next((f for f in page.frames if "studentCourse" in f.url), None)
    if fr:
        try:
            loc = fr.get_by_text("回到旧版", exact=False).first
            if loc.count():
                loc.click(timeout=5000)
                page.wait_for_timeout(8000)
        except Exception:  # noqa: BLE001
            pass
    try:
        page.get_by_text("作业", exact=True).first.click(timeout=5000)
        page.wait_for_timeout(5000)
    except Exception:  # noqa: BLE001
        pass

    wf = next((f for f in page.frames if "work/list" in f.url), None)
    if not wf:
        print("无 work/list")
        context.close(); pw.stop(); return

    info = wf.evaluate(
        """() => {
          const els = Array.from(document.querySelectorAll('*')).filter(e => (e.innerText||'').includes('剩余'));
          if (!els.length) return {count: 0};
          const el = els[0];
          const chain = [];
          let n = el;
          for (let i=0; i<5 && n; i++){ chain.push({tag:n.tagName, cls:n.className, text:(n.innerText||'').slice(0,80)}); n = n.parentElement; }
          return {count: els.length, first: chain, html: el.outerHTML.slice(0, 400)};
        }"""
    )
    print("含「剩余」元素数:", info.get("count"))
    print("层级链:")
    for c in info.get("first", []):
        print("  ", c)
    print("outerHTML:", info.get("html"))

    # 同时看一个「未交」项的完整 outerHTML
    item = wf.evaluate(
        """() => {
          const a = Array.from(document.querySelectorAll('a[aria-label]')).find(x => (x.getAttribute('aria-label')||'').includes('未交'));
          return a ? a.outerHTML.slice(0, 1200) : '(无未交项)';
        }"""
    )
    print("\n未交项 outerHTML:\n", item)

    context.close()
    pw.stop()


if __name__ == "__main__":
    main()
