"""只读诊断11：提取 work/list 里的 endTime 与作业项结构（标题/状态/截止）。"""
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
        except Exception:  # noqa: BLE001
            pass
    try:
        page.get_by_text("作业", exact=True).first.click(timeout=5000)
        page.wait_for_timeout(5000)
    except Exception:  # noqa: BLE001
        pass

    wf = next((f for f in page.frames if "work/list" in f.url), None)
    if not wf:
        print("未找到 work/list")
        context.close(); pw.stop(); return
    html = wf.content()

    # 提取 endTime 上下文
    for m in re.finditer(r"endTime[^,}]{0,80}", html):
        print("endTime 片段:", m.group(0))

    # 提取每个作业项：标题 + 状态 + 剩余
    items = re.findall(r'overHidden2[^>]*>([^<]+)</p>.*?status[^>]*>([^<]+)</p>(.*?)(?=work-icon|overHidden2|$)', html, re.S)
    print("\n正则提取项数:", len(items))

    # 更简单：找所有 overHidden2 标题 + status + 剩余
    titles = re.findall(r'overHidden2[^>]*>([^<]+)</p>', html)
    statuses = re.findall(r'class="status[^"]*"[^>]*>([^<]+)</p>', html)
    remains = re.findall(r'(剩余[^<]{1,30})', html)
    print("标题:", titles)
    print("状态:", statuses)
    print("剩余:", remains[:20])

    context.close()
    pw.stop()


if __name__ == "__main__":
    main()
