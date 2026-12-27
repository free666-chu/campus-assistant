"""生成 PWA 应用图标（192 / 512）。运行一次即可：python tools/make_icons.py"""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
ICONS = ROOT / "web" / "icons"
ICONS.mkdir(parents=True, exist_ok=True)


def _font(size: int):
    for p in (r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\msyhbd.ttc", r"C:\Windows\Fonts\simhei.ttf"):
        if Path(p).exists():
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                continue
    return ImageFont.load_default()


def make(size: int) -> Image.Image:
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # 圆角渐变背景
    radius = size // 5
    for y in range(size):
        t = y / size
        r = int(47 + (90 - 47) * t)
        g = int(107 + (141 - 107) * t)
        b = int(255)
        d.rounded_rectangle([0, 0, size - 1, size - 1], radius=radius, fill=(r, g, b, 255))

    # 中心字
    ch = "校"
    font = _font(int(size * 0.52))
    box = d.textbbox((0, 0), ch, font=font)
    w, h = box[2] - box[0], box[3] - box[1]
    d.text(((size - w) / 2 - box[0], (size - h) / 2 - box[1]), ch, font=font, fill=(255, 255, 255, 255))
    return img


for s in (192, 512):
    out = ICONS / f"icon-{s}.png"
    make(s).save(out, "PNG")
    print(f"生成 {out} ({out.stat().st_size} bytes)")
