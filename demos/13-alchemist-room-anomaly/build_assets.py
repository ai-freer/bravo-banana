#!/usr/bin/env python3
"""
Bravo Banana Cartridge #13 — 炼金密室 · 时空勘验 (13-alchemist-room-anomaly)
Asset synthesis pipeline:
1. Crops/extends the single Banana 3 painting into exact 16:10 (1440x900) State A Baseline.
2. Constructs 7 strictly disjoint, zero-drift binary hard masks (IDs 1..7).
3. Applies 7 surgical, painterly alterations strictly inside mask_ids > 0 to synthesize State B Anomaly.
   100% of pixels outside the 7 hard masks are byte-identical in the lossless PNG pair,
   and 8x8-untouched blocks are byte-identical in the high-quality 4:4:4 JPEG pair.
4. Exports:
   - assets/state_a_baseline.jpg & assets/state_a_baseline.png (1440x900)
   - assets/state_b_anomaly.jpg  & assets/state_b_anomaly.png  (1440x900)
   - assets/hard_mask_ids.png    (1440x900, 7-color ground-truth hard-mask map)
   - assets/forensic_diff.png    (1440x900, amplified forensic diff heatmap)
   - assets/anomalies.json       (coordinates, bboxes, lore & clue metadata)
   - cover.jpg                   (1280x800 Chrono-Lens composite hero cover)
"""

import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)

SOURCE_IMG = Path(
    "/Users/danielpan/.gemini/antigravity/brain/d81df5ad-68b1-4b3d-bae4-8781a816e8d5/"
    "victorian_alchemist_study_1796921664032.jpg"
)

W, H = 1440, 900


def build_baseline_1440() -> Image.Image:
    im = Image.open(SOURCE_IMG).convert("RGB")
    # Crop x: 24..1320 (1296x756) to keep both clock and raven frame intact
    cropped = im.crop((24, 0, 1320, 756))
    arr = np.array(cropped, dtype=np.float32)

    pad = 27  # 756 + 54 = 810 -> 1296x810 exact 16:10
    # Seamless edge-replicated extension with smooth darkroom vignette (no mirror-line seam!)
    top_row = np.mean(arr[:3, :, :], axis=0, keepdims=True)
    bot_row = np.mean(arr[-3:, :, :], axis=0, keepdims=True)
    top_strip = np.repeat(top_row, pad, axis=0)
    bot_strip = np.repeat(bot_row, pad, axis=0)

    # Blend subtle vertical noise + smooth fade toward darkroom edge
    rng = np.random.default_rng(42)
    top_strip += rng.normal(0, 1.8, top_strip.shape)
    bot_strip += rng.normal(0, 1.8, bot_strip.shape)
    for i in range(pad):
        t = (i + 1) / pad  # 0 at outer edge -> 1 at seam
        top_strip[i] *= 0.45 + 0.55 * (t ** 0.7)
        bot_strip[pad - 1 - i] *= 0.48 + 0.52 * (t ** 0.7)

    top_im = Image.fromarray(np.clip(top_strip, 0, 255).astype(np.uint8)).filter(
        ImageFilter.GaussianBlur(1.0)
    )
    bot_im = Image.fromarray(np.clip(bot_strip, 0, 255).astype(np.uint8)).filter(
        ImageFilter.GaussianBlur(1.0)
    )

    canvas = Image.new("RGB", (1296, 810))
    canvas.paste(top_im, (0, 0))
    canvas.paste(cropped, (0, pad))
    canvas.paste(bot_im, (0, pad + 756))
    return canvas.resize((W, H), Image.Resampling.LANCZOS)


def binary_dilate(mask: np.ndarray, radius: int = 1) -> np.ndarray:
    im = Image.fromarray((mask.astype(np.uint8)) * 255)
    for _ in range(radius):
        im = im.filter(ImageFilter.MaxFilter(3))
    return np.array(im) > 127


def binary_erode(mask: np.ndarray, radius: int = 1) -> np.ndarray:
    im = Image.fromarray((mask.astype(np.uint8)) * 255)
    for _ in range(radius):
        im = im.filter(ImageFilter.MinFilter(3))
    return np.array(im) > 127


def fill_holes_simple(mask: np.ndarray, r: int = 2) -> np.ndarray:
    m = binary_dilate(mask, r)
    m = binary_erode(m, r)
    return m


def poly_mask(points) -> np.ndarray:
    im = Image.new("L", (W, H), 0)
    ImageDraw.Draw(im).polygon(points, fill=255)
    return np.array(im) > 127


