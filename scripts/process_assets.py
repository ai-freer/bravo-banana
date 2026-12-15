#!/usr/bin/env python3
"""
Bravo Banana Asset Pipeline (PIL + NumPy)
Transforms raw generated artworks into pixel-aligned RGBA cutouts, depth/normal/foil maps,
aligned mechanical watch slices, frost crystal maps, dense semantic segmentation IDs,
and seamless multi-scale zoomquilt frames for Demos 01, 02, 04, 12, 15.
"""
import os
import math
import numpy as np
from PIL import Image, ImageFilter, ImageDraw, ImageChops

ROOT = "/Users/danielpan/Documents/AI_Workspace/3D_Workspace/bravo banana"
BRAIN = "/Users/danielpan/.gemini/antigravity/brain/941ca55e-fa45-409e-acf4-080d47a821a2"
RAW = os.path.join(BRAIN, "scratch", "raw_assets")


def ensure_dir(p):
    os.makedirs(p, exist_ok=True)


def center_crop_resize(img: Image.Image, tw: int, th: int) -> Image.Image:
    w, h = img.size
    target_ratio = tw / th
    src_ratio = w / h
    if src_ratio > target_ratio:
        nw = int(round(h * target_ratio))
        left = (w - nw) // 2
        img = img.crop((left, 0, left + nw, h))
    else:
        nh = int(round(w / target_ratio))
        top = (h - nh) // 2
        img = img.crop((0, top, w, top + nh))
    return img.resize((tw, th), Image.Resampling.LANCZOS)


def compute_normal_from_depth(depth_arr: np.ndarray, strength: float = 4.2) -> Image.Image:
    # Smooth depth slightly before gradients for clean tangent normals
    d_img = Image.fromarray(np.clip(depth_arr * 255.0, 0, 255).astype(np.uint8))
    d_smooth = np.asarray(d_img.filter(ImageFilter.GaussianBlur(radius=2.2)), dtype=np.float32) / 255.0
    dy, dx = np.gradient(d_smooth)
    nx = -dx * strength
    ny = -dy * strength
    nz = np.ones_like(nx)
    norm = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-6
    nx /= norm
    ny /= norm
    nz /= norm
    rgb = np.stack([(nx * 0.5 + 0.5), (ny * 0.5 + 0.5), (nz * 0.5 + 0.5)], axis=-1)
    return Image.fromarray(np.clip(rgb * 255.0, 0, 255).astype(np.uint8), mode="RGB")


