"""只读诊断7：新版课程门户 iframe 里，「任务中心」「作业考试」点进去是什么、链接指向哪。"""
import sys

import _paths  # noqa: E402
sys.path.insert(0, str(_paths.XUEXITONG_HOME))

from playwright.sync_api import sync_playwright  # noqa: E402

from xuexitong import config  # noqa: E402

ENTRY = "https://mooc1-2.chaoxing.com/mooc-ans/visit/stucoursemiddle?courseid=0&clazzid=0&vc=1&cpi=0&ismooc2=1&v=2"


def find_course_frame(page):
    for fr in page.frames:
        if "studentCourse" in fr.url:
            try:
                if fr.inner_text("body"):
                    return fr
            except Exception:
                pass
    return None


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

    fr = find_course_frame(page)
    if not fr:
        print("未找到课程门户 iframe")
        for f in page.frames:
            print("  frame:", f.url[:100])
        context.close()
        pw.stop()
        return

    print("课程门户 frame url:", fr.url)

    # 抓「任务中心」「作业考试」的可点击元素和链接
    info = fr.evaluate(
        """() => Array.from(document.querySelectorAll('a,div,span,li,button'))
            .map(el => ({t:(el.innerText||'').trim(), h:el.href||'', tag:el.tagName}))
            .filter(x => /任务中心|作业考试|作业|考试|待完成|未交/.test(x.t) && x.t.length < 20)"""
    )
    print("相关可点击元素:")
    for i in info[:30]:
        print("  ", i)

    # 尝试点「任务中心」
    try:
        loc = fr.get_by_text("任务中心", exact=False).first
        if loc.count():
            loc.click(timeout=5000)
            page.wait_for_timeout(5000)
            print("\n点击任务中心后 frame url:", fr.url)
            txt = fr.inner_text("body")
            print("含「截止」:", "截止" in txt, " 含「未交」:", "未交" in txt, " 含「作业」:", "作业" in txt)
            print("文本前1000字:", txt[:1000].replace("\n", " "))
    except Exception as e:  # noqa: BLE001
        print("点任务中心失败:", e)

    context.close()
    pw.stop()


if __name__ == "__main__":
    main()
