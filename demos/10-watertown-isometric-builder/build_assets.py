#!/usr/bin/env python3
"""
Build and register assets for Bravo Banana Cartridge #10:
10-watertown-isometric-builder (水院叠叠乐)

Reads the two 3-tile Banana 3 isometric sprite plates, cleanly extracts each
miniature clay/celadon tile with shadow-free alpha matting and edge color
decontamination, registers all 6 tiles onto an identical 512x560 canonical 2:1
isometric diamond footprint, and composes cover.jpg (1280x800) + cover-fg.png
(1280x800 RGBA cutout).
"""

from collections import deque
from pathlib import Path
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"

PLATE_WATER = Path(
    "/Users/danielpan/.gemini/antigravity/brain/ea389fa4-2f28-452b-8578-ec16c8c06e97/"
    "jiangnan_canal_tiles_sheet_1796920801361.jpg"
)
PLATE_ARCH = Path(
    "/Users/danielpan/.gemini/antigravity/brain/ea389fa4-2f28-452b-8578-ec16c8c06e97/"
    "jiangnan_isometric_tiles_sheet_1796920791101.jpg"
)

# Canonical output sprite geometry (2:1 true isometric diamond footprint)
OUT_W = 512
OUT_H = 560
CANON_CX = 256.0
CANON_BOT_Y = 536.0
CANON_HALF_W = 200.0  # total diamond width = 400 px => left=56, right=456
CANON_SLOPE = 0.500   # 2:1 isometric slope => diamond height = 200 px
CANON_PLINTH_H = 38.0


def fit_robust_line(xs: np.ndarray, ys: np.ndarray) -> tuple[float, float]:
    m, c = np.polyfit(xs, ys, 1)
    for _ in range(4):
        res = np.abs(ys - (m * xs + c))
        thresh = max(2.5, float(np.percentile(res, 72)))
        keep = res <= thresh
        if keep.sum() >= 10:
            m, c = np.polyfit(xs[keep], ys[keep], 1)
    return float(m), float(c)


def detect_plinth_geometry(sub_rgb: np.ndarray) -> dict:
    """Detect bottom plinth V-rim lines, apex intersection, and outer side spans."""
    h, w, _ = sub_rgb.shape
    lum = sub_rgb.mean(axis=2)
    sat = sub_rgb.max(axis=2) - sub_rgb.min(axis=2)

    obj = (lum < 220) & (sat > 6)
    ys_o, xs_o = np.where(obj)
    cx_approx = int(np.median(xs_o))
    y_max_approx = int(ys_o.max())

    rim_y = np.full(w, -1.0)
    for x in range(max(0, cx_approx - 208), min(w, cx_approx + 208)):
        y_hi = min(h - 5, y_max_approx + 20)
        y_lo = max(10, y_max_approx - 135)
        col = lum[y_lo:y_hi, x]
        for i in range(len(col) - 5, 2, -1):
            if col[i] < 200 and (col[i + 3] - col[i] > 26 or col[i + 4] - col[i] > 30):
                rim_y[x] = y_lo + i
                break

    xs = np.where(rim_y > 0)[0]
    ys = rim_y[xs]
    mid = xs[np.abs(xs - cx_approx) < 50]
    x_b = int(mid[np.argmax(rim_y[mid])])

    l_mask = (xs < x_b - 20) & (xs > x_b - 165)
    r_mask = (xs > x_b + 20) & (xs < x_b + 165)
    ml, cl = fit_robust_line(xs[l_mask], ys[l_mask])
    mr, cr = fit_robust_line(xs[r_mask], ys[r_mask])

    ix = (cr - cl) / (ml - mr)
    iy = ml * ix + cl

    # Measure outer vertical plinth edges using sharp brightness jump into neutral background
    lx_end = int(round(ix)) - 193
    for step in range(180, 202):
        xx = int(round(ix)) - step
        if xx < 2:
            break
        yy = int(round(ml * xx + cl))
        if yy - 24 < 0 or yy >= h:
            break
        # Plinth solid material has lum < 222 or sat > 7
        solid = ((lum[yy - 22 : yy - 4, xx] < 224) | (sat[yy - 22 : yy - 4, xx] > 7)).sum()
        if solid >= 7:
            lx_end = xx

    rx_end = int(round(ix)) + 193
    for step in range(180, 202):
        xx = int(round(ix)) + step
        if xx >= w - 2:
            break
        yy = int(round(mr * xx + cr))
        if yy - 24 < 0 or yy >= h:
            break
        solid = ((lum[yy - 22 : yy - 4, xx] < 224) | (sat[yy - 22 : yy - 4, xx] > 7)).sum()
        if solid >= 7:
            rx_end = xx

    span_l = float(np.clip(ix - lx_end, 190.0, 196.0))
    span_r = float(np.clip(rx_end - ix, 190.0, 196.0))
    return {
        "ix": float(ix),
        "iy": float(iy),
        "ml": ml,
        "mr": mr,
        "cl": cl,
        "cr": cr,
        "span_l": span_l,
        "span_r": span_r,
    }


