from __future__ import annotations

"""聚合层：把「学习通」与「到梦空间」两个模块的数据合并成统一 JSON 信封，供 HTTP 接口与移动端 PWA 使用。"""

import time
from typing import Any

from . import config, modules


def _ds_cached() -> dict[str, Any] | None:
    try:
        report = modules.dreamspace_report()
        snap = report.load_snapshot()
        return snap if isinstance(snap, dict) else None
    except Exception:
        return None


def _xt_cached() -> dict[str, Any] | None:
    try:
        collector = modules.xuexitong_collector()
        summary = collector.load_summary()
        return summary if isinstance(summary, dict) else None
    except Exception:
        return None


def _xt_envelope(summary: dict[str, Any]) -> dict[str, Any]:
    """把 xuexitong 原始 summary 规整成稳定结构（与 fetch_all 输出一致）。"""
    tasks = summary.get("tasks") or {}
    return {
        "ok": True,
        "generated_at": summary.get("generated_at"),
        "generated_ts": summary.get("generated_ts"),
        "profile": summary.get("profile") or {},
        "timetable": summary.get("timetable") or {},
        "courses": summary.get("courses") or [],
        "courses_summary": summary.get("courses_summary") or {},
        "tasks": {
            "unexpired": tasks.get("unexpired") or [],
            "expired": tasks.get("expired") or [],
            "unknown": tasks.get("unknown") or [],
        },
        "tasks_summary": tasks.get("summary") or {},
        "skipped_courses": summary.get("skipped_courses") or [],
    }


def _compute_summary(ds: dict[str, Any] | None, xt: dict[str, Any] | None) -> dict[str, Any]:
    out: dict[str, Any] = {}

    if xt:
        ts = xt.get("tasks_summary") or (xt.get("tasks") or {}).get("summary") or {}
        cs = xt.get("courses_summary") or {}
        unexpired = (xt.get("tasks") or {}).get("unexpired") or []
        out["tasks_unexpired"] = ts.get("unexpired", 0) or len(unexpired)
        out["tasks_total"] = ts.get("total", 0)
        out["tasks_expired"] = ts.get("expired", 0)
        out["courses_total"] = cs.get("total", 0)
        out["courses_unfinished"] = cs.get("unfinished", 0)
        if unexpired:
            out["soonest_task"] = unexpired[0]
    else:
        for k in ("tasks_unexpired", "tasks_total", "tasks_expired", "courses_total", "courses_unfinished"):
            out[k] = 0

    if ds:
        s = ds.get("summary") or {}
        followed = ds.get("followed") or []
        open_items = [a for a in followed if ((a.get("registration") or {}).get("status_code") == "open")]
        upcoming_items = [a for a in followed if ((a.get("registration") or {}).get("status_code") == "upcoming")]
        out["activities_joined"] = s.get("joined_count", len(ds.get("joined") or []))
        out["activities_followed"] = s.get("followed_count", len(followed))
        out["activities_open"] = s.get("followed_open_count", len(open_items))
        out["activities_upcoming"] = s.get("followed_upcoming_count", len(upcoming_items))
        close = s.get("followed_open_soonest_close")
        if close:
            out["soonest_activity_close"] = close
    else:
        for k in ("activities_joined", "activities_followed", "activities_open", "activities_upcoming"):
            out[k] = 0

    return out


def build_combined(ds: dict[str, Any] | None, xt: dict[str, Any] | None, *, cache_used: bool) -> dict[str, Any]:
    errors: list[str] = []
    if ds is None:
        errors.append("到梦空间暂无缓存数据")
    if xt is None:
        errors.append("学习通暂无缓存数据")

    xt_env = _xt_envelope(xt) if xt else None

    generated = []
    if ds and ds.get("generated_at"):
        generated.append(str(ds["generated_at"]))
    if xt and xt.get("generated_at"):
        generated.append(str(xt["generated_at"]))
    generated_at = " / ".join(generated) or None

    profile: dict[str, Any] = {}
    if xt and xt.get("profile"):
        profile["name"] = (xt.get("profile") or {}).get("name") or ""
        profile["school"] = (xt.get("profile") or {}).get("school") or ""
    if ds and ds.get("user"):
        profile["dreamspace_user"] = ds["user"]

    summary = _compute_summary(ds, xt_env)

    return {
        "ok": True,
        "app": config.APP_NAME,
        "version": config.VERSION,
        "generated_at": generated_at,
        "generated_ts": int(time.time() * 1000),
        "cache_used": bool(cache_used),
        "profile": profile,
        "summary": summary,
        "dreamspace": ds,
        "xuexitong": xt_env,
        "errors": errors,
        "warnings": [],
    }


def cached_combined() -> dict[str, Any]:
    """读取两个模块的本地缓存并合并（不启动浏览器，毫秒级）。"""
    ds = _ds_cached()
    xt = _xt_cached()
    return build_combined(ds, xt, cache_used=True)


def _fetch_dreamspace(*, headed: bool = False, login_timeout: int | None = None) -> tuple[dict[str, Any] | None, str | None]:
    try:
        from dreamspace import service as ds_service

        ds = ds_service.fetch_snapshot(
            only="all", status="all", cache=False, save=True,
            headed=headed, login_timeout=login_timeout,
        )
        return ds, None
    except Exception as exc:  # noqa: BLE001
        return _ds_cached(), f"到梦空间抓取失败：{exc}"


def _fetch_xuexitong(*, headed: bool = False, login_timeout: int | None = None) -> tuple[dict[str, Any] | None, str | None]:
    try:
        from xuexitong import fetch_all as xt_fetch_all

        full = xt_fetch_all(cache=False, headed=headed, login_timeout=login_timeout)
        return (full if isinstance(full, dict) else None), None
    except Exception as exc:  # noqa: BLE001
        return _xt_cached(), f"学习通抓取失败：{exc}"


def fresh_combined(*, headed: bool = False, login_timeout: int | None = None, progress=None) -> dict[str, Any]:
    """并行真实抓取两个模块（到梦空间 ∥ 学习通，各自独立浏览器），再合并。

    progress(stage: str) 可选回调，用于把当前进度实时上报到界面。
    """
    from concurrent.futures import ThreadPoolExecutor

    from . import logincheck

    def setp(stage: str) -> None:
        if progress:
            try:
                progress(stage)
            except Exception:
                pass

    errors: list[str] = []

    setp("检查登录态…")
    st = logincheck.login_status()
    ds_ok = bool(st.get("dreamspace", {}).get("logged_in"))
    xt_ok = bool(st.get("xuexitong", {}).get("logged_in"))
    if not xt_ok:
        errors.append("学习通未登录：抓取时会打开电脑端浏览器弹二维码，请到电脑上扫码")
    if not ds_ok:
        errors.append("到梦空间未登录：抓取时会打开电脑端浏览器弹二维码，请到电脑上扫码")

    setp("并行抓取到梦空间 + 学习通…")
    with ThreadPoolExecutor(max_workers=2, thread_name_prefix="campus") as ex:
        f_ds = ex.submit(_fetch_dreamspace, headed=headed, login_timeout=login_timeout)
        f_xt = ex.submit(_fetch_xuexitong, headed=headed, login_timeout=login_timeout)
        ds, ds_err = f_ds.result()
        xt, xt_err = f_xt.result()
    if ds_err:
        errors.append(ds_err)
    if xt_err:
        errors.append(xt_err)

    setp("汇总结果…")
    combined = build_combined(ds, xt, cache_used=False)
    combined["errors"] = errors + combined.get("errors", [])
    return combined
