"""只读诊断8：新版课程门户点「回到旧版」是否回到旧界面（旧爬虫仍可用）。"""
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

    # 在课程门户 iframe 里点「回到旧版」
    fr = None
    for f in page.frames:
        if "studentCourse" in f.url:
            fr = f
            break
    if not fr:
        print("未找到 studentCourse iframe")
        context.close(); pw.stop(); return

    try:
        loc = fr.get_by_text("回到旧版", exact=False).first
        if loc.count():
            print("点击「回到旧版」…")
            loc.click(timeout=5000)
            page.wait_for_timeout(8000)
        else:
            print("未找到「回到旧版」")
    except Exception as e:  # noqa: BLE001
        print("点击失败:", e)

    print("\n页面 tabs:")
    for p in context.pages:
        print("  tab:", p.url[:160])
    print("\n主页面 url:", page.url)
    print("frames:")
    for f in page.frames:
        print("  ", f.url[:140])
    body = page.inner_text("body")
    for kw in ("作业考试", "任务中心", "作业", "考试", "章节", "截止时间"):
        print(f"主 frame 含「{kw}」:", kw in body)
    print("主 frame 文本前500字:", body[:500].replace("\n", " "))

    context.close()
    pw.stop()


if __name__ == "__main__":
    main()