def extract_clean_rgba(sub_rgb: np.ndarray, geom: dict) -> np.ndarray:
    """Segment tile cleanly from white studio + cast floor shadow, with de-fringing."""
    h, w, _ = sub_rgb.shape
    r, g, b = sub_rgb[:, :, 0], sub_rgb[:, :, 1], sub_rgb[:, :, 2]
    min_c = np.minimum(np.minimum(r, g), b)
    max_c = np.maximum(np.maximum(r, g), b)
    lum = (r + g + b) / 3.0
    sat = max_c - min_c

    ix = geom["ix"]
    ml, cl = geom["ml"], geom["cl"]
    mr, cr = geom["mr"], geom["cr"]
    span_l, span_r = geom["span_l"], geom["span_r"]

    xs_grid = np.arange(w, dtype=np.float32)[None, :]
    ys_grid = np.arange(h, dtype=np.float32)[:, None]
    rim_line = np.where(xs_grid <= ix, ml * xs_grid + cl, mr * xs_grid + cr)

    # Hard clip everything strictly below the plinth bottom V-rim (removes cast shadow!)
    below_rim = ys_grid > (rim_line + 0.6)

    # Side shadow zone beside plinth (near plinth height)
    x_left_edge = ix - span_l - 0.5
    x_right_edge = ix + span_r + 0.5
    in_plinth_band = ys_grid > (rim_line - 40.0)
    outside_plinth_sides = in_plinth_band & ((xs_grid < x_left_edge) | (xs_grid > x_right_edge))

    # Neutral studio white / faint shadow candidate for flood-fill from borders
    neutral_bright = (lum >= 240.0) & (sat <= 9.0)
    very_bright_neutral = (min_c >= 246.0) & (sat <= 6.5)

    bg_mask = np.zeros((h, w), dtype=bool)
    bg_mask[below_rim] = True
    bg_mask[outside_plinth_sides] = True

    # BFS flood fill from all 4 borders + outside plinth rim
    q = deque()
    for x in range(w):
        for y in (0, h - 1):
            if not bg_mask[y, x] and neutral_bright[y, x]:
                bg_mask[y, x] = True
                q.append((y, x))
    for y in range(h):
        for x in (0, w - 1):
            if not bg_mask[y, x] and neutral_bright[y, x]:
                bg_mask[y, x] = True
                q.append((y, x))
    for x in range(w):
        y_seed = int(min(h - 1, max(0, round(rim_line[0, x] - 1))))
        if (x < x_left_edge + 2 or x > x_right_edge - 2) and not bg_mask[y_seed, x] and neutral_bright[y_seed, x]:
            bg_mask[y_seed, x] = True
            q.append((y_seed, x))

    while q:
        cy, cx = q.popleft()
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < h and 0 <= nx < w and not bg_mask[ny, nx]:
                if neutral_bright[ny, nx]:
                    bg_mask[ny, nx] = True
                    q.append((ny, nx))

    # Remove enclosed pure-white holes in upper architectural region (moon gate, bamboo gaps)
    upper_zone = ys_grid < (rim_line - 46.0)
    hole_cand = (~bg_mask) & upper_zone & very_bright_neutral
    visited = np.zeros((h, w), dtype=bool)
    ys_h, xs_h = np.where(hole_cand)
    for sy, sx in zip(ys_h, xs_h):
        if visited[sy, sx]:
            continue
        comp = []
        hq = deque([(sy, sx)])
        visited[sy, sx] = True
        while hq:
            cy, cx = hq.popleft()
            comp.append((cy, cx))
            for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
                if 0 <= ny < h and 0 <= nx < w and not visited[ny, nx] and hole_cand[ny, nx]:
                    visited[ny, nx] = True
                    hq.append((ny, nx))
        if len(comp) >= 16:
            for cy, cx in comp:
                bg_mask[cy, cx] = True

    # Build smooth anti-aliased alpha from background mask
    fg_bin = (~bg_mask).astype(np.float32) * 255.0
    alpha_img = Image.fromarray(fg_bin.astype(np.uint8), mode="L")
    alpha_smooth = np.array(alpha_img.filter(ImageFilter.GaussianBlur(radius=0.6)), dtype=np.float32)
    alpha = np.where(bg_mask, np.minimum(alpha_smooth, 130.0) * 0.4, np.maximum(alpha_smooth, 236.0))
    alpha[ys_grid > (rim_line + 0.9)] = 0.0
    alpha[outside_plinth_sides] = 0.0
    alpha[alpha < 10.0] = 0.0
    alpha = np.clip(alpha / 255.0, 0.0, 1.0)

    # Decontaminate semi-transparent edge pixels against studio white (254)
    rgba = np.zeros((h, w, 4), dtype=np.float32)
    a_safe = np.maximum(alpha, 0.20)
    for c in range(3):
        ch = sub_rgb[:, :, c]
        decontam = np.where(
            (alpha > 0.0) & (alpha < 0.94),
            (ch - (1.0 - alpha) * 254.0) / a_safe,
            ch,
        )
        rgba[:, :, c] = np.clip(decontam, 0.0, 255.0)
    rgba[:, :, 3] = np.clip(alpha * 255.0, 0.0, 255.0)
    return rgba


