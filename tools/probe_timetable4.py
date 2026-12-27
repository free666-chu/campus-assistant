"""只读诊断：空间页全部应用（setUrl 入口），找「课表」应用。"""
import re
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

    html = page.content()
    # 提取所有 setUrl 调用（应用入口）
    apps = re.findall(r"setUrl\(\s*['\"](\d+)['\"]\s*,\s*['\"]([^'\"]+)['\"]", html)
    print("setUrl 应用入口:")
    for aid, url in apps:
        print(f"  appid={aid}  url={url[:110]}")

    # 页面里是否含「课表」字样
    body = page.inner_text("body")
    print("\n空间页含「课表」:", "课表" in body)

    # 找「更多」/「全部应用」入口
    more = page.evaluate(
        """() => Array.from(document.querySelectorAll('a,div,span,li,button'))
            .map(e => ({t:(e.innerText||'').trim(), h:e.href||'', oc:(e.getAttribute('onclick')||'').slice(0,50)}))
            .filter(x => /更多|全部应用|应用中心|我的应用/.test(x.t) && x.t.length < 20)"""
    )
    print("更多应用入口:", more[:10])

    context.close()
    pw.stop()


if __name__ == "__main__":
    main()
