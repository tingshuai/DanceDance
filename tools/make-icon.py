#!/usr/bin/env python3
"""Generate the minimal DanceDesktop monogram for macOS and Windows. Requires Pillow."""
from __future__ import annotations

import struct
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter


ROOT = Path(__file__).resolve().parents[1]
SIZE = 1024


def make_icon() -> Image.Image:
    # Fresh direction: a single bold D mark with two rhythm accents.
    im = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    shadow = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle((105, 112, 919, 926), radius=185, fill=(0, 0, 0, 120))
    im.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(26)))

    d = ImageDraw.Draw(im)
    plate = (100, 100, 924, 924)
    rounded = (18, 24, 66, 255)
    d.rounded_rectangle(plate, radius=185, fill=rounded)

    # One continuous-looking D: straight stem and a generous circular bowl.
    d.rounded_rectangle((270, 205, 472, 819), radius=94, fill=(248, 249, 255, 255))
    d.ellipse((275, 205, 830, 819), fill=(248, 249, 255, 255))
    d.ellipse((510, 368, 701, 656), fill=rounded)

    # Two small off-beat dots add motion without introducing another symbol.
    d.ellipse((751, 225, 823, 297), fill=(77, 224, 199, 255))
    d.ellipse((757, 727, 817, 787), fill=(255, 104, 139, 255))

    d.rounded_rectangle((102, 102, 922, 922), radius=183, outline=(255, 255, 255, 35), width=4)
    return im


def write_icns(image: Image.Image, path: Path) -> None:
    entries = []
    for size, chunk in [(16, b"icp4"), (32, b"icp5"), (64, b"icp6"), (128, b"ic07"), (256, b"ic08"), (512, b"ic09"), (1024, b"ic10")]:
        buf = BytesIO()
        image.resize((size, size), Image.Resampling.LANCZOS).save(buf, format="PNG", optimize=True)
        data = buf.getvalue()
        entries.append(chunk + struct.pack(">I", len(data) + 8) + data)
    payload = b"".join(entries)
    path.write_bytes(b"icns" + struct.pack(">I", len(payload) + 8) + payload)


def main() -> None:
    icon = make_icon()
    icon.save(ROOT / "tools" / "icon-preview.png", optimize=True)
    icon.save(ROOT / "windows" / "app.ico", format="ICO", sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
    write_icns(icon, ROOT / "AppIcon.icns")
    print("Generated tools/icon-preview.png, AppIcon.icns, and windows/app.ico")


if __name__ == "__main__":
    main()
