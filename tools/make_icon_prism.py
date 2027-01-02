#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""핫작 v1.3.0 출시 런처 아이콘 생성 — 유리 프리즘 플레이(3번 로고).

원본: tools/app-icon-source-prism.png
      (= downloads/brand/gamebebe-hotjak-logo.png, 2027-01-02 확정 1024×1024 PNG)

원본은 짙은 네이비(#0D1019) 배경 위에 살짝 기울어진 유리 프리즘 플레이 타일이
가운데 놓인 정사각 이미지다. 바깥 검정 여백이 따로 없으므로(배경이 끝까지 채워짐)
따로 배경을 칠하지 않고, 원본의 배경 그라데이션을 그대로 이어(반사 패딩) 두고
아트(유리 타일)만 원하는 비율로 가운데 맞춰 잘라 쓴다.

  - 레거시 ic_launcher.png            : 48dp, 아트 78% (배경 #0D1019 꽉 채운 불투명)
  - 레거시 ic_launcher_round.png      : 같은 그림에 원형 알파 마스크
  - 어댑티브 ic_launcher_foreground.png: 108dp 캔버스, 아트 56dp(≈51.9%)
        → 런처가 보여 주는 가운데 72dp 안에서 아트가 78% — 안전 원(66dp) 안에 들어온다
  - values/colors.xml ic_launcher_background = 원본 배경색(#0D1019)
  - icon-preview-512.png (저장소 루트, .gitignore 대상) = Play 스토어 512 아이콘
  - tools/icon-preview-prism.png = 밝은/어두운 배경·스퀴클·원형 확인 시트

실행: python3 tools/make_icon_prism.py
"""
import math
import os
import shutil

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAIN = os.path.join(ROOT, "app", "src", "main", "res")
SOURCE = os.path.join(ROOT, "tools", "app-icon-source-prism.png")

DENSITIES = {"mdpi": 1, "hdpi": 1.5, "xhdpi": 2, "xxhdpi": 3, "xxxhdpi": 4}
LEGACY_ART = 0.78            # 레거시 48dp 캔버스 대비 아트 최대 변
ADAPTIVE_ART_DP = 56.0       # 어댑티브 108dp 캔버스 대비 아트 최대 변(dp)
VISIBLE = 72.0 / 108.0       # 어댑티브에서 런처가 보여 주는 영역
ART_DIFF = 24                # 배경색과 이만큼 다르면 아트 픽셀
SHEET_TARGETS = (
    os.path.join(ROOT, "tools", "icon-preview-prism.png"),
    os.path.normpath(os.path.join(ROOT, "..", "..", "downloads", "hotjak-launch",
                                  "icon-prism-preview.png")),
)


# ---------------------------------------------------------------- 원본 분석
def load_source():
    src = Image.open(SOURCE).convert("RGB")
    arr = np.asarray(src).astype(np.int16)
    h, w = arr.shape[0], arr.shape[1]
    ring = 24
    edge = np.concatenate([
        arr[:ring].reshape(-1, 3), arr[-ring:].reshape(-1, 3),
        arr[:, :ring].reshape(-1, 3), arr[:, -ring:].reshape(-1, 3),
    ])
    bg = tuple(int(round(v)) for v in np.median(edge, axis=0))
    diff = np.abs(arr - np.array(bg, dtype=np.int16)).max(axis=2)
    mask = diff > ART_DIFF
    ys, xs = np.where(mask)
    x0, x1, y0, y1 = int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max())
    cx, cy = (x0 + x1 + 1) / 2.0, (y0 + y1 + 1) / 2.0
    art_w, art_h = x1 - x0 + 1, y1 - y0 + 1
    r = np.sqrt((xs + 0.5 - cx) ** 2 + (ys + 0.5 - cy) ** 2).max()
    info = {"size": (w, h), "bg": bg, "bbox": (x0, y0, x1, y1), "center": (cx, cy),
            "art": (art_w, art_h), "max_side": max(art_w, art_h), "radius": float(r)}
    return src, arr, info


def compose(arr, info, canvas_px, art_ratio):
    """원본을 art_ratio(캔버스 대비 아트 최대 변)에 맞춰 가운데 자른 정사각 캔버스."""
    cx, cy = info["center"]
    max_side = info["max_side"]
    half = max_side / (2.0 * art_ratio)          # 원본 픽셀 단위 반폭
    h, w = arr.shape[0], arr.shape[1]
    pad = int(math.ceil(max(0.0, half - min(cx, cy, w - cx, h - cy)))) + 4
    if pad > 0:
        ext = np.pad(arr, ((pad, pad), (pad, pad), (0, 0)), mode="reflect")
    else:
        ext = arr
    ext_img = Image.fromarray(ext.astype(np.uint8), "RGB")
    cx += pad
    cy += pad
    box = (cx - half, cy - half, cx + half, cy + half)
    return ext_img.resize((canvas_px, canvas_px), Image.LANCZOS, box=box)


# ---------------------------------------------------------------- 마스크
def squircle_alpha(px, n=4.0, ss=4):
    big = max(px * ss, 8)
    c = (np.arange(big) + 0.5) / big * 2.0 - 1.0
    inside = (np.abs(c[None, :]) ** n + np.abs(c[:, None]) ** n) <= 1.0
    a = inside.astype(np.float32).reshape(px, ss, px, ss).mean(axis=(1, 3))
    return Image.fromarray(np.round(a * 255).astype(np.uint8), "L")


def circle_alpha(px, ss=4):
    big = max(px * ss, 8)
    c = (np.arange(big) + 0.5) / big * 2.0 - 1.0
    inside = (c[None, :] ** 2 + c[:, None] ** 2) <= 1.0
    a = inside.astype(np.float32).reshape(px, ss, px, ss).mean(axis=(1, 3))
    return Image.fromarray(np.round(a * 255).astype(np.uint8), "L")


def masked(img, shape=None):
    out = img.convert("RGBA")
    if shape == "circle":
        out.putalpha(circle_alpha(out.size[0]))
    elif shape == "squircle":
        out.putalpha(squircle_alpha(out.size[0]))
    return out


# ---------------------------------------------------------------- 미리보기 시트
def load_font(size):
    for p in ("/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except OSError:
                continue
    return ImageFont.load_default()


def make_sheet(legacy_master, fg_master, bg, info):
    W, H = 1320, 1010
    sheet = Image.new("RGB", (W, H), (247, 246, 242))
    d = ImageDraw.Draw(sheet)
    f_title, f_sub, f_lbl, f_small, f_name = (load_font(30), load_font(19), load_font(18),
                                              load_font(15), load_font(20))
    INK, INK_SUB = (28, 32, 42), (92, 100, 116)
    LIGHT, DARK = (250, 249, 245), (13, 14, 19)

    d.text((36, 26), "핫작 v1.3.0 출시 아이콘 — 유리 프리즘 플레이 (3번 로고)", font=f_title, fill=INK)
    d.text((36, 72), "원본 gamebebe-hotjak-logo.png 1024×1024 · 배경 #%02X%02X%02X · 아트 %d×%dpx" % (
        bg[0], bg[1], bg[2], info["art"][0], info["art"][1]), font=f_sub, fill=INK_SUB)
    d.text((36, 102), "레거시 아트 %d%% (48dp) · 어댑티브 108dp 캔버스에 아트 %ddp (보이는 72dp 기준 %d%%)"
           % (int(LEGACY_ART * 100), int(ADAPTIVE_ART_DP), round(ADAPTIVE_ART_DP / 72.0 * 100)),
           font=f_small, fill=INK_SUB)

    col_w, top = 616, 136
    vis_len = int(round(fg_master.size[0] * VISIBLE))
    vis_off = (fg_master.size[0] - vis_len) // 2
    vis = fg_master.crop((vis_off, vis_off, vis_off + vis_len, vis_off + vis_len))

    for i, (c_bg, ink, ink_sub, title) in enumerate((
            (LIGHT, INK, INK_SUB, "밝은 런처 배경"),
            (DARK, (226, 230, 238), (150, 158, 174), "어두운 런처 배경"))):
        x0 = 36 + i * (col_w + 16)
        d.rounded_rectangle([x0, top, x0 + col_w, top + 640], radius=18, fill=c_bg)
        d.text((x0 + 20, top + 14), title, font=f_lbl, fill=ink_sub)
        cx = x0 + 24
        # 1) 레거시 48·72·96·144
        d.text((cx, top + 52), "레거시 ic_launcher — 48 · 72 · 96 · 144px (스퀴클 마스크)", font=f_small, fill=ink_sub)
        x = cx
        for px in (48, 72, 96, 144):
            t = masked(legacy_master.resize((px, px), Image.LANCZOS), "squircle")
            sheet.paste(t, (x, top + 78), t)
            x += px + 14
        # 2) 큰 레거시 192 + 원형 144·96
        d.text((cx, top + 244), "ic_launcher 192 · ic_launcher_round 144 · 96", font=f_small, fill=ink_sub)
        t = masked(legacy_master.resize((192, 192), Image.LANCZOS), "squircle")
        sheet.paste(t, (cx, top + 270), t)
        x = cx + 214
        for px in (144, 96):
            t = masked(legacy_master.resize((px, px), Image.LANCZOS), "circle")
            sheet.paste(t, (x, top + 270), t)
            x += px + 14
        # 3) 어댑티브 (보이는 72dp)
        d.text((cx, top + 482), "어댑티브 — 스퀴클 · 원형 (보이는 72dp만)", font=f_small, fill=ink_sub)
        for j, shape in enumerate(("squircle", "circle")):
            t = masked(vis.resize((130, 130), Image.LANCZOS), shape)
            sheet.paste(t, (cx + j * 146, top + 504), t)

    # 실제 홈 화면 크기(48dp) 느낌 확인
    dy = 800
    d.text((36, dy), "실제 크기 느낌 — 48dp 아이콘 (스퀴클 · 원형 · 어댑티브)", font=f_lbl, fill=INK)
    for i, c_bg in enumerate((LIGHT, DARK)):
        x0 = 36 + i * (col_w + 16)
        d.rounded_rectangle([x0, dy + 34, x0 + col_w, dy + 160], radius=18, fill=c_bg)
        x = x0 + 24
        for img, shape in ((legacy_master, "squircle"), (legacy_master, "circle")):
            t = masked(img.resize((48, 48), Image.LANCZOS), shape)
            sheet.paste(t, (x, dy + 72), t)
            x += 48 + 26
        t = masked(vis.resize((48, 48), Image.LANCZOS), "squircle")
        sheet.paste(t, (x, dy + 72), t)
        d.text((x + 60, dy + 85), "핫작", font=f_name, fill=(236, 239, 244) if i else INK)
    d.text((36, 975), "회색 스퀴클 = 삼성 One UI 마스크 근사(n=4) · 원형 = 원형 마스크 · 실제 마스크는 제조사마다 조금 다릅니다.",
           font=f_small, fill=INK_SUB)
    return sheet


# ---------------------------------------------------------------- main
def main():
    src, arr, info = load_source()
    bg = info["bg"]
    bg_hex = "#%02X%02X%02X" % bg
    print("원본 %dx%d · 배경 %s · 아트 bbox %s (%dx%d) · 중심 (%.1f, %.1f) · 최대 반지름 %.1fpx"
          % (info["size"][0], info["size"][1], bg_hex, info["bbox"], info["art"][0],
             info["art"][1], info["center"][0], info["center"][1], info["radius"]))

    adaptive_ratio = ADAPTIVE_ART_DP / 108.0
    art_radius_dp = info["radius"] / info["max_side"] * ADAPTIVE_ART_DP
    print("어댑티브: 아트 %ddp/108dp · 아트 최대 반지름 %.1fdp (안전 원 33.0dp, 보이는 원 36.0dp)"
          % (ADAPTIVE_ART_DP, art_radius_dp))
    assert art_radius_dp <= 33.0, "아트가 어댑티브 안전 원(66dp)을 넘습니다"
    legacy_radius_dp = info["radius"] / info["max_side"] * 48.0 * LEGACY_ART
    print("레거시: 아트 %.1fdp/48dp · 최대 반지름 %.1fdp (원형 반지름 24.0dp)" % (48.0 * LEGACY_ART, legacy_radius_dp))
    assert legacy_radius_dp <= 24.0, "레거시 아트가 원형 마스크 밖으로 나갑니다"

    # 레거시 마스터 (1024px) — 각 해상도로 줄여 쓴다
    legacy_master = compose(arr, info, 1024, LEGACY_ART)
    fg_master = compose(arr, info, 1024, adaptive_ratio)

    for name, mult in DENSITIES.items():
        d_path = os.path.join(MAIN, "mipmap-" + name)
        os.makedirs(d_path, exist_ok=True)
        px = int(round(48 * mult))
        legacy = legacy_master.resize((px, px), Image.LANCZOS)
        legacy.save(os.path.join(d_path, "ic_launcher.png"))
        rnd = legacy.convert("RGBA")
        rnd.putalpha(circle_alpha(px))
        rnd.save(os.path.join(d_path, "ic_launcher_round.png"))
        fg_px = int(round(108 * mult))
        fg_master.resize((fg_px, fg_px), Image.LANCZOS).save(
            os.path.join(d_path, "ic_launcher_foreground.png"))

    with open(os.path.join(MAIN, "values", "colors.xml"), "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="utf-8"?>\n<resources>\n'
                '    <color name="ic_launcher_background">%s</color>\n'
                '</resources>\n' % bg_hex)

    # Play 스토어 512×512 아이콘(저장소 루트, .gitignore 대상)
    legacy_master.resize((512, 512), Image.LANCZOS).save(os.path.join(ROOT, "icon-preview-512.png"))

    sheet = make_sheet(legacy_master, fg_master, bg, info)
    for path in SHEET_TARGETS:
        parent = os.path.dirname(path)
        if not os.path.isdir(parent):
            os.makedirs(parent, exist_ok=True)
        sheet.save(path)
        print("시트 저장:", path)
    print("아이콘 생성 완료:", MAIN)


if __name__ == "__main__":
    main()
