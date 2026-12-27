"""统一 HTTP 服务：单端口同时对外提供「学习通 + 到梦空间」接口与安卓手机端 PWA。

约定：
- GET  /api/all         读取两模块缓存并合并（毫秒级，不启动浏览器）
- POST /api/all         真实抓取两模块并合并（约 1~3 分钟，复用登录态）
- POST /api/refresh     同上（别名）
- GET  /api/dreamspace  只读到梦空间缓存
- GET  /api/xuexitong   只读学习通缓存
- GET  /api/health      两模块状态 + 局域网地址
- GET  /api/docs        接口契约
- GET  /                安卓手机端 PWA（可“添加到主屏幕”安装）
"""

from __future__ import annotations

import ipaddress
import json
import socket
import sys
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from . import aggregator, config, modules

CONTENT_TYPES = {
    ".html": "text/html; charset=utf-8",
    ".js": "application/javascript; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".webmanifest": "application/manifest+json; charset=utf-8",
    ".json": "application/json; charset=utf-8",
    ".svg": "image/svg+xml",
    ".png": "image/png",
    ".ico": "image/x-icon",
}


def log(msg: str) -> None:
    print(f"[{config.APP_NAME}] {msg}", file=sys.stderr, flush=True)


# ---------------------------------------------------------------- 局域网地址
def _is_lan_ip(ip: str) -> bool:
    try:
        addr = ipaddress.ip_address(ip)
        return addr.version == 4 and addr.is_private and not addr.is_loopback and not addr.is_link_local
    except ValueError:
        return False


def get_lan_ips() -> list[str]:
    primary: list[str] = []
    for target in ("8.8.8.8", "223.5.5.5", "192.168.1.1", "10.0.0.1"):
        sock = None
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.settimeout(0.2)
            sock.connect((target, 80))
            ip = sock.getsockname()[0]
            if _is_lan_ip(ip) and ip not in primary:
                primary.append(ip)
        except Exception:
            pass
        finally:
            if sock is not None:
                try:
                    sock.close()
                except Exception:
                    pass
    others: set[str] = set()
    try:
        for info in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET, socket.SOCK_STREAM):
            ip = info[4][0]
            if _is_lan_ip(ip) and ip not in primary:
                others.add(ip)
    except Exception:
        pass
    ordered = sorted(others, key=lambda v: (0 if v.startswith("192.168.") else 1 if v.startswith("10.") else 2, v))
    return primary + ordered


def _generate_qr(url: str, path: Path) -> Path | None:
    try:
        import segno  # type: ignore

        path.parent.mkdir(parents=True, exist_ok=True)
        qr = segno.make(url, error="m")
        qr.save(str(path), scale=8, border=2)
        return path
    except Exception as exc:  # noqa: BLE001
        log(f"二维码生成跳过：{exc}")
        return None


# ---------------------------------------------------------------- 后台刷新任务
# 刷新在后台线程执行，接口立即返回；进度写入 refresh_state，由 /api/health 供界面轮询。
_refresh_lock = threading.Lock()
refresh_state: dict[str, Any] = {
    "running": False,
    "stage": "",
    "started_at": None,
    "finished_at": None,
    "ok": False,
    "error": "",
    "result": None,
}


def _set_stage(stage: str) -> None:
    with _refresh_lock:
        refresh_state["stage"] = stage


def _run_refresh() -> None:
    with _refresh_lock:
        refresh_state.update(running=True, stage="准备中…", started_at=time.time(), finished_at=None, ok=False, error="", result=None)
    try:
        result = aggregator.fresh_combined(progress=_set_stage)
        with _refresh_lock:
            refresh_state.update(ok=True, error="", result=result)
    except Exception as exc:  # noqa: BLE001
        log(f"刷新失败：{exc}")
        with _refresh_lock:
            refresh_state.update(ok=False, error=str(exc))
    finally:
        with _refresh_lock:
            refresh_state.update(running=False, finished_at=time.time())


def start_refresh() -> dict[str, Any]:
    """启动后台刷新；若已在刷新则直接返回当前状态。"""
    with _refresh_lock:
        if refresh_state["running"]:
            return {"ok": True, "started": False, "in_progress": True, "stage": refresh_state["stage"]}
    threading.Thread(target=_run_refresh, daemon=True).start()
    with _refresh_lock:
        return {"ok": True, "started": True, "in_progress": True, "stage": refresh_state["stage"]}


def refresh_status() -> dict[str, Any]:
    with _refresh_lock:
        st = dict(refresh_state)
    if st.get("started_at"):
        st["duration_seconds"] = round((st.get("finished_at") or time.time()) - st["started_at"], 1)
    st.pop("result", None)
    return st


