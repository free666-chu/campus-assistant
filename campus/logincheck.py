from __future__ import annotations

"""登录态只读预检：直接读两个模块的浏览器 Cookie 数据库（不启动浏览器）。

用于让手机界面在抓取前就能知道「哪个平台没登录」，而不是干等超时。
注意：Cookie 是否存在只能证明“有登录痕迹”，是否真正有效要等抓取时在线校验。
"""

import sqlite3
from pathlib import Path
from typing import Any

from . import modules


def _cookie_rows(profile_root: str) -> list[tuple[str, str]]:
    cands = [
        Path(profile_root) / "Default" / "Network" / "Cookies",
        Path(profile_root) / "Default" / "Cookies",
    ]
    for f in cands:
        if not f.exists():
            continue
        try:
            con = sqlite3.connect("file:" + str(f) + "?mode=ro", uri=True)
            cur = con.cursor()
            cur.execute("SELECT host_key, name FROM cookies")
            rows = cur.fetchall()
            con.close()
            return [(r[0], r[1]) for r in rows]
        except Exception:
            continue
    return []


def login_status() -> dict[str, Any]:
    """返回两个模块的登录态概览。"""
    result: dict[str, Any] = {"dreamspace": {}, "xuexitong": {}}

    try:
        home = str(modules.dreamspace_home())
        rows = _cookie_rows(str(Path(home) / ".profile"))
        token = any(name == "dmkj_web_token" and host == "www.5idream.net" for host, name in rows)
        result["dreamspace"] = {
            "logged_in": token,
            "token_present": token,
            "note": "token 存在" if token else "未登录（需要扫码）",
        }
    except Exception as exc:  # noqa: BLE001
        result["dreamspace"] = {"logged_in": False, "error": str(exc)}

    try:
        home = str(modules.xuexitong_home())
        rows = _cookie_rows(str(Path(home) / ".profile"))
        uid = any(name == "_uid" and "chaoxing.com" in host for host, name in rows)
        result["xuexitong"] = {
            "logged_in": uid,
            "has_uid": uid,
            "note": "已登录" if uid else "未登录（需要扫码）",
        }
    except Exception as exc:  # noqa: BLE001
        result["xuexitong"] = {"logged_in": False, "error": str(exc)}

    result["any_missing"] = not (result["dreamspace"].get("logged_in") and result["xuexitong"].get("logged_in"))
    return result
