#!/usr/bin/env python3
"""(구) 오늘뭐봐(v1.1.x) 런처 아이콘 생성 — 지금은 쓰지 않는다.

v1.3.0부터 핫작 아이콘은 유리 프리즘 플레이(tools/make_icon_prism.py — 원본 tools/app-icon-source-prism.png)로
생성한다. 이 파일은 v1.1.0~v1.1.1 시절 「오늘뭐봐?」 글자 아이콘 기록용으로만 남겨 둔다.

원본: tools/app-icon-source.png (네이버·플레이스토어 프리뷰용 1254px 마스터, 모서리 바깥이 검정)
원본의 둥근 사각형 바깥 검정 여백을 배경 네이비로 채운 뒤,
  - 레거시 아이콘(mipmap-*/ic_launcher.png, ic_launcher_round.png)  : 아트 78%
  - 어댑티브 아이콘 전경(mipmap-*/ic_launcher_foreground.png, 108dp) : 아트 52%, 1.5% 위로 보정
  - 512px 프리뷰(icon-preview-512.png)
  - 확인용 시트(tools/icon-preview-sheet.png, downloads/.../oneulmwobwa-icon-sheet-v2.png)
를 만든다.

v1.1.0까지는 어댑티브 전경의 아트를 108dp 중 64%로 크게 넣어서, 삼성 One UI
스퀴클 마스크 모서리에서 '오늘뭐봐?' 글자(구 아이콘)의 양 끝('오', '?')이 잘렸다.
어댑티브 아이콘은 108dp 캔버스 가운데 72dp만 보이므로, 아트를 52%로 줄이면
보이는 영역(72dp) 기준 78%가 되어 스퀴클 모서리에도 여백이 남는다.
실행: python3 tools/make_icon.py
"""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAIN = os.path.join(ROOT, "app/src/main/res")
SOURCE = os.path.join(ROOT, "tools/app-icon-source.png")

DENSITIES = {"mdpi": 1, "hdpi": 1.5, "xhdpi": 2, "xxhdpi": 3, "xxxhdpi": 4}
DARK_MAX = 22          # 이보다 어두우면 '검정 여백' 후보
BG_FALLBACK = (1, 8, 30)   # 원본 가장자리 네이비(계산 실패 시)

ADAPTIVE_ART = 0.52        # 108dp 캔버스 대비 아트 최대 변 길이(52% → 56dp)
ADAPTIVE_SHIFT_UP = 0.015  # 캔버스 위로 1.5% 보정(하단 모서리 간섭 완화)
LEGACY_ART = 0.78          # 레거시 아이콘 캔버스 대비 아트 최대 변 길이
VISIBLE = 72.0 / 108.0     # 어댑티브 아이콘에서 런처가 실제로 보여 주는 영역(가운데 72dp)
SQUIRCLE_N = 4.0           # 삼성 One UI 스퀴클 근사(초타원 지수)
ART_DIFF = 18              # 배경색과 이만큼 다르면 아트 픽셀

SHEET_TARGETS = (
    os.path.join(ROOT, "tools", "icon-preview-sheet.png"),
    os.path.normpath(os.path.join(ROOT, "..", "..", "downloads", "enter-radar-app",
                                  "oneulmwobwa-icon-sheet-v2.png")),
)


# ---------------------------------------------------------------- 기본 처리

def flood_outside(dark, seed_frame=True):
    """테두리에서 이어진 어두운 픽셀만 4방향으로 번지게 해 '바깥 여백'을 찾는다."""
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


# ---------------------------------------------------------------- 마스크

def squircle_alpha(px, n=SQUIRCLE_N, ss=4):
    """삼성 One UI 스퀴클(|x|^n + |y|^n <= 1) 알파 마스크. ss는 슈퍼샘플링 배수."""
    big = max(px * ss, 8)
    coords = (np.arange(big) + 0.5) / big * 2.0 - 1.0
    inside = (np.abs(coords[None, :]) ** n + np.abs(coords[:, None]) ** n) <= 1.0
    a = inside.astype(np.float32).reshape(px, ss, px, ss).mean(axis=(1, 3))
    return Image.fromarray(np.round(a * 255).astype(np.uint8), "L")


def circle_alpha(px, ss=4):
    big = max(px * ss, 8)
    coords = (np.arange(big) + 0.5) / big * 2.0 - 1.0
    inside = (coords[None, :] ** 2 + coords[:, None] ** 2) <= 1.0
    a = inside.astype(np.float32).reshape(px, ss, px, ss).mean(axis=(1, 3))
    return Image.fromarray(np.round(a * 255).astype(np.uint8), "L")