# ---------------------------------------------------------------- 服务器
class Server(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True

    def __init__(self, addr, *, local_url: str = "", lan_urls: list[str] | None = None, qr_path: Path | None = None):
        super().__init__(addr, Handler)
        self.local_url = local_url
        self.lan_urls = lan_urls or []
        self.qr_path = qr_path
        self.started_at = time.strftime("%Y-%m-%d %H:%M:%S")


class Handler(BaseHTTPRequestHandler):
    server_version = "CampusAssistant/1.0"
    protocol_version = "HTTP/1.1"

    @property
    def app(self) -> Server:
        return self.server  # type: ignore[return-value]

    # ---------------- 基础响应
    def _cors(self) -> None:
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Cache-Control", "no-store")

    def _send_bytes(self, status: int, body: bytes, ctype: str) -> None:
        try:
            self.send_response(status)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self._cors()
            self.end_headers()
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            pass

    def _send_json(self, status: int, payload: Any) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self._send_bytes(status, body, "application/json; charset=utf-8")

    def _send_file(self, path: Path, ctype: str | None = None) -> None:
        try:
            data = path.read_bytes()
        except OSError:
            self._send_json(404, {"ok": False, "error": f"文件不存在：{path.name}"})
            return
        self._send_bytes(200, data, ctype or CONTENT_TYPES.get(path.suffix.lower(), "application/octet-stream"))

    def log_message(self, fmt: str, *args: Any) -> None:  # noqa: A003
        return

    def do_OPTIONS(self) -> None:  # noqa: N802
        self._send_bytes(204, b"", "text/plain; charset=utf-8")

    # ---------------- 路由
    def do_GET(self) -> None:  # noqa: N802
        path = urlparse(self.path).path.rstrip("/") or "/"

        if path == "/":
            self._send_file(config.WEB_DIR / "index.html")
            return
        if path in ("/app.js", "/style.css", "/sw.js", "/manifest.webmanifest", "/manifest.json"):
            name = path.lstrip("/")
            self._send_file(config.WEB_DIR / name)
            return
        if path.startswith("/icons/"):
            rel = path[len("/icons/"):]
            if rel and "/" not in rel and ".." not in rel:
                self._send_file(config.WEB_DIR / "icons" / rel)
                return
        if path == "/favicon.ico":
            self._send_bytes(204, b"", "image/x-icon")
            return

        if path == "/qr.png":
            qr = self.app.qr_path
            if qr and qr.exists():
                self._send_file(qr)
            else:
                self._send_json(404, {"ok": False, "error": "未生成二维码（未检测到局域网或未安装 segno）"})
            return

        if path in ("/api/all", "/api/cache", "/api/summary"):
            self._send_json(200, aggregator.cached_combined())
            return

        if path == "/api/dreamspace":
            report = modules.dreamspace_report()
            snap = report.load_snapshot()
            if snap is None:
                self._send_json(404, {"ok": False, "error": "到梦空间暂无缓存数据"})
            else:
                self._send_json(200, snap)
            return

        if path == "/api/xuexitong":
            collector = modules.xuexitong_collector()
            summary = collector.load_summary()
            if summary is None:
                self._send_json(404, {"ok": False, "error": "学习通暂无缓存数据"})
            else:
                self._send_json(200, aggregator._xt_envelope(summary))
            return

        if path == "/api/health":
            self._send_json(200, self._health())
            return

        if path == "/api/docs":
            self._send_json(200, self._docs())
            return

        self._send_json(404, {"ok": False, "error": "接口不存在", "endpoints": ["/", "/api/all", "/api/refresh", "/api/dreamspace", "/api/xuexitong", "/api/health", "/api/docs", "/qr.png"]})

    def do_POST(self) -> None:  # noqa: N802
        path = urlparse(self.path).path.rstrip("/") or "/"
        if path in ("/api/all", "/api/refresh", "/api/fetch"):
            payload = start_refresh()
            log(f"收到刷新请求：{payload.get('stage')}")
            self._send_json(200, payload)
            return
        self._send_json(404, {"ok": False, "error": "接口不存在", "endpoints": ["POST /api/all", "POST /api/refresh"]})

    # ---------------- 健康检查 / 契约
    def _health(self) -> dict[str, Any]:
        cached = aggregator.cached_combined()
        from . import logincheck

        return {
            "ok": True,
            "app": config.APP_NAME,
            "version": config.VERSION,
            "started_at": self.app.started_at,
            "local_url": self.app.local_url,
            "lan_urls": self.app.lan_urls,
            "qr_available": bool(self.app.qr_path and self.app.qr_path.exists()),
            "modules": modules.resolve_info(),
            "has_dreamspace": bool(cached.get("dreamspace")),
            "has_xuexitong": bool(cached.get("xuexitong")),
            "summary": cached.get("summary"),
            "refresh": refresh_status(),
            "login": logincheck.login_status(),
        }

    def _docs(self) -> dict[str, Any]:
        base = self.app.local_url
        lan = self.app.lan_urls[0] if self.app.lan_urls else base
        return {
            "name": config.DISPLAY_NAME,
            "version": config.VERSION,
            "description": "学习通（课表/课程/作业考试）+ 到梦空间（活动/报名）一体化接口与安卓手机端软件。",
            "base_urls": {"local": base, "lan": self.app.lan_urls},
            "endpoints": [
                {"method": "GET", "path": "/api/all", "desc": "读两模块缓存并合并（毫秒级）"},
                {"method": "POST", "path": "/api/all", "desc": "真实抓取两模块并合并（约 1~3 分钟）"},
                {"method": "POST", "path": "/api/refresh", "desc": "同 POST /api/all（别名）"},
                {"method": "GET", "path": "/api/dreamspace", "desc": "只读到梦空间缓存"},
                {"method": "GET", "path": "/api/xuexitong", "desc": "只读学习通缓存"},
                {"method": "GET", "path": "/api/health", "desc": "状态 + 局域网地址"},
                {"method": "GET", "path": "/", "desc": "安卓手机端 PWA（可添加到主屏幕）"},
            ],
            "examples": {
                "mobile_install": f"手机浏览器打开 {lan}/ → 菜单「添加到主屏幕」即可像 App 一样使用",
                "curl_cached": f"curl \"{base}/api/all\"",
                "curl_refresh": f"curl -X POST \"{base}/api/all\"",
                "python": f"from campus import fetch_cached, fetch_all, serve",
            },
        }


# ---------------------------------------------------------------- 启动
def _bind(host: str, port: int, local_url: str, lan_urls: list[str], qr_path: Path | None) -> tuple[Server, int]:
    last_error: Exception | None = None
    for candidate in range(port, port + 15):
        try:
            httpd = Server((host, candidate), local_url=local_url, lan_urls=lan_urls, qr_path=qr_path)
            return httpd, candidate
        except OSError as exc:
            last_error = exc
            if getattr(exc, "errno", None) in (48, 98, 10048, 10013, 10061):
                continue
            raise
    raise RuntimeError(f"无法监听端口 {port}~{port + 14}：{last_error}")


def serve(*, host: str | None = None, port: int | None = None, open_browser: bool = True) -> None:
    bind_host = (host or config.DEFAULT_HOST).strip() or config.DEFAULT_HOST
    requested = int(port or config.DEFAULT_PORT)
    lan_enabled = bind_host in ("0.0.0.0", "::", "")

    httpd, actual = _bind(bind_host, requested, "", [], None)
    local_url = f"http://127.0.0.1:{actual}"
    lan_ips = get_lan_ips() if lan_enabled else []
    lan_urls = [f"http://{ip}:{actual}" for ip in lan_ips]
    httpd.local_url = local_url
    httpd.lan_urls = lan_urls

    qr_path: Path | None = None
    if lan_urls:
        qr_path = config.QR_PATH
        _generate_qr(lan_urls[0] + "/", qr_path)
        httpd.qr_path = qr_path if qr_path.exists() else None

    log("=" * 62)
    log(f"{config.DISPLAY_NAME} v{config.VERSION} · 一体化服务已启动")
    log(f"  本机地址：{local_url}/")
    log(f"  本机接口：{local_url}/api/all")
    if lan_urls:
        log(f"  手机地址（同一 Wi-Fi）：{lan_urls[0]}/")
        log(f"  手机接口：{lan_urls[0]}/api/all")
        if httpd.qr_path:
            log(f"  手机扫码二维码：{httpd.qr_path}")
        log("  手机浏览器打开后点「添加到主屏幕」即可像 App 一样安装使用")
    elif lan_enabled:
        log("  未检测到局域网 IP（可能未连 Wi-Fi），当前仅本机可用")
    for url in lan_urls[1:]:
        log(f"  其他局域网地址：{url}/")
    log("  GET /api/all 读缓存（毫秒级）；POST /api/all 真实抓取（约 1~3 分钟）")
    log("  首次运行若 Windows 防火墙弹窗，请勾选“专用网络”并允许访问")
    log("  按 Ctrl+C 结束服务")
    log("=" * 62)

    if open_browser:
        try:
            webbrowser.open(local_url + "/")
        except Exception:
            pass
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        log("服务已停止")
    finally:
        httpd.server_close()
