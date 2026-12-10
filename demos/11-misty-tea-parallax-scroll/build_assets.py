#!/usr/bin/env python3
"""
Build 6 aligned 1440x900 RGBA depth layers + cover.jpg (1280x800) + cover-fg.png (1280x800)
for Bravo Banana Cartridge #11 (11-misty-tea-parallax-scroll) from the two Banana 3 plates.
"""

from pathlib import Path
from collections import deque
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent
SRC_DIR = ROOT / "sources"
ASSETS_DIR = ROOT / "assets"

TARGET_W, TARGET_H = 1440, 900
COVER_W, COVER_H = 1280, 800
PAPER_RGB = np.array([239.0, 236.0, 228.0], dtype=np.float32)  # #EFECE4


def load_and_normalize_plate(path: Path) -> np.ndarray:
    """Center-crop 16:9 plate to 16:10, resize to 1440x900, and align paper whitepoint to #EFECE4."""
    im = Image.open(path).convert("RGB")
    w, h = im.size
    target_aspect = TARGET_W / TARGET_H  # 1.6
    crop_w = int(round(h * target_aspect))
    left = max(0, (w - crop_w) // 2)
    im = im.crop((left, 0, left + crop_w, h))
    im = im.resize((TARGET_W, TARGET_H), Image.Resampling.LANCZOS)

    arr = np.asarray(im, dtype=np.float32)
    paper_est = np.median(arr[:18, :, :], axis=(0, 1))
    gain = PAPER_RGB / np.maximum(paper_est, 1.0)
    lum = (0.299 * arr[..., 0] + 0.587 * arr[..., 1] + 0.114 * arr[..., 2]) / 255.0
    w_lum = np.clip((lum - 0.35) / 0.60, 0.0, 1.0)[..., None]
    balanced = arr * (1.0 + (gain - 1.0) * w_lum)
    return np.clip(balanced, 0.0, 255.0)


def smoothstep(edge0, edge1, x: np.ndarray) -> np.ndarray:
    denom = edge1 - edge0
    safe_denom = np.where(np.abs(denom) < 1e-6, 1e-6, denom)
    t = np.clip((x - edge0) / safe_denom, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def make_polygon_mask(points_norm, feather: float = 0.0) -> np.ndarray:
    """Rasterize normalized (x, y) polygon into a [0, 1] float mask of size (TARGET_H, TARGET_W)."""
    m = Image.new("L", (TARGET_W, TARGET_H), 0)
    draw = ImageDraw.Draw(m)
    pts = [(x * TARGET_W, y * TARGET_H) for (x, y) in points_norm]
    draw.polygon(pts, fill=255)
    if feather > 0:
        m = m.filter(ImageFilter.GaussianBlur(radius=feather))
    return np.asarray(m, dtype=np.float32) / 255.0


def paper_distance(arr: np.ndarray) -> np.ndarray:
    """Compute Euclidean RGB distance from #EFECE4 Xuan paper."""
    diff = arr - PAPER_RGB
    return np.sqrt(np.sum(diff * diff, axis=-1))


def decontaminate_edges(rgb: np.ndarray, alpha: np.ndarray) -> np.ndarray:
    """Remove #EFECE4 paper color fringe from semi-transparent alpha edges."""
    out = rgb.copy()
    a = np.clip(alpha, 0.0, 1.0)[..., None]
    edge = (a > 0.02) & (a < 0.96)
    safe_a = np.maximum(a, 0.14)
    unmixed = (rgb - (1.0 - a) * PAPER_RGB) / safe_a
    return np.where(edge, np.clip(unmixed, 0.0, 255.0), out)


def to_rgba_image(rgb: np.ndarray, alpha: np.ndarray) -> Image.Image:
    clean_rgb = decontaminate_edges(rgb, alpha)
    rgba = np.zeros((TARGET_H, TARGET_W, 4), dtype=np.uint8)
    rgba[..., :3] = np.clip(np.round(clean_rgb), 0, 255).astype(np.uint8)
    rgba[..., 3] = np.clip(np.round(alpha * 255.0), 0, 255).astype(np.uint8)
    return Image.fromarray(rgba, mode="RGBA")


def flood_sky_mask(arr: np.ndarray, seed_y_max: int = 8, dist_thresh: float = 20.0, min_luma: float = 205.0) -> np.ndarray:
    """
    Flood-fill from the top sky border through contiguous light paper pixels.
    Returns boolean mask where True = connected exterior sky/mist.
    """
    dist = paper_distance(arr)
    luma = 0.299 * arr[..., 0] + 0.587 * arr[..., 1] + 0.114 * arr[..., 2]
    is_sky_cand = (dist < dist_thresh) & (luma > min_luma)

    visited = np.zeros((TARGET_H, TARGET_W), dtype=bool)
    q = deque()
    for x in range(TARGET_W):
        for y in range(seed_y_max):
            if is_sky_cand[y, x] and not visited[y, x]:
                visited[y, x] = True
                q.append((y, x))

    while q:
        cy, cx = q.popleft()
        if cy > 0 and is_sky_cand[cy - 1, cx] and not visited[cy - 1, cx]:
            visited[cy - 1, cx] = True
            q.append((cy - 1, cx))
        if cy + 1 < TARGET_H and is_sky_cand[cy + 1, cx] and not visited[cy + 1, cx]:
            visited[cy + 1, cx] = True
            q.append((cy + 1, cx))
        if cx > 0 and is_sky_cand[cy, cx - 1] and not visited[cy, cx - 1]:
            visited[cy, cx - 1] = True
            q.append((cy, cx - 1))
        if cx + 1 < TARGET_W and is_sky_cand[cy, cx + 1] and not visited[cy, cx + 1]:
            visited[cy, cx + 1] = True
            q.append((cy, cx + 1))

    return visited


def build_layer_01_sky_sun(p1: np.ndarray) -> Image.Image:
    """
    Layer 01: Warm #EFECE4 Xuan paper sky + glowing morning sun & dawn haze from Plate 1.
    Completely clears any mountain peak tips below y=0.24 so parallax never ghosts peaks.
    """
    yy, xx = np.mgrid[0:TARGET_H, 0:TARGET_W].astype(np.float32)
    xn = xx / TARGET_W
    yn = yy / TARGET_H

    sun_cx, sun_cy = 0.315, 0.212
    r_sun = np.sqrt(((xn - sun_cx) * (TARGET_W / TARGET_H)) ** 2 + (yn - sun_cy) ** 2)

    # Smooth synthetic dawn aura + subtle Xuan paper texture
    dawn_glow = np.exp(-(r_sun ** 2) / (2.0 * 0.16 ** 2))
    warm_tint = np.array([250.0, 235.0, 204.0], dtype=np.float32)
    base_sky = PAPER_RGB[None, None, :] * (1.0 - 0.38 * dawn_glow[..., None]) + warm_tint[None, None, :] * (0.38 * dawn_glow[..., None])

    top_strip = p1[:40, :, :]
    tiled_noise = np.tile(
        top_strip - np.mean(top_strip, axis=(0, 1), keepdims=True),
        (TARGET_H // 40 + 1, 1, 1)
    )[:TARGET_H, :TARGET_W, :]
    base_sky = np.clip(base_sky + tiled_noise * 0.65, 0.0, 255.0)

    # Keep authentic sun disc & immediate bright golden haze above y=0.235 only
    sky_clear_mask = smoothstep(0.24, 0.14, yn)
    sun_disc_mask = smoothstep(0.09, 0.035, r_sun) * smoothstep(0.255, 0.225, yn)
    keep = np.clip(np.maximum(sky_clear_mask, sun_disc_mask), 0.0, 1.0)

    p1_luma = 0.299 * p1[..., 0] + 0.587 * p1[..., 1] + 0.114 * p1[..., 2]
    # Reject cooler/darker mountain pixels even near the sun
    warm_sky_only = smoothstep(208.0, 228.0, p1_luma) * smoothstep(-4.0, 10.0, p1[..., 0] - p1[..., 2])
    blend = keep * warm_sky_only
    rgb = p1 * blend[..., None] + base_sky * (1.0 - blend[..., None])
    alpha = np.ones((TARGET_H, TARGET_W), dtype=np.float32)
    return to_rgba_image(rgb, alpha)


def build_layer_02_far_peaks(p1: np.ndarray) -> Image.Image:
    """
    Layer 02: Distant azurite & malachite peaks emerging from the sea of clouds (Plate 1).
    Uses cool/dark ink & mineral pigment separation so warm sun glow never causes a halo ring.
    """
    yy, xx = np.mgrid[0:TARGET_H, 0:TARGET_W].astype(np.float32)
    xn = xx / TARGET_W
    yn = yy / TARGET_H

    # Smooth curved cloud-sea split line between far peaks (above) and waterfall ridge (below)
    split_x = np.array([0.00, 0.08, 0.18, 0.30, 0.40, 0.52, 0.66, 0.78, 0.90, 1.00])
    split_y = np.array([0.36, 0.38, 0.39, 0.43, 0.49, 0.53, 0.52, 0.45, 0.42, 0.40])
    y_curve = np.interp(xn, split_x, split_y)
    valley_fade = smoothstep(y_curve + 0.03, y_curve - 0.07, yn)

    # Exclude warm sun glow cleanly using blue-vs-red warmth & brightness
    # Warm sun haze has high luma (>215) and strong warm cast (R - B > 14); peaks have lower luma or cooler/mineral hue
    luma = 0.299 * p1[..., 0] + 0.587 * p1[..., 1] + 0.114 * p1[..., 2]
    warm_haze = smoothstep(12.0, 24.0, p1[..., 0] - p1[..., 2]) * smoothstep(205.0, 228.0, luma)

    # Flood-fill sky above peaks (with relaxed threshold for warm sky so sun clouds also flood as sky!)
    p1_cool = p1.copy()
    p1_cool = np.where(warm_haze[..., None] > 0.35, PAPER_RGB[None, None, :], p1_cool)
    sky_vis = flood_sky_mask(p1_cool, seed_y_max=10, dist_thresh=17.5, min_luma=200.0)
    sky_alpha = 1.0 - (
        np.asarray(Image.fromarray((sky_vis * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.6)), dtype=np.float32)
        / 255.0
    )

    dist = paper_distance(p1_cool)
    mist_key = smoothstep(8.0, 22.0, dist)
    interior_solid = np.clip(sky_alpha * 0.95 + mist_key * 0.45, 0.0, 1.0)
    alpha = sky_alpha * interior_solid * valley_fade * (1.0 - warm_haze * 0.95)

    return to_rgba_image(p1, alpha)


def build_layer_03_waterfall_ridge(p1: np.ndarray) -> Image.Image:
    """
    Layer 03: Steep ink & malachite cliff ridge with cascading silver waterfall (Plate 1).
    Uses a bottom-connected flood fill through cliff/tree strokes to eliminate floating sky islands
    without clipping any pine crowns.
    """
    yy, xx = np.mgrid[0:TARGET_H, 0:TARGET_W].astype(np.float32)
    xn = xx / TARGET_W
    yn = yy / TARGET_H

    # Gentle upper guard clearly above all Layer 03 tree crowns (no straight-line clipping)
    split_x = np.array([0.00, 0.12, 0.25, 0.38, 0.50, 0.62, 0.76, 0.90, 1.00])
    split_y = np.array([0.37, 0.40, 0.42, 0.48, 0.54, 0.59, 0.51, 0.43, 0.39])
    y_curve = np.interp(xn, split_x, split_y)

    dist = paper_distance(p1)
    luma = 0.299 * p1[..., 0] + 0.587 * p1[..., 1] + 0.114 * p1[..., 2]

    # Solid body mask: rock/ink/foliage strokes plus waterfall & interior mist below crest
    solid_cand = ((dist > 34.0) & (luma < 184.0)) | (yn > 0.72)
    solid_cand &= (yn >= y_curve - 0.005)

    # Dilate solid_cand slightly (3px) via MaxFilter so thin pine branches stay connected to the cliff
    cand_img = Image.fromarray((solid_cand.astype(np.uint8) * 255)).filter(ImageFilter.MaxFilter(3))
    cand = np.asarray(cand_img) > 128

    # BFS from bottom row to keep only cliff mass connected to the ground
    connected = np.zeros((TARGET_H, TARGET_W), dtype=bool)
    q = deque()
    for x in range(TARGET_W):
        if cand[TARGET_H - 1, x]:
            connected[TARGET_H - 1, x] = True
            q.append((TARGET_H - 1, x))
    while q:
        cy, cx = q.popleft()
        if cy > 0 and cand[cy - 1, cx] and not connected[cy - 1, cx]:
            connected[cy - 1, cx] = True
            q.append((cy - 1, cx))
        if cy + 1 < TARGET_H and cand[cy + 1, cx] and not connected[cy + 1, cx]:
            connected[cy + 1, cx] = True
            q.append((cy + 1, cx))
        if cx > 0 and cand[cy, cx - 1] and not connected[cy, cx - 1]:
            connected[cy, cx - 1] = True
            q.append((cy, cx - 1))
        if cx + 1 < TARGET_W and cand[cy, cx + 1] and not connected[cy, cx + 1]:
            connected[cy, cx + 1] = True
            q.append((cy, cx + 1))

    # Close tiny interior bright rock highlight holes without altering outer silhouette
    conn_img = Image.fromarray((connected.astype(np.uint8) * 255))
    conn_img = conn_img.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.MinFilter(7))
    conn_alpha = np.asarray(
        conn_img.filter(ImageFilter.GaussianBlur(1.4)),
        dtype=np.float32
    ) / 255.0

    # In the right mist valley (x > 0.55, y > 0.72), softly key pale paper so clouds stay luminous
    waterfall_zone = make_polygon_mask([
        (0.0, 0.35), (0.60, 0.52), (0.62, 1.0), (0.0, 1.0)
    ], feather=20.0)
    mist_soft = smoothstep(14.0, 32.0, dist)
    alpha = conn_alpha * np.maximum(waterfall_zone, np.where(yn > 0.72, mist_soft, 1.0))

    return to_rgba_image(p1, alpha)


def build_layer_04_tea_terraces(p2: np.ndarray) -> Image.Image:
    """
    Layer 04: Sweeping terraced tea hills & winding stone stair path (Plate 2, lower-left).
    """
    yy, xx = np.mgrid[0:TARGET_H, 0:TARGET_W].astype(np.float32)
    xn = xx / TARGET_W
    yn = yy / TARGET_H

    # Diagonal mist-following boundary avoids vertical cutoff strip
    terrace_region = make_polygon_mask([
        (-0.05, 0.43),
        (0.24, 0.42),
        (0.41, 0.55),
        (0.49, 0.73),
        (0.54, 1.05),
        (-0.05, 1.05),
    ], feather=24.0)

    dist = paper_distance(p2)
    luma = 0.299 * p2[..., 0] + 0.587 * p2[..., 1] + 0.114 * p2[..., 2]
    crest_signal = np.where(luma < 216.0, dist, dist * 0.35)

    top_y = np.full(TARGET_W, TARGET_H, dtype=np.float32)
    for x in range(int(TARGET_W * 0.56)):
        y_start = int(0.42 * TARGET_H)
        col = crest_signal[y_start:, x]
        hits = np.where(col > 30.0)[0]
        if len(hits) > 0:
            top_y[x] = y_start + hits[0]

    crest = smoothstep(top_y[None, :] - 7.0, top_y[None, :] + 10.0, yy)
    mist_key = smoothstep(14.0, 28.0, dist)

    # Diagonal mist dissolve along the right slope
    diag_fade = smoothstep(0.58, 0.36, xn - (yn - 0.5) * 0.18)
    alpha = terrace_region * crest * np.maximum(mist_key, 0.75 * smoothstep(0.56, 0.92, yn)) * diag_fade

    return to_rgba_image(p2, alpha)


def build_layer_05_tea_pavilion(p2: np.ndarray) -> Image.Image:
    """
    Layer 05: Cliffside wooden tea pavilion, glowing lantern, tea steam & mossy cliff (Plate 2).
    Preserves the full stone stairs and mossy cliff while letting Layer 06 pine sit cleanly in front.
    """
    yy, xx = np.mgrid[0:TARGET_H, 0:TARGET_W].astype(np.float32)
    xn = xx / TARGET_W
    yn = yy / TARGET_H

    # Full pavilion + stone steps + mossy cliff pedestal, excluding top-left & bottom-right pine needles
    pav_region = make_polygon_mask([
        (0.51, 0.18),
        (0.98, 0.18),
        (1.04, 0.36),
        (1.04, 0.58),
        (0.93, 0.59),
        (0.83, 0.65),
        (0.75, 0.75),
        (0.68, 0.85),
        (0.64, 1.04),
        (0.44, 1.04),
        (0.43, 0.55),
        (0.51, 0.40),
    ], feather=22.0)

    sky_vis = flood_sky_mask(p2, seed_y_max=12, dist_thresh=18.0, min_luma=205.0)
    sky_clear = 1.0 - (
        np.asarray(Image.fromarray((sky_vis * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5)), dtype=np.float32)
        / 255.0
    )

    dist = paper_distance(p2)
    pav_interior_vista = make_polygon_mask([
        (0.62, 0.39), (0.84, 0.39), (0.84, 0.55), (0.62, 0.55)
    ], feather=4.0)
    lantern_steam_protect = make_polygon_mask([
        (0.66, 0.41), (0.76, 0.41), (0.76, 0.54), (0.66, 0.54)
    ], feather=6.0)

    open_gap_alpha = smoothstep(10.0, 22.0, dist)
    interior_alpha = np.where(
        pav_interior_vista > 0.1,
        np.maximum(open_gap_alpha, lantern_steam_protect * 0.75),
        1.0
    )

    # Wide organic mist fade on the left side (x: 0.42..0.56) so no straight cut appears
    cliff_mist_fade = smoothstep(0.42, 0.55, xn)
    alpha = pav_region * sky_clear * interior_alpha * cliff_mist_fade

    # Key out faint sky smudges around roof & left floating mist
    outer_paper = smoothstep(12.0, 26.0, dist)
    alpha = np.where(yn < 0.56, alpha * np.maximum(outer_paper, 0.08 * sky_clear), alpha)

    return to_rgba_image(p2, alpha)


def build_layer_06_fore_pine(p2: np.ndarray) -> Image.Image:
    """
    Layer 06: Overhanging ancient gnarled pine branches (top-left + bottom-right) from Plate 2.
    Strictly excludes the pavilion's stone steps and left mossy cliff.
    """
    # Top-left overhanging pine polygon (tightened above mist smudge on left)
    tl_pine = make_polygon_mask([
        (-0.05, -0.05),
        (0.54, -0.05),
        (0.52, 0.32),
        (0.45, 0.40),
        (0.24, 0.37),
        (0.08, 0.39),
        (-0.05, 0.41),
    ], feather=8.0)

    # Bottom-right overhanging pine polygon (tightly around pine branches, no beige cliff triangle)
    br_pine = make_polygon_mask([
        (0.95, 0.61),
        (1.05, 0.61),
        (1.05, 1.05),
        (0.66, 1.05),
        (0.68, 0.88),
        (0.78, 0.79),
        (0.87, 0.68),
    ], feather=8.0)

    dist = paper_distance(p2)
    luma = 0.299 * p2[..., 0] + 0.587 * p2[..., 1] + 0.114 * p2[..., 2]
    chroma = np.max(p2, axis=-1) - np.min(p2, axis=-1)

    signal = np.maximum(dist, (236.0 - luma) * 1.15 + chroma * 0.42)
    matte_tl = smoothstep(20.0, 42.0, signal)

    # For bottom-right pine: isolate dark ink bark & malachite-green needles, dropping pale tan cliff rock behind
    green_needle = smoothstep(-2.0, 8.0, p2[..., 1] - p2[..., 0]) * smoothstep(205.0, 155.0, luma)
    dark_bark_ink = smoothstep(162.0, 118.0, luma)
    matte_br = np.clip(np.maximum(green_needle, dark_bark_ink) * smoothstep(22.0, 46.0, signal), 0.0, 1.0)

    alpha = np.clip(np.maximum(tl_pine * matte_tl, br_pine * matte_br), 0.0, 1.0)
    return to_rgba_image(p2, alpha)


def build_covers(layers_rgba):
    """Compose cover.jpg (1280x800 RGB without foreground pine) & cover-fg.png (1280x800 RGBA pine)."""
    base = Image.new("RGBA", (TARGET_W, TARGET_H), (239, 236, 228, 255))
    for lyr in layers_rgba[:5]:
        base = Image.alpha_composite(base, lyr)

    cover_rgb = base.convert("RGB").resize((COVER_W, COVER_H), Image.Resampling.LANCZOS)
    cover_rgb.save(ROOT / "cover.jpg", quality=92, optimize=True)

    cover_fg = layers_rgba[5].resize((COVER_W, COVER_H), Image.Resampling.LANCZOS)
    cover_fg.save(ROOT / "cover-fg.png", optimize=True)


def main():
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    p1 = load_and_normalize_plate(SRC_DIR / "plate1_landscape.jpg")
    p2 = load_and_normalize_plate(SRC_DIR / "plate2_pavilion.jpg")

    builders = [
        ("layer_01_sky_sun.png",         build_layer_01_sky_sun(p1)),
        ("layer_02_far_peaks.png",       build_layer_02_far_peaks(p1)),
        ("layer_03_waterfall_ridge.png", build_layer_03_waterfall_ridge(p1)),
        ("layer_04_tea_terraces.png",    build_layer_04_tea_terraces(p2)),
        ("layer_05_tea_pavilion.png",    build_layer_05_tea_pavilion(p2)),
        ("layer_06_fore_pine.png",       build_layer_06_fore_pine(p2)),
    ]

    layers_rgba = []
    for fname, im in builders:
        out_path = ASSETS_DIR / fname
        im.save(out_path, optimize=True)
        layers_rgba.append(im)
        print(f"Saved {out_path.name}: {im.size} {im.mode}")

    build_covers(layers_rgba)
    print("Saved cover.jpg (1280x800) and cover-fg.png (1280x800)")


if __name__ == "__main__":
    main()
