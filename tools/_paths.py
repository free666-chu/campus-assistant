"""路径解析：脚本不写死本机路径，按环境变量或同级目录查找。"""
from __future__ import annotations

import os
from pathlib import Path

# 本仓库根目录（campus-assistant/）
CAMPUS_ROOT = Path(__file__).resolve().parent.parent


def _resolve(env_name: str, dirname: str) -> Path:
    """优先环境变量，其次与本仓库同级的目录。"""
    value = os.environ.get(env_name)
    if value:
        return Path(value).expanduser().resolve()
    return (CAMPUS_ROOT.parent / dirname).resolve()


# 两个采集模块的家目录（该目录下需直接包含 xuexitong/ 或 dreamspace/ 包）
XUEXITONG_HOME = _resolve("XUEXITONG_HOME", "xuexitong-assistant")
DREAMSPACE_HOME = _resolve("DREAMSPACE_HOME", "dreamspace-task-module")
