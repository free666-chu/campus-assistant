from __future__ import annotations

"""校园助手 —— 学习通 + 到梦空间 一体化命令行入口。

用法：
    python run.py              启动统一服务（默认，含安卓手机端 PWA）
    python run.py serve        同上
    python run.py fetch        读两模块缓存并输出合并 JSON（毫秒级）
    python run.py fetch --cache  同 fetch（读缓存）
    python run.py refresh      真实抓取两模块并输出合并 JSON（约 1~3 分钟）
    python run.py show         命令行打印摘要
"""

import argparse
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from campus import config  # noqa: E402

BANNER = """==========================================================
  校园助手 · 学习通 + 到梦空间 一体化
-----------------------------------------------------------
  手机（同一 Wi-Fi）打开下面地址，点「添加到主屏幕」即可
  像 App 一样安装到安卓手机使用。
  数据接口：GET /api/all 读缓存；POST /api/all 真实抓取
=========================================================="""


def _init_console() -> None:
    if sys.platform == "win32":
        try:
            os.system("chcp 65001 >nul")
        except Exception:
            pass
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass


def _print_show(data: dict) -> None:
    s = data.get("summary") or {}
    p = data.get("profile") or {}
    print("=" * 62)
    print(f"校园助手  {p.get('name', '')}  {p.get('school', '')}")
    print(f"生成时间：{data.get('generated_at')}   {'缓存' if data.get('cache_used') else '实时'}")
    print("-" * 62)
    print(f"学习通：待办 {s.get('tasks_unexpired', 0)} 个作业/考试，未完成课程 {s.get('courses_unfinished', 0)} 门")
    print(f"到梦空间：报名中 {s.get('activities_open', 0)} 个，即将开始报名 {s.get('activities_upcoming', 0)} 个，已报名 {s.get('activities_joined', 0)} 个")
    st = s.get("soonest_task")
    if st:
        print(f"  最近作业截止：{st.get('title')}（{st.get('course')}）{st.get('remaining_text') or st.get('deadline')}")
    ac = s.get("soonest_activity_close")
    if ac:
        print(f"  最近报名截止：{ac.get('name')}  {ac.get('countdown_text')}")
    for e in data.get("errors") or []:
        print(f"  [提示] {e}")
    print("=" * 62)


def main(argv=None) -> int:
    _init_console()
    parser = argparse.ArgumentParser(description="校园助手 · 学习通 + 到梦空间 一体化")
    parser.add_argument("command", nargs="?", default="serve",
                        choices=["serve", "fetch", "json", "refresh", "sync", "show", "login"],
                        help="serve(默认)=启动统一服务  fetch/json=读缓存输出JSON  refresh/sync=真实抓取  show=打印摘要")
    parser.add_argument("--port", type=int, default=config.DEFAULT_PORT, help="接口端口（默认 8765）")
    parser.add_argument("--host", default=None, help="监听地址（默认 0.0.0.0，允许手机/局域网）")
    parser.add_argument("--no-open", action="store_true", help="不自动打开浏览器")
    parser.add_argument("--cache", action="store_true", help="fetch 时只读缓存")
    parser.add_argument("--headed", action="store_true", help="抓取时显示浏览器窗口")
    parser.add_argument("--timeout", type=int, default=None, help="等待登录的秒数")
    args = parser.parse_args(argv)
    cmd = args.command

    if cmd in ("fetch", "json", "show"):
        from campus import fetch_cached, fetch_all

        if args.cache or cmd == "show" or cmd == "json":
            data = fetch_cached()
        else:
            data = fetch_all(headed=args.headed, login_timeout=args.timeout)
        if cmd == "show":
            _print_show(data)
        else:
            sys.stdout.write(json.dumps(data, ensure_ascii=False, indent=2))
            sys.stdout.write("\n")
            sys.stdout.flush()
        return 0

    if cmd in ("refresh", "sync"):
        from campus import fetch_all

        data = fetch_all(headed=args.headed, login_timeout=args.timeout)
        _print_show(data)
        return 0

    if cmd == "login":
        # 引导登录两个模块：分别弹窗扫码（或复用已保存登录态）
        from campus import fetch_all

        print("=" * 62, flush=True)
        print(" 开始登录 / 刷新两个模块", flush=True)
        print(" - 电脑会依次弹出 Edge 窗口显示二维码", flush=True)
        print(" - 到梦空间：用「到梦空间」App 扫一扫", flush=True)
        print(" - 学习通：用「学习通」App 扫一扫（或账号密码登录）", flush=True)
        print(" - 每个平台只需登录一次，之后自动记住", flush=True)
        print("=" * 62, flush=True)
        data = fetch_all(headed=True, login_timeout=args.timeout)
        _print_show(data)
        return 0

    # serve
    from campus import serve

    print(BANNER, flush=True)
    serve(host=args.host, port=args.port, open_browser=not args.no_open)
    return 0


if __name__ == "__main__":
    code = 0
    try:
        code = main()
    except KeyboardInterrupt:
        code = 130
    except Exception as exc:  # noqa: BLE001
        print(f"[校园助手] 失败：{exc}", file=sys.stderr)
        code = 1
    raise SystemExit(code)
