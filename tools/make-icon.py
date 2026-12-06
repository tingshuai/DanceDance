#!/usr/bin/env python3
"""Package the approved DanceDesktop logo into macOS and Windows icon files. Requires Pillow."""
from __future__ import annotations

import struct
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageOps


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "tools" / "dancedesktop-logo.png"
SIZE = 1024


def load_logo() -> Image.Image:
    with Image.open(SOURCE) as source:
        return ImageOps.fit(source.convert("RGBA"), (SIZE, SIZE), method=Image.Resampling.LANCZOS)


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
    icon = load_logo()
    icon.save(ROOT / "tools" / "icon-preview.png", optimize=True)
    icon.save(ROOT / "windows" / "app.ico", format="ICO", sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
    write_icns(icon, ROOT / "AppIcon.icns")
    print("Generated tools/icon-preview.png, AppIcon.icns, and windows/app.ico from tools/dancedesktop-logo.png")


if __name__ == "__main__":
    main()
