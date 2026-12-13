#!/usr/bin/env python3
"""엔터레이더 런처 아이콘 생성 (레이더 모티프)."""
import math
import os
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAIN = os.path.join(ROOT, "app/src/main/res")
GOLD = (200, 150, 46)
GOLD_LIGHT = (245, 206, 120)
NAVY_TOP = (13, 18, 38)
NAVY_BOTTOM = (26, 33, 62)


def bg_layer(size):
    img = Image.new("RGBA", (size, size), NAVY_BOTTOM + (255,))
    d = ImageDraw.Draw(img)
    for y in range(size):
        t = y / max(1, size - 1)
        c = tuple(int(NAVY_TOP[i] + (NAVY_BOTTOM[i] - NAVY_TOP[i]) * t) for i in range(3))
        d.line([(0, y), (size, y)], fill=c + (255,))
    return img


def motif(size, scale=1.0):
    """레이더 화면을 투명 배경 위에 그린다. scale 로 여백을 조절한다."""
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    cx = cy = size / 2
    r = size * 0.42 * scale

    # 스윕(빗자루) 부채꼴
    sweep = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sweep)
    steps = 40
    for i in range(steps):
        a0 = -90 - 60 + (60 * i / steps)
        a1 = -90 - 60 + (60 * (i + 1) / steps)
        alpha = int(6 + 120 * (i / steps) ** 2)
        sd.pieslice(
            [cx - r, cy - r, cx + r, cy + r],
            start=a0, end=a1, fill=GOLD_LIGHT + (alpha,),
        )
    sweep = sweep.filter(ImageFilter.GaussianBlur(size * 0.006))
    img = Image.alpha_composite(img, sweep)

    d = ImageDraw.Draw(img)
    # 동심원
    for frac, w, alpha in ((1.0, 0.018, 210), (0.66, 0.013, 160), (0.33, 0.011, 120)):
        rr = r * frac
        d.ellipse(
            [cx - rr, cy - rr, cx + rr, cy + rr],
            outline=GOLD + (alpha,), width=max(1, int(size * w)),
        )
    # 십자 눈금
    tick = size * 0.055
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        d.line(
            [(cx + dx * r, cy + dy * r), (cx + dx * (r + tick), cy + dy * (r + tick))],
            fill=GOLD + (200,), width=max(1, int(size * 0.016)),
        )
    # 스윕 라인
    ang = math.radians(-32)
    d.line(
        [(cx, cy), (cx + r * math.cos(ang), cy + r * math.sin(ang))],
        fill=GOLD_LIGHT + (235,), width=max(1, int(size * 0.014)),
    )
    # 중심점과 표적
    d.ellipse([cx - size * 0.028, cy - size * 0.028, cx + size * 0.028, cy + size * 0.028],
              fill=GOLD_LIGHT + (255,))
    for bx, by, br in ((0.46, -0.34, 0.032), (-0.30, 0.42, 0.024)):
        px, py, pr = cx + r * bx * 2 * 0.5, cy + r * by * 2 * 0.5, size * br
        d.ellipse([px - pr, py - pr, px + pr, py + pr], fill=(255, 255, 255, 225))
    return img


def rounded(img, radius_ratio=0.22):
    size = img.size[0]
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        [0, 0, size - 1, size - 1], radius=int(size * radius_ratio), fill=255
    )
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.paste(img, (0, 0), mask)
    return out


DENSITIES = {"mdpi": 1, "hdpi": 1.5, "xhdpi": 2, "xxhdpi": 3, "xxxhdpi": 4}


def main():
    base = 512
    full = Image.alpha_composite(bg_layer(base), motif(base, scale=0.92))
    hero = rounded(full)
    hero.save(os.path.join(ROOT, "icon-preview-512.png"))

    # 레거시 아이콘 (48dp)
    for name, mult in DENSITIES.items():
        px = int(48 * mult)
        out = hero.resize((px, px), Image.LANCZOS)
        d = os.path.join(MAIN, f"mipmap-{name}")
        os.makedirs(d, exist_ok=True)
        out.save(os.path.join(d, "ic_launcher.png"))
        out.save(os.path.join(d, "ic_launcher_round.png"))

    # 어댑티브 아이콘 전경 (108dp, 안전영역 66%)
    fg_base = 432
    fg = motif(fg_base, scale=0.72)
    for name, mult in DENSITIES.items():
        px = int(108 * mult)
        d = os.path.join(MAIN, f"mipmap-{name}")
        os.makedirs(d, exist_ok=True)
        fg.resize((px, px), Image.LANCZOS).save(os.path.join(d, "ic_launcher_foreground.png"))

    # 색/어댑티브 XML
    v = os.path.join(MAIN, "values")
    os.makedirs(v, exist_ok=True)
    with open(os.path.join(v, "colors.xml"), "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="utf-8"?>\n<resources>\n'
                '    <color name="ic_launcher_background">#0D1226</color>\n</resources>\n')

    anydpi = os.path.join(MAIN, "mipmap-anydpi-v26")
    os.makedirs(anydpi, exist_ok=True)
    for fname, fg_ref in (("ic_launcher.xml", "@mipmap/ic_launcher_foreground"),
                          ("ic_launcher_round.xml", "@mipmap/ic_launcher_foreground")):
        with open(os.path.join(anydpi, fname), "w", encoding="utf-8") as f:
            f.write('<?xml version="1.0" encoding="utf-8"?>\n'
                    '<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n'
                    '    <background android:drawable="@color/ic_launcher_background" />\n'
                    f'    <foreground android:drawable="{fg_ref}" />\n'
                    '</adaptive-icon>\n')
    print("icons written to", MAIN)


if __name__ == "__main__":
    main()
