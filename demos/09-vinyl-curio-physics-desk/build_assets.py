#!/usr/bin/env python3
"""
Build script for Bravo Banana Cartridge #09: 午夜黑胶奇物桌 (Midnight Vinyl & Curio Desk).
Extracts crisp RGBA sprites from the two generated studio flat-lay plates,
synthesizes a rich dark walnut tabletop texture, and composites cover.jpg + cover-fg.png.
"""

from collections import deque
from pathlib import Path
import shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

DEMO_DIR = Path(__file__).resolve().parent
ASSETS_DIR = DEMO_DIR / "assets"
SRC_DIR = DEMO_DIR / "src_plates"

BRAIN_DIR = Path("/Users/danielpan/.gemini/antigravity/brain/a09ae551-1d5a-4c1f-a6ff-ca47069ce09a")
RAW_PLATE1 = BRAIN_DIR / "turntable_vinyl_asset_sheet_1796920791149.jpg"
RAW_PLATE2 = BRAIN_DIR / "studio_flatlay_2x2_assets_1796920963216.jpg"


def ensure_plates():
    SRC_DIR.mkdir(parents=True, exist_ok=True)
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    p1 = SRC_DIR / "plate1_turntable_vinyls.jpg"
    p2 = SRC_DIR / "plate2_soul_curios.jpg"
    if RAW_PLATE1.exists() and not p1.exists():
        shutil.copy2(RAW_PLATE1, p1)
    if RAW_PLATE2.exists() and not p2.exists():
        shutil.copy2(RAW_PLATE2, p2)
    return Image.open(p1).convert("RGB"), Image.open(p2).convert("RGB")


def flood_remove_bg(rgb_arr: np.ndarray, lum_thresh: float = 218.0, sat_thresh: float = 22.0,
                    feather_px: float = 1.2, remove_interior_holes: bool = False,
                    hole_min_lum: float = 225.0) -> Image.Image:
    """
    Flood-fill background starting from image edges using luminance + low-saturation criteria.
    Applies edge color decontamination against white and smooth alpha feathering.
    """
    h, w, _ = rgb_arr.shape
    r = rgb_arr[:, :, 0].astype(np.float32)
    g = rgb_arr[:, :, 1].astype(np.float32)
    b = rgb_arr[:, :, 2].astype(np.float32)
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    sat = np.maximum(np.maximum(r, g), b) - np.minimum(np.minimum(r, g), b)

    is_bg_cand = (lum >= lum_thresh) & (sat <= sat_thresh)
    visited = np.zeros((h, w), dtype=bool)
    q = deque()

    # Seed from all 4 borders
    for x in range(w):
        if is_bg_cand[0, x]:
            visited[0, x] = True
            q.append((0, x))
        if is_bg_cand[h - 1, x] and not visited[h - 1, x]:
            visited[h - 1, x] = True
            q.append((h - 1, x))
    for y in range(h):
        if is_bg_cand[y, 0] and not visited[y, 0]:
            visited[y, 0] = True
            q.append((y, 0))
        if is_bg_cand[y, w - 1] and not visited[y, w - 1]:
            visited[y, w - 1] = True
            q.append((y, w - 1))

    while q:
        cy, cx = q.popleft()
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            ny, nx = cy + dy, cx + dx
            if 0 <= ny < h and 0 <= nx < w and not visited[ny, nx] and is_bg_cand[ny, nx]:
                visited[ny, nx] = True
                q.append((ny, nx))

    if remove_interior_holes:
        # Remove bright neutral interior holes in top suspension ring (compass)
        hole_cand = (~visited) & (lum >= hole_min_lum) & (sat <= sat_thresh + 2.0)
        visited[: int(h * 0.28), :] |= hole_cand[: int(h * 0.28), :]

    alpha = (~visited).astype(np.float32) * 255.0

    # Smooth boundary alpha and decontaminate white/light-grey fringe
    alpha_img = Image.fromarray(alpha.astype(np.uint8), mode="L")
    if feather_px > 0:
        # Inward choke by 1px to strip light fringe before smooth anti-aliasing
        eroded = alpha_img.filter(ImageFilter.MinFilter(3))
        alpha_blend = Image.blend(eroded, alpha_img, 0.28)
        alpha_img = alpha_blend.filter(ImageFilter.GaussianBlur(radius=feather_px * 0.55))

    a_arr = np.array(alpha_img, dtype=np.float32) / 255.0
    # Decontaminate edge pixels mixed with light neutral background
    edge_mask = (a_arr > 0.02) & (a_arr < 0.96)
    out_rgb = rgb_arr.astype(np.float32).copy()
    for c in range(3):
        ch = out_rgb[:, :, c]
        unmixed = np.where(edge_mask, (ch - (1.0 - a_arr) * 225.0) / np.maximum(a_arr, 0.35), ch)
        out_rgb[:, :, c] = np.clip(unmixed, 0, 255)

    out_rgba = np.dstack([out_rgb.astype(np.uint8), (a_arr * 255.0).astype(np.uint8)])
    return Image.fromarray(out_rgba, mode="RGBA")


