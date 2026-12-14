#!/usr/bin/env python3
"""오늘뭐봐 런처 아이콘 생성.

원본: tools/app-icon-source.png (네이버·플레이스토어 프리뷰용 1254px 마스터, 모서리 바깥이 검정)
원본의 둥근 사각형 바깥 검정 여백을 배경 네이비로 채운 뒤,
  - 레거시 아이콘(mipmap-*/ic_launcher.png, ic_launcher_round.png)
  - 어댑티브 아이콘 전경(mipmap-*/ic_launcher_foreground.png, 108dp 안전영역)
  - 512px 프리뷰(icon-preview-512.png)
를 만든다. 실행: python3 tools/make_icon.py
"""
import os

import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAIN = os.path.join(ROOT, "app/src/main/res")
SOURCE = os.path.join(ROOT, "tools/app-icon-source.png")

DENSITIES = {"mdpi": 1, "hdpi": 1.5, "xhdpi": 2, "xxhdpi": 3, "xxxhdpi": 4}
DARK_MAX = 22          # 이보다 어두우면 '검정 여백' 후보
BG_FALLBACK = (1, 8, 30)   # 원본 가장자리 네이비(계산 실패 시)


def flood_outside(dark, seed_frame=True):
    """테두리에서 이어진 어두운 픽셀만 4방향으로 번지게 해 '바깥 여백'을 찾는다."""
    h, w = dark.shape
    filled = np.zeros_like(dark)
    filled[0, :] = dark[0, :]
    filled[-1, :] = dark[-1, :]
    filled[:, 0] = dark[:, 0]
    filled[:, -1] = dark[:, -1]

    while True:
        grown = filled.copy()
        grown[1:, :] |= filled[:-1, :]
        grown[:-1, :] |= filled[1:, :]
        grown[:, 1:] |= filled[:, :-1]
        grown[:, :-1] |= filled[:, 1:]
        grown &= dark
        if np.array_equal(grown, filled):
            return filled
        filled = grown


def extend_edges(arr, known, steps=210):
    """알려진 영역 바깥을 이웃 색의 평균으로 메꾸어 네이비 배경이 그대로 이어지게 한다."""
    rgb = arr[:, :, :3].astype(np.float32)
    known = known.copy()
    for _ in range(steps):
        if known.all():
            break
        acc = np.zeros_like(rgb)
        cnt = np.zeros(known.shape, dtype=np.float32)
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            k = np.zeros_like(known)
            a = np.zeros_like(rgb)
            ys = slice(max(0, dy), known.shape[0] + min(0, dy))
            yd = slice(max(0, -dy), known.shape[0] + min(0, -dy))
            xs = slice(max(0, dx), known.shape[1] + min(0, dx))
            xd = slice(max(0, -dx), known.shape[1] + min(0, -dx))
            k[yd, xd] = known[ys, xs]
            a[yd, xd] = rgb[ys, xs]
            acc += a * k[:, :, None]
            cnt += k
        fill = (~known) & (cnt > 0)
        if not fill.any():
            break
        rgb[fill] = acc[fill] / cnt[fill][:, None]
        known |= fill
    out = arr.copy()
    out[:, :, :3] = np.clip(rgb, 0, 255).astype(np.uint8)
    return out


