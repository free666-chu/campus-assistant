"""只读诊断12：找 cpi 来源（API 响应 / 页面 / cookie）。"""
import json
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

    # cookie 里有没有 cpi
    cookies = context.cookies()
    cpi_cookies = [c for c in cookies if "cpi" in (c.get("name") or "").lower()]
    print("cpi 相关 cookie:", cpi_cookies)

    # API 响应里有没有 cpi
    page.goto("https://i.chaoxing.com/base", wait_until="domcontentloaded")
    page.wait_for_timeout(3000)
    try:
        raw = page.evaluate(
            "async () => { const r = await fetch('https://mooc1-api.chaoxing.com/mycourse/backclazzdata?view=json&rss=1', {credentials:'include'}); return await r.text(); }"
        )
        data = json.loads(raw)
        # 递归找 cpi 键
        hits = []
        def walk(o, path=""):
            if isinstance(o, dict):
                for k, v in o.items():
                    if "cpi" in k.lower() and not isinstance(v, (dict, list)):
                        hits.append((path + "/" + k, v))
                    walk(v, path + "/" + k)
            elif isinstance(o, list):
                for i, v in enumerate(o[:3]):
                    walk(v, path + f"[{i}]")
        walk(data)
        print("API 中 cpi 字段:", hits[:10])
        # 打印第一个课程对象的键
        ch = (data.get("channelList") or [{}])[0]
        content = ch.get("content") or {}
        course = content.get("course") or {}
        cdata = (course.get("data") or [{}])[0]
        print("单门课 API 字段:", list(cdata.keys()))
        print("单门课 cpi 值:", cdata.get("cpi"), " id:", cdata.get("id"), " name:", cdata.get("name"))
    except Exception as e:  # noqa: BLE001
        print("API 检查失败:", e)

    context.close()
    pw.stop()


if __name__ == "__main__":
    main()
