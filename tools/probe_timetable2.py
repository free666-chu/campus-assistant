"""只读诊断：空间页里找课表入口链接。"""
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
    print("空间页 url:", page.url[:120])

    # 找含「课表」的元素/链接
    info = page.evaluate(
        """() => {
          const out = [];
          for (const el of document.querySelectorAll('a,div,span,li,button')) {
            const t = (el.innerText || '').trim();
            if (!t || t.length > 12) continue;
            if (/课表|课 表|课程表/.test(t)) {
              out.push({t, h: el.href || '', tag: el.tagName});
            }
          }
          // 也找 kb.chaoxing 相关链接
          for (const a of document.querySelectorAll('a[href]')) {
            if (/kb\\.chaoxing|timetable|schedule|kebiao/i.test(a.href || '')) {
              out.push({t:(a.innerText||'').trim().slice(0,12), h:a.href, tag:'A'});
            }
          }
          return out;
        }"""
    )
    print("课表相关元素:")
    for i in info:
        print("  ", i)

    # 试试点「课程」看有没有课表子标签
    try:
        page.get_by_text("课程", exact=True).first.click(timeout=5000)
        page.wait_for_timeout(4000)
        print("\n点「课程」后 url:", page.url[:120])
        body = page.inner_text("body")
        print("含「课表」:", "课表" in body, " 含「周一」:", "周一" in body)
        print("文本前400字:", body[:400].replace("\n", " "))
    except Exception as e:  # noqa: BLE001
        print("点课程失败:", e)

    context.close()
    pw.stop()


if __name__ == "__main__":
    main()
