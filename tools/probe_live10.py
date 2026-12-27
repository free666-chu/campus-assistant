"""只读诊断10：作业列表 work/list 的 HTML，找绝对截止时间（data 属性/时间戳）。"""
import re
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
        except Exception as e:  # noqa: BLE001
            print("回到旧版失败:", e)

    try:
        page.get_by_text("作业", exact=True).first.click(timeout=5000)
        page.wait_for_timeout(5000)
    except Exception as e:  # noqa: BLE001
        print("点作业失败:", e)

    # 找 work/list 的 iframe
    wf = next((f for f in page.frames if "work/list" in f.url), None)
    if not wf:
        print("未找到 work/list iframe")
        for f in page.frames:
            print("  ", f.url[:120])
        context.close(); pw.stop(); return
    print("work/list frame url:", wf.url)

    html = wf.content()
    print("HTML 长度:", len(html))
    # 找截止时间相关字段
    for pat in ("截止", "endTime", "end_time", "deadline", "limitTime", "timeOver", "dateEnd", "enddate"):
        hits = re.findall(pat, html, re.I)
        if hits:
            print(f"  含「{pat}」: {len(hits)} 次")
    # 打印包含截止/剩余 的片段
    for m in re.finditer(r".{80}(?:截止|剩余|endTime|deadline|limitTime).{120}", html, re.I):
        print("  片段:", m.group(0).replace("\n", " ")[:220])
        break
    # 打印「未交」附近的 html
    idx = html.find("未交")
    if idx >= 0:
        print("「未交」附近 HTML:", html[idx-200:idx+400].replace("\n", " ")[:600])

    context.close()
    pw.stop()


if __name__ == "__main__":
    main()