def crop_tight_rgba(img: Image.Image, pad: int = 8) -> Image.Image:
    arr = np.array(img)
    ys, xs = np.where(arr[:, :, 3] > 12)
    if len(xs) == 0:
        return img
    x0 = max(0, int(xs.min()) - pad)
    y0 = max(0, int(ys.min()) - pad)
    x1 = min(img.width, int(xs.max()) + pad + 1)
    y1 = min(img.height, int(ys.max()) + pad + 1)
    return img.crop((x0, y0, x1, y1))


def extract_turntable_base(plate1: Image.Image) -> tuple[Image.Image, dict]:
    """Extract the rectangular walnut turntable deck cleanly with rounded anti-aliased corners."""
    # Top-left region of plate1
    quad = plate1.crop((0, 0, 610, 510))
    arr = np.array(quad)
    lum = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]
    # Plinth is clearly non-white (lum < 225)
    mask = lum < 225
    ys, xs = np.where(mask)
    # Trim 2px inward to completely remove any white anti-aliasing halo from the rectangle border
    x0 = int(xs.min()) + 2
    y0 = int(ys.min()) + 2
    x1 = int(xs.max()) - 1
    y1 = int(ys.max()) - 1

    cropped = quad.crop((x0, y0, x1, y1)).convert("RGBA")
    w, h = cropped.size

    # Create high-res anti-aliased rounded rectangle alpha mask (4x supersampled)
    scale = 4
    m = Image.new("L", (w * scale, h * scale), 0)
    d = ImageDraw.Draw(m)
    d.rounded_rectangle([2, 2, w * scale - 3, h * scale - 3], radius=6 * scale, fill=255)
    m = m.resize((w, h), Image.Resampling.LANCZOS)
    cropped.putalpha(m)

    # Measure spindle center inside the cropped plinth by finding bright silver spindle circle near platter center
    c_arr = np.array(cropped)
    # Approximate platter region: left ~70% of plinth width, center Y
    px0, px1 = int(w * 0.22), int(w * 0.56)
    py0, py1 = int(h * 0.35), int(h * 0.65)
    sub = c_arr[py0:py1, px0:px1]
    s_lum = 0.299 * sub[:, :, 0] + 0.587 * sub[:, :, 1] + 0.114 * sub[:, :, 2]
    s_sat = np.maximum(np.maximum(sub[:, :, 0], sub[:, :, 1]), sub[:, :, 2]) - np.minimum(np.minimum(sub[:, :, 0], sub[:, :, 1]), sub[:, :, 2])
    # Spindle cap is bright metallic grey (lum > 140, sat < 25) inside dark black mat
    spindle_mask = (s_lum > 135) & (s_sat < 26)
    sy, sx = np.where(spindle_mask)
    if len(sx) > 10:
        cx = px0 + float(np.median(sx))
        cy = py0 + float(np.median(sy))
    else:
        cx = w * 0.395
        cy = h * 0.50

    # Measure outer brass platter radius by scanning horizontally rightwards from spindle center
    # (looking for transition from brass platter to dark walnut around 40-50% of width)
    platter_nx = cx / w
    platter_ny = cy / h

    meta = {
        "size": (w, h),
        "spindle_norm": (round(platter_nx, 4), round(platter_ny, 4)),
    }
    return cropped, meta