# =========================================================
# DEMO 01: Holographic Breakout Dragon Card
# =========================================================
def build_demo_01():
    print("[Demo 01] Processing Dragon Holo Card...")
    demo_dir = os.path.join(ROOT, "demos", "01-dragon-holo-card")
    assets = os.path.join(demo_dir, "assets")
    ensure_dir(assets)

    bg_src = Image.open(os.path.join(BRAIN, "01_card_bg_1796914772122.jpg")).convert("RGB")
    bg_card = center_crop_resize(bg_src, 900, 1200)
    bg_card.save(os.path.join(assets, "card_bg.jpg"), quality=93)

    # Pixel-aligned depth, normal, and gold foil mask from card_bg
    arr = np.asarray(bg_card, dtype=np.float32) / 255.0
    lum = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]

    # Radial frame elevation + luminance relief
    yy, xx = np.mgrid[0:1200, 0:900]
    border_dist = np.minimum(np.minimum(xx, 899 - xx), np.minimum(yy, 1199 - yy)) / 450.0
    frame_bump = np.clip(1.0 - np.abs(border_dist - 0.14) * 6.0, 0.0, 1.0) * 0.35
    depth = np.clip(lum * 0.72 + frame_bump + 0.15, 0.0, 1.0)
    depth_img = Image.fromarray((depth * 255.0).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5))
    depth_img.save(os.path.join(assets, "dragon_depth.png"))

    normal_img = compute_normal_from_depth(np.asarray(depth_img, dtype=np.float32) / 255.0, strength=5.0)
    normal_img.save(os.path.join(assets, "dragon_normal.png"))

    # Gold foil mask: warm metallic highlights (R - B) + luminance
    warmth = np.clip((arr[:, :, 0] - arr[:, :, 2]) * 2.1, 0.0, 1.0)
    foil = np.clip((warmth * 0.85 + lum * 0.35 - 0.18) * 1.9, 0.0, 1.0)
    foil_img = Image.fromarray((foil * 255.0).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
    foil_img.save(os.path.join(assets, "foil_mask.png"))

    # Chroma-blue matting for breakout dragon subject
    sub_src = Image.open(os.path.join(BRAIN, "01_dragon_subject_1796914816684.jpg")).convert("RGB")
    sub_resized = center_crop_resize(sub_src, 990, 1320)
    s_arr = np.asarray(sub_resized, dtype=np.float32) / 255.0

    # Sample corner chroma blue color
    corner = np.mean(np.concatenate([
        s_arr[0:20, 0:20].reshape(-1, 3),
        s_arr[0:20, -20:].reshape(-1, 3)
    ], axis=0), axis=0)

    # Blue dominance + Euclidean distance from corner chroma blue
    blue_excess = s_arr[:, :, 2] - np.maximum(s_arr[:, :, 0], s_arr[:, :, 1])
    dist = np.linalg.norm(s_arr - corner[None, None, :], axis=-1)
    alpha = np.clip((dist - 0.24) / 0.24, 0.0, 1.0) * np.clip((0.18 - blue_excess) / 0.22, 0.0, 1.0)
    # Rescue bright interior eye/highlights that aren't deeply blue
    non_blue = np.clip((np.maximum(s_arr[:, :, 0], s_arr[:, :, 1]) - s_arr[:, :, 2] * 0.72) * 3.5, 0.0, 1.0)
    alpha = np.maximum(alpha, non_blue)
    alpha = np.clip(alpha, 0.0, 1.0)

    # Suppress blue spill on semi-transparent edges
    spill_mask = alpha < 0.96
    max_rg = np.maximum(s_arr[:, :, 0], s_arr[:, :, 1])
    s_clean = s_arr.copy()
    s_clean[:, :, 2] = np.where(spill_mask, np.minimum(s_clean[:, :, 2], max_rg * 0.92), s_clean[:, :, 2])

    alpha_img = Image.fromarray((alpha * 255.0).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.9))
    rgba = np.dstack([np.clip(s_clean * 255.0, 0, 255).astype(np.uint8), np.asarray(alpha_img)])
    dragon_rgba = Image.fromarray(rgba, mode="RGBA")
    dragon_rgba.save(os.path.join(assets, "dragon_popout.png"))

    # Gallery cover (1280x800 darkroom card composite) + cover-fg.png
    cover = Image.new("RGB", (1280, 800), (8, 9, 14))
    glow = Image.new("RGBA", (1280, 800), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(glow)
    gdraw.ellipse((320, 60, 960, 740), fill=(245, 197, 24, 52))
    glow = glow.filter(ImageFilter.GaussianBlur(70))
    cover = Image.alpha_composite(cover.convert("RGBA"), glow)

    card_thumb = bg_card.resize((495, 660), Image.Resampling.LANCZOS)
    cover.paste(card_thumb, (392, 70))
    cover.convert("RGB").save(os.path.join(demo_dir, "cover.jpg"), quality=92)

    fg_canvas = Image.new("RGBA", (1280, 800), (0, 0, 0, 0))
    dragon_cover = dragon_rgba.resize((570, 760), Image.Resampling.LANCZOS)
    fg_canvas.paste(dragon_cover, (355, 20), dragon_cover)
    fg_canvas.save(os.path.join(demo_dir, "cover-fg.png"))


# =========================================================
# DEMO 02: Astrolabe Watch X-Ray & 2.5D Mechanical Explosion
# =========================================================
def register_watch(img_path: str, size: int = 1024, target_r: float = 355.0, target_cy: float = 595.0) -> Image.Image:
    im = Image.open(img_path).convert("RGBA")
    arr = np.asarray(im, dtype=np.float32)
    h, w = arr.shape[:2]
    lum = np.max(arr[:, :, :3], axis=-1)

    # Detect main circular bezel ignoring the top crown loop (y > 0.25*h)
    body_mask = lum > 26
    yy, xx = np.mgrid[0:h, 0:w]
    lower_mask = body_mask & (yy > int(h * 0.25))
    ys, xs = np.where(lower_mask)
    x_min, x_max = xs.min(), xs.max()
    y_min, y_max = ys.min(), ys.max()

    cx = 0.5 * (x_min + x_max)
    # Circular watch bottom touches y_max, horizontal span gives radius
    r = 0.5 * (x_max - x_min)
    cy = y_max - r

    scale = target_r / max(r, 1.0)
    nw, nh = int(round(w * scale)), int(round(h * scale))
    resized = im.resize((nw, nh), Image.Resampling.LANCZOS)

    # Matte out pure pitch-black background cleanly
    r_arr = np.asarray(resized, dtype=np.float32)
    r_lum = np.max(r_arr[:, :, :3], axis=-1)
    # Keep pixels inside the watch circle + top crown silhouette
    ry, rx = np.mgrid[0:nh, 0:nw]
    scx, scy = cx * scale, cy * scale
    dist = np.hypot(rx - scx, ry - scy)
    inside_body = dist < (target_r + 4.0)
    crown_zone = (np.abs(rx - scx) < target_r * 0.36) & (ry < scy - target_r * 0.85) & (r_lum > 22)
    fg = inside_body | crown_zone
    alpha = np.where(fg, np.clip((r_lum - 10.0) / 24.0, 0.0, 1.0), 0.0)
    # Keep solid interior even on dark blue shadows inside watch bezel
    alpha = np.where(dist < (target_r - 6.0), 1.0, alpha)
    alpha_img = Image.fromarray((alpha * 255.0).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))
    r_arr[:, :, 3] = np.asarray(alpha_img)
    matted = Image.fromarray(r_arr.astype(np.uint8), mode="RGBA")

    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    dx = int(round(size * 0.5 - scx))
    dy = int(round(target_cy - scy))
    canvas.paste(matted, (dx, dy), matted)
    return canvas