def warp_to_canonical_iso(src_rgba: np.ndarray, geom: dict) -> Image.Image:
    """Piecewise vertical-preserving isometric warp onto OUT_W x OUT_H canonical canvas."""
    sh, sw, _ = src_rgba.shape
    ix = geom["ix"]
    ml, mr = geom["ml"], geom["mr"]
    cl, cr = geom["cl"], geom["cr"]
    span_l, span_r = geom["span_l"], geom["span_r"]

    avg_slope = 0.5 * (abs(ml) + abs(mr))
    sy = CANON_SLOPE / avg_slope

    a = src_rgba[:, :, 3:4] / 255.0
    premult = np.concatenate([src_rgba[:, :, :3] * a, src_rgba[:, :, 3:4]], axis=2)

    tx = np.arange(OUT_W, dtype=np.float32)
    ty = np.arange(OUT_H, dtype=np.float32)
    gx, gy = np.meshgrid(tx, ty)

    dx = gx - CANON_CX
    sx_arr = np.where(
        dx <= 0,
        ix + dx * (span_l / CANON_HALF_W),
        ix + dx * (span_r / CANON_HALF_W),
    )
    src_rim_x = np.where(sx_arr <= ix, ml * sx_arr + cl, mr * sx_arr + cr)
    dst_rim_x = CANON_BOT_Y - CANON_SLOPE * np.abs(dx)
    sy_arr = src_rim_x + (gy - dst_rim_x) / sy

    x0 = np.floor(sx_arr).astype(np.int32)
    y0 = np.floor(sy_arr).astype(np.int32)
    fx = sx_arr - x0
    fy = sy_arr - y0

    valid = (x0 >= 0) & (x0 < sw - 1) & (y0 >= 0) & (y0 < sh - 1)
    x0c = np.clip(x0, 0, sw - 2)
    y0c = np.clip(y0, 0, sh - 2)

    p00 = premult[y0c, x0c]
    p10 = premult[y0c, x0c + 1]
    p01 = premult[y0c + 1, x0c]
    p11 = premult[y0c + 1, x0c + 1]

    w00 = ((1.0 - fx) * (1.0 - fy))[:, :, None]
    w10 = (fx * (1.0 - fy))[:, :, None]
    w01 = ((1.0 - fx) * fy)[:, :, None]
    w11 = (fx * fy)[:, :, None]

    sampled = p00 * w00 + p10 * w10 + p01 * w01 + p11 * w11
    sampled[~valid] = 0.0

    out_a = sampled[:, :, 3]
    out_rgba = np.zeros((OUT_H, OUT_W, 4), dtype=np.uint8)
    nz = out_a > 1.0
    for c in range(3):
        ch = np.zeros((OUT_H, OUT_W), dtype=np.float32)
        ch[nz] = sampled[:, :, c][nz] / (out_a[nz] / 255.0)
        out_rgba[:, :, c] = np.clip(np.round(ch), 0, 255).astype(np.uint8)
    out_rgba[:, :, 3] = np.clip(np.round(out_a), 0, 255).astype(np.uint8)

    # Clean clip strictly below canonical bottom diamond rim & outside plinth vertical bounds
    dst_rim_1d = CANON_BOT_Y - CANON_SLOPE * np.abs(tx - CANON_CX)
    below_canon = ty[:, None] > (dst_rim_1d[None, :] + 0.6)
    plinth_band_canon = ty[:, None] > (dst_rim_1d[None, :] - 35.0)
    outside_canon_sides = plinth_band_canon & ((tx[None, :] < 55.5) | (tx[None, :] > 456.5))
    out_rgba[below_canon | outside_canon_sides, 3] = 0

    return Image.fromarray(out_rgba, mode="RGBA")


