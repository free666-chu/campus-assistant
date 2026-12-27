"""只读诊断：在课表页跑 TIMETABLE_JS，看它到底解析出了什么。"""
import json
import sys

import _paths  # noqa: E402
sys.path.insert(0, str(_paths.XUEXITONG_HOME))

from playwright.sync_api import sync_playwright  # noqa: E402

from xuexitong import config, scraper  # noqa: E402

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

    data = page.evaluate(scraper.TIMETABLE_JS)
    print("headers:", data.get("headers"))
    print("rows:", data.get("rows"))
    print("blocks 数量:", len(data.get("blocks", [])))
    print("blocks 前8个:", json.dumps(data.get("blocks", [])[:8], ensure_ascii=False))
    print("semester:", data.get("semester"), " week:", data.get("week"))

    # 同时 dump 课表区域的 DOM 结构，看课程块是怎么组织的
    dom = page.evaluate(
        """() => {
          const out = [];
          // 找所有含 '@' 的元素
          for (const el of document.querySelectorAll('*')) {
            const t = (el.innerText||'').trim();
            if (t.includes('@') && t.length < 60 && el.children.length === 0) {
              const r = el.getBoundingClientRect();
              out.push({tag:el.tagName, cls:(el.className||'').toString().slice(0,30), text:t.slice(0,30), x:Math.round(r.x), y:Math.round(r.y)});
            }
          }
          return out.slice(0, 12);
        }"""
    )
    print("含@的叶子元素(前12):", json.dumps(dom, ensure_ascii=False))

    context.close()
    pw.stop()


if __name__ == "__main__":
    main()