def extract_tonearm(plate1: Image.Image) -> Image.Image:
    """Extract the isolated brushed-brass tonearm from top-right of plate1."""
    quad = plate1.crop((610, 0, plate1.width, 520))
    rgba = flood_remove_bg(np.array(quad), lum_thresh=232.0, sat_thresh=26.0, feather_px=1.0)
    return crop_tight_rgba(rgba, pad=6)


def extract_vinyl(plate: Image.Image, box: tuple[int, int, int, int], out_size: int = 480) -> Image.Image:
    """
    Extract a circular vinyl LP record with sub-pixel circle fitting so rotation has zero wobble,
    and punch a crisp centered spindle hole.
    """
    quad = plate.crop(box)
    arr = np.array(quad)
    lum = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]

    # Binary mask of disc silhouette
    disc_mask = lum < 175
    ys, xs = np.where(disc_mask)
    cx0 = 0.5 * (xs.min() + xs.max())
    cy0 = 0.5 * (ys.min() + ys.max())

    # Sub-pixel radial edge scan across 360 angles to refine center & radius
    angles = np.linspace(0, 2 * np.pi, 360, endpoint=False)
    r_max_search = min(quad.width, quad.height) * 0.49
    radii = []
    qh, qw = lum.shape
    for ang in angles:
        ca, sa = np.cos(ang), np.sin(ang)
        # Walk inward from outer edge to find first dark vinyl pixel
        r_hit = None
        for r in np.arange(r_max_search, 60.0, -0.5):
            px = int(round(cx0 + r * ca))
            py = int(round(cy0 + r * sa))
            if 0 <= px < qw and 0 <= py < qh and lum[py, px] < 165:
                r_hit = r
                break
        if r_hit is not None:
            radii.append((ang, r_hit))

    # Fit circle offset: r(theta) ≈ R + dx*cos(theta) + dy*sin(theta)
    angs = np.array([p[0] for p in radii])
    rs = np.array([p[1] for p in radii])
    # Use robust median filtering against outliers
    med_r = np.median(rs)
    keep = np.abs(rs - med_r) < 6.0
    A = np.column_stack([np.ones(keep.sum()), np.cos(angs[keep]), np.sin(angs[keep])])
    coeffs, _, _, _ = np.linalg.lstsq(A, rs[keep], rcond=None)
    R_fit, dx, dy = coeffs
    cx = cx0 + dx
    cy = cy0 + dy

    # Trim 1.6px inward to completely avoid white perimeter fringe
    R_clean = R_fit - 1.6

    # Sample centered square patch using affine / crop + resample to out_size x out_size
    half = R_clean + 4.0
    # Use PIL transform AFFINE so sub-pixel (cx, cy) maps to exact (out_size/2, out_size/2)
    scale = (out_size * 0.5 - 6.0) / R_clean
    inv_scale = 1.0 / scale
    # Pixel (u, v) in output maps to (cx + (u - out_size/2)*inv_scale, cy + (v - out_size/2)*inv_scale)
    tx = cx - (out_size * 0.5) * inv_scale
    ty = cy - (out_size * 0.5) * inv_scale
    centered = quad.transform(
        (out_size, out_size),
        Image.Transform.AFFINE,
        (inv_scale, 0.0, tx, 0.0, inv_scale, ty),
        resample=Image.Resampling.BICUBIC,
    ).convert("RGBA")

    # Anti-aliased circular outer mask + crisp centered spindle hole
    yy, xx = np.mgrid[0:out_size, 0:out_size]
    dist = np.sqrt((xx - (out_size - 1) * 0.5) ** 2 + (yy - (out_size - 1) * 0.5) ** 2)
    outer_r = out_size * 0.5 - 6.0
    hole_r = out_size * 0.0155  # realistic 7mm / 300mm ≈ 2.3% radius, ~7.4px on 480px

    outer_alpha = np.clip((outer_r + 0.75 - dist) / 1.5, 0.0, 1.0)
    hole_alpha = np.clip((dist - (hole_r - 0.75)) / 1.5, 0.0, 1.0)
    alpha = (outer_alpha * hole_alpha * 255.0).astype(np.uint8)

    c_arr = np.array(centered)
    c_arr[:, :, 3] = alpha
    return Image.fromarray(c_arr, mode="RGBA")