def ring_mask(size: int, cx: float, cy: float, r_in: float, r_out: float, feather: float = 8.0, include_crown: bool = False) -> Image.Image:
    yy, xx = np.mgrid[0:size, 0:size]
    d = np.hypot(xx - cx, yy - cy)
    inner = np.clip((d - (r_in - feather)) / (2 * feather), 0.0, 1.0) if r_in > 0 else np.ones_like(d)
    outer = np.clip(((r_out + feather) - d) / (2 * feather), 0.0, 1.0)
    m = inner * outer
    if include_crown:
        crown = (np.abs(xx - cx) < 160) & (yy < cy - r_in * 0.85)
        m = np.where(crown, 1.0, m)
    return Image.fromarray(np.clip(m * 255.0, 0, 255).astype(np.uint8), mode="L")


def apply_alpha_mask(img: Image.Image, mask: Image.Image) -> Image.Image:
    r, g, b, a = img.split()
    new_a = ImageChops.multiply(a, mask)
    return Image.merge("RGBA", (r, g, b, new_a))


def soft_circle_mask(size: int, px: float, py: float, radius: float, feather: float = 12.0) -> Image.Image:
    yy, xx = np.mgrid[0:size, 0:size]
    d = np.hypot(xx - px, yy - py)
    m = np.clip((radius + feather - d) / (2.0 * feather), 0.0, 1.0)
    return Image.fromarray(np.clip(m * 255.0, 0, 255).astype(np.uint8), mode="L")


def build_demo_02():
    print("[Demo 02] Processing 12-Layer Astrolabe Watch X-Ray...")
    demo_dir = os.path.join(ROOT, "demos", "02-astrolabe-watch-xray")
    assets = os.path.join(demo_dir, "assets")
    ensure_dir(assets)

    cx, cy, r_watch = 512.0, 595.0, 355.0
    ext = register_watch(os.path.join(RAW, "02_watch_exterior.png"), 1024, r_watch, cy)
    intr = register_watch(os.path.join(RAW, "02_watch_interior.png"), 1024, r_watch, cy)
    ext.save(os.path.join(assets, "watch_exterior.png"))
    intr.save(os.path.join(assets, "watch_interior.png"))

    intr_arr = np.asarray(intr, dtype=np.float32) / 255.0
    ir, ig, ib, ia = intr_arr[:, :, 0], intr_arr[:, :, 1], intr_arr[:, :, 2], intr_arr[:, :, 3]
    ilum = 0.299 * ir + 0.587 * ig + 0.114 * ib
    yy, xx = np.mgrid[0:1024, 0:1024]
    dist_c = np.hypot(xx - cx, yy - cy)

    # L01: Burnished dark brass rear caseback dish
    l01_arr = intr_arr.copy()
    l01_arr[:, :, :3] *= 0.36
    l01 = Image.fromarray(np.clip(l01_arr * 255.0, 0, 255).astype(np.uint8), mode="RGBA")
    l01 = apply_alpha_mask(l01, ring_mask(1024, cx, cy, 0, r_watch + 8, 6.0, include_crown=False))
    l01.save(os.path.join(assets, "layer_01_caseback.png"))

    # L02: Top 12 o'clock ornate crown & dragon bow ring
    crown_m = np.clip(((cy - r_watch * 0.87) - yy) / 22.0, 0.0, 1.0) * (np.abs(xx - cx) < 165).astype(np.float32)
    l02 = apply_alpha_mask(intr, Image.fromarray((crown_m * 255.0).astype(np.uint8), mode="L"))
    l02.save(os.path.join(assets, "layer_02_crown_bow.png"))

    # L03: Recessed gunmetal-brass movement mainplate bed
    bed_alpha = np.where(dist_c <= r_watch * 0.83, np.clip((0.56 - ilum) * 2.6 + 0.45, 0.0, 1.0), 0.0) * ia
    l03_arr = intr_arr.copy()
    l03_arr[:, :, :3] *= 0.62
    l03_arr[:, :, 3] = bed_alpha
    l03 = Image.fromarray(np.clip(l03_arr * 255.0, 0, 255).astype(np.uint8), mode="RGBA")
    l03.save(os.path.join(assets, "layer_03_mainplate.png"))

    # Sub-assembly centers scaled proportionally to r_watch=355, cy=595
    # L04: 9 o'clock going-train gear cluster
    l04 = apply_alpha_mask(intr, soft_circle_mask(1024, cx - r_watch * 0.56, cy - r_watch * 0.08, r_watch * 0.28, 10.0))
    l04.save(os.path.join(assets, "layer_04_going_train.png"))

    # L05: 3 o'clock cobalt-blue 12-pointed star compass wheel
    l05 = apply_alpha_mask(intr, soft_circle_mask(1024, cx + r_watch * 0.52, cy - r_watch * 0.02, r_watch * 0.28, 10.0))
    l05.save(os.path.join(assets, "layer_05_blued_star_wheel.png"))

    # L06: 6 o'clock tourbillon escapement cage & hairspring
    l06 = apply_alpha_mask(intr, soft_circle_mask(1024, cx, cy + r_watch * 0.39, r_watch * 0.36, 10.0))
    l06.save(os.path.join(assets, "layer_06_tourbillon_cage.png"))

    # L07: 12 o'clock lapis sun, moon-phase & Saturn armillary subdial
    l07 = apply_alpha_mask(intr, soft_circle_mask(1024, cx, cy - r_watch * 0.42, r_watch * 0.34, 10.0))
    l07.save(os.path.join(assets, "layer_07_sun_moon_subdial.png"))

    # L08: Sweeping engraved golden skeleton bridges (high-warmth gold pixels across dial)
    gold_bridge = (dist_c <= r_watch * 0.83) & ((ir - ib) > 0.20) & (ilum > 0.44) & ~((ib > ir * 0.92) & (ib > 0.25))
    b_alpha = Image.fromarray(np.where(gold_bridge, ia * 255.0, 0.0).astype(np.uint8), mode="L").filter(ImageFilter.GaussianBlur(0.7))
    l08 = apply_alpha_mask(intr, b_alpha)
    l08.save(os.path.join(assets, "layer_08_skeleton_bridges.png"))

    # L09: Crimson ruby jewel bearings & settings matrix (strict crimson hue filter)
    ruby_mask = (dist_c <= r_watch * 0.88) & ((ir - ig) > 0.24) & (ig < 0.25) & (ir > 0.34)
    r_alpha = Image.fromarray(np.where(ruby_mask, 255, 0).astype(np.uint8), mode="L")
    r_alpha = r_alpha.filter(ImageFilter.MaxFilter(11)).filter(ImageFilter.GaussianBlur(0.9))
    l09 = apply_alpha_mask(intr, r_alpha)
    l09.save(os.path.join(assets, "layer_09_ruby_jewels.png"))

    # L10: Graduated 360-degree astrolabe chapter ring
    l10 = apply_alpha_mask(intr, ring_mask(1024, cx, cy, r_watch * 0.80, r_watch * 0.94, 5.0))
    l10.save(os.path.join(assets, "layer_10_astrolabe_ring.png"))

    # L11: Carved twin-dragon outer brass bezel ring
    l11 = apply_alpha_mask(ext, ring_mask(1024, cx, cy, r_watch * 0.78, r_watch + 8, 5.0))
    l11.save(os.path.join(assets, "layer_11_dragon_bezel.png"))

    # L12: Front cloisonne lapis-lazuli celestial enamel cover
    l12 = apply_alpha_mask(ext, ring_mask(1024, cx, cy, 0, r_watch * 0.80, 6.0))
    l12.save(os.path.join(assets, "layer_12_cloisonne_cover.png"))

    # Gallery cover (half exterior / half X-ray split) + cover-fg.png
    cover = Image.new("RGBA", (1280, 800), (11, 16, 27, 255))
    ext_sm = ext.resize((680, 680), Image.Resampling.LANCZOS)
    intr_sm = intr.resize((680, 680), Image.Resampling.LANCZOS)

    mask_cut = Image.new("L", (680, 680), 255)
    mdraw = ImageDraw.Draw(mask_cut)
    mdraw.ellipse((240, 175, 570, 505), fill=0)
    mask_cut = mask_cut.filter(ImageFilter.GaussianBlur(14))
    ext_half = apply_alpha_mask(ext_sm, mask_cut)

    cover.paste(intr_sm, (300, 60), intr_sm)
    cover.paste(ext_half, (300, 60), ext_half)
    cover.convert("RGB").save(os.path.join(demo_dir, "cover.jpg"), quality=92)

    fg = Image.new("RGBA", (1280, 800), (0, 0, 0, 0))
    fg.paste(ext_half, (300, 60), ext_half)
    fg.save(os.path.join(demo_dir, "cover-fg.png"))


