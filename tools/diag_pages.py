"""诊断：查看抓取失败的调试页面的可见文本，判断是被重定向到登录页还是别的。"""
import re
import html as _html


def txt(p: str) -> str:
    try:
        s = open(p, encoding="utf-8", errors="ignore").read()
    except Exception as e:  # noqa: BLE001
        return f"(读取失败 {e})"
    s = re.sub(r"<script.*?</script>", " ", s, flags=re.S | re.I)
    s = re.sub(r"<style.*?</style>", " ", s, flags=re.S | re.I)
    s = re.sub(r"<[^>]+>", " ", s)
    s = _html.unescape(s)
    s = re.sub(r"\s+", " ", s).strip()
    return s[:1200]


import _paths  # noqa: E402
base = str(_paths.XUEXITONG_HOME / "data" / "debug")
for name in ("timetable_failed.html", "course_267906384_no_task_center.html"):
    print(f"\n========== {name} ==========")
    print(txt(base + "\\" + name))
