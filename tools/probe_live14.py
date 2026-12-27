"""只读诊断14：未交项的 DOM 结构，定位「剩余」与标题/状态的关系。"""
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

    out = wf.evaluate(
        """() => {
          // 找一个含「未交」状态的项容器
          const rc = Array.from(document.querySelectorAll('div.right-content'))
            .find(el => (el.querySelector('.status') || {}).innerText === '未交');
          if (!rc) return {found: false};
          // 找包含「剩余」的最深后代
          const walk = (el) => {
            let best = null;
            for (const ch of el.children) {
              if ((ch.innerText||'').includes('剩余')) { best = ch; walk(ch); }
            }
            return best;
          };
          const remainEl = walk(rc) || rc;
          return {
            found: true,
            rcHTML: rc.outerHTML.slice(0, 900),
            remainElTag: remainEl.tagName, remainElCls: remainEl.className,
            remainText: remainEl.innerText.slice(0, 120),
            parentHTML: (rc.parentElement ? rc.parentElement.outerHTML.slice(0, 300) : '')
          };
        }"""
    )
    print("结果:", out)

    context.close()
    pw.stop()


if __name__ == "__main__":
    main()