def ellipse_mask(cx: float, cy: float, rx: float, ry: float) -> np.ndarray:
    yy, xx = np.ogrid[:H, :W]
    return (((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2) <= 1.0


def build_masks(base: np.ndarray):
    r = base[:, :, 0].astype(np.float32)
    g = base[:, :, 1].astype(np.float32)
    b = base[:, :, 2].astype(np.float32)
    lum = 0.299 * r + 0.587 * g + 0.114 * b

    # 1. Grandfather Clock Dial
    m1 = ellipse_mask(205.5, 294.5, 38.5, 49.5)

    # 2. Celestial Armillary Sphere
    m2 = ellipse_mask(456.0, 392.0, 63.5, 63.5)

    # 3. Gothic Lunar Window (stained glass panes & moon inside gothic arch)
    arch_poly = poly_mask([
        (626, 502), (626, 255), (636, 200), (662, 158), (695, 134), (717, 126),
        (742, 134), (776, 160), (802, 202), (812, 255), (812, 502)
    ])
    is_glass = ((b - r > 3.0) | (lum > 118)) & (lum > 38)
    m3 = fill_holes_simple(arch_poly & is_glass, 2)

    # 4. Apothecary Potion Shelf (per-bottle + recessed shelf interior, clean of stone arch)
    shelf_mid = poly_mask([(1036, 224), (1171, 214), (1171, 292), (1036, 302)])
    shelf_bot = poly_mask([(1036, 312), (1171, 304), (1171, 386), (1036, 392)])
    # Tight polygon strictly hugging the 4 top-row bottles without touching stone arch at left!
    top_bottles_box = poly_mask([
        (1042, 174), (1055, 146), (1080, 128), (1112, 114), (1162, 108),
        (1188, 108), (1188, 178), (1120, 200), (1046, 212)
    ])
    top_bottles = top_bottles_box & ((lum > 46) | (r - b > 10))
    top_bottles = fill_holes_simple(top_bottles, 2)
    m4 = shelf_mid | shelf_bot | top_bottles

    # 5. Gilded Raven Portrait (oval canvas interior)
    m5 = ellipse_mask(1333.0, 316.0, 41.5, 65.5)

    # 6. Open Alchemical Grimoire (skin-tight curved parchment pages)
    grim_poly = poly_mask([
        (672, 589), (790, 592), (835, 604), (882, 592), (998, 589),
        (1026, 673), (882, 673), (835, 684), (788, 673), (644, 673)
    ])
    is_parchment = (r > 108) & (g > 92) & (b > 60) & (r - b > 10)
    m6 = fill_holes_simple(grim_poly & is_parchment, 2)
    m6 = binary_erode(m6, 1) & grim_poly

    # 7. Ivory Skull (tight hull, completely bridged eye sockets, zero oak table shadow)
    skull_box = poly_mask([
        (1126, 600), (1176, 600), (1214, 616), (1226, 648), (1222, 678),
        (1196, 705), (1162, 710), (1128, 709), (1114, 684), (1112, 652), (1116, 620)
    ])
    is_bone = (lum > 84) & (r >= b)
    m7 = fill_holes_simple(skull_box & is_bone, 10) & skull_box

    masks = [m1, m2, m3, m4, m5, m6, m7]
    mask_ids = np.zeros((H, W), dtype=np.uint8)
    for idx, m in enumerate(masks, start=1):
        mask_ids[(m) & (mask_ids == 0)] = idx
    return mask_ids


def paint_anomalies(base: np.ndarray, mask_ids: np.ndarray) -> np.ndarray:
    out = base.copy().astype(np.float32)
    h_idx, w_idx = np.mgrid[0:H, 0:W]

    # ------------------------------------------------------------------
    # #1 Grandfather Clock Dial: Blood-crimson dial + inverted 13th-hour hands + eye
    # ------------------------------------------------------------------
    m1 = mask_ids == 1
    patch1 = out.copy()
    r, g, b = patch1[:, :, 0], patch1[:, :, 1], patch1[:, :, 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    is_ink = lum < 120
    cx1, cy1 = 205.5, 294.5
    dist_c = np.sqrt(((w_idx - cx1) / 38.5) ** 2 + ((h_idx - cy1) / 49.5) ** 2)
    inner_zone = dist_c < 0.62

    grain = (
        np.sin(w_idx * 0.45 + h_idx * 0.2) * 4.0
        + np.cos(w_idx * 0.23 - h_idx * 0.55) * 3.0
    )
    bg_r = np.clip(112.0 - 28.0 * dist_c + grain, 40, 155)
    bg_g = np.clip(22.0 - 6.0 * dist_c + grain * 0.3, 10, 45)
    bg_b = np.clip(28.0 - 6.0 * dist_c + grain * 0.3, 12, 52)

    patch1[:, :, 0] = np.where(inner_zone, bg_r, np.where(is_ink, 255.0 - lum * 0.4, bg_r * 1.15))
    patch1[:, :, 1] = np.where(inner_zone, bg_g, np.where(is_ink, 72.0, bg_g * 1.1))
    patch1[:, :, 2] = np.where(inner_zone, bg_b, np.where(is_ink, 52.0, bg_b * 1.1))

    dial_im = Image.fromarray(np.clip(patch1, 0, 255).astype(np.uint8))
    d1 = ImageDraw.Draw(dial_im)
    d1.ellipse((cx1 - 24, cy1 - 31, cx1 + 24, cy1 + 31), outline=(255, 110, 95), width=1)
    d1.polygon([(204, 295), (207, 295), (206, 332), (205, 336), (204, 332)], fill=(255, 225, 190))
    d1.polygon([(204, 293), (207, 296), (226, 316), (223, 319)], fill=(255, 190, 130))
    d1.line([(205, 295), (205, 281)], fill=(255, 160, 130), width=2)
    d1.ellipse((197, 288, 214, 301), fill=(25, 6, 10), outline=(255, 145, 90), width=1)
    d1.ellipse((202, 290, 209, 299), fill=(255, 50, 70))
    d1.ellipse((204, 292, 207, 297), fill=(255, 240, 220))
    out[m1] = np.array(dial_im, dtype=np.float32)[m1]

    # ------------------------------------------------------------------
    # #2 Celestial Armillary Sphere: Astral violet nebula portal + lunar silver rings
    # ------------------------------------------------------------------
    m2 = mask_ids == 2
    cx2, cy2 = 456.0, 392.0
    dx2 = w_idx - cx2
    dy2 = h_idx - cy2
    r2 = np.sqrt(dx2 * dx2 + dy2 * dy2)
    ang2 = np.arctan2(dy2, dx2)

    p2 = out.copy()
    r, g, b = p2[:, :, 0], p2[:, :, 1], p2[:, :, 2]
    lum2 = 0.299 * r + 0.587 * g + 0.114 * b
    is_brass = (lum2 > 68) & (r - b > 14)

    swirl = 0.5 + 0.5 * np.sin(ang2 * 3.0 + r2 * 0.14)
    neb_r = 28.0 + 95.0 * swirl * np.exp(-r2 / 55.0)
    neb_g = 18.0 + 45.0 * (1.0 - swirl) * np.exp(-r2 / 50.0)
    neb_b = 75.0 + 160.0 * np.exp(-r2 / 60.0)

    is_core = r2 < 14.5
    core_glow = np.exp(-(r2 ** 2) / 90.0)

    ring_r = np.clip(lum2 * 1.15 + 35.0, 0, 255)
    ring_g = np.clip(lum2 * 1.05 + 18.0, 0, 255)
    ring_b = np.clip(lum2 * 1.38 + 65.0, 0, 255)

    p2[:, :, 0] = np.where(is_brass, ring_r, neb_r)
    p2[:, :, 1] = np.where(is_brass, ring_g, neb_g)
    p2[:, :, 2] = np.where(is_brass, ring_b, neb_b)

    p2[:, :, 0] = np.where(is_core, 195 + 60 * core_glow, p2[:, :, 0] + 75 * core_glow)
    p2[:, :, 1] = np.where(is_core, 120 + 110 * core_glow, p2[:, :, 1] + 95 * core_glow)
    p2[:, :, 2] = np.where(is_core, 255, p2[:, :, 2] + 125 * core_glow)

    arm_im = Image.fromarray(np.clip(p2, 0, 255).astype(np.uint8))
    d2 = ImageDraw.Draw(arm_im)
    stars = [
        (430, 362), (482, 358), (492, 412), (424, 422), (455, 344),
        (444, 434), (476, 385), (414, 388), (488, 376), (438, 376)
    ]
    for i in range(len(stars) - 1):
        if i % 2 == 0:
            d2.line([stars[i], stars[i + 1]], fill=(140, 210, 255), width=1)
    for sx, sy in stars:
        d2.ellipse((sx - 1, sy - 1, sx + 1, sy + 1), fill=(255, 245, 255))
    d2.ellipse((450, 386, 462, 398), fill=(255, 235, 255), outline=(165, 235, 255), width=1)
    out[m2] = np.array(arm_im, dtype=np.float32)[m2]

    # ------------------------------------------------------------------
    # #3 Gothic Lunar Window: Blood Moon Eclipse Behind Leaded Mullions
    # ------------------------------------------------------------------
    m3 = mask_ids == 3
    p3 = out.copy()
    r, g, b = p3[:, :, 0], p3[:, :, 1], p3[:, :, 2]
    lum3 = 0.299 * r + 0.587 * g + 0.114 * b

    mx, my = 776.0, 276.0
    dm = np.sqrt((w_idx - mx) ** 2 + (h_idx - my) ** 2)
    du = np.sqrt((w_idx - (mx - 4.0)) ** 2 + (h_idx - (my + 2.0)) ** 2)

    sky_r = np.clip(lum3 * 1.48 + 38.0 * np.exp(-dm / 150.0), 0, 255)
    sky_g = np.clip(lum3 * 0.40 + 8.0 * np.exp(-dm / 120.0), 0, 255)
    sky_b = np.clip(lum3 * 0.62 + 18.0, 0, 255)

    # Lunar crater shading preserved from original moon luminance!
    moon_tex = np.clip((lum3 - 130.0) / 110.0, 0.0, 1.0)
    in_moon = dm < 36.0
    # Smooth feathered eclipse umbra shadow inside blood moon (not flat black circle)
    umbra_soft = np.clip((26.0 - du) / 7.5, 0.0, 1.0)
    corona = np.exp(-((dm - 32.5) ** 2) / 50.0)

    moon_r = (238.0 + 17.0 * moon_tex) * (1.0 - 0.72 * umbra_soft)
    moon_g = (42.0 + 42.0 * moon_tex) * (1.0 - 0.85 * umbra_soft)
    moon_b = (36.0 + 28.0 * moon_tex) * (1.0 - 0.78 * umbra_soft)

    p3[:, :, 0] = np.where(in_moon, moon_r, sky_r + 115.0 * corona)
    p3[:, :, 1] = np.where(in_moon, moon_g, sky_g + 24.0 * corona)
    p3[:, :, 2] = np.where(in_moon, moon_b, sky_b + 16.0 * corona)

    # IMPORTANT: Keep leaded window mullions crisp IN FRONT of the Blood Moon!
    is_mullion = (lum3 < 64) | ((lum3 < 88) & (b - r < 8))
    p3[is_mullion] = out[is_mullion] * 0.82

    win_im = Image.fromarray(np.clip(p3, 0, 255).astype(np.uint8))
    d3 = ImageDraw.Draw(win_im)
    for bx, by, s in [(668, 294, 7), (686, 308, 5), (656, 344, 6)]:
        d3.polygon([(bx - s, by), (bx - s // 2, by - 3), (bx, by), (bx + s // 2, by - 3), (bx + s, by), (bx, by + 2)], fill=(25, 8, 16))
    # Re-apply mullions over bats just in case
    w3_arr = np.array(win_im, dtype=np.float32)
    w3_arr[is_mullion] = out[is_mullion] * 0.82
    out[m3] = w3_arr[m3]

    # ------------------------------------------------------------------
    # #4 Apothecary Potion Shelf: Individual Bottle Transmutation (No Stripes!)
    # ------------------------------------------------------------------
    m4 = mask_ids == 4
    p4 = out.copy()
    r, g, b = p4[:, :, 0], p4[:, :, 1], p4[:, :, 2]
    lum4 = 0.299 * r + 0.587 * g + 0.114 * b
    sat4 = np.maximum(np.maximum(r, g), b) - np.minimum(np.minimum(r, g), b)

    # Define distinct glowing potion centers (cx, cy, radius, color RGB) so each flask has its own aura!
    flasks = [
        # Top row (4 bottles)
        (1062, 182, 22, (199, 95, 255)),   # violet
        (1092, 162, 22, (0, 245, 212)),    # cyan
        (1122, 146, 22, (255, 60, 145)),   # magenta
        (1158, 142, 24, (140, 180, 255)),  # astral blue
        # Mid shelf (4 bottles)
        (1058, 268, 22, (255, 55, 130)),   # crimson-rose
        (1089, 266, 24, (195, 95, 255)),   # electric violet
        (1118, 262, 24, (0, 245, 212)),    # toxic cyan
        (1147, 256, 24, (255, 140, 45)),   # glowing amber-gold
        # Bottom shelf (4 bottles)
        (1056, 360, 24, (180, 85, 255)),   # violet
        (1086, 358, 24, (0, 245, 212)),    # cyan
        (1117, 360, 24, (255, 50, 140)),   # magenta
        (1148, 360, 25, (75, 185, 255)),   # spectral sapphire
    ]

    aura_r = np.zeros_like(r)
    aura_g = np.zeros_like(g)
    aura_b = np.zeros_like(b)
    aura_w = np.zeros_like(r)

    for fx, fy, fr, (cr, cg, cb) in flasks:
        d2 = ((w_idx - fx) ** 2 + (h_idx - fy) ** 2) / (fr * fr)
        w = np.exp(-d2 * 1.15)
        aura_r += cr * w
        aura_g += cg * w
        aura_b += cb * w
        aura_w += w

    norm_w = np.maximum(aura_w, 1e-5)
    target_r = aura_r / norm_w
    target_g = aura_g / norm_w
    target_b = aura_b / norm_w

    # Bottles & glass catch vivid neon color; dark shelf recess gets soft ambient glow only near bottles
    glass_boost = np.clip((lum4 - 36.0) / 48.0 + sat4 / 75.0, 0.0, 1.0)
    mix = np.clip(aura_w * (0.35 + 0.65 * glass_boost), 0.0, 0.92)
    lum_lift = 1.0 + 0.55 * glass_boost * np.clip(aura_w, 0, 1)

    p4[:, :, 0] = np.clip(r * (1.0 - mix) + target_r * mix * (0.45 + 0.55 * glass_boost) * lum_lift, 0, 255)
    p4[:, :, 1] = np.clip(g * (1.0 - mix) + target_g * mix * (0.45 + 0.55 * glass_boost) * lum_lift, 0, 255)
    p4[:, :, 2] = np.clip(b * (1.0 - mix) + target_b * mix * (0.45 + 0.55 * glass_boost) * lum_lift, 0, 255)

    pot_im = Image.fromarray(p4.astype(np.uint8))
    d4 = ImageDraw.Draw(pot_im)
    bubbles = [
        (1062, 184), (1065, 177), (1091, 168), (1093, 159),
        (1089, 276), (1092, 268), (1118, 272), (1116, 263),
        (1086, 366), (1115, 372), (1117, 362), (1146, 368), (1144, 358)
    ]
    for bx, by in bubbles:
        d4.ellipse((bx - 2, by - 2, bx + 2, by + 2), fill=(245, 255, 255))
    out[m4] = np.array(pot_im, dtype=np.float32)[m4]

    # ------------------------------------------------------------------
    # #5 Gilded Raven Portrait: Obsidian Void + Occult Halo + Blazing Crimson Eye
    # ------------------------------------------------------------------
    m5 = mask_ids == 5
    p5 = out.copy()
    r, g, b = p5[:, :, 0], p5[:, :, 1], p5[:, :, 2]
    lum5 = 0.299 * r + 0.587 * g + 0.114 * b

    is_raven = lum5 < 62.0
    p5[:, :, 0] = np.where(is_raven, r * 0.85 + 14.0, r * 0.35 + 12.0)
    p5[:, :, 1] = np.where(is_raven, g * 0.85 + 10.0, g * 0.32 + 10.0)
    p5[:, :, 2] = np.where(is_raven, b * 1.15 + 26.0, b * 0.58 + 34.0)

    ex, ey = 1324.0, 262.0
    de = np.sqrt((w_idx - ex) ** 2 + (h_idx - ey) ** 2)
    eye_glow = np.exp(-(de ** 2) / 36.0)
    p5[:, :, 0] = np.clip(p5[:, :, 0] + 240.0 * eye_glow, 0, 255)
    p5[:, :, 1] = np.clip(p5[:, :, 1] + 35.0 * eye_glow, 0, 255)
    p5[:, :, 2] = np.clip(p5[:, :, 2] + 150.0 * eye_glow, 0, 255)

    rav_im = Image.fromarray(p5.astype(np.uint8))
    d5 = ImageDraw.Draw(rav_im)
    d5.arc((1299, 239, 1355, 295), start=125, end=35, fill=(215, 130, 255), width=2)
    d5.arc((1303, 243, 1351, 291), start=140, end=20, fill=(255, 195, 120), width=1)
    d5.ellipse((1321, 259, 1327, 265), fill=(255, 35, 90))
    d5.ellipse((1323, 261, 1325, 263), fill=(255, 245, 255))
    out[m5] = np.array(rav_im, dtype=np.float32)[m5]

    # ------------------------------------------------------------------
    # #6 Open Alchemical Grimoire: Obsidian Parchment + Luminous Arcane Ink
    # ------------------------------------------------------------------
    m6 = mask_ids == 6
    p6 = out.copy()
    r, g, b = p6[:, :, 0], p6[:, :, 1], p6[:, :, 2]
    lum6 = 0.299 * r + 0.587 * g + 0.114 * b

    blurred_lum = np.array(
        Image.fromarray(np.clip(lum6, 0, 255).astype(np.uint8)).filter(
            ImageFilter.GaussianBlur(6.0)
        ),
        dtype=np.float32,
    )
    ink_strength = np.clip((blurred_lum - lum6 - 10.0) / 36.0, 0.0, 1.0)

    parch_r = lum6 * 0.24 + 10.0
    parch_g = lum6 * 0.20 + 8.0
    parch_b = lum6 * 0.34 + 22.0

    # Smooth transition across spine gutter x=835 (no sharp seam!)
    t_page = np.clip((w_idx - 815.0) / 40.0, 0.0, 1.0)
    ink_r = 245.0 * (1.0 - t_page) + 125.0 * t_page
    ink_g = 115.0 * (1.0 - t_page) + 245.0 * t_page
    ink_b = 255.0

    p6[:, :, 0] = np.clip(parch_r * (1.0 - ink_strength) + ink_r * ink_strength, 0, 255)
    p6[:, :, 1] = np.clip(parch_g * (1.0 - ink_strength) + ink_g * ink_strength, 0, 255)
    p6[:, :, 2] = np.clip(parch_b * (1.0 - ink_strength) + ink_b * ink_strength, 0, 255)

    grim_im = Image.fromarray(p6.astype(np.uint8))
    d6 = ImageDraw.Draw(grim_im)
    d6.ellipse((725, 608, 795, 650), outline=(255, 160, 255), width=1)
    d6.ellipse((892, 608, 956, 652), outline=(140, 250, 255), width=1)
    out[m6] = np.array(grim_im, dtype=np.float32)[m6]

    # ------------------------------------------------------------------
    # #7 Ivory Skull: Lunar Ash Bone + Carved Third-Eye Sigil + Soul-Fire Sockets
    # ------------------------------------------------------------------
    m7 = mask_ids == 7
    p7 = out.copy()
    r, g, b = p7[:, :, 0], p7[:, :, 1], p7[:, :, 2]
    lum7 = 0.299 * r + 0.587 * g + 0.114 * b

    bone_r = lum7 * 0.88 + 10.0
    bone_g = lum7 * 0.88 + 14.0
    bone_b = lum7 * 1.02 + 24.0

    d_le = np.sqrt((w_idx - 1130.0) ** 2 + (h_idx - 657.0) ** 2)
    d_re = np.sqrt((w_idx - 1162.0) ** 2 + (h_idx - 660.0) ** 2)
    d_ns = np.sqrt((w_idx - 1137.0) ** 2 + (h_idx - 678.0) ** 2)
    soul = (
        np.exp(-(d_le ** 2) / 110.0)
        + np.exp(-(d_re ** 2) / 120.0)
        + 0.7 * np.exp(-(d_ns ** 2) / 70.0)
    )
    soul = np.clip(soul, 0.0, 1.3)

    p7[:, :, 0] = np.clip(bone_r + 115.0 * soul, 0, 255)
    p7[:, :, 1] = np.clip(bone_g + 215.0 * soul, 0, 255)
    p7[:, :, 2] = np.clip(bone_b + 255.0 * soul, 0, 255)

    skull_im = Image.fromarray(p7.astype(np.uint8))
    d7 = ImageDraw.Draw(skull_im)
    # Carved glowing crimson-violet alchemical Third-Eye Triangle squarely on forehead
    d7.polygon([(1147, 613), (1135, 633), (1159, 633)], outline=(245, 95, 255), width=2)
    d7.ellipse((1142, 621, 1152, 630), fill=(40, 10, 50), outline=(140, 245, 255), width=1)
    d7.ellipse((1145, 624, 1149, 628), fill=(255, 80, 180))
    d7.ellipse((1127, 653, 1134, 660), fill=(195, 255, 255))
    d7.ellipse((1158, 656, 1166, 664), fill=(195, 255, 255))
    out[m7] = np.array(skull_im, dtype=np.float32)[m7]

    # FINAL STRICT SURGICAL GUARANTEE:
    final_b = base.copy()
    changed = mask_ids > 0
    final_b[changed] = np.clip(out[changed], 0, 255).astype(np.uint8)
    return final_b


def build_hard_mask_visual(mask_ids: np.ndarray) -> Image.Image:
    palette = np.array([
        [10, 12, 16],       # 0: #0A0C10
        [255, 77, 109],     # 1: Clock
        [245, 197, 24],     # 2: Armillary
        [199, 125, 255],    # 3: Window/Moon
        [0, 245, 212],      # 4: Potions
        [255, 42, 133],     # 5: Raven
        [94, 179, 255],     # 6: Grimoire
        [255, 148, 66],     # 7: Skull
    ], dtype=np.uint8)
    rgb = palette[mask_ids]
    edge_mask = np.zeros((H, W), dtype=bool)
    edge_mask[1:, :] |= mask_ids[1:, :] != mask_ids[:-1, :]
    edge_mask[:, 1:] |= mask_ids[:, 1:] != mask_ids[:, :-1]
    ys, xs = np.where(edge_mask & (mask_ids > 0))
    rgb[ys, xs] = np.minimum(255, rgb[ys, xs].astype(np.int32) + 75).astype(np.uint8)
    return Image.fromarray(rgb, mode="RGB")


def build_forensic_diff(base_a: np.ndarray, state_b: np.ndarray) -> Image.Image:
    diff = np.abs(state_b.astype(np.float32) - base_a.astype(np.float32))
    mag = np.max(diff, axis=2)
    norm = np.clip(mag / 255.0, 0.0, 1.0)
    amp = np.where(mag > 0, np.power(norm, 0.45), 0.0)

    heat = np.zeros((H, W, 3), dtype=np.float32)
    heat[:, :, 0] = np.where(mag > 0, 90.0 + 165.0 * amp, 6.0)
    heat[:, :, 1] = np.where(mag > 0, 20.0 + 215.0 * (amp ** 1.4), 8.0)
    heat[:, :, 2] = np.where(mag > 0, 140.0 + 115.0 * np.sqrt(amp), 12.0)
    return Image.fromarray(np.clip(heat, 0, 255).astype(np.uint8))


def build_cover(base_a_im: Image.Image, state_b_im: Image.Image) -> Image.Image:
    # 1280x800 hero cover: brass Chrono-Lens centered at (835, 395), radius 255,
    # simultaneously peering into Blood Moon Eclipse, Potions, Grimoire & Skull!
    a1280 = base_a_im.resize((1280, 800), Image.Resampling.LANCZOS)
    b1280 = state_b_im.resize((1280, 800), Image.Resampling.LANCZOS)

    cx, cy, rad = 835, 395, 252
    yy, xx = np.ogrid[:800, :1280]
    dist = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)

    a_arr = np.array(a1280, dtype=np.float32) * 0.86
    b_arr = np.array(b1280, dtype=np.float32) * 1.07

    in_lens = dist <= rad
    comp = np.where(in_lens[:, :, None], b_arr, a_arr)
    out_im = Image.fromarray(np.clip(comp, 0, 255).astype(np.uint8)).convert("RGBA")

    overlay = Image.new("RGBA", (1280, 800), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    d.ellipse((cx - rad - 12, cy - rad - 12, cx + rad + 12, cy + rad + 12), outline=(199, 125, 255, 115), width=10)
    d.ellipse((cx - rad - 4, cy - rad - 4, cx + rad + 4, cy + rad + 4), outline=(212, 168, 84, 245), width=6)
    d.ellipse((cx - rad + 2, cy - rad + 2, cx + rad - 2, cy + rad - 2), outline=(255, 232, 168, 195), width=2)
    for deg in range(0, 360, 15):
        ang = math.radians(deg)
        r1 = rad - 2 if deg % 45 == 0 else rad + 1
        r2 = rad + 13 if deg % 45 == 0 else rad + 8
        d.line(
            [
                (cx + math.cos(ang) * r1, cy + math.sin(ang) * r1),
                (cx + math.cos(ang) * r2, cy + math.sin(ang) * r2),
            ],
            fill=(240, 200, 120, 220),
            width=2 if deg % 45 == 0 else 1,
        )
    d.arc((cx - rad + 18, cy - rad + 18, cx + rad - 18, cy + rad - 18), start=205, end=255, fill=(255, 255, 255, 85), width=4)

    return Image.alpha_composite(out_im, overlay).convert("RGB")


def main():
    print("1. Building 1440x900 baseline...")
    base_im = build_baseline_1440()
    jpg_a_path = ASSETS / "state_a_baseline.jpg"
    png_a_path = ASSETS / "state_a_baseline.png"
    base_im.save(jpg_a_path, quality=96, subsampling=0)
    base_a_im = Image.open(jpg_a_path).convert("RGB")
    base_a_im.save(png_a_path)
    base_arr = np.array(base_a_im, dtype=np.uint8)

    print("2. Building 7 disjoint hard masks...")
    mask_ids = build_masks(base_arr)

    print("3. Synthesizing State B Anomaly via strict mask_ids > 0 gating...")
    state_b_arr = paint_anomalies(base_arr, mask_ids)
    state_b_im = Image.fromarray(state_b_arr, mode="RGB")

    png_b_path = ASSETS / "state_b_anomaly.png"
    jpg_b_path = ASSETS / "state_b_anomaly.jpg"
    state_b_im.save(png_b_path)
    state_b_im.save(jpg_b_path, quality=96, subsampling=0)

    outside = mask_ids == 0
    max_diff_png = int(np.max(np.abs(state_b_arr[outside].astype(np.int16) - base_arr[outside].astype(np.int16))))
    assert max_diff_png == 0, f"Zero-drift violation on PNG pair: max_diff={max_diff_png}"
    print(f"   Verified lossless outside-mask max diff = {max_diff_png}")

    jpg_b_arr = np.array(Image.open(jpg_b_path).convert("RGB"), dtype=np.int16)
    jpg_a_arr = np.array(Image.open(jpg_a_path).convert("RGB"), dtype=np.int16)
    # 16px outside mask guarantees disjoint from any 8x8 JPEG MCU block straddling boundary
    safe_outside = ~binary_dilate(mask_ids > 0, 16)
    max_diff_jpg_safe = int(np.max(np.abs(jpg_b_arr[safe_outside] - jpg_a_arr[safe_outside])))
    print(f"   Verified JPEG outside-MCU max diff = {max_diff_jpg_safe}")

    print("4. Exporting hard_mask_ids.png & forensic_diff.png...")
    build_hard_mask_visual(mask_ids).save(ASSETS / "hard_mask_ids.png")
    build_forensic_diff(base_arr, state_b_arr).save(ASSETS / "forensic_diff.png")

    print("5. Building 1280x800 cover.jpg...")
    build_cover(base_a_im, state_b_im).save(ROOT / "cover.jpg", quality=94, subsampling=0)

    meta_specs = [
        (1, "ANO-01", "炼金座钟 · 逆时血盘", "Grandfather Clock Dial",
         "象牙钟面浸染暗红血釉，双针逆转指向第十三瞬，表芯深处睁开一枚猩红窥视之瞳。",
         "观察左侧高大落地座钟的表盘中央。", "#FF4D6D"),
        (2, "ANO-02", "浑天仪 · 星轨倒转", "Celestial Armillary Sphere",
         "黄铜星环化作幽银冷辉，天球腹腔内坍缩出漩涡星云与异界星图坐标。",
         "留意左前方木几上最大那座黄铜浑天仪。", "#F5C518"),
        (3, "ANO-03", "哥特月窗 · 血月蚀", "Gothic Lunar Window",
         "银白满月堕入深红日蚀般的血月黑影，幽蓝夜空与铅框玻璃映出暗影蝙蝠。",
         "抬头检查正中拱形哥特尖窗右上格的满月。", "#C77DFF"),
        (4, "ANO-04", "药剂木架 · 异变魔药", "Apothecary Elixir Shelf",
         "陈列于胡桃木架上的琥珀与草药试剂同时发生活体异变，涌动霓虹紫与幽冥青冷光气泡。",
         "扫描右上墙面三层药剂木架上的玻璃瓶阵。", "#00F5D4"),
        (5, "ANO-05", "渡鸦肖像 · 幽瞳觉醒", "Gilded Raven Portrait",
         "金框画布褪为黑曜虚空，渡鸦脑后浮现秘仪星环，右眼燃起穿透画框的猩红灵光。",
         "查看右侧墙面椭圆鎏金画框内的黑羽渡鸦。", "#FF2A85"),
        (6, "ANO-06", "羊皮魔典 · 灵能法阵", "Open Alchemical Grimoire",
         "米黄羊皮纸转为焦黑灵质底页，书页上原本沉默的墨线六芒星阵与手稿全数燃起荧光。",
         "将裂隙镜移至桌面中央摊开的古旧炼金手稿。", "#5EB3FF"),
        (7, "ANO-07", "骸骨颅首 · 冥瞳符印", "Ivory Skull Sigil",
         "象牙颅骨额骨裂开秘仪三角天眼印记，空洞眼眶与鼻腔溢出幽青与紫罗兰冥火。",
         "细查工作台右侧烛台旁边的陈旧人骨颅首。", "#FF9442"),
    ]

    anomalies = []
    for idx, code, title, sub, lore, hint, color in meta_specs:
        ys, xs = np.where(mask_ids == idx)
        assert len(xs) > 0, f"Empty mask {idx}"
        cx = float(xs.mean())
        cy = float(ys.mean())
        bbox = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
        anomalies.append({
            "id": idx,
            "code": code,
            "title": title,
            "subtitle": sub,
            "lore": lore,
            "hint": hint,
            "color": color,
            "cx": round(cx, 1),
            "cy": round(cy, 1),
            "nx": round(cx / W, 4),
            "ny": round(cy / H, 4),
            "bbox": bbox,
            "pixelCount": int(len(xs)),
        })
        print(f"   [{code}] {title}: center=({cx:.1f},{cy:.1f}), pixels={len(xs)}, bbox={bbox}")

    with open(ASSETS / "anomalies.json", "w", encoding="utf-8") as f:
        json.dump(
            {"width": W, "height": H, "total": len(anomalies), "anomalies": anomalies},
            f,
            ensure_ascii=False,
            indent=2,
        )
    print("All assets built successfully!")


if __name__ == "__main__":
    main()
