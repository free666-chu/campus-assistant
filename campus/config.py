from __future__ import annotations

import os
from pathlib import Path

APP_NAME = "校园助手"
APP_NAME_EN = "campus-assistant"
DISPLAY_NAME = "校园助手 · 学习通 + 到梦空间"
VERSION = "1.0.0"

DEFAULT_HOST = "0.0.0.0"
DEFAULT_PORT = int(os.environ.get("CAMPUS_PORT", "8765"))

# 统一项目根目录 = 本文件所在包的上一级（campus-assistant/）
ROOT = Path(__file__).resolve().parent.parent
WEB_DIR = ROOT / "web"

# 两个子模块的“家目录”（该目录下必须直接包含 dreamspace/ 或 xuexitong/ 包）。
# 默认指向原程序所在位置；若目录变化，可设置环境变量或直接修改下方默认值。
DREAMSPACE_HOME_ENV = "DREAMSPACE_HOME"
XUEXITONG_HOME_ENV = "XUEXITONG_HOME"
# 默认按“同级目录”查找：本仓库与两个子模块放在同一层即可
_SIBLING = ROOT.parent
DEFAULT_DREAMSPACE_HOME = str(_SIBLING / "dreamspace-task-module")
DEFAULT_XUEXITONG_HOME = str(_SIBLING / "xuexitong-assistant")

# 服务 worker / 应用图标
ICON_192 = WEB_DIR / "icons" / "icon-192.png"
ICON_512 = WEB_DIR / "icons" / "icon-512.png"
QR_PATH = ROOT / "data" / "mobile_qr.png"