def build_tiles() -> dict[str, Image.Image]:
    water_arr = np.array(Image.open(PLATE_WATER).convert("RGB"), dtype=np.float32)
    arch_arr = np.array(Image.open(PLATE_ARCH).convert("RGB"), dtype=np.float32)

    specs = [
        ("tile_canal", water_arr[:, 0:445]),
        ("tile_arch_bridge", water_arr[:, 445:875]),
        ("tile_boat_dock", water_arr[:, 875:1344]),
        ("tile_tea_pavilion", arch_arr[:, 0:470]),
        ("tile_bamboo_yard", arch_arr[:, 470:906]),
        ("tile_pagoda", arch_arr[:, 906:1344]),
    ]

    tiles = {}
    for name, sub in specs:
        geom = detect_plinth_geometry(sub)
        rgba = extract_clean_rgba(sub, geom)
        iso_img = warp_to_canonical_iso(rgba, geom)
        out_path = ASSETS / f"{name}.png"
        iso_img.save(out_path, optimize=True)
        tiles[name] = iso_img
        print(
            f"[OK] {name}.png -> {iso_img.size}, "
            f"span=({geom['span_l']:.1f},{geom['span_r']:.1f}), "
            f"slope=({geom['ml']:.3f},{geom['mr']:.3f})"
        )
    return tiles


def draw_soft_petal(canvas: Image.Image, cx: float, cy: float, length: float, angle: float, color: tuple) -> None:
    """Draw a delicate rotated watercolor blossom petal with 2x supersampling."""
    box = int(math.ceil(length * 3.0))
    patch = Image.new("RGBA", (box * 2, box * 2), (0, 0, 0, 0))
    pd = ImageDraw.Draw(patch)
    pts = []
    for i in range(16):
        t = (i / 16.0) * math.tau
        # Teardrop petal curve
        lx = math.cos(t) * length * 1.15
        ly = math.sin(t) * (length * 0.48) * (0.75 + 0.35 * math.cos(t))
        rx = box + lx * math.cos(angle) - ly * math.sin(angle)
        ry = box + lx * math.sin(angle) + ly * math.cos(angle)
        pts.append((rx, ry))
    pd.polygon(pts, fill=color)
    patch = patch.resize((box, box), Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(radius=0.4))
    canvas.alpha_composite(patch, (int(round(cx - box * 0.5)), int(round(cy - box * 0.5))))


