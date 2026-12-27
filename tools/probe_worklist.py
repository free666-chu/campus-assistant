"""诊断：work/list 作业列表是否分页/加载不全，考试列表是否有内容。"""
import json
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

    info = wf.evaluate("""() => {
        const rc = Array.from(document.querySelectorAll('div.right-content'));
        const titles = rc.map(el => (el.querySelector('.overHidden2')||{}).innerText || '').filter(Boolean);
        // 找分页/加载更多
        const more = Array.from(document.querySelectorAll('*')).filter(e => /加载更多|查看更多|下一页|更多/.test(e.innerText||'') && (e.innerText||'').length < 12);
        const scrollEls = Array.from(document.querySelectorAll('*')).filter(e => {
          const st = getComputedStyle(e);
          return /(auto|scroll)/.test(st.overflowY) && e.scrollHeight > e.clientHeight + 40;
        }).map(e => ({tag:e.tagName, cls:(e.className||'').toString().slice(0,30), sh:e.scrollHeight, ch:e.clientHeight}));
        return JSON.stringify({ rcCount: rc.length, titles, moreButtons: more.map(e=>(e.innerText||'').trim()), scrollContainers: scrollEls });
    }""")
    data = json.loads(info)
    print("作业条目数:", data["rcCount"])
    print("标题:", data["titles"])
    print("加载更多按钮:", data["moreButtons"])
    print("可滚动容器:", data["scrollContainers"])

    # 滚动到底再数一次
    try:
        wf.evaluate("""() => {
            const all = Array.from(document.querySelectorAll('*'));
            let best = null, bestArea = 0;
            for (const el of all) {
                const st = getComputedStyle(el);
                if (!/(auto|scroll)/.test(st.overflowY)) continue;
                if (el.scrollHeight - el.clientHeight < 40) continue;
                const r = el.getBoundingClientRect();
                const area = r.width * r.height;
                if (area > bestArea) { bestArea = area; best = el; }
            }
            if (best) { best.scrollTop = best.scrollHeight; }
            window.scrollTo(0, document.body.scrollHeight);
        }""")
        wf.wait_for_timeout(2000)
        cnt2 = wf.evaluate("() => Array.from(document.querySelectorAll('div.right-content')).length")
        print("滚动后作业条目数:", cnt2)
    except Exception as e:  # noqa: BLE001
        print("滚动失败:", e)

    context.close()
    pw.stop()


if __name__ == "__main__":
    main()