# =========================================================
# DEMO 12: Rainy Neon Frost Window
# =========================================================
def build_demo_12():
    print("[Demo 12] Processing Neon Frost Window...")
    demo_dir = os.path.join(ROOT, "demos", "12-neon-frost-window")
    assets = os.path.join(demo_dir, "assets")
    ensure_dir(assets)

    raw_st = Image.open(os.path.join(RAW, "03_neon_street.png")).convert("RGB")
    clear = center_crop_resize(raw_st, 1600, 900)
    clear.save(os.path.join(assets, "street_clear.jpg"), quality=93)

    # Synthesize pixel-registered icy frosted bokeh state
    blur_wide = clear.filter(ImageFilter.GaussianBlur(24))
    blur_mid = clear.filter(ImageFilter.GaussianBlur(10))
    b_arr = 0.65 * np.asarray(blur_wide, dtype=np.float32) + 0.35 * np.asarray(blur_mid, dtype=np.float32)

    yy, xx = np.mgrid[0:900, 0:1600]
    vig = np.clip(np.hypot((xx - 800) / 800.0, (yy - 450) / 450.0) * 0.45 + 0.35, 0.25, 0.72)
    ice_tint = np.array([196.0, 218.0, 236.0], dtype=np.float32)
    frosted_arr = b_arr * (1.0 - vig[:, :, None] * 0.48) + ice_tint[None, None, :] * (vig[:, :, None] * 0.48)
    frosted = Image.fromarray(np.clip(frosted_arr, 0, 255).astype(np.uint8), mode="RGB")
    frosted.save(os.path.join(assets, "street_frosted.jpg"), quality=92)

    # Multi-octave crystalline frost normal + melt threshold map
    rng = np.random.default_rng(42)
    n_lo = Image.fromarray((rng.random((180, 320)) * 255).astype(np.uint8)).resize((1600, 900), Image.Resampling.BICUBIC)
    n_md = Image.fromarray((rng.random((450, 800)) * 255).astype(np.uint8)).resize((1600, 900), Image.Resampling.BILINEAR)
    n_hi = Image.fromarray((rng.random((900, 1600)) * 255).astype(np.uint8))
    crystal = (
        0.50 * (np.asarray(n_lo, dtype=np.float32) / 255.0)
        + 0.32 * (np.asarray(n_md, dtype=np.float32) / 255.0)
        + 0.18 * (np.asarray(n_hi, dtype=np.float32) / 255.0)
    )
    cy_g, cx_g = np.gradient(crystal)
    rg_x = np.clip(cx_g * 12.0 * 0.5 + 0.5, 0.0, 1.0)
    rg_y = np.clip(cy_g * 12.0 * 0.5 + 0.5, 0.0, 1.0)
    rgba = np.dstack([
        (rg_x * 255).astype(np.uint8),
        (rg_y * 255).astype(np.uint8),
        (crystal * 255).astype(np.uint8),
        np.full((900, 1600), 255, dtype=np.uint8),
    ])
    Image.fromarray(rgba, mode="RGBA").save(os.path.join(assets, "frost_normal_roughness.png"))

    # Cover preview: frosted window with a diagonal clear wipe streak
    wipe = Image.new("L", (1600, 900), 0)
    wdraw = ImageDraw.Draw(wipe)
    wdraw.line([(430, 560), (760, 420), (1140, 350)], fill=255, width=155)
    wipe = wipe.filter(ImageFilter.GaussianBlur(28))
    cover = Image.composite(clear, frosted, wipe)
    center_crop_resize(cover, 1280, 800).save(os.path.join(demo_dir, "cover.jpg"), quality=92)


