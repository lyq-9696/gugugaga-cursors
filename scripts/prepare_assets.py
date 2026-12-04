#!/usr/bin/env python3
"""
Prepare 1024x1024 transparent PNG cursor masters, manifest.json, 状态映射表.csv,
and 总览.png for the 咕咕嘎嘎 (Gugugaga) AI Kid Windows 11 cursor set.
"""

from __future__ import annotations

import csv
import json
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "cursor_assets" / "raw"
MASTER_DIR = ROOT / "cursor_assets" / "masters"

STATES = [
    {
        "id": 1,
        "slug": "normal_select",
        "name_zh": "正常选择",
        "windows_role": "Normal select",
        "registry_key": "Arrow",
        "legacy_short_name": "pointer.cur",
        "meme_form": "抱着深灰大箭头、呆萌小o嘴",
        "hotspot_mode": "top_left_tip",
        "hotspot_256": [18, 18],
        "animated_suggested": False,
    },
    {
        "id": 2,
        "slug": "text_select",
        "name_zh": "文本选择",
        "windows_role": "Text select",
        "registry_key": "IBeam",
        "legacy_short_name": "beam.cur",
        "meme_form": "抱 I 形光标、小翅托腮思考",
        "hotspot_mode": "vertical_shaft_center",
        "hotspot_256": [96, 128],
        "animated_suggested": False,
    },
    {
        "id": 3,
        "slug": "link_select",
        "name_zh": "链接选择",
        "windows_role": "Link select",
        "registry_key": "Hand",
        "legacy_short_name": "link.cur",
        "meme_form": "元气前倾伸手指向左上方",
        "hotspot_mode": "leftmost_tip",
        "hotspot_256": [24, 128],
        "animated_suggested": False,
    },
    {
        "id": 4,
        "slug": "working_in_background",
        "name_zh": "后台运行",
        "windows_role": "Working in background",
        "registry_key": "AppStarting",
        "legacy_short_name": "working.cur",
        "meme_form": "蓝环加载圈 + 抱奶瓶眯眼笑",
        "hotspot_mode": "blue_ring_center",
        "hotspot_256": [78, 128],
        "animated_suggested": True,
    },
    {
        "id": 5,
        "slug": "vertical_resize",
        "name_zh": "垂直调整",
        "windows_role": "Vertical resize",
        "registry_key": "SizeNS",
        "legacy_short_name": "vert.cur",
        "meme_form": "攀着上下双向箭头呆萌仰望",
        "hotspot_mode": "vertical_shaft_center",
        "hotspot_256": [128, 128],
        "animated_suggested": False,
    },
    {
        "id": 6,
        "slug": "horizontal_resize",
        "name_zh": "水平调整",
        "windows_role": "Horizontal resize",
        "registry_key": "SizeWE",
        "legacy_short_name": "horz.cur",
        "meme_form": "鼓起腮帮子拉开左右双向箭头",
        "hotspot_mode": "center",
        "hotspot_256": [128, 128],
        "animated_suggested": False,
    },
    {
        "id": 7,
        "slug": "diagonal_resize_nwse",
        "name_zh": "斜向调整1",
        "windows_role": "Diagonal resize 1",
        "registry_key": "SizeNWSE",
        "legacy_short_name": "dgn1.cur",
        "meme_form": "斜拽 ↖↘ 双向箭头",
        "hotspot_mode": "center",
        "hotspot_256": [128, 128],
        "animated_suggested": False,
    },
    {
        "id": 8,
        "slug": "diagonal_resize_nesw",
        "name_zh": "斜向调整2",
        "windows_role": "Diagonal resize 2",
        "registry_key": "SizeNESW",
        "legacy_short_name": "dgn2.cur",
        "meme_form": "挂在 ↙↗ 双向箭头上晃脚丫",
        "hotspot_mode": "center",
        "hotspot_256": [128, 128],
        "animated_suggested": False,
    },
    {
        "id": 9,
        "slug": "move",
        "name_zh": "移动",
        "windows_role": "Move",
        "registry_key": "SizeAll",
        "legacy_short_name": "move.cur",
        "meme_form": "托举四向十字箭头张手准备搬运",
        "hotspot_mode": "center",
        "hotspot_256": [128, 128],
        "animated_suggested": False,
    },
    {
        "id": 10,
        "slug": "help_select",
        "name_zh": "帮助选择",
        "windows_role": "Help select",
        "registry_key": "Help",
        "legacy_short_name": "help.cur",
        "meme_form": "抱箭头 + 大问号、歪头疑惑",
        "hotspot_mode": "top_left_tip",
        "hotspot_256": [18, 18],
        "animated_suggested": False,
    },
    {
        "id": 11,
        "slug": "unavailable",
        "name_zh": "不可用",
        "windows_role": "Unavailable",
        "registry_key": "No",
        "legacy_short_name": "unavailable.cur",
        "meme_form": "委屈倒立/鼓腮 + 红色禁止符",
        "hotspot_mode": "red_sign_center",
        "hotspot_256": [128, 128],
        "animated_suggested": False,
    },
    {
        "id": 12,
        "slug": "busy",
        "name_zh": "忙碌",
        "windows_role": "Busy",
        "registry_key": "Wait",
        "legacy_short_name": "busy.cur",
        "meme_form": "蓝环时钟盘 + 捧腹哈哈大笑",
        "hotspot_mode": "blue_ring_center",
        "hotspot_256": [78, 128],
        "animated_suggested": True,
    },
    {
        "id": 13,
        "slug": "alternate_select",
        "name_zh": "候选选择",
        "windows_role": "Alternative select",
        "registry_key": "UpArrow",
        "legacy_short_name": "alternate.cur",
        "meme_form": "双手高举头顶向上箭头",
        "hotspot_mode": "top_center_tip",
        "hotspot_256": [128, 18],
        "animated_suggested": False,
    },
    {
        "id": 14,
        "slug": "precision_select",
        "name_zh": "精确选择",
        "windows_role": "Precision select",
        "registry_key": "Crosshair",
        "legacy_short_name": "precision.cur",
        "meme_form": "戴圆框小眼镜认真抱十字准星",
        "hotspot_mode": "lower_cross_center",
        "hotspot_256": [128, 184],
        "animated_suggested": False,
    },
    {
        "id": 15,
        "slug": "handwriting",
        "name_zh": "手写",
        "windows_role": "Pen",
        "registry_key": "NWPen",
        "legacy_short_name": "handwriting.cur",
        "meme_form": "抱着大黄色铅笔认真准备画画",
        "hotspot_mode": "top_left_tip",
        "hotspot_256": [18, 18],
        "animated_suggested": False,
    },
    {
        "id": 16,
        "slug": "location_select",
        "name_zh": "位置选择",
        "windows_role": "Location select",
        "registry_key": "Pin",
        "legacy_short_name": "pin.cur",
        "meme_form": "背小书包抱定位针探险",
        "hotspot_mode": "bottom_tip",
        "hotspot_256": [128, 238],
        "animated_suggested": False,
    },
    {
        "id": 17,
        "slug": "person_select",
        "name_zh": "个人选择",
        "windows_role": "Person select",
        "registry_key": "Person",
        "legacy_short_name": "person.cur",
        "meme_form": "元气挥手 + 小人图标与手形",
        "hotspot_mode": "center",
        "hotspot_256": [128, 128],
        "animated_suggested": False,
    },
]


