"""只读诊断9：回到旧版后，点「作业」「考试」标签，看作业/考试列表长什么样。"""
import sys

import _paths  # noqa: E402
sys.path.insert(0, str(_paths.XUEXITONG_HOME))

from playwright.sync_api import sync_playwright  # noqa: E402

from xuexitong import config  # noqa: E402

ENTRY = "https://mooc1-2.chaoxing.com/mooc-ans/visit/stucoursemiddle?courseid=0&clazzid=0&vc=1&cpi=0&ismooc2=1&v=2"


def dump_all_frames(page, label):
    print(f"\n===== {label} =====")
    print("主 url:", page.url[:140])
    for i, f in enumerate(page.frames):
        try:
            t = f.inner_text("body")
        except Exception:
            t = ""
        print(f"\n--- frame {i}: {f.url[:120]}")
        print("    文本前600字:", t.strip()[:600].replace("\n", " ") if t.strip() else "(空)")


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

    # 点回到旧版
    fr = next((f for f in page.frames if "studentCourse" in f.url), None)
    if fr:
        try:
            loc = fr.get_by_text("回到旧版", exact=False).first
            if loc.count():
                loc.click(timeout=5000)
                page.wait_for_timeout(8000)
        except Exception as e:  # noqa: BLE001
            print("回到旧版点击失败:", e)

    dump_all_frames(page, "回到旧版后")

    # 点「作业」
    try:
        page.get_by_text("作业", exact=True).first.click(timeout=5000)
        page.wait_for_timeout(5000)
        dump_all_frames(page, "点「作业」后")
    except Exception as e:  # noqa: BLE001
        print("点作业失败:", e)

    # 点「考试」
    try:
        page.get_by_text("考试", exact=True).first.click(timeout=5000)
        page.wait_for_timeout(5000)
        dump_all_frames(page, "点「考试」后")
    except Exception as e:  # noqa: BLE001
        print("点考试失败:", e)

    context.close()
    pw.stop()


if __name__ == "__main__":
    main()