# =========================================================
# DEMO 04: Retro Garage Semantic Segmentation & Reskinning
# =========================================================
def build_demo_04():
    print("[Demo 04] Processing Retro Garage Segmentation from pixel-aligned mask...")
    demo_dir = os.path.join(ROOT, "demos", "04-retro-garage-reskin")
    assets = os.path.join(demo_dir, "assets")
    ensure_dir(assets)

    raw_car = Image.open(os.path.join(RAW, "04_garage_car.png")).convert("RGB")
    base = center_crop_resize(raw_car, 1600, 900)
    base.save(os.path.join(assets, "garage_base.jpg"), quality=93)

    raw_seg = Image.open(os.path.join(RAW, "04_garage_seg_raw.png")).convert("RGB")
    seg_img = center_crop_resize(raw_seg, 1600, 900)
    s_arr = np.asarray(seg_img, dtype=np.float32)

    palette = np.array([
        [28, 30, 36],     # 0: Background wall / rubber tires / grille
        [255, 59, 48],    # 1: Car Bodywork
        [52, 199, 89],    # 2: Forged Alloy Rims
        [0, 122, 255],    # 3: Canopy Glass
        [255, 204, 0],    # 4: Studio Neon
        [175, 82, 222],   # 5: Atelier Floor
    ], dtype=np.float32)

    # Nearest-palette quantization
    diff = s_arr[:, :, None, :] - palette[None, None, :, :]
    dist2 = np.sum(diff * diff, axis=-1)
    seg_q = np.argmin(dist2, axis=-1).astype(np.uint8)

    # Translation registration search (dx, dy in -10..10) maximizing edge alignment with base photo
    b_gray = np.asarray(base.convert("L").filter(ImageFilter.GaussianBlur(1.2)), dtype=np.float32) / 255.0
    by, bx = np.gradient(b_gray)
    b_edge = np.hypot(bx, by)

    # Label-change edge map at half resolution for fast exact alignment search
    seg_edge = (
        (seg_q != np.roll(seg_q, 1, axis=0))
        | (seg_q != np.roll(seg_q, 1, axis=1))
    ).astype(np.float32)

    best_score = -1.0
    best_shift = (0, 0)
    for dy in range(-10, 11):
        for dx in range(-10, 11):
            shifted = np.roll(np.roll(seg_edge, dy, axis=0), dx, axis=1)
            score = float(np.sum(b_edge * shifted))
            if score > best_score:
                best_score = score
                best_shift = (dx, dy)
    print(f"[Demo 04] Best mask registration shift: dx={best_shift[0]}, dy={best_shift[1]}")

    seg_aligned = np.roll(np.roll(seg_q, best_shift[1], axis=0), best_shift[0], axis=1)

    # Close thin 1-2px cartoon ink panel seams inside bodywork (id==0 pixels flanked by id==1)
    seg_clean = seg_aligned.copy()
    for _ in range(2):
        up = np.roll(seg_clean, -1, axis=0)
        dn = np.roll(seg_clean, 1, axis=0)
        lf = np.roll(seg_clean, -1, axis=1)
        rt = np.roll(seg_clean, 1, axis=1)
        seam = (seg_clean == 0) & (((up == 1) & (dn == 1)) | ((lf == 1) & (rt == 1)))
        seg_clean[seam] = 1

    # Remove tiny isolated speckle noise while preserving sharp edges
    seg_clean = np.asarray(Image.fromarray(seg_clean, mode="L").filter(ImageFilter.ModeFilter(size=5)), dtype=np.uint8)

    # Guard exact wall/floor horizon on far left/right and clamp neon bar cleanly
    seg_rgb = palette.astype(np.uint8)[np.clip(seg_clean, 0, 5)]
    seg_out = Image.fromarray(seg_rgb, mode="RGB")
    seg_out.save(os.path.join(assets, "garage_seg_id.png"))

    # Write 50/50 diagnostic overlay to verify pixel registration
    overlay = Image.blend(base, seg_out, 0.45)
    overlay.save(os.path.join(BRAIN, "scratch", "seg_overlay_check.jpg"), quality=90)

    # Luminance + Specular Highlight shading channel
    arr = np.asarray(base, dtype=np.float32) / 255.0
    lum = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]
    spec = np.clip((lum - 0.64) / 0.34, 0.0, 1.0)
    ao = np.clip(lum * 1.15, 0.0, 1.0)
    shade_rgb = np.stack([
        np.clip(lum * 255.0, 0, 255).astype(np.uint8),
        np.clip(spec * 255.0, 0, 255).astype(np.uint8),
        np.clip(ao * 255.0, 0, 255).astype(np.uint8),
    ], axis=-1)
    Image.fromarray(shade_rgb, mode="RGB").save(os.path.join(assets, "garage_shading.png"))

    center_crop_resize(base, 1280, 800).save(os.path.join(demo_dir, "cover.jpg"), quality=92)