def build_cover_images(tiles: dict[str, Image.Image]) -> None:
    """
    Build 1280x800 cover.jpg (lush 4x4 watertown diorama on celadon studio stage)
    and 1280x800 cover-fg.png (floating hero 3-tier pagoda + drifting blossom petals
    for 2.5D gallery card hover parallax).
    """
    W, H = 1280, 800
    rng = np.random.default_rng(10)

    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dist = np.sqrt(((xx - W * 0.5) / (W * 0.58)) ** 2 + ((yy - H * 0.44) / (H * 0.62)) ** 2)
    t = np.clip(dist, 0.0, 1.0)
    bg_r = 242 - 22 * (t ** 1.35)
    bg_g = 240 - 22 * (t ** 1.35)
    bg_b = 232 - 24 * (t ** 1.35)
    grain = rng.normal(0.0, 1.2, size=(H, W)).astype(np.float32)
    bg_rgb = np.stack([bg_r + grain, bg_g + grain, bg_b + grain], axis=2)
    bg = Image.fromarray(np.clip(bg_rgb, 0, 255).astype(np.uint8), mode="RGB").convert("RGBA")

    scale = 0.635
    sw = int(round(OUT_W * scale))
    sh = int(round(OUT_H * scale))
    tw = CANON_HALF_W * 2.0 * scale
    th = tw * 0.5

    origin_x = W * 0.50
    origin_y = H * 0.42

    def grid_to_anchor(gx: int, gy: int) -> tuple[float, float]:
        cx = origin_x + (gx - gy) * (tw * 0.5)
        cy = origin_y + (gx + gy) * (th * 0.5)
        return cx, cy

    shadow_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow_layer)
    p_top = (origin_x, origin_y - th * 0.5 + 16)
    p_right = (origin_x + 4 * tw * 0.5, origin_y + 3 * th * 0.5 + th * 0.5 + 18)
    p_bot = (origin_x, origin_y + 3 * th + th * 0.5 + 26)
    p_left = (origin_x - 4 * tw * 0.5, origin_y + 3 * th * 0.5 + th * 0.5 + 18)
    sd.polygon([p_top, p_right, p_bot, p_left], fill=(64, 72, 68, 44))
    shadow_layer = shadow_layer.filter(ImageFilter.GaussianBlur(radius=24))
    bg = Image.alpha_composite(bg, shadow_layer)

    tray = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    td = ImageDraw.Draw(tray)
    for i in range(5):
        ax, ay = grid_to_anchor(i, 0)
        bx, by = grid_to_anchor(i, 4)
        td.line([(ax, ay - th * 0.5), (bx, by - th * 0.5)], fill=(176, 174, 164, 105), width=1)
        ax2, ay2 = grid_to_anchor(0, i)
        bx2, by2 = grid_to_anchor(4, i)
        td.line([(ax2, ay2 - th * 0.5), (bx2, by2 - th * 0.5)], fill=(176, 174, 164, 105), width=1)
    bg = Image.alpha_composite(bg, tray)

    layout_bg = {
        (0, 0): "tile_bamboo_yard",
        (1, 0): "tile_tea_pavilion",
        (2, 0): "tile_bamboo_yard",
        (3, 0): "tile_tea_pavilion",
        (0, 1): "tile_canal",
        (1, 1): "tile_arch_bridge",
        (2, 1): "tile_canal",
        (3, 1): "tile_boat_dock",
        (0, 2): "tile_tea_pavilion",
        (1, 2): "tile_bamboo_yard",
        (2, 2): "tile_canal",
        (3, 2): "tile_canal",
        (0, 3): "tile_canal",
        (1, 3): "tile_boat_dock",
        (2, 3): "tile_arch_bridge",
        (3, 3): "tile_canal",
    }

    scaled_cache = {
        k: v.resize((sw, sh), Image.Resampling.LANCZOS) for k, v in tiles.items()
    }

    def paste_tile(canvas: Image.Image, tile_name: str, gx: int, gy: int, dy_offset: float = 0.0) -> None:
        spr = scaled_cache[tile_name]
        cx, cy = grid_to_anchor(gx, gy)
        px = int(round(cx - CANON_CX * scale))
        py = int(round(cy - CANON_BOT_Y * scale + dy_offset))
        canvas.alpha_composite(spr, (px, py))

    order = sorted([(gx, gy) for gx in range(4) for gy in range(4)], key=lambda p: (p[0] + p[1], p[1]))
    for gx, gy in order:
        name = layout_bg[(gx, gy)]
        if name:
            paste_tile(bg, name, gx, gy)

    # Subtle celadon builder placement highlight + soft hovering shadow on (2, 2)
    hi = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    hd = ImageDraw.Draw(hi)
    cx2, cy2 = grid_to_anchor(2, 2)
    pl_h = CANON_PLINTH_H * scale
    d_pts = [
        (cx2, cy2 - th - pl_h),
        (cx2 + tw * 0.5, cy2 - th * 0.5 - pl_h),
        (cx2, cy2 - pl_h),
        (cx2 - tw * 0.5, cy2 - th * 0.5 - pl_h),
    ]
    hd.polygon(d_pts, fill=(42, 157, 143, 38), outline=(42, 157, 143, 175), width=2)
    bg = Image.alpha_composite(bg, hi)

    bg.convert("RGB").save(ROOT / "cover.jpg", quality=93)

    # Build cover-fg.png (floating hero 3-tier pagoda hovering cleanly above (2,2) + petals)
    fg = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    paste_tile(fg, "tile_pagoda", 2, 2, dy_offset=-26.0)

    petal_rng = np.random.default_rng(77)
    for _ in range(28):
        px = float(petal_rng.uniform(190, W - 190))
        py = float(petal_rng.uniform(85, H - 110))
        length = float(petal_rng.uniform(5.5, 10.5))
        angle = float(petal_rng.uniform(0, math.tau))
        if petal_rng.random() > 0.35:
            col = (242, 198, 190, int(petal_rng.integers(145, 215)))
        else:
            col = (232, 214, 154, int(petal_rng.integers(140, 205)))
        draw_soft_petal(fg, px, py, length, angle, col)

    fg.save(ROOT / "cover-fg.png", optimize=True)
    print("[OK] cover.jpg & cover-fg.png generated (1280x800)")


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    tiles = build_tiles()
    build_cover_images(tiles)


if __name__ == "__main__":
    main()