def squircle_points(px, n=SQUIRCLE_N, steps=1440):
    t = np.linspace(0, 2 * np.pi, steps)
    ct, st = np.cos(t), np.sin(t)
    x = np.sign(ct) * np.abs(ct) ** (2.0 / n) * 0.5 * px + px / 2.0
    y = np.sign(st) * np.abs(st) ** (2.0 / n) * 0.5 * px + px / 2.0
    return list(zip(x.tolist(), y.tolist()))


def apply_mask(img, radius_mask):
    out = img.copy().convert("RGBA")
    out.putalpha(radius_mask)
    return out


# ---------------------------------------------------------------- 구성

def build_foreground(square_img, art_box, bg, canvas, art_ratio, shift_up):
    """어댑티브 전경: 아트 최대 변을 canvas*art_ratio로 맞추고 살짝 위로 올린다."""
    x0, y0, x1, y1 = art_box
    art_w, art_h = x1 - x0 + 1, y1 - y0 + 1
    scale = canvas * art_ratio / max(art_w, art_h)
    size = square_img.size[0]
    scaled = square_img.resize((max(1, int(round(size * scale))),
                                max(1, int(round(size * scale)))), Image.LANCZOS)
    cx = (x0 + x1 + 1) / 2.0 * scale
    cy = (y0 + y1 + 1) / 2.0 * scale
    px = int(round(canvas / 2.0 - cx))
    py = int(round(canvas / 2.0 - cy - shift_up * canvas))
    master = Image.new("RGBA", (canvas, canvas), bg + (255,))
    master.alpha_composite(scaled, (px, py))
    return master, scale


def build_legacy(square_img, art_box, bg, canvas, art_ratio):
    """레거시(비어댑티브) 아이콘: 아트를 canvas*art_ratio로 줄여 배경 네이비 캔버스 가운데에."""
    x0, y0, x1, y1 = art_box
    art_w, art_h = x1 - x0 + 1, y1 - y0 + 1
    scale = canvas * art_ratio / max(art_w, art_h)
    size = square_img.size[0]
    scaled = square_img.resize((max(1, int(round(size * scale))),
                                max(1, int(round(size * scale)))), Image.LANCZOS)
    cx = (x0 + x1 + 1) / 2.0 * scale
    cy = (y0 + y1 + 1) / 2.0 * scale
    px = int(round(canvas / 2.0 - cx))
    py = int(round(canvas / 2.0 - cy))
    master = Image.new("RGBA", (canvas, canvas), bg + (255,))
    master.alpha_composite(scaled, (px, py))
    return master, scale


def measure_clearance(master, bg, crop=None, shape="squircle", label="", strict_th=None):
    """마스크 대비 아트 여백 측정.

    master: 캔버스 전체 이미지(108dp 또는 레거시). crop을 주면 가운데를 잘라 보이는 영역만 본다.
    strict_th: 주면 '선명한 아트'(픽셀 합 > strict_th)만 글자 기준으로 따로 잰다.
    반환: 잘린 아트 픽셀 수, 최소 좌우 여백(dp), 아트 픽셀 수, 잘린 영역 상자(0~1 정규화).
    """
    img = master
    if crop is not None:
        s = int(round(master.size[0] * crop))
        off = (master.size[0] - s) // 2
        img = master.crop((off, off, off + s, off + s))
    px = img.size[0]
    arr = np.asarray(img.convert("RGB")).astype(np.int16)
    art = np.abs(arr - np.array(bg, dtype=np.int16)).max(axis=2) > ART_DIFF

    mask_img = squircle_alpha(px) if shape == "squircle" else circle_alpha(px)
    alpha = np.asarray(mask_img).astype(np.int16)
    inside = alpha >= 128

    clipped = int((art & ~inside).sum())
    total = int(art.sum())
    dp_per_px = (72.0 if crop is not None else 108.0) / px

    # 행별 좌우 여백(스퀴클이 모서리에서 안쪽으로 들어오는 정도를 그대로 반영)
    margins = []
    rows = np.where(art.any(axis=1))[0]
    for y in rows:
        row_art = np.where(art[y])[0]
        row_in = np.where(inside[y])[0]
        if row_art.size == 0 or row_in.size == 0:
            continue
        left = row_art[0] - row_in[0]
        right = row_in[-1] - row_art[-1]
        margins.append(min(left, right))
    min_margin = min(margins) if margins else 0.0

    # 잘린 곳 위치(좌/우 덩어리) — 시트에 빨간 상자로 표시하기 위해
    boxes = []
    clip = art & ~inside
    cols = np.where(clip.any(axis=0))[0]
    if cols.size:
        gaps = np.diff(cols)
        cut = int(np.argmax(gaps)) + 1 if gaps.size and gaps.max() > px * 0.05 else None
        groups = [cols] if cut is None else [cols[:cut], cols[cut:]]
        for g in groups:
            if g.size == 0:
                continue
            rows_g = np.where(clip[:, g].any(axis=1))[0]
            boxes.append((g[0] / px, rows_g[0] / px, (g[-1] + 1) / px, (rows_g[-1] + 1) / px))

    extra = ""
    if strict_th is not None:
        strong = (arr.sum(axis=2) > strict_th)
        s_clip = int((strong & ~inside).sum())
        s_total = int(strong.sum())
        s_margins = []
        for y in np.where(strong.any(axis=1))[0]:
            row_art = np.where(strong[y])[0]
            row_in = np.where(inside[y])[0]
            if row_art.size == 0 or row_in.size == 0:
                continue
            s_margins.append(min(row_art[0] - row_in[0], row_in[-1] - row_art[-1]))
        s_min = min(s_margins) if s_margins else 0.0
        extra = f" | 선명한 글자 기준 잘림 {s_clip:,}px·여백 {s_min * dp_per_px:.2f}dp"

    print(f"    {label:<26} 아트 픽셀 {total:>7,} · 잘림 {clipped:>5,} "
          f"· 최소 좌우 여백 {min_margin * dp_per_px:5.2f}dp{extra}")
    return {"clipped": clipped, "total": total, "min_margin_dp": min_margin * dp_per_px,
            "art_px": total, "px": px, "boxes": boxes}