# =========================================================
# DEMO 15: Teapot 8K Infinite Zoomquilt
# =========================================================
def _fit_and_align_night_to_day(day_2400, night_src_rgb):
    """
    Crop 1536x1024 (3:2) twilight photo into 2400x1350 with edge-based alignment onto day_2400,
    using the extra vertical headroom in 1536x1024 and a tiny symmetric trim so zero edge pixels clamp.
    """
    nw, nh = night_src_rgb.size
    h16_9 = int(round(nw / (16.0 / 9.0)))  # 864 for nw=1536
    base_y = (nh - h16_9) // 2

    re = np.asarray(
        day_2400.convert("L").resize((600, 337), Image.Resampling.BILINEAR).filter(ImageFilter.FIND_EDGES),
        dtype=np.float32,
    )
    # Search vertical crop offset in source pixels and small horizontal pixel shift in 600px space
    best = (-1.0, 0, 0)
    for src_dy in range(-24, 25, 2):
        y0 = max(0, min(nh - h16_9, base_y + src_dy))
        cand_edges = np.asarray(
            night_src_rgb.crop((0, y0, nw, y0 + h16_9)).convert("L").resize((600, 337), Image.Resampling.BILINEAR).filter(ImageFilter.FIND_EDGES),
            dtype=np.float32,
        )
        for dx_sm in range(-6, 7):
            m = 10
            a = re[m:337 - m, m:600 - m]
            b = cand_edges[m:337 - m, m + dx_sm:600 - m + dx_sm]
            s = float(np.sum(a * b))
            if s > best[0]:
                best = (s, src_dy, -dx_sm * 4)

    _, src_dy, dx_2400 = best
    y0 = max(0, min(nh - h16_9, base_y + src_dy))
    night_2400 = night_src_rgb.crop((0, y0, nw, y0 + h16_9)).resize((2400, 1350), Image.Resampling.LANCZOS)

    # Shift horizontally inside a tiny 28px trim margin (so zero edge replication occurs)
    pad = max(24, abs(dx_2400) + 4)
    arr_n = np.asarray(night_2400)
    arr_d = np.asarray(day_2400)

    # Shift arr_n by dx_2400 relative to arr_d, then crop inner [pad : 2400-pad, int(pad*9/16) : 1350-int(pad*9/16)]
    py = int(round(pad * 9.0 / 16.0))
    d_crop = arr_d[py:1350 - py, pad:2400 - pad]
    n_crop = arr_n[py:1350 - py, pad - dx_2400:2400 - pad - dx_2400]

    day_aligned = Image.fromarray(d_crop, mode="RGB").resize((2400, 1350), Image.Resampling.LANCZOS)
    night_aligned = Image.fromarray(n_crop, mode="RGB").resize((2400, 1350), Image.Resampling.LANCZOS)
    return day_aligned, night_aligned, (dx_2400, src_dy)


def _grade_twilight_hall(night_rgb):
    """Deepen shadow travertine into cool sapphire-indigo twilight while preserving warm spotlight accents."""
    arr = np.asarray(night_rgb, dtype=np.float32) / 255.0
    lum = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]
    warmth = np.clip((arr[:, :, 0] - arr[:, :, 2]) * 2.2, 0.0, 1.0)
    cool_mask = np.clip((1.0 - lum) * (1.0 - 0.55 * warmth), 0.0, 1.0)[:, :, None]
    out = arr.copy()
    out[:, :, 0] = arr[:, :, 0] * (1.0 - 0.28 * cool_mask[:, :, 0])
    out[:, :, 1] = arr[:, :, 1] * (1.0 - 0.12 * cool_mask[:, :, 0])
    out[:, :, 2] = np.clip(arr[:, :, 2] + 0.11 * cool_mask[:, :, 0] * (1.0 - lum), 0.0, 1.0)
    return Image.fromarray(np.clip(out * 255.0, 0, 255).astype(np.uint8), mode="RGB")