def remove_white_bg(img: Image.Image, punch_left_hole: bool = False) -> Image.Image:
    """
    Flood-fill background removal from image edges, preserving interior white
    (like the penguin belly and eye highlights), with smooth edge alpha
    matting and white halo decontamination.
    """
    rgba = img.convert("RGBA")
    arr = np.array(rgba, dtype=np.float32)
    h, w, _ = arr.shape
    rgb = arr[:, :, :3]

    # Sample background color from corners (should be near 255,255,255)
    corners = np.concatenate(
        [
            rgb[0:8, 0:8].reshape(-1, 3),
            rgb[0:8, -8:].reshape(-1, 3),
            rgb[-8:, 0:8].reshape(-1, 3),
            rgb[-8:, -8:].reshape(-1, 3),
        ],
        axis=0,
    )
    bg_color = np.median(corners, axis=0)

    # Distance from background white + chroma saturation
    diff = np.linalg.norm(rgb - bg_color, axis=2)
    max_c = rgb.max(axis=2)
    min_c = rgb.min(axis=2)
    sat = max_c - min_c

    # Background candidate: very close to pure white & very low saturation
    is_bg_cand = (diff < 24.0) & (sat < 14.0)

    # BFS flood fill from all 4 border pixels
    bg_mask = np.zeros((h, w), dtype=bool)
    q: deque[tuple[int, int]] = deque()
    for x in range(w):
        if is_bg_cand[0, x]:
            bg_mask[0, x] = True
            q.append((0, x))
        if is_bg_cand[h - 1, x] and not bg_mask[h - 1, x]:
            bg_mask[h - 1, x] = True
            q.append((h - 1, x))
    for y in range(h):
        if is_bg_cand[y, 0] and not bg_mask[y, 0]:
            bg_mask[y, 0] = True
            q.append((y, 0))
        if is_bg_cand[y, w - 1] and not bg_mask[y, w - 1]:
            bg_mask[y, w - 1] = True
            q.append((y, w - 1))

    if punch_left_hole:
        # Seed inside the left blue ring's hollow center
        r_ch, g_ch, b_ch = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
        blue = (b_ch > 145) & (b_ch - r_ch > 55) & (g_ch > 90)
        blue[:, w // 2 + 40 :] = False
        bys, bxs = np.where(blue)
        if len(bxs) > 200:
            sy = int(round((bys.min() + bys.max()) / 2.0))
            sx = int(round((bxs.min() + bxs.max()) / 2.0))
            if is_bg_cand[sy, sx] and not bg_mask[sy, sx]:
                bg_mask[sy, sx] = True
                q.append((sy, sx))

    while q:
        cy, cx = q.popleft()
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < h and 0 <= nx < w and not bg_mask[ny, nx] and is_bg_cand[ny, nx]:
                bg_mask[ny, nx] = True
                q.append((ny, nx))

    # Also catch enclosed pure-white holes ONLY inside rings/handles if they are
    # completely pure white (diff < 8 & sat < 6) and large enough (e.g., inside
    # the blue loading ring or loop of arrows) - skip small highlights & belly
    # (belly is off-white ~240-248 with plush texture, whereas pure bg is >252).
    # We keep interior holes intact if they belong to the character; for rings
    # we check separately if needed.

    alpha = np.where(bg_mask, 0.0, 255.0)

    # Dilate bg_mask by 2px to locate the anti-aliasing fringe border
    border = np.zeros((h, w), dtype=bool)
    padded = np.pad(bg_mask, 2, mode="constant", constant_values=True)
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            if dy == 0 and dx == 0:
                continue
            border |= padded[2 + dy : 2 + dy + h, 2 + dx : 2 + dx + w]
    fringe = border & (~bg_mask)

    # Soft alpha on bright low-sat fringe pixels to eliminate white staircasing
    fringe_low = 20.0
    fringe_high = 68.0
    soft_zone = fringe & (diff < fringe_high) & (sat < 26.0)
    t = np.clip((diff - fringe_low) / (fringe_high - fringe_low), 0.0, 1.0)
    alpha = np.where(soft_zone, t * 255.0, alpha)

    # Un-premultiply white halo on semi-transparent edge pixels
    semi = (alpha > 0.0) & (alpha < 254.0)
    a_norm = np.clip(alpha / 255.0, 0.05, 1.0)
    out_rgb = rgb.copy()
    for c in range(3):
        defringed = (rgb[:, :, c] - (1.0 - a_norm) * bg_color[c]) / a_norm
        out_rgb[:, :, c] = np.where(semi, np.clip(defringed, 0.0, 255.0), rgb[:, :, c])

    out = np.zeros((h, w, 4), dtype=np.uint8)
    out[:, :, :3] = np.round(out_rgb).astype(np.uint8)
    out[:, :, 3] = np.round(alpha).astype(np.uint8)
    return Image.fromarray(out, mode="RGBA")


def normalize_to_1024(img: Image.Image, target_size: int = 1024, margin_ratio: float = 0.045) -> Image.Image:
    """Crop to non-transparent bounding box and center proportionally on 1024x1024."""
    alpha = np.array(img.getchannel("A"))
    ys, xs = np.where(alpha > 20)
    if len(xs) == 0 or len(ys) == 0:
        return img.resize((target_size, target_size), Image.Resampling.LANCZOS)

    x0, x1 = int(xs.min()), int(xs.max()) + 1
    y0, y1 = int(ys.min()), int(ys.max()) + 1
    cropped = img.crop((x0, y0, x1, y1))

    cw, ch = cropped.size
    inner = int(round(target_size * (1.0 - 2.0 * margin_ratio)))
    scale = min(inner / cw, inner / ch)
    nw = max(1, int(round(cw * scale)))
    nh = max(1, int(round(ch * scale)))
    resized = cropped.resize((nw, nh), Image.Resampling.LANCZOS)

    canvas = Image.new("RGBA", (target_size, target_size), (0, 0, 0, 0))
    ox = (target_size - nw) // 2
    oy = (target_size - nh) // 2
    canvas.paste(resized, (ox, oy), resized)
    return canvas


def detect_hotspot_256(img_1024: Image.Image, mode: str) -> list[int]:
    """Estimate precise hotspot in 256x256 space based on symbol geometry."""
    arr = np.array(img_1024)
    a = arr[:, :, 3]
    r = arr[:, :, 0].astype(np.int32)
    g = arr[:, :, 1].astype(np.int32)
    b = arr[:, :, 2].astype(np.int32)
    opaque = a > 128

    if mode == "top_left_tip":
        ys, xs = np.where(opaque)
        if len(xs):
            # Closest opaque pixel to (0, 0) using L1+L2 blend
            score = xs.astype(np.float32) + ys.astype(np.float32)
            idx = int(np.argmin(score))
            # Nudge 2px inward toward center so it sits right on the visible tip
            hx = int(round(xs[idx] / 4.0))
            hy = int(round(ys[idx] / 4.0))
            return [max(2, min(253, hx)), max(2, min(253, hy))]
        return [18, 18]

    if mode == "top_center_tip":
        ys, xs = np.where(opaque)
        if len(xs):
            min_y = int(ys.min())
            band = xs[ys <= min_y + 12]
            hx = int(round(float(np.median(band)) / 4.0))
            hy = int(round(min_y / 4.0))
            return [max(2, min(253, hx)), max(2, min(253, hy))]
        return [128, 18]

    if mode == "leftmost_tip":
        ys, xs = np.where(opaque)
        if len(xs):
            min_x = int(xs.min())
            band = ys[xs <= min_x + 12]
            hx = int(round(min_x / 4.0))
            hy = int(round(float(np.median(band)) / 4.0))
            return [max(2, min(253, hx)), max(2, min(253, hy))]
        return [24, 128]

    if mode == "bottom_tip":
        ys, xs = np.where(opaque)
        if len(xs):
            # Look at dark charcoal pixels near bottom for teardrop pin tip
            dark = opaque & (r < 95) & (g < 95) & (b < 105)
            dys, dxs = np.where(dark)
            if len(dxs) > 100:
                max_y = int(dys.max())
                band = dxs[dys >= max_y - 16]
                hx = int(round(float(np.median(band)) / 4.0))
                hy = int(round(max_y / 4.0))
                return [max(2, min(253, hx)), max(2, min(253, hy))]
            max_y = int(ys.max())
            band = xs[ys >= max_y - 12]
            hx = int(round(float(np.median(band)) / 4.0))
            hy = int(round(max_y / 4.0))
            return [max(2, min(253, hx)), max(2, min(253, hy))]
        return [128, 238]

    if mode == "blue_ring_center":
        # Restrict to left half so milk bottle cap on right doesn't skew center
        blue_mask = opaque & (b > 145) & (b - r > 55) & (g > 90)
        blue_mask[:, 560:] = False
        ys, xs = np.where(blue_mask)
        if len(xs) > 200:
            hx = int(round(((xs.min() + xs.max()) / 2.0) / 4.0))
            hy = int(round(((ys.min() + ys.max()) / 2.0) / 4.0))
            return [hx, hy]
        return [78, 128]

    if mode == "vertical_shaft_center":
        dark = opaque & (r < 90) & (g < 90) & (b < 95)
        dark[:, 560:] = False
        ys, xs = np.where(dark)
        if len(xs) > 200:
            hx = int(round(((xs.min() + xs.max()) / 2.0) / 4.0))
            hy = int(round(((ys.min() + ys.max()) / 2.0) / 4.0))
            return [hx, hy]
        return [128, 128]

    if mode == "lower_cross_center":
        # Crosshair held in front of belly (lower half, dark charcoal)
        dark = opaque & (r < 95) & (g < 95) & (b < 100)
        dark[:560, :] = False
        dark[900:, :] = False
        dark[:, :320] = False
        dark[:, 704:] = False
        ys, xs = np.where(dark)
        if len(xs) > 200:
            hx = int(round(float(np.median(xs)) / 4.0))
            hy = int(round(float(np.median(ys)) / 4.0))
            return [hx, hy]
        return [128, 184]

    if mode == "red_sign_center":
        red_mask = opaque & (r > 160) & (r - g > 65) & (r - b > 65)
        ys, xs = np.where(red_mask)
        if len(xs) > 200:
            hx = int(round(((xs.min() + xs.max()) / 2.0) / 4.0))
            hy = int(round(((ys.min() + ys.max()) / 2.0) / 4.0))
            return [hx, hy]
        return [128, 128]

    return [128, 128]


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = (
        [r"C:\Windows\Fonts\msyhbd.ttc", r"C:\Windows\Fonts\simhei.ttf", r"C:\Windows\Fonts\msyh.ttc"]
        if bold
        else [r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\simhei.ttf"]
    )
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


def build_overview(states_out: list[dict], out_path: Path) -> None:
    cols, rows = 5, 4
    card_w, card_h = 320, 320
    gap = 18
    pad = 24
    canvas_w = pad * 2 + cols * card_w + (cols - 1) * gap
    canvas_h = pad * 2 + rows * card_h + (rows - 1) * gap

    bg = Image.new("RGBA", (canvas_w, canvas_h), (250, 246, 240, 255))
    draw = ImageDraw.Draw(bg)

    font_title = load_font(22, bold=True)
    font_sub = load_font(15, bold=False)
    font_hero = load_font(40, bold=True)
    font_desc = load_font(22, bold=False)
    font_small = load_font(19, bold=False)

    icon_box = 240

    for idx, st in enumerate(states_out):
        col = idx % cols
        row = idx // cols
        x0 = pad + col * (card_w + gap)
        y0 = pad + row * (card_h + gap)
        x1 = x0 + card_w
        y1 = y0 + card_h

        # Card with subtle rounded border
        draw.rounded_rectangle(
            [x0, y0, x1, y1],
            radius=16,
            fill=(255, 255, 255, 255),
            outline=(215, 206, 194, 255),
            width=2,
        )

        master_path = MASTER_DIR / st["master"]
        if master_path.exists():
            icon = Image.open(master_path).convert("RGBA")
            icon_small = icon.resize((icon_box, icon_box), Image.Resampling.LANCZOS)

            ix = x0 + (card_w - icon_box) // 2
            iy = y0 + 14
            bg.paste(icon_small, (ix, iy), icon_small)

            # Draw red crosshair at hotspot position
            hx256, hy256 = st["hotspot_256"]
            cx = ix + int(round(hx256 / 256.0 * icon_box))
            cy = iy + int(round(hy256 / 256.0 * icon_box))
            arm = 9
            draw.line([(cx - arm, cy), (cx + arm, cy)], fill=(225, 35, 35, 255), width=3)
            draw.line([(cx, cy - arm), (cx, cy + arm)], fill=(225, 35, 35, 255), width=3)
            hs_text = f"hotspot {hx256},{hy256} · {st['registry_key']}"
        else:
            draw.rounded_rectangle(
                [x0 + 36, y0 + 44, x1 - 36, y0 + 224],
                radius=14,
                fill=(244, 240, 234, 255),
                outline=(205, 196, 184, 255),
                width=2,
            )
            draw.text((x0 + 96, y0 + 118), "待补生图", fill=(160, 148, 136, 255), font=font_title)
            hs_text = f"待生成 · {st['registry_key']}"

        # Labels
        label = f"{st['id']:02d} {st['name_zh']}"
        draw.text((x0 + 16, y1 - 56), label, fill=(35, 35, 35, 255), font=font_title)
        draw.text((x0 + 16, y1 - 28), hs_text, fill=(135, 128, 120, 255), font=font_sub)

    # Info block in bottom-right empty 3 cells (cols 2..4, row 3)
    info_x = pad + 2 * (card_w + gap) + 28
    info_y = pad + 3 * (card_h + gap) + 34
    draw.text((info_x, info_y), "咕咕嘎嘎光标套装", fill=(32, 32, 32, 255), font=font_hero)
    draw.text((info_x, info_y + 68), "17 个 Windows 11 指针状态（1024px 透明母版）", fill=(72, 68, 64, 255), font=font_desc)
    draw.text((info_x, info_y + 108), "红色十字 = 热点校准标记（安装后不会显示）", fill=(105, 98, 92, 255), font=font_small)
    draw.text((info_x, info_y + 144), "五档尺寸 32 / 48 / 64 / 128 / 256 · 支持系统滑块无损放大", fill=(135, 128, 120, 255), font=font_small)
    draw.text((info_x, info_y + 180), "参考角色：抖音/B站「咕咕嘎嘎」AI企鹅萌娃", fill=(135, 128, 120, 255), font=font_small)

    bg.convert("RGB").save(out_path, format="PNG", optimize=True)


def main() -> None:
    MASTER_DIR.mkdir(parents=True, exist_ok=True)
    states_out: list[dict] = []

    for st in STATES:
        prefix = f"{st['id']:02d}_{st['slug']}"
        matches = sorted(RAW_DIR.glob(f"{prefix}.*"))
        master_name = f"{st['slug']}.png"
        if matches:
            raw_path = matches[0]
            raw_img = Image.open(raw_path)
            cutout = remove_white_bg(raw_img, punch_left_hole=(st["slug"] == "working_in_background"))
            master_1024 = normalize_to_1024(cutout, target_size=1024, margin_ratio=0.045)
            master_1024.save(MASTER_DIR / master_name, format="PNG", optimize=True)
            hotspot = detect_hotspot_256(master_1024, st["hotspot_mode"])
            status = "ready"
            print(f"[{st['id']:02d}/17] {master_name} -> hotspot_256={hotspot}")
        else:
            hotspot = st["hotspot_256"]
            status = "pending_image"
            print(f"[{st['id']:02d}/17] {master_name} -> MISSING (skipped)")

        states_out.append(
            {
                "id": st["id"],
                "file": f"{st['slug']}.cur",
                "master": master_name,
                "name_zh": st["name_zh"],
                "windows_role": st["windows_role"],
                "registry_key": st["registry_key"],
                "legacy_short_name": st["legacy_short_name"],
                "meme_form": st["meme_form"],
                "hotspot_256": hotspot,
                "animated_suggested": st["animated_suggested"],
                "status": status,
            }
        )

    manifest = {
        "theme": "咕咕嘎嘎 AI小孩鼠标光标套装 / Gugugaga Cursors",
        "platform": "Windows 10 / 11",
        "asset_type": ".cur 静态光标（素材待验证阶段，后续导出多分辨率 .cur）",
        "source": "基于角色定妆参考图生成 17 张咕咕嘎嘎企鹅萌娃设计图，白底自动抠透明，1024px 母版裁边等比居中",
        "master_resolution": "1024x1024",
        "static_cur_sizes": [32, 48, 64, 128, 256],
        "encoding": "32bpp BMP + AND mask（兼容旧版软件）；每档热点按 256 基准等比缩放",
        "state_count": 17,
        "animated_suggested": ["working_in_background", "busy"],
        "states": states_out,
    }

    (ROOT / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    csv_path = ROOT / "状态映射表.csv"
    with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(
            ["序号", "文件名", "母版文件", "中文状态", "Win11 设置角色", "注册表键", "参考包短名", "图案动作", "热点(256基准)", "动画建议"]
        )
        for st in states_out:
            writer.writerow(
                [
                    st["id"],
                    st["file"],
                    st["master"],
                    st["name_zh"],
                    st["windows_role"],
                    st["registry_key"],
                    st["legacy_short_name"],
                    st["meme_form"],
                    f"{st['hotspot_256'][0]},{st['hotspot_256'][1]}",
                    "建议动画" if st["animated_suggested"] else "静态",
                ]
            )

    build_overview(states_out, ROOT / "总览.png")
    print("Done! Generated masters, manifest.json, 状态映射表.csv, 总览.png")


if __name__ == "__main__":
    main()
