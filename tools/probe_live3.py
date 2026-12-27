"""只读诊断3：新版学习通「我学的课」列表里，课程链接长什么样、点进去作业考试在哪。"""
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

    page.goto("http://mooc1-2.chaoxing.com/visit/interaction", wait_until="domcontentloaded")
    page.wait_for_timeout(5000)
    print("列表页 url:", page.url)

    # 抓取所有带 courseId 的链接
    links = page.evaluate(
        """() => Array.from(document.querySelectorAll('a[href]'))
            .map(a => ({t:(a.innerText||'').trim().slice(0,30), h:a.href}))
            .filter(x => /courseId|courseid|mycourse|visit/i.test(x.h))"""
    )
    print("课程相关链接数:", len(links))
    for l in links[:20]:
        print("  ", l)

    # 找到「Python开发实训」的链接并点击
    try:
        target = page.get_by_text("Python开发实训", exact=False).first
        if target.count():
            # 取其所在可点击元素
            box = target.bounding_box()
            print("\n找到「Python开发实训」，点击…", box)
            target.click(timeout=5000)
            page.wait_for_timeout(8000)
            print("点击后 url:", page.url)
            print("frames:", [f.url for f in page.frames])
            body = page.inner_text("body")
            for kw in ("作业", "考试", "任务", "章节", "作业考试", "任务中心"):
                print(f"  含「{kw}」:", kw in body)
            print("文本前600字:", body[:600].replace("\n", " "))
    except Exception as e:  # noqa: BLE001
        print("点击失败:", e)

    context.close()
    pw.stop()


if __name__ == "__main__":
    main()