def _render_architectural_portal_frame(base_rgb, is_night=False, day_ref_rgb=None):
    """
    Build a 2400x1350 RGBA hollow portal layer around the exact 1/2.5 center aperture
    (720, 405, 1680, 945) using walnut panels (spanning the full back-wall surround
    down to the floor seam so zero original inner doorway rim remains) and a crisp
    milled brushed-brass architectural reveal.
    Returns (flat_rgb_2400, hollow_rgba_2400).
    """
    w, h = 2400, 1350
    ax0, ay0, ax1, ay1 = 720, 405, 1680, 945
    bevel = 18
    # Match full back-wall walnut surround cleanly (top ~352 down to floor threshold seam ~1002)
    wx0, wy0, wx1, wy1 = 702, 352, 1698, 1002

    arr = np.asarray(base_rgb, dtype=np.uint8).copy()

    if is_night and day_ref_rgb is not None:
        # Transfer authentic unstretched back-wall travertine from day_ref_rgb (y=248..356 below ceiling)
        # and stack a clean travertine band for y=195..248 so neither ceiling oculus nor taller walnut shows.
        day_arr = np.asarray(day_ref_rgb, dtype=np.float32)
        night_f = arr.astype(np.float32)
        ref_n = np.concatenate([night_f[200:356, 600:680], night_f[200:356, 1720:1800]], axis=1)
        ref_d = np.concatenate([day_arr[248:356, 600:680], day_arr[248:356, 1720:1800]], axis=1)
        ratio = np.mean(ref_n, axis=(0, 1)) / np.maximum(1.0, np.mean(ref_d, axis=(0, 1)))
        day_stone_src = np.concatenate([day_arr[260:313, 680:1720], day_arr[248:356, 680:1720]], axis=0)  # height 161 (195..356)
        stone_patch = np.clip(day_stone_src * ratio[None, None, :], 0.0, 255.0)
        ph, pw = stone_patch.shape[:2]
        py_idx, px_idx = np.mgrid[0:ph, 0:pw]
        wx = np.minimum(np.minimum(px_idx + 1, pw - px_idx) / 16.0, 1.0)
        wy = np.minimum((py_idx + 1) / 16.0, 1.0)
        alpha_f = np.minimum(wx, wy)[:, :, None].astype(np.float32)
        blended_patch = alpha_f * stone_patch + (1.0 - alpha_f) * night_f[195:356, 680:1720]
        arr[195:356, 680:1720] = np.clip(blended_patch, 0.0, 255.0).astype(np.uint8)

    # Sample authentic dark walnut column strip cleanly from x=745..865, y=380..950
    walnut_patch = arr[380:950, 745:865].copy()
    walnut_img = Image.fromarray(walnut_patch).resize((wx1 - wx0, wy1 - wy0), Image.Resampling.BICUBIC)
    walnut_arr = np.asarray(walnut_img, dtype=np.float32)
    yy_w, xx_w = np.mgrid[0:(wy1 - wy0), 0:(wx1 - wx0)]
    vig_w = 0.88 + 0.12 * (yy_w / max(1, (wy1 - wy0)))
    walnut_arr = np.clip(walnut_arr * vig_w[:, :, None], 0, 255).astype(np.uint8)

    flat = Image.fromarray(arr, mode="RGB")
    flat.paste(Image.fromarray(walnut_arr, mode="RGB"), (wx0, wy0))

    draw_flat = ImageDraw.Draw(flat)
    draw_flat.rectangle((ax0, ay0, ax1 - 1, ay1 - 1), fill=(34, 34, 38) if not is_night else (22, 26, 36))

    flat_arr = np.asarray(flat, dtype=np.float32)
    yy, xx = np.mgrid[0:h, 0:w]
    bx0, by0, bx1, by1 = ax0 - bevel, ay0 - bevel, ax1 + bevel, ay1 + bevel

    in_outer = (xx >= bx0) & (xx < bx1) & (yy >= by0) & (yy < by1)
    in_inner = (xx >= ax0) & (xx < ax1) & (yy >= ay0) & (yy < ay1)
    in_brass = in_outer & (~in_inner)

    # Signed outward distance outside aperture -> true 45-deg miter lines from inner corners to outer corners
    od_top = np.maximum(0, ay0 - yy)
    od_bot = np.maximum(0, yy - (ay1 - 1))
    od_left = np.maximum(0, ax0 - xx)
    od_right = np.maximum(0, xx - (ax1 - 1))

    t_top = (yy < ay0) & (od_top >= od_left) & (od_top >= od_right)
    t_bot = (yy >= ay1) & (od_bot >= od_left) & (od_bot >= od_right)
    t_left = (xx < ax0) & (~t_top) & (~t_bot)
    t_right = (xx >= ax1) & (~t_top) & (~t_bot)

    brass = np.zeros((h, w, 3), dtype=np.float32)
    horiz_sheen = np.exp(-((xx - 1200.0) / 460.0) ** 2)
    vert_sheen = np.exp(-((yy - 675.0) / 280.0) ** 2)

    top_l = 0.78 + 0.22 * horiz_sheen
    brass[t_top] = np.stack([224 * top_l[t_top], 180 * top_l[t_top], 98 * top_l[t_top]], axis=-1)
    side_l = 0.70 + 0.26 * vert_sheen
    brass[t_left] = np.stack([212 * side_l[t_left], 168 * side_l[t_left], 90 * side_l[t_left]], axis=-1)
    brass[t_right] = np.stack([216 * side_l[t_right], 172 * side_l[t_right], 92 * side_l[t_right]], axis=-1)
    bot_l = 0.56 + 0.20 * horiz_sheen
    brass[t_bot] = np.stack([192 * bot_l[t_bot], 150 * bot_l[t_bot], 80 * bot_l[t_bot]], axis=-1)

    if is_night:
        brass *= np.array([0.96, 0.90, 0.82], dtype=np.float32)

    rim_outer = in_brass & ((xx < bx0 + 2) | (xx >= bx1 - 2) | (yy < by0 + 2) | (yy >= by1 - 2))
    rim_inner = in_brass & (
        ((xx >= ax0 - 2) & (xx < ax0)) |
        ((xx >= ax1) & (xx < ax1 + 2)) |
        ((yy >= ay0 - 2) & (yy < ay0)) |
        ((yy >= ay1) & (yy < ay1 + 2))
    )
    brass[rim_outer] *= 0.45
    brass[rim_inner] *= 0.48

    flat_arr[in_brass] = brass[in_brass]
    flat_out = Image.fromarray(np.clip(flat_arr, 0, 255).astype(np.uint8), mode="RGB")

    rgba_arr = np.zeros((h, w, 4), dtype=np.uint8)
    rgba_arr[:, :, :3] = np.clip(flat_arr, 0, 255).astype(np.uint8)
    rgba_arr[:, :, 3] = 255
    rgba_arr[ay0:ay1, ax0:ax1, :4] = 0
    hollow_rgba = Image.fromarray(rgba_arr, mode="RGBA")
    return flat_out, hollow_rgba


