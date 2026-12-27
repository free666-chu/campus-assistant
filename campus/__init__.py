"""校园助手 —— 学习通 + 到梦空间 一体化模块。

对外统一入口：

    from campus import fetch_all, fetch_cached, serve

    data = fetch_cached()          # 读两个模块的缓存（毫秒级，不启动浏览器）
    data = fetch_all()             # 真实抓取两个模块并合并（需登录态）
    serve()                        # 启动统一 HTTP 服务 + 安卓手机端 PWA
"""

from __future__ import annotations

from . import config
from .aggregator import build_combined, cached_combined, fresh_combined

__version__ = config.VERSION
__all__ = ["__version__", "fetch_all", "fetch_cached", "serve", "config"]


def fetch_cached() -> dict:
    """读取学习通 + 到梦空间两个模块的本地缓存并合并返回（毫秒级）。"""
    return cached_combined()


def fetch_all(*, headed: bool = False, login_timeout: int | None = None) -> dict:
    """真实抓取学习通 + 到梦空间并合并（复用持久登录态，必要时弹窗扫码一次）。"""
    return fresh_combined(headed=headed, login_timeout=login_timeout)


def serve(*, host: str | None = None, port: int | None = None, open_browser: bool = True) -> None:
    """启动统一 HTTP 服务：本机 + 同 Wi-Fi 手机均可访问，含安卓手机端 PWA。"""
    from .server import serve as _serve

    _serve(host=host, port=port, open_browser=open_browser)
