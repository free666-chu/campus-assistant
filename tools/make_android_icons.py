"""生成安卓启动图标（各密度 mipmap）。复用 PWA 的 icon-512.png。"""
from pathlib import Path

from PIL import Image

import _paths  # noqa: E402
ROOT = Path(_paths.CAMPUS_ROOT)
SRC = ROOT / "web" / "icons" / "icon-512.png"
ANDROID = ROOT / "android" / "app" / "src" / "main" / "res"

SIZES = {
    "mdpi": 48,
    "hdpi": 72,
    "xhdpi": 96,
    "xxhdpi": 144,
    "xxxhdpi": 192,
}


def main() -> None:
    img = Image.open(SRC).convert("RGBA")
    for bucket, size in SIZES.items():
        out = ANDROID / f"mipmap-{bucket}" / "ic_launcher.png"
        out.parent.mkdir(parents=True, exist_ok=True)
        img.resize((size, size), Image.LANCZOS).save(out, "PNG")
        print("生成", out.name, size, "px")
    # 方形图标也放一份（部分启动器用）
    square = ANDROID / "drawable" / "ic_launcher_square.png"
    square.parent.mkdir(parents=True, exist_ok=True)
    img.save(square, "PNG")
    print("生成", square)


if __name__ == "__main__":
    main()
