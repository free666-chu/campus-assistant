"""临时自测：验证并行聚合路径（用桩替换真实抓取，不启动浏览器）。"""
import sys
import time

import _paths  # noqa: E402
sys.path.insert(0, str(_paths.CAMPUS_ROOT))
import campus.aggregator as a  # noqa: E402


def stub_ds(**k):
    time.sleep(0.8)
    return {"ok": True, "generated_at": "ds", "joined": [], "followed": [], "summary": {}, "user": {"name": "X"}}, None


def stub_xt(**k):
    time.sleep(0.8)
    return {
        "ok": True, "generated_at": "xt", "profile": {}, "courses": [], "courses_summary": {},
        "tasks": {"unexpired": [], "expired": [], "unknown": []}, "tasks_summary": {}, "timetable": {},
    }, None


a._fetch_dreamspace = stub_ds
a._fetch_xuexitong = stub_xt

t0 = time.time()
out = a.fresh_combined()
dt = time.time() - t0
print(f"耗时 {dt:.2f}s（并行应≈0.8s，串行≈1.6s）")
print("combined ok=", out["ok"], "cache_used=", out["cache_used"],
      "has_ds=", bool(out["dreamspace"]), "has_xt=", bool(out["xuexitong"]))
print("errors=", out["errors"])