def fit_circle_from_angles(lum: np.ndarray, cx0: float, cy0: float, angles_deg: np.ndarray,
                           lum_edge: float = 165.0) -> tuple[float, float, float]:
    """Fit exact circle center & radius using radial edge scans on clean shadow-free arcs."""
    qh, qw = lum.shape
    r_max = min(qw, qh) * 0.48
    pts_x, pts_y = [], []
    for deg in angles_deg:
        ang = np.deg2rad(deg)
        ca, sa = np.cos(ang), np.sin(ang)
        for r in np.arange(r_max, 40.0, -0.5):
            px = int(round(cx0 + r * ca))
            py = int(round(cy0 + r * sa))
            if 0 <= px < qw and 0 <= py < qh and lum[py, px] < lum_edge:
                pts_x.append(cx0 + r * ca)
                pts_y.append(cy0 + r * sa)
                break
    px_arr = np.array(pts_x)
    py_arr = np.array(pts_y)
    # Algebraic circle fit: x^2 + y^2 + A*x + B*y + C = 0
    M = np.column_stack([px_arr, py_arr, np.ones_like(px_arr)])
    rhs = -(px_arr ** 2 + py_arr ** 2)
    sol, _, _, _ = np.linalg.lstsq(M, rhs, rcond=None)
    cx = -0.5 * sol[0]
    cy = -0.5 * sol[1]
    R = float(np.sqrt(max(1.0, cx ** 2 + cy ** 2 - sol[2])))
    return float(cx), float(cy), R


def extract_curio_compass(plate2: Image.Image) -> Image.Image:
    """Extract brass pocket compass using exact circle fit on body + shadow-free crown/ring mask."""
    quad = plate2.crop((512, 0, 1024, 520))
    arr = np.array(quad)
    r, g, b = arr[:, :, 0].astype(np.float32), arr[:, :, 1].astype(np.float32), arr[:, :, 2].astype(np.float32)
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    sat = np.maximum(np.maximum(r, g), b) - np.minimum(np.minimum(r, g), b)

    # Rough body center below crown (lower 70% of quadrant)
    body_mask = (lum < 150) & (np.arange(quad.height)[:, None] > 140)
    ys, xs = np.where(body_mask)
    cx0, cy0 = 0.5 * (xs.min() + xs.max()), 0.5 * (ys.min() + ys.max())

    # Fit exact circle from left/top-left/bottom-left arcs (115°..245° in image coords where +x right, +y down)
    cx, cy, R = fit_circle_from_angles(lum, cx0, cy0, np.linspace(115, 250, 120), lum_edge=165.0)
    R_clean = R - 1.2

    # Base flood-fill mask for crown/ring area (strictly rejecting neutral shadow: lum>142 & sat<22)
    rgba_flood = flood_remove_bg(arr, lum_thresh=148.0, sat_thresh=22.0, feather_px=1.0,
                                 remove_interior_holes=True, hole_min_lum=175.0)
    f_arr = np.array(rgba_flood)

    yy, xx = np.mgrid[0:quad.height, 0:quad.width]
    dist = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    circle_alpha = np.clip((R_clean + 0.75 - dist) / 1.5, 0.0, 1.0) * 255.0

    # Below crown neck (y > cy - R_clean * 0.88), enforce exact circle mask so zero bottom-right shadow remains
    use_circle = yy > (cy - R_clean * 0.88)
    final_alpha = np.where(use_circle, np.minimum(f_arr[:, :, 3].astype(np.float32), circle_alpha), f_arr[:, :, 3].astype(np.float32))
    # Also keep exact circle inside body even if brass highlight was bright
    final_alpha = np.where(dist < R_clean - 3.0, 255.0, final_alpha)

    out = arr.copy()
    out_rgba = np.dstack([out, np.clip(final_alpha, 0, 255).astype(np.uint8)])
    return crop_tight_rgba(Image.fromarray(out_rgba, mode="RGBA"), pad=6)


