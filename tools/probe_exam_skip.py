"""诊断：体育1 的考试列表（未开始）结构，以及跳过课程为何失败。"""
import json
import sys

import _paths  # noqa: E402
sys.path.insert(0, str(_paths.XUEXITONG_HOME))

from playwright.sync_api import sync_playwright  # noqa: E402

from xuexitong import config  # noqa: E402

# 体育1
ENTRY_TY = "https://mooc1-2.chaoxing.com/mooc-ans/visit/stucoursemiddle?courseid=0&clazzid=0&vc=1&cpi=0&ismooc2=1&v=2"
# 大数据算法（跳过课程）
ENTRY_SJ = "https://mooc1-2.chaoxing.com/mooc-ans/visit/stucoursemiddle?courseid=0&clazzid=0&vc=1&cpi=0&ismooc2=1&v=2"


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

    # 1) 体育1 考试列表
    page.goto(ENTRY_TY, wait_until="domcontentloaded")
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
        page.get_by_text("考试", exact=True).first.click(timeout=5000)
        page.wait_for_timeout(5000)
    except Exception:  # noqa: BLE001
        pass
    ef = next((f for f in page.frames if "exam-list" in f.url), None)
    if ef:
        s = ef.evaluate("() => { const rc = document.querySelectorAll('div.right-content'); return JSON.stringify(Array.from(rc).map(el => el.innerText.replace(/\\s+/g,' ').slice(0,120))); }")
        print("体育1 考试项:", json.loads(s))
    else:
        print("体育1 无 exam-list")

    # 2) 大数据算法（跳过课程）看为什么失败
    page.goto(ENTRY_SJ, wait_until="domcontentloaded")
    page.wait_for_timeout(7000)
    print("\n大数据算法 主页面 url:", page.url[:120])
    print("frames:", [f.url[:100] for f in page.frames])
    body = page.inner_text("body")
    print("含「回到旧版」:", "回到旧版" in body, " 含「章节」:", "章节" in body, " 含「课程已结束」:", "课程已结束" in body)
    print("文本前400字:", body[:400].replace("\n", " "))

    context.close()
    pw.stop()


if __name__ == "__main__":
    main()
