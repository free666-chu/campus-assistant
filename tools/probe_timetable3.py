"""只读诊断：彻底排查新版课表位置——空间页所有链接 + 课程菜单 + 常见课表 URL。"""
import sys

import _paths  # noqa: E402
sys.path.insert(0, str(_paths.XUEXITONG_HOME))

from playwright.sync_api import sync_playwright  # noqa: E402

from xuexitong import config  # noqa: E402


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
    page.goto(config.SPACE_URL, wait_until="domcontentloaded")
    page.wait_for_timeout(5000)

    # 1) 「课程」元素的 href/onclick/结构
    info = page.evaluate(
        """() => {
          const els = Array.from(document.querySelectorAll('a,div,span,li')).filter(e => {
            const t = (e.innerText||'').trim();
            return t === '课程' || t === '课表' || t === '我的课表' || t === '课程表';
          });
          return els.map(e => ({tag:e.tagName, cls:(e.className||'').toString().slice(0,40), href:e.href||'', onclick:(e.getAttribute('onclick')||'').slice(0,60), parent:(e.parentElement||{}).className||''}));
        }"""
    )
    print("「课程/课表」元素:")
    for i in info:
        print("  ", i)

    # 2) 页面里所有含 kb / timetable / schedule / 课表 的链接
    links = page.evaluate(
        """() => Array.from(document.querySelectorAll('a[href]'))
            .map(a => ({t:(a.innerText||'').trim().slice(0,14), h:a.href}))
            .filter(x => /kb\\.chaoxing|timetable|schedule|kebiao|curriculum/i.test(x.h))"""
    )
    print("\n课表相关链接:")
    for l in links[:20]:
        print("  ", l)

    context.close()
    pw.stop()


if __name__ == "__main__":
    main()
