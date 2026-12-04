#!/usr/bin/env python3
"""
Create cohesive 1024x1024 composite raw assets for the 5 quota-paused states
(02, 06, 07, 10, 13) and fix the missing top arrowhead on 09_move, using
our existing 3D Gugugaga renders so all 17 Windows cursor states are ready.
"""

from __future__ import annotations

from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from prepare_assets import remove_white_bg

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "cursor_assets" / "raw"
CHAR_REF = ROOT / "cursor_assets" / "character_ref.jpg"


def on_white(rgba: Image.Image) -> Image.Image:
    bg = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
    bg.alpha_composite(rgba)
    return bg.convert("RGB")


def crop_tight(rgba: Image.Image) -> Image.Image:
    a = np.array(rgba.getchannel("A"))
    ys, xs = np.where(a > 24)
    return rgba.crop((int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1))


def make_beveled_shape(mask_img: Image.Image) -> Image.Image:
    """Turn a crisp binary/alpha mask into a matching 3D matte charcoal icon."""
    w, h = mask_img.size
    m = np.array(mask_img, dtype=np.float32) / 255.0

    # Soft inner shading via blurred mask offset (top-left highlight, bottom-right shade)
    blur_hi = np.array(mask_img.filter(ImageFilter.GaussianBlur(10)), dtype=np.float32) / 255.0
    shifted_hi = np.roll(np.roll(blur_hi, 8, axis=0), 8, axis=1)
    shifted_lo = np.roll(np.roll(blur_hi, -10, axis=0), -10, axis=1)

    # Vertical studio gradient from #474D55 (top) to #2B3036 (bottom)
    yy = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None]
    base_r = 74.0 * (1.0 - yy) + 40.0 * yy
    base_g = 79.0 * (1.0 - yy) + 44.0 * yy
    base_b = 86.0 * (1.0 - yy) + 50.0 * yy

    bevel = (shifted_lo - shifted_hi) * 42.0
    r = np.clip(base_r + bevel, 22, 125)
    g = np.clip(base_g + bevel, 24, 130)
    b = np.clip(base_b + bevel, 28, 138)

    out = np.zeros((h, w, 4), dtype=np.uint8)
    out[:, :, 0] = np.round(r).astype(np.uint8)
    out[:, :, 1] = np.round(g).astype(np.uint8)
    out[:, :, 2] = np.round(b).astype(np.uint8)
    out[:, :, 3] = np.round(m * 255.0).astype(np.uint8)
    return Image.fromarray(out, mode="RGBA")


def draw_double_arrow_horiz(size: int = 1024) -> Image.Image:
    """Crisp chunky horizontal double-headed arrow matching the 3D charcoal set."""
    mask = Image.new("L", (size, size), 0)
    d = ImageDraw.Draw(mask)
    cy = size // 2
    # Shaft
    d.rounded_rectangle([195, cy - 42, size - 195, cy + 42], radius=16, fill=255)
    # Left triangle head
    d.polygon([(55, cy), (255, cy - 135), (255, cy + 135)], fill=255)
    # Right triangle head
    d.polygon([(size - 55, cy), (size - 255, cy - 135), (size - 255, cy + 135)], fill=255)
    # Slightly round corners via blur + smooth threshold
    soft = mask.filter(ImageFilter.GaussianBlur(7))
    arr = np.array(soft, dtype=np.float32)
    arr = np.clip((arr - 115.0) * 6.0, 0, 255).astype(np.uint8)
    return make_beveled_shape(Image.fromarray(arr, mode="L"))


def draw_up_arrow(size: int = 1024) -> Image.Image:
    """Chunky upward arrow to float/rest above Gugugaga's head."""
    mask = Image.new("L", (size, size), 0)
    d = ImageDraw.Draw(mask)
    cx = size // 2
    # Arrowhead at top
    d.polygon([(cx, 55), (cx - 175, 265), (cx + 175, 265)], fill=255)
    # Shaft
    d.rounded_rectangle([cx - 64, 240, cx + 64, 435], radius=24, fill=255)
    soft = mask.filter(ImageFilter.GaussianBlur(7))
    arr = np.array(soft, dtype=np.float32)
    arr = np.clip((arr - 115.0) * 6.0, 0, 255).astype(np.uint8)
    return make_beveled_shape(Image.fromarray(arr, mode="L"))


def draw_ibeam(size: int = 1024) -> Image.Image:
    """Chunky 3D I-beam text cursor."""
    mask = Image.new("L", (size, size), 0)
    d = ImageDraw.Draw(mask)
    cx = size // 2 - 120
    # Top & bottom horizontal serifs
    d.rounded_rectangle([cx - 125, 85, cx + 125, 165], radius=32, fill=255)
    d.rounded_rectangle([cx - 125, size - 165, cx + 125, size - 85], radius=32, fill=255)
    # Vertical stem
    d.rounded_rectangle([cx - 46, 130, cx + 46, size - 130], radius=20, fill=255)
    soft = mask.filter(ImageFilter.GaussianBlur(5))
    arr = np.array(soft, dtype=np.float32)
    arr = np.clip((arr - 115.0) * 6.0, 0, 255).astype(np.uint8)
    return make_beveled_shape(Image.fromarray(arr, mode="L"))