def main():
    src = Image.open(SOURCE).convert("RGBA")
    size = src.size[0]
    arr = np.array(src)

    dark = (arr[:, :, :3].max(axis=2) < DARK_MAX)
    outside = flood_outside(dark)
    ratio = outside.mean()
    print(f"source {src.size[0]}x{src.size[1]}, 바깥 검정 여백 {ratio * 100:.2f}%")

    # 둥근 사각형 테두리 바로 안쪽 네이비를 재서, 그 색으로 바깥 여백을 채운다(이음매 없이)
    band = outside.copy()
    for _ in range(5):
        grown = band.copy()
        grown[1:, :] |= band[:-1, :]
        grown[:-1, :] |= band[1:, :]
        grown[:, 1:] |= band[:, :-1]
        grown[:, :-1] |= band[:, 1:]
        band = grown
    ring = band & ~outside
    ring &= (arr[:, :, :3].astype(np.int16).sum(axis=2) < 165)  # 금색 아트는 제외
    if ring.sum() > 500:
        bg = tuple(int(v) for v in np.median(arr[ring][:, :3], axis=0))
    else:
        bg = BG_FALLBACK
    print("배경 네이비:", bg, "#%02X%02X%02X" % bg)

    # 바깥 여백을 배경 네이비로 채운 '정사각' 아이콘
    square = arr.copy()
    square[outside] = bg + (255,)
    inside = ~outside
    extended = extend_edges(arr, inside)
    extended[~inside] = np.concatenate([extended[~inside][:, :3], np.full((int((~inside).sum()), 1), 255, np.uint8)], axis=1)
    square_img = Image.fromarray(square, "RGBA")
    extended_img = Image.fromarray(extended, "RGBA")

    # 아트(금색) 영역 경계 — 어댑티브 전경 배치 기준
    bright = (arr[:, :, :3].astype(np.int16).sum(axis=2) > 165)
    bright &= ~outside
    ys, xs = np.where(bright)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    print(f"아트 경계 x {x0}~{x1} ({x1 - x0 + 1}px), y {y0}~{y1} ({y1 - y0 + 1}px)")

    # 1) 미리보기 512 (스토어 아이콘)
    preview = square_img.resize((512, 512), Image.LANCZOS)
    preview.save(os.path.join(ROOT, "icon-preview-512.png"))

    # 2) 레거시 아이콘 + 둥근 아이콘
    for name, mult in DENSITIES.items():
        px = int(48 * mult)
        d = os.path.join(MAIN, f"mipmap-{name}")
        os.makedirs(d, exist_ok=True)
        flat = square_img.resize((px, px), Image.LANCZOS)
        flat.save(os.path.join(d, "ic_launcher.png"))

        mask = Image.new("L", (px * 4, px * 4), 0)
        ImageDraw.Draw(mask).ellipse([0, 0, px * 4 - 1, px * 4 - 1], fill=255)
        mask = mask.resize((px, px), Image.LANCZOS)
        round_icon = Image.new("RGBA", (px, px), (0, 0, 0, 0))
        round_icon.paste(flat, (0, 0), mask)
        round_icon.save(os.path.join(d, "ic_launcher_round.png"))

    # 3) 어댑티브 전경 (108dp 캔버스, 아트는 가운데 60% 안에)
    master = int(108 * 8)  # 864px 마스터
    art_target = 0.64 * master
    scale = art_target / max(x1 - x0 + 1, y1 - y0 + 1)
    scaled = extended_img.resize(
        (max(1, int(round(size * scale))), max(1, int(round(size * scale)))),
        Image.LANCZOS,
    )
    cx_art = (x0 + x1) / 2 * scale
    cy_art = (y0 + y1) / 2 * scale
    paste_x = int(round(master / 2 - cx_art))
    paste_y = int(round(master / 2 - cy_art))

    fg_master = Image.new("RGBA", (master, master), bg + (255,))
    fg_master.paste(scaled, (paste_x, paste_y))

    for name, mult in DENSITIES.items():
        px = int(108 * mult)
        d = os.path.join(MAIN, f"mipmap-{name}")
        os.makedirs(d, exist_ok=True)
        fg_master.resize((px, px), Image.LANCZOS).save(
            os.path.join(d, "ic_launcher_foreground.png")
        )

    # 4) 색 리소스·어댑티브 XML
    hex_bg = "#%02X%02X%02X" % bg
    with open(os.path.join(MAIN, "values", "colors.xml"), "w", encoding="utf-8") as f:
        f.write(
            '<?xml version="1.0" encoding="utf-8"?>\n<resources>\n'
            f'    <color name="ic_launcher_background">{hex_bg}</color>\n'
            "</resources>\n"
        )

    anydpi = os.path.join(MAIN, "mipmap-anydpi-v26")
    os.makedirs(anydpi, exist_ok=True)
    for fname in ("ic_launcher.xml", "ic_launcher_round.xml"):
        with open(os.path.join(anydpi, fname), "w", encoding="utf-8") as f:
            f.write(
                '<?xml version="1.0" encoding="utf-8"?>\n'
                '<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n'
                '    <background android:drawable="@color/ic_launcher_background" />\n'
                '    <foreground android:drawable="@mipmap/ic_launcher_foreground" />\n'
                "</adaptive-icon>\n"
            )

    # 5) 한 장짜리 미리보기 (밝은/어두운 런처 배경, 원형 마스크)
    sheet_w = 1180
    sheet = Image.new("RGB", (sheet_w, 760), (246, 245, 240))
    sheet_w = 1180
    d = ImageDraw.Draw(sheet)
    d.rectangle([sheet_w // 2, 0, sheet_w, 760], fill=(16, 17, 22))

    def tile(img, mask_round, px):
        out = img.resize((px, px), Image.LANCZOS)
        if mask_round:
            m = Image.new("L", (px * 4, px * 4), 0)
            ImageDraw.Draw(m).ellipse([0, 0, px * 4 - 1, px * 4 - 1], fill=255)
            m = m.resize((px, px), Image.LANCZOS)
            r = Image.new("RGBA", (px, px), (0, 0, 0, 0))
            r.paste(out, (0, 0), m)
            return r
        return out

    half = sheet_w // 2
    for base_x in (18, half + 18):
        x = base_x
        for px in (48, 72, 96, 144):
            sheet.paste(tile(square_img, False, px), (x, 56), tile(square_img, False, px))
            x += px + 16
        x = base_x
        for px in (192, 144, 96):
            sheet.paste(tile(square_img, True, px), (x, 240), tile(square_img, True, px))
            x += px + 16
        # 어댑티브: 원형·스퀘어클 마스크로 잘라 본 모습
        for i, kind in enumerate(("circle", "squircle")):
            fg = tile(fg_master, kind == "circle", 200)
            sheet.paste(fg, (base_x + i * 230, 440), fg)
    d.text((18, 22), "legacy 48/72/96/144 · round 192/144/96 · adaptive 200", fill=(60, 60, 70))
    d.text((half + 18, 22), "dark launcher", fill=(200, 200, 210))
    sheet.save(os.path.join(ROOT, "tools", "icon-preview-sheet.png"))
    print("아이콘 생성 완료:", MAIN)


if __name__ == "__main__":
    main()