# ---------------------------------------------------------------- 시트 그리기

def load_font(size, bold=False):
    paths = [
        "/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for p in paths:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except OSError:
                continue
    return ImageFont.load_default()


def tile(master, px, bg, crop=None, shape=None, outline_guide=False):
    """마스터의 (가운데 crop 영역)을 px로 줄이고 마스크를 적용한 타일을 만든다."""
    img = master
    if crop is not None:
        s = int(round(master.size[0] * crop))
        off = (master.size[0] - s) // 2
        img = master.crop((off, off, off + s, off + s))
    out = img.resize((px, px), Image.LANCZOS)
    if shape == "squircle":
        base = Image.new("RGBA", (px, px), bg + (255,))
        base.alpha_composite(apply_mask(out, squircle_alpha(px)))
        out = base
    elif shape == "circle":
        base = Image.new("RGBA", (px, px), bg + (255,))
        base.alpha_composite(apply_mask(out, circle_alpha(px)))
        out = base
    return out


def make_sheet(fg, fg_old, legacy, round_img, bg, m_new, m_old, m_legacy):
    W, H = 1280, 1270
    sheet = Image.new("RGB", (W, H), (247, 246, 242))
    d = ImageDraw.Draw(sheet)

    f_title = load_font(30)
    f_sub = load_font(19)
    f_lbl = load_font(17)
    f_small = load_font(15)

    LIGHT = (250, 249, 245)
    DARK = (13, 14, 19)
    INK = (28, 32, 42)
    INK_SUB = (92, 100, 116)
    INK_D = (226, 230, 238)
    INK_D_SUB = (150, 158, 174)

    d.text((36, 26), "(구) 오늘뭐봐 아이콘 시트 v2 — 삼성 One UI 스퀴클 마스크 확인", font=f_title, fill=INK)
    d.text((36, 70),
           f"어댑티브: 108dp 캔버스 중 가운데 72dp만 보임 · 아트 {int(ADAPTIVE_ART * 100)}%"
           f" · 위로 {ADAPTIVE_SHIFT_UP * 100:.1f}% 보정   |   레거시: 아트 {int(LEGACY_ART * 100)}%",
           font=f_sub, fill=INK_SUB)
    d.text((36, 100),
           "회색 점선 = 스퀴클 마스크 경계 시뮬레이션(초타원 n=4), 주황 점선 = 안드로이드 안전 원 66dp",
           font=f_small, fill=INK_SUB)

    col_w = 600
    top = 130
    bot = 850
    for i, (col_bg, ink, ink_sub, title) in enumerate((
            (LIGHT, INK, INK_SUB, "밝은 런처 배경"),
            (DARK, INK_D, INK_D_SUB, "어두운 런처 배경"))):
        x0 = 36 + i * (col_w + 8)
        d.rounded_rectangle([x0, top, x0 + col_w, bot], radius=18, fill=col_bg)
        d.text((x0 + 20, top + 14), title, font=f_lbl, fill=ink_sub)

    for i, (col_bg, ink, ink_sub) in enumerate(((LIGHT, INK, INK_SUB), (DARK, INK_D, INK_D_SUB))):
        x0 = 36 + i * (col_w + 8)
        cx = x0 + 20

        # 1) 레거시 크기별 (스퀴클 마스크로 잘라 본 모습)
        d.text((cx, top + 52), "ic_launcher 48 · 72 · 96 · 144 (스퀴클 마스크)", font=f_small, fill=ink_sub)
        x = cx
        for px in (48, 72, 96, 144):
            t = tile(legacy, px, col_bg, shape="squircle")
            sheet.paste(t, (x, top + 78), t)
            x += px + 14

        # 2) 큰 레거시 192 + 원형 아이콘
        d.text((cx, top + 240), "ic_launcher 192 · ic_launcher_round 144 · 96", font=f_small, fill=ink_sub)
        t = tile(legacy, 192, col_bg, shape="squircle")
        sheet.paste(t, (cx, top + 266), t)
        x = cx + 206
        for px in (144, 96):
            t = tile(round_img, px, col_bg, shape="circle")
            sheet.paste(t, (x, top + 266), t)
            x += px + 12

        # 3) 어댑티브 (보이는 72dp만)
        d.text((cx, top + 470), "adaptive — 삼성 스퀴클 / 원형 (보이는 72dp만)", font=f_small, fill=ink_sub)
        t = tile(fg, 200, col_bg, crop=VISIBLE, shape="squircle")
        sheet.paste(t, (cx, top + 496), t)
        t = tile(fg, 200, col_bg, crop=VISIBLE, shape="circle")
        sheet.paste(t, (cx + 214, top + 496), t)
        d.text((cx, top + 700), f"잘린 아트 픽셀 — 스퀴클 {m_new['clipped']:,} / 여백 {m_new['min_margin_dp']:.2f}dp",
               font=f_small, fill=ink_sub)

    # 4) 진단: 이전/이후 + 마스크 외곽선·안전원
    dy = 878
    d.text((36, dy), "스퀴클 진단 — v1.1.0(아트 64%) / v1.1.1(아트 52%+1.5% 위) / 마스크 외곽선 겹쳐 보기",
           font=f_lbl, fill=INK)

    def diag(master, x, y, px, caption, clipped, min_margin, visible=72, outline=False, boxes=None):
        crop = visible / 108.0 if visible != 108 else None
        base = Image.new("RGBA", (px, px), LIGHT + (255,))
        t = tile(master, px, LIGHT, crop=crop, shape="squircle")
        base.alpha_composite(t)
        dd = ImageDraw.Draw(base)
        if outline:
            pts = squircle_points(px)
            dd.line(pts + [pts[0]], fill=(120, 126, 140), width=2)
            r = px * (66.0 / visible) / 2.0
            c = px / 2.0
            dd.ellipse([c - r, c - r, c + r, c + r], outline=(235, 140, 60), width=2)
        for (bx0, by0, bx1, by1) in (boxes or []):
            dd.rectangle([bx0 * px - 3, by0 * px - 3, bx1 * px + 3, by1 * px + 3],
                         outline=(232, 60, 50), width=3)
        sheet.paste(base, (x, y), base)
        col = INK if clipped == 0 else (196, 62, 52)
        d.text((x, y + px + 8), caption[0], font=f_small, fill=col)
        d.text((x, y + px + 28), caption[1], font=f_small, fill=col)

    diag(fg_old, 48, dy + 40, 240,
         ("v1.1.0 · 아트 64% (빨간 곳이 잘린 자리)",
          f"잘림 {m_old['clipped']:,}px · 여백 {m_old['min_margin_dp']:.2f}dp"),
         m_old["clipped"], m_old["min_margin_dp"], boxes=m_old["boxes"])
    diag(fg, 336, dy + 40, 240,
         ("v1.1.1 · 아트 52% + 1.5% 위",
          f"잘림 {m_new['clipped']:,}px · 여백 {m_new['min_margin_dp']:.2f}dp"),
         m_new["clipped"], m_new["min_margin_dp"])
    diag(fg, 624, dy + 40, 240,
         ("v1.1.1 + 스퀴클 경계 겹쳐 보기",
          "주황 점선 = 안전 원 66dp"), m_new["clipped"], m_new["min_margin_dp"], outline=True)
    diag(legacy, 912, dy + 40, 240,
         ("legacy (미지원런처 대비) · 아트 78%",
          f"잘림 {m_legacy['clipped']:,}px · 여백 {m_legacy['min_margin_dp']:.2f}dp"),
         m_legacy["clipped"], m_legacy["min_margin_dp"], visible=108)

    d.text((36, 1215),
           "실제 마스크는 제조사·런처마다 조금 다릅니다. 이 시트는 초타원(n=4) 근사로 여백을 확인한 것입니다.",
           font=f_small, fill=INK_SUB)
    return sheet


# ---------------------------------------------------------------- main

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
    print("배경 네이비: #%02X%02X%02X" % bg)

    # 바깥 여백을 배경 네이비로 채운 '정사각' 아이콘
    square = arr.copy()
    square[outside] = bg + (255,)
    square_img = Image.fromarray(square, "RGBA")
    extended = extend_edges(arr, ~outside)
    extended_img = Image.fromarray(extended, "RGBA")

    # 아트(금색) 영역 경계 — 아트 배치 기준
    bright = (arr[:, :, :3].astype(np.int16).sum(axis=2) > 165)
    bright &= ~outside
    ys, xs = np.where(bright)
    x0, x1, y0, y1 = int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max())
    art_box = (x0, y0, x1, y1)
    print(f"아트 경계 x {x0}~{x1} ({x1 - x0 + 1}px), y {y0}~{y1} ({y1 - y0 + 1}px)")

    # 1) 미리보기 512 (스토어 아이콘) — 여백 보정한 레거시 마스터 사용
    leg_master_px = size
    legacy_master, leg_scale = build_legacy(square_img, art_box, bg, leg_master_px, LEGACY_ART)
    legacy_master.resize((512, 512), Image.LANCZOS).save(os.path.join(ROOT, "icon-preview-512.png"))

    # 2) 레거시 아이콘 + 둥근 아이콘
    for name, mult in DENSITIES.items():
        px = int(48 * mult)
        d_path = os.path.join(MAIN, f"mipmap-{name}")
        os.makedirs(d_path, exist_ok=True)
        flat = legacy_master.resize((px, px), Image.LANCZOS)
        flat.save(os.path.join(d_path, "ic_launcher.png"))
        round_icon = Image.new("RGBA", (px, px), (0, 0, 0, 0))
        round_icon.alpha_composite(apply_mask(flat, circle_alpha(px)))
        round_icon.save(os.path.join(d_path, "ic_launcher_round.png"))

    # 3) 어댑티브 전경 (108dp 캔버스, 아트 52% + 1.5% 위)
    master = int(108 * 8)  # 864px 마스터
    fg_master, fg_scale = build_foreground(square_img, art_box, bg, master,
                                           ADAPTIVE_ART, ADAPTIVE_SHIFT_UP)
    fg_old, _ = build_foreground(square_img, art_box, bg, master, 0.64, 0.0)
    print(f"아트 배율 fg {ADAPTIVE_ART * 100:.0f}% / legacy {LEGACY_ART * 100:.0f}% "
          f"(fg scale {fg_scale:.4f}, legacy scale {leg_scale:.4f})")

    for name, mult in DENSITIES.items():
        px = int(108 * mult)
        d_path = os.path.join(MAIN, f"mipmap-{name}")
        os.makedirs(d_path, exist_ok=True)
        fg_master.resize((px, px), Image.LANCZOS).save(
            os.path.join(d_path, "ic_launcher_foreground.png")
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

    # 5) 여백 측정 (스퀴클·원형)
    print("여백 측정:")
    m_new = measure_clearance(fg_master, bg, crop=VISIBLE, shape="squircle", label="adaptive v1.1.1 / 스퀴클", strict_th=330)
    m_new_circle = measure_clearance(fg_master, bg, crop=VISIBLE, shape="circle", label="adaptive v1.1.1 / 원형", strict_th=330)
    m_old = measure_clearance(fg_old, bg, crop=VISIBLE, shape="squircle", label="adaptive v1.1.0(64%) / 스퀴클", strict_th=330)
    m_legacy = measure_clearance(legacy_master, bg, crop=None, shape="squircle", label="legacy 78% / 스퀴클", strict_th=330)

    # 6) 확인용 시트 (밝은/어두운 배경 + 스퀴클 진단)
    sheet = make_sheet(fg_master, fg_old, legacy_master, legacy_master, bg, m_new, m_old, m_legacy)
    for path in SHEET_TARGETS:
        parent = os.path.dirname(path)
        if not os.path.isdir(parent):
            print("건너뜀(폴더 없음):", path)
            continue
        sheet.save(path)
        print("시트 저장:", path)

    print("아이콘 생성 완료:", MAIN)


if __name__ == "__main__":
    main()
