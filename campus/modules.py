from __future__ import annotations

"""子模块定位与导入：把「学习通」和「到梦空间」两个既有 Python 包接到统一后端里。

原则：
- 不改动两个原程序的任何源码；
- 直接复用它们已经保存好的登录态（.profile）与缓存（data/），避免重新扫码登录；
- 只在 sys.path 里加上两个原程序所在目录，然后按原名 import。
"""

import os
import sys
from pathlib import Path
from typing import Any

from . import config


def _pick(home_env: str, default: str, pkg_name: str) -> Path:
    """返回“家目录”（其下直接存在 pkg_name/__init__.py）。"""
    candidates: list[str] = []
    env = os.environ.get(home_env, "").strip()
    if env:
        candidates.append(env)
    candidates.append(default)
    # 兜底：也找统一项目自身目录下的同名子目录（若用户把包复制进来）
    candidates.append(str(config.ROOT / pkg_name))
    candidates.append(str(config.ROOT / "modules" / pkg_name))
    for cand in candidates:
        if not cand:
            continue
        home = Path(cand)
        if (home / pkg_name / "__init__.py").exists():
            return home
    raise FileNotFoundError(
        f"未找到子模块「{pkg_name}」：请在 {home_env} 环境变量或 "
        f"campus/config.py 中指定包含 {pkg_name}/ 包的目录。已尝试：{candidates}"
    )


def dreamspace_home() -> Path:
    return _pick(config.DREAMSPACE_HOME_ENV, config.DEFAULT_DREAMSPACE_HOME, "dreamspace")


def xuexitong_home() -> Path:
    return _pick(config.XUEXITONG_HOME_ENV, config.DEFAULT_XUEXITONG_HOME, "xuexitong")


def _ensure_paths() -> None:
    for home in (dreamspace_home(), xuexitong_home()):
        s = str(home)
        if s not in sys.path:
            sys.path.insert(0, s)


def get_dreamspace() -> Any:
    _ensure_paths()
    import dreamspace  # type: ignore

    return dreamspace


def get_xuexitong() -> Any:
    _ensure_paths()
    import xuexitong  # type: ignore

    return xuexitong


def dreamspace_report() -> Any:
    _ensure_paths()
    from dreamspace import report  # type: ignore

    return report


def xuexitong_collector() -> Any:
    _ensure_paths()
    from xuexitong import collector  # type: ignore

    return collector


def resolve_info() -> dict[str, Any]:
    """供健康检查展示：两个子模块分别从哪个目录加载。"""
    info: dict[str, Any] = {}
    for key, fn, pkg in (
        ("dreamspace_home", dreamspace_home, "dreamspace"),
        ("xuexitong_home", xuexitong_home, "xuexitong"),
    ):
        try:
            info[key] = str(fn())
        except FileNotFoundError as exc:
            info[key] = None
            info[key + "_error"] = str(exc)
    return info