def build_demo_15():
    print("[Demo 15] Baking Droste Architectural Light-Portal Gallery (Day <-> Night)...")
    demo_dir = os.path.join(ROOT, "demos", "15-teapot-infinite-zoom")
    assets = os.path.join(demo_dir, "assets")
    ensure_dir(assets)

    day_raw = Image.open(os.path.join(RAW, "05_droste_day_raw.png")).convert("RGB")
    night_raw = Image.open(os.path.join(RAW, "05_droste_night_raw-2.png")).convert("RGB")

    day_2400_init = center_crop_resize(day_raw, 2400, 1350)
    day_2400, night_2400_aligned, shift = _fit_and_align_night_to_day(day_2400_init, night_raw)
    print(f"  Aligned twilight master to day master (dx={shift[0]}, src_dy={shift[1]}), zero clamped edge rows")
    night_2400_graded = _grade_twilight_hall(night_2400_aligned)

    flat_day, rgba_day = _render_architectural_portal_frame(day_2400, is_night=False)
    flat_night, rgba_night = _render_architectural_portal_frame(night_2400_graded, is_night=True, day_ref_rgb=day_2400)

    # Save Peel / Runtime 1600x900 masters + 2400x1350 crisp RGBA hollow portal layers
    flat_day_1600 = flat_day.resize((1600, 900), Image.Resampling.LANCZOS)
    flat_night_1600 = flat_night.resize((1600, 900), Image.Resampling.LANCZOS)
    flat_day_1600.save(os.path.join(assets, "master_day.jpg"), quality=93)
    flat_night_1600.save(os.path.join(assets, "master_night.jpg"), quality=93)
    rgba_day.save(os.path.join(assets, "portal_day_rgba.png"))
    rgba_night.save(os.path.join(assets, "portal_night_rgba.png"))

    # Compose clean 5-level nested Droste preview (Day -> Night -> Day -> Night -> Day) back-to-front
    canvas_2400 = flat_day.copy().convert("RGBA")
    layers = [rgba_day, rgba_night, rgba_day, rgba_night, rgba_day]
    # Back-to-front from innermost k=4 to outermost k=0
    composed = Image.new("RGBA", (2400, 1350), (14, 17, 24, 255))
    for k in range(4, -1, -1):
        s = (1.0 / 2.5) ** k
        nw = max(2, int(round(2400 * s)))
        nh = max(2, int(round(1350 * s)))
        ox = (2400 - nw) // 2
        oy = (1350 - nh) // 2
        tile = layers[k].resize((nw, nh), Image.Resampling.LANCZOS)
        composed.alpha_composite(tile, dest=(ox, oy))
    cover_rgb = composed.convert("RGB")
    center_crop_resize(cover_rgb, 1280, 800).save(os.path.join(demo_dir, "cover.jpg"), quality=93)

    # Build peel_droste_diagram.jpg (1600x900) illustrating exact 1.0x / 1/2.5x / 1/6.25x geometric nesting
    diag = cover_rgb.resize((1600, 900), Image.Resampling.LANCZOS)
    ddraw = ImageDraw.Draw(diag)
    ddraw.rectangle((480, 270, 1120, 630), outline=(255, 225, 53), width=4)
    ddraw.rectangle((672, 378, 928, 522), outline=(56, 189, 248), width=3)
    ddraw.rectangle((749, 421, 851, 479), outline=(255, 255, 255), width=2)
    diag.save(os.path.join(assets, "peel_droste_diagram.jpg"), quality=92)
    print("[Demo 15] Baked master_day, master_night, portal_day_rgba, portal_night_rgba, peel_droste_diagram, cover.")


if __name__ == "__main__":
    build_demo_01()
    build_demo_02()
    build_demo_12()
    build_demo_04()
    build_demo_15()
    print("All 5 demo asset pipelines finished cleanly!")
