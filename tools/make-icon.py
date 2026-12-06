#!/usr/bin/env python3
"""Generate the DanceDesktop app icons for macOS and Windows. Requires Pillow."""
from __future__ import annotations

import struct
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter


ROOT = Path(__file__).resolve().parents[1]
SIZE = 1024


def rounded(draw: ImageDraw.ImageDraw, box, radius, fill, outline=None, width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def make_icon() -> Image.Image:
    # A dancing desktop tile inside a monitor, with a music note to tie the icon
    # to the app's animation and per-motion soundtrack features.
    im = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    shadow = Image.new("RGBA", im.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    rounded(sd, (105, 112, 919, 926), 185, (0, 0, 0, 130))
    shadow = shadow.filter(ImageFilter.GaussianBlur(25))
    im.alpha_composite(shadow)

    # Smooth vertical gradient clipped to the rounded app-icon plate.
    grad = Image.new("RGBA", im.size, (0, 0, 0, 0))
    px = grad.load()
    top, bottom = (53, 82, 194), (12, 16, 48)
    for y in range(100, 925):
        t = (y - 100) / 824
        c = tuple(round(top[i] * (1 - t) + bottom[i] * t) for i in range(3)) + (255,)
        for x in range(100, 925):
            px[x, y] = c
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((100, 100, 924, 924), radius=185, fill=255)
    im.alpha_composite(Image.composite(grad, Image.new("RGBA", im.size), mask))
    d = ImageDraw.Draw(im)

    # Subtle stage glow.
    glow = Image.new("RGBA", im.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((190, 210, 850, 880), fill=(125, 159, 255, 62))
    glow = glow.filter(ImageFilter.GaussianBlur(105))
    im.alpha_composite(glow)
    d = ImageDraw.Draw(im)

    # Monitor bezel and screen.
    rounded(d, (210, 245, 814, 705), 54, (238, 243, 255, 255), outline=(255, 255, 255, 235), width=8)
    rounded(d, (238, 273, 786, 670), 31, (24, 35, 91, 255))
    # A few tiny desktop tiles establish the screen context.
    for x, y, color in [(280, 318, (74, 213, 175)), (344, 318, (255, 194, 66)), (280, 382, (255, 104, 134))]:
        rounded(d, (x, y, x + 35, y + 35), 9, color)

    # Dancing figure: vivid rounded limbs and a bright tile head.
    joints = {
        "hip": (517, 520), "neck": (513, 418), "el": (432, 430), "hand": (385, 348),
        "er": (606, 464), "handr": (680, 405), "kl": (465, 612), "fl": (407, 645),
        "kr": (577, 609), "fr": (644, 642),
    }
    d.line([joints["hip"], joints["kl"], joints["fl"]], fill=(246, 104, 172), width=35, joint="curve")
    d.line([joints["hip"], joints["kr"], joints["fr"]], fill=(70, 199, 255), width=35, joint="curve")
    d.line([joints["neck"], joints["el"], joints["hand"]], fill=(255, 198, 66), width=35, joint="curve")
    d.line([joints["neck"], joints["er"], joints["handr"]], fill=(97, 230, 175), width=35, joint="curve")
    d.line([joints["neck"], joints["hip"]], fill=(133, 148, 255), width=53, joint="curve")
    for name, color in [("hip", (88, 148, 255)), ("neck", (88, 148, 255)), ("el", (255, 198, 66)), ("er", (97, 230, 175)), ("kl", (246, 104, 172)), ("kr", (70, 199, 255))]:
        x, y = joints[name]
        rounded(d, (x - 24, y - 24, x + 24, y + 24), 12, color)
    d.ellipse((477, 320, 552, 395), fill=(248, 250, 255), outline=(255, 255, 255), width=5)
    d.ellipse((496, 351, 505, 365), fill=(25, 34, 85))
    d.ellipse((526, 351, 535, 365), fill=(25, 34, 85))

    # Monitor stand/base.
    d.polygon([(478, 705), (546, 705), (566, 780), (458, 780)], fill=(229, 236, 255))
    rounded(d, (398, 770, 627, 807), 18, (242, 246, 255))

    # Music note and sparkle accents.
    d.ellipse((682, 312, 734, 354), fill=(255, 211, 78))
    d.rounded_rectangle((721, 220, 739, 340), radius=9, fill=(255, 211, 78))
    d.line([(732, 224), (795, 245), (795, 270)], fill=(255, 211, 78), width=18)
    d.ellipse((768, 255, 816, 295), fill=(255, 211, 78))
    for x, y, r in [(286, 547, 11), (735, 555, 10), (316, 492, 7)]:
        d.ellipse((x-r, y-r, x+r, y+r), fill=(255, 255, 255, 200))

    # Thin inner highlight, matching macOS icon treatment.
    d.rounded_rectangle((102, 102, 922, 922), radius=184, outline=(255, 255, 255, 45), width=4)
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