def extract_curio_cassette(plate2: Image.Image) -> Image.Image:
    """Extract smoked-amber cassette tape cleanly using shadow-free edge detection + AA rounded rect."""
    quad = plate2.crop((0, 520, 512, 1024))
    arr = np.array(quad)
    lum = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]

    # Top and left edges have zero shadow
    dark = lum < 175
    ys, xs = np.where(dark)
    x0 = int(np.percentile(xs, 0.3)) + 2
    y0 = int(np.percentile(ys, 0.3)) + 2
    # Right edge measured on upper 45% (no shadow)
    upper_ys, upper_xs = np.where(dark & (np.arange(quad.height)[:, None] < y0 + 130))
    x1 = int(upper_xs.max()) - 1
    # Bottom edge measured on left 40% (no shadow)
    left_ys, left_xs = np.where(dark & (np.arange(quad.width)[None, :] < x0 + 140))
    y1 = int(left_ys.max()) - 2

    cropped = quad.crop((x0, y0, x1, y1)).convert("RGBA")
    w, h = cropped.size
    scale = 4
    m = Image.new("L", (w * scale, h * scale), 0)
    d = ImageDraw.Draw(m)
    d.rounded_rectangle([1, 1, w * scale - 2, h * scale - 2], radius=8 * scale, fill=255)
    m = m.resize((w, h), Image.Resampling.LANCZOS)
    cropped.putalpha(m)
    return cropped


def extract_curio_coffee(plate2: Image.Image) -> Image.Image:
    """Extract espresso cup + walnut coaster using exact circle fit on coaster + tight handle cutout."""
    quad = plate2.crop((512, 520, 1024, 1024))
    arr = np.array(quad)
    r, g, b = arr[:, :, 0].astype(np.float32), arr[:, :, 1].astype(np.float32), arr[:, :, 2].astype(np.float32)
    lum = 0.299 * r + 0.587 * g + 0.114 * b

    # Estimate coaster center from dark walnut pixels (excluding handle sticking far right)
    walnut = (lum < 150) & ((r - b) > 12)
    ys, xs = np.where(walnut)
    cx0, cy0 = 0.5 * (xs.min() + xs.max()), 0.5 * (ys.min() + ys.max())

    # Fit exact coaster circle from shadow-free left & top arcs (105°..285°)
    cx, cy, R = fit_circle_from_angles(lum, cx0, cy0, np.linspace(105, 285, 140), lum_edge=165.0)
    R_clean = R - 1.2

    yy, xx = np.mgrid[0:quad.height, 0:quad.width]
    dist = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    coaster_alpha = np.clip((R_clean + 0.75 - dist) / 1.5, 0.0, 1.0) * 255.0

    # Cup handle protrudes right around cy (|y - cy| < R*0.24, x > cx + R*0.82)
    handle_zone = (np.abs(yy - cy) < R_clean * 0.24) & (xx > cx + R_clean * 0.80)
    rgba_flood = flood_remove_bg(arr, lum_thresh=150.0, sat_thresh=20.0, feather_px=1.0)
    h_alpha = np.where(handle_zone, np.array(rgba_flood)[:, :, 3].astype(np.float32), 0.0)

    final_alpha = np.maximum(coaster_alpha, h_alpha)
    out_rgba = np.dstack([arr, np.clip(final_alpha, 0, 255).astype(np.uint8)])
    return crop_tight_rgba(Image.fromarray(out_rgba, mode="RGBA"), pad=6)