def draw_question_mark(size: int = 420) -> Image.Image:
    """Bold 3D charcoal question mark badge."""
    mask = Image.new("L", (size, size), 0)
    d = ImageDraw.Draw(mask)
    font_path = None
    for cand in (r"C:\Windows\Fonts\arialbd.ttf", r"C:\Windows\Fonts\msyhbd.ttc", r"C:\Windows\Fonts\segoeuib.ttf"):
        if Path(cand).exists():
            font_path = cand
            break
    font = ImageFont.truetype(font_path, 350) if font_path else ImageFont.load_default()
    bbox = d.textbbox((0, 0), "?", font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    tx = (size - tw) // 2 - bbox[0]
    ty = (size - th) // 2 - bbox[1]
    d.text((tx, ty), "?", fill=255, font=font)
    # Add crisp white sticker border around ? so it separates cleanly from black suit
    beveled = make_beveled_shape(mask)
    outline_mask = mask.filter(ImageFilter.MaxFilter(19)).filter(ImageFilter.GaussianBlur(2))
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    white_layer = Image.new("RGBA", (size, size), (255, 255, 255, 255))
    white_layer.putalpha(outline_mask)
    out.alpha_composite(white_layer)
    out.alpha_composite(beveled)
    return out


def main() -> None:
    char_rgba = crop_tight(remove_white_bg(Image.open(CHAR_REF)))

    # 1) 07_diagonal_resize_nwse: clean horizontal flip of 08_diagonal_resize_nesw
    img08 = Image.open(RAW_DIR / "08_diagonal_resize_nesw.jpg").convert("RGB")
    img07 = img08.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    img07.save(RAW_DIR / "07_diagonal_resize_nwse.jpg", quality=96)
    print("Created 07_diagonal_resize_nwse.jpg (mirrored from 08)")

    # 2) 09_move: preserve original raw as backup & add matching top arrowhead
    orig09_backup = RAW_DIR / "_09_move_orig.jpg"
    raw09_path = RAW_DIR / "09_move.jpg"
    if not orig09_backup.exists():
        orig09_backup.write_bytes(raw09_path.read_bytes())
    img09 = remove_white_bg(Image.open(orig09_backup))
    # Build matching top arrowhead behind her hood
    top_arrow = draw_up_arrow(1024)
    # Crop just the top arrow head+shaft and position behind the top of her hood
    top_crop = crop_tight(top_arrow)
    top_resized = top_crop.resize((275, 285), Image.Resampling.LANCZOS)
    canvas09 = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
    # Shift original character slightly down to make room for top arrow
    char09 = crop_tight(img09)
    cw, ch = char09.size
    scale = min(890 / cw, 770 / ch)
    char09_r = char09.resize((int(cw * scale), int(ch * scale)), Image.Resampling.LANCZOS)
    cx0 = (1024 - char09_r.width) // 2
    cy0 = 1024 - char09_r.height - 52
    # Paste top arrow behind her head, centered horizontally
    canvas09.alpha_composite(top_resized, ((1024 - top_resized.width) // 2, 34))
    canvas09.alpha_composite(char09_r, (cx0, cy0))
    on_white(canvas09).save(raw09_path, quality=96)
    print("Fixed 09_move.jpg (added matching upward arrowhead -> 4-way cross)")

    # 3) 06_horizontal_resize: Gugugaga behind/hugging chunky horizontal double arrow
    canvas06 = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
    arrow_h = draw_double_arrow_horiz(1024)
    ch06 = char_rgba.resize(
        (int(char_rgba.width * 760 / char_rgba.height), 760), Image.Resampling.LANCZOS
    )
    canvas06.alpha_composite(ch06, ((1024 - ch06.width) // 2, 130))
    canvas06.alpha_composite(arrow_h, (0, 80))
    on_white(canvas06).save(RAW_DIR / "06_horizontal_resize.jpg", quality=96)
    print("Created 06_horizontal_resize.jpg")

    # 4) 13_alternate_select: Gugugaga holding chunky upward arrow above head
    canvas13 = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
    up_arrow = draw_up_arrow(1024)
    ch13 = char_rgba.resize(
        (int(char_rgba.width * 590 / char_rgba.height), 590), Image.Resampling.LANCZOS
    )
    canvas13.alpha_composite(up_arrow, (0, 0))
    canvas13.alpha_composite(ch13, ((1024 - ch13.width) // 2, 390))
    on_white(canvas13).save(RAW_DIR / "13_alternate_select.jpg", quality=96)
    print("Created 13_alternate_select.jpg")

    # 5) 02_text_select: chunky I-beam on left-center + Gugugaga peeking beside it
    canvas02 = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
    ibeam = draw_ibeam(1024)
    ch02 = char_rgba.resize(
        (int(char_rgba.width * 760 / char_rgba.height), 760), Image.Resampling.LANCZOS
    )
    canvas02.alpha_composite(ch02, (390, 175))
    canvas02.alpha_composite(ibeam, (0, 0))
    on_white(canvas02).save(RAW_DIR / "02_text_select.jpg", quality=96)
    print("Created 02_text_select.jpg")

    # 6) 10_help_select: 01_normal_select + bold 3D charcoal '?' badge at bottom-right
    img01 = remove_white_bg(Image.open(RAW_DIR / "01_normal_select.jpg"))
    canvas10 = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
    canvas10.alpha_composite(img01, (-36, -16))
    qmark = draw_question_mark(410)
    canvas10.alpha_composite(qmark, (595, 560))
    on_white(canvas10).save(RAW_DIR / "10_help_select.jpg", quality=96)
    print("Created 10_help_select.jpg")


if __name__ == "__main__":
    main()