def generate_walnut_desk_bg(width: int = 1280, height: int = 800) -> Image.Image:
    """Synthesize a rich midnight American dark walnut desk surface with subtle warm overhead glow."""
    rng = np.random.default_rng(42)
    yy, xx = np.mgrid[0:height, 0:width].astype(np.float32)

    # Multi-frequency horizontal wood grain warped by gentle vertical sine waves
    warp = (
        18.0 * np.sin(xx * 0.0032 + 0.5)
        + 9.0 * np.sin(xx * 0.0085 + yy * 0.004)
        + 4.0 * np.cos(xx * 0.019 - yy * 0.007)
    )
    y_w = yy + warp

    grain1 = np.sin(y_w * 0.14) * 0.5 + 0.5
    grain2 = np.sin(y_w * 0.42 + np.sin(xx * 0.011) * 3.0) * 0.5 + 0.5
    grain3 = np.sin(y_w * 1.15 + xx * 0.004) * 0.5 + 0.5

    # Fine pores (horizontal streaks)
    fine = rng.normal(0.0, 1.0, (height, width // 4 + 1)).astype(np.float32)
    fine_img = Image.fromarray(((fine * 0.25 + 0.5).clip(0, 1) * 255).astype(np.uint8), mode="L")
    fine_stretched = np.array(fine_img.resize((width, height), Image.Resampling.BILINEAR), dtype=np.float32) / 255.0

    # Plank divisions (3 subtle horizontal walnut planks)
    plank_h = height / 3.0
    plank_idx = np.floor(yy / plank_h)
    plank_tone = np.where(plank_idx == 1, 1.06, np.where(plank_idx == 2, 0.94, 1.0))
    seam = np.exp(-((np.abs(yy - plank_h) < 1.5) | (np.abs(yy - 2 * plank_h) < 1.5)).astype(np.float32) * 0.0)
    seam_line = np.minimum(np.abs(yy - plank_h), np.abs(yy - 2 * plank_h))
    seam_mask = np.clip(seam_line / 2.2, 0.35, 1.0)

    # Combine wood tone
    wood = (0.48 * grain1 + 0.28 * grain2 + 0.12 * grain3 + 0.12 * fine_stretched) * plank_tone * seam_mask

    # Dark midnight walnut palette: shadow #0D0B0A -> warm umber #2D1C12 -> rich highlight #422A1B
    r = 16.0 + wood * 38.0
    g = 11.0 + wood * 23.0
    b = 9.0 + wood * 15.0

    # Subtle warm overhead listening lamp glow centered slightly left/above
    nx = (xx - width * 0.44) / (width * 0.58)
    ny = (yy - height * 0.46) / (height * 0.62)
    rad2 = nx * nx + ny * ny
    lamp = np.exp(-rad2 * 1.45) * 0.65 + 0.22
    vignette = np.clip(1.08 - 0.58 * rad2, 0.24, 1.05)

    r = np.clip(r * lamp * vignette + np.exp(-rad2 * 2.4) * 16.0, 7, 255)
    g = np.clip(g * lamp * vignette + np.exp(-rad2 * 2.4) * 9.0, 6, 255)
    b = np.clip(b * lamp * vignette + np.exp(-rad2 * 2.4) * 4.0, 5, 255)

    rgb = np.dstack([r, g, b]).astype(np.uint8)
    return Image.fromarray(rgb, mode="RGB")


def paste_with_shadow(canvas: Image.Image, sprite: Image.Image, center_xy: tuple[int, int],
                      scale: float = 1.0, angle_deg: float = 0.0,
                      shadow_offset: tuple[int, int] = (10, 14), shadow_blur: int = 16,
                      shadow_alpha: float = 0.58) -> Image.Image:
    w = max(1, int(round(sprite.width * scale)))
    h = max(1, int(round(sprite.height * scale)))
    scaled = sprite.resize((w, h), Image.Resampling.LANCZOS)
    if abs(angle_deg) > 0.01:
        rotated = scaled.rotate(-angle_deg, resample=Image.Resampling.BICUBIC, expand=True)
    else:
        rotated = scaled

    cx, cy = center_xy
    px = int(round(cx - rotated.width * 0.5))
    py = int(round(cy - rotated.height * 0.5))

    # Build soft shadow from alpha channel
    pad = shadow_blur * 2
    s_layer = Image.new("RGBA", (rotated.width + pad * 2, rotated.height + pad * 2), (0, 0, 0, 0))
    alpha_mask = rotated.getchannel("A")
    black_sil = Image.new("RGBA", rotated.size, (5, 3, 2, int(255 * shadow_alpha)))
    s_layer.paste(black_sil, (pad, pad), alpha_mask)
    s_layer = s_layer.filter(ImageFilter.GaussianBlur(radius=shadow_blur))

    canvas.alpha_composite(s_layer, (px + shadow_offset[0] - pad, py + shadow_offset[1] - pad))
    canvas.alpha_composite(rotated, (px, py))
    return canvas


def build_covers(walnut_bg: Image.Image, sprites: dict, tt_meta: dict):
    """Build 1280x800 cover.jpg and 1280x800 transparent foreground cover-fg.png."""
    W, H = 1280, 800
    base = walnut_bg.convert("RGBA")

    # 1. Turntable placed on left-center of cover.jpg
    tt = sprites["turntable_base"]
    tt_scale = 0.96
    tt_cx, tt_cy = 430, 415
    paste_with_shadow(base, tt, (tt_cx, tt_cy), scale=tt_scale, angle_deg=0.0,
                      shadow_offset=(14, 22), shadow_blur=22, shadow_alpha=0.68)

    # Spindle position in cover coordinates
    tt_w = tt.width * tt_scale
    tt_h = tt.height * tt_scale
    snx, sny = tt_meta["spindle_norm"]
    spindle_x = int(round(tt_cx - tt_w * 0.5 + tt_w * snx))
    spindle_y = int(round(tt_cy - tt_h * 0.5 + tt_h * sny))

    # Seat Banana Jazz vinyl centered on the spindle
    v_jazz = sprites["vinyl_banana_jazz"]
    paste_with_shadow(base, v_jazz, (spindle_x, spindle_y), scale=0.635, angle_deg=-18.0,
                      shadow_offset=(2, 4), shadow_blur=5, shadow_alpha=0.42)

    # Mount brass tonearm on right side of turntable plinth, pivoted onto the record groove
    arm = sprites["brass_tonearm"]
    arm_scaled = arm.resize((int(round(arm.width * 0.72)), int(round(arm.height * 0.72))), Image.Resampling.LANCZOS)
    # Gimbal pivot center in brass_tonearm.png is ~27.3% down from top
    pivot_in_arm = (arm_scaled.width * 0.50, arm_scaled.height * 0.273)
    # Mount point on plinth right-top corner
    mount_x = int(round(tt_cx - tt_w * 0.5 + tt_w * 0.835))
    mount_y = int(round(tt_cy - tt_h * 0.5 + tt_h * 0.285))

    # Rotate tonearm around its gimbal pivot onto the vinyl groove (+20 deg inward)
    rot_deg = 20.0
    # Pad around pivot so rotating around center keeps pivot aligned
    big = int(max(arm_scaled.width, arm_scaled.height) * 2.2)
    arm_canvas = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    arm_canvas.paste(arm_scaled, (int(big * 0.5 - pivot_in_arm[0]), int(big * 0.5 - pivot_in_arm[1])))
    arm_rot = arm_canvas.rotate(-rot_deg, resample=Image.Resampling.BICUBIC)
    paste_with_shadow(base, arm_rot, (mount_x, mount_y), scale=1.0, angle_deg=0.0,
                      shadow_offset=(6, 10), shadow_blur=9, shadow_alpha=0.55)

    # Curio Coffee & Curio Cassette on upper/bottom right of desk
    paste_with_shadow(base, sprites["curio_coffee"], (1065, 195), scale=0.45, angle_deg=-12.0,
                      shadow_offset=(10, 14), shadow_blur=14, shadow_alpha=0.60)
    paste_with_shadow(base, sprites["curio_cassette"], (785, 655), scale=0.52, angle_deg=11.0,
                      shadow_offset=(8, 12), shadow_blur=12, shadow_alpha=0.58)

    # Warm corner vignette polish
    cover_rgb = base.convert("RGB")
    cover_rgb.save(DEMO_DIR / "cover.jpg", quality=93, optimize=True)

    # 2. Foreground parallax layer: cover-fg.png (1280x800 RGBA cutout)
    fg = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    paste_with_shadow(fg, sprites["vinyl_cyber_synth"], (975, 455), scale=0.73, angle_deg=14.0,
                      shadow_offset=(12, 18), shadow_blur=18, shadow_alpha=0.52)
    paste_with_shadow(fg, sprites["vinyl_crimson_soul"], (195, 655), scale=0.68, angle_deg=-24.0,
                      shadow_offset=(10, 16), shadow_blur=16, shadow_alpha=0.50)
    paste_with_shadow(fg, sprites["curio_compass"], (810, 165), scale=0.38, angle_deg=-16.0,
                      shadow_offset=(8, 12), shadow_blur=12, shadow_alpha=0.55)
    fg.save(DEMO_DIR / "cover-fg.png", optimize=True)


def main():
    plate1, plate2 = ensure_plates()
    print(f"Loaded Plate 1: {plate1.size}, Plate 2: {plate2.size}")

    turntable_base, tt_meta = extract_turntable_base(plate1)
    turntable_base.save(ASSETS_DIR / "turntable_base.png", optimize=True)
    print(f"Saved turntable_base.png: {turntable_base.size}, meta={tt_meta}")

    brass_tonearm = extract_tonearm(plate1)
    brass_tonearm.save(ASSETS_DIR / "brass_tonearm.png", optimize=True)
    print(f"Saved brass_tonearm.png: {brass_tonearm.size}")

    vinyl_banana_jazz = extract_vinyl(plate1, (0, 500, 512, 1024), out_size=480)
    vinyl_banana_jazz.save(ASSETS_DIR / "vinyl_banana_jazz.png", optimize=True)
    print(f"Saved vinyl_banana_jazz.png: {vinyl_banana_jazz.size}")

    vinyl_cyber_synth = extract_vinyl(plate1, (512, 500, 1024, 1024), out_size=480)
    vinyl_cyber_synth.save(ASSETS_DIR / "vinyl_cyber_synth.png", optimize=True)
    print(f"Saved vinyl_cyber_synth.png: {vinyl_cyber_synth.size}")

    vinyl_crimson_soul = extract_vinyl(plate2, (0, 0, 512, 512), out_size=480)
    vinyl_crimson_soul.save(ASSETS_DIR / "vinyl_crimson_soul.png", optimize=True)
    print(f"Saved vinyl_crimson_soul.png: {vinyl_crimson_soul.size}")

    curio_compass = extract_curio_compass(plate2)
    curio_compass.save(ASSETS_DIR / "curio_compass.png", optimize=True)
    print(f"Saved curio_compass.png: {curio_compass.size}")

    curio_cassette = extract_curio_cassette(plate2)
    curio_cassette.save(ASSETS_DIR / "curio_cassette.png", optimize=True)
    print(f"Saved curio_cassette.png: {curio_cassette.size}")

    curio_coffee = extract_curio_coffee(plate2)
    curio_coffee.save(ASSETS_DIR / "curio_coffee.png", optimize=True)
    print(f"Saved curio_coffee.png: {curio_coffee.size}")

    walnut_bg = generate_walnut_desk_bg(1280, 800)
    walnut_bg.save(ASSETS_DIR / "walnut_desk_bg.jpg", quality=92, optimize=True)
    print(f"Saved walnut_desk_bg.jpg: {walnut_bg.size}")

    sprites = {
        "turntable_base": turntable_base,
        "brass_tonearm": brass_tonearm,
        "vinyl_banana_jazz": vinyl_banana_jazz,
        "vinyl_cyber_synth": vinyl_cyber_synth,
        "vinyl_crimson_soul": vinyl_crimson_soul,
        "curio_compass": curio_compass,
        "curio_cassette": curio_cassette,
        "curio_coffee": curio_coffee,
    }
    build_covers(walnut_bg, sprites, tt_meta)
    print("Saved cover.jpg (1280x800) and cover-fg.png (1280x800)")


if __name__ == "__main__":
    main()
