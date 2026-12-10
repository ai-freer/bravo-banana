#!/usr/bin/env python3
"""
Asset generator for Bravo Banana Cartridge #14:
14-four-seasons-window-slider (山窗四时令)

Produces 4 strictly pixel-locked (0px drift) seasonal/time-of-day plates (1440x900),
a multi-channel physical mask (surface_snow_glow_mask.png: R=top-surface snow,
G=pavilion warm interior glow, B=lake reflection / rain sheen), and a 4-slice
1280x800 cover.jpg from the single base 16:9 photograph.
"""

from __future__ import annotations

import argparse
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

DEFAULT_SOURCE = Path(
    "/Users/danielpan/.gemini/antigravity/brain/8634f9af-0c20-4c74-9b57-e3292ad2fc13/source_window_1796921661525.jpg"
)
OUT_DIR = Path(__file__).resolve().parent
ASSETS_DIR = OUT_DIR / "assets"

TARGET_W, TARGET_H = 1440, 900
COVER_W, COVER_H = 1280, 800


def blur_mask(arr: np.ndarray, radius: float) -> np.ndarray:
    """Apply Gaussian blur to a [0,1] float32 2D mask using PIL."""
    img = Image.fromarray(np.clip(arr * 255.0, 0, 255).astype(np.uint8), mode="L")
    img = img.filter(ImageFilter.GaussianBlur(radius=radius))
    return np.asarray(img, dtype=np.float32) / 255.0


def smoothstep(edge0: float, edge1: float, x: np.ndarray | float) -> np.ndarray | float:
    t = np.clip((x - edge0) / (edge1 - edge0 + 1e-8), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def ellipse_mask(
    yy: np.ndarray, xx: np.ndarray, cy: float, cx: float, ry: float, rx: float
) -> np.ndarray:
    d = np.sqrt(((yy - cy) / ry) ** 2 + ((xx - cx) / rx) ** 2)
    return np.clip(1.0 - smoothstep(0.25, 1.0, d), 0.0, 1.0)


def load_locked_base(src_path: Path) -> np.ndarray:
    """Center-crop 16:9 source to exact 16:10 and Lanczos resize to 1440x900."""
    im = Image.open(src_path).convert("RGB")
    w, h = im.size
    crop_w = int(round(h * (TARGET_W / TARGET_H)))
    x0 = (w - crop_w) // 2
    cropped = im.crop((x0, 0, x0 + crop_w, h))
    resized = cropped.resize((TARGET_W, TARGET_H), Image.Resampling.LANCZOS)
    return np.asarray(resized, dtype=np.float32) / 255.0


def build_semantic_masks(base: np.ndarray) -> dict[str, np.ndarray]:
    h, w, _ = base.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    yn = yy / h
    xn = xx / w

    r, g, b = base[:, :, 0], base[:, :, 1], base[:, :, 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    maxc = np.maximum(np.maximum(r, g), b)
    minc = np.minimum(np.minimum(r, g), b)
    sat = (maxc - minc) / (maxc + 1e-5)

    # Sharp local detail for separating smooth sky from blossoms/twigs
    lum_blur_fine = blur_mask(lum, 0.6)
    local_detail = blur_mask(np.abs(lum - lum_blur_fine), 0.6)
    lum_blur_med = blur_mask(lum, 2.8)
    blossom_texture = blur_mask(np.abs(lum - lum_blur_med), 2.0)

    # 1. Window outer frame & carved lattice mask (solid outer casing + dark lattice bars)
    outer_border = (
        (xn < 0.034) | (xn > 0.966) | (yn < 0.068) | (yn > 0.926)
    ).astype(np.float32)
    lattice_zone = (
        (xn < 0.155) | (xn > 0.845) | (yn < 0.196) | (yn > 0.804)
    ).astype(np.float32)
    dark_wood = smoothstep(0.32, 0.14, lum) * (1.0 - smoothstep(0.24, 0.48, sat))
    frame_mask = np.clip(np.maximum(outer_border, lattice_zone * dark_wood), 0.0, 1.0)
    frame_mask = blur_mask(frame_mask, 0.8)
    open_view = 1.0 - frame_mask

    # 2. Sky mask: pixel-exact bright sky (excludes dark roof & twigs naturally without any box!)
    sky_region = smoothstep(0.56, 0.40, yn) * smoothstep(0.08, 0.11, yn)
    sky_lum = smoothstep(0.56, 0.68, lum)
    sky_smooth = 1.0 - smoothstep(0.055, 0.140, local_detail)
    # Exclude pavilion roof & terrace strictly via dark-neutral / warm-timber tone (lum < 0.60 already handles roof)
    pavilion_roof_box = (
        smoothstep(0.52, 0.54, xn)
        * (1.0 - smoothstep(0.77, 0.80, xn))
        * smoothstep(0.35, 0.38, yn)
        * (1.0 - smoothstep(0.60, 0.64, yn))
    )
    sky_mask = np.clip(
        sky_region * sky_lum * sky_smooth * open_view,
        0.0,
        1.0,
    )
    sky_mask = blur_mask(sky_mask, 0.5)

    # 3. Mountain & misty valley mask (between sky & lake shoreline)
    mtn_band = smoothstep(0.20, 0.28, yn) * (1.0 - smoothstep(0.51, 0.58, yn))
    mtn_mask = np.clip(
        mtn_band * (1.0 - sky_mask) * (1.0 - pavilion_roof_box * 0.92) * open_view,
        0.0,
        1.0,
    )
    mtn_mask = blur_mask(mtn_mask, 1.5)

    # 4. Lake water mask (below shoreline, lower under pavilion terrace)
    shoreline_y = np.where(
        xn < 0.47,
        0.558,
        np.where(xn < 0.82, 0.558 + 0.085 * smoothstep(0.47, 0.54, xn), 0.635),
    )
    below_shore = smoothstep(shoreline_y - 0.012, shoreline_y + 0.022, yn)
    # Keep dark foreground willow/trunk twigs mostly unmasked
    not_dark_twig = smoothstep(0.14, 0.25, lum)
    lake_mask = np.clip(
        below_shore * open_view * (0.25 + 0.75 * not_dark_twig), 0.0, 1.0
    )
    lake_mask *= 1.0 - smoothstep(0.895, 0.928, yn)
    lake_mask = blur_mask(lake_mask, 1.0)

    # 5. Cherry Blossom mask: strictly textured pinkish-white petal clusters (NEVER smooth sky!)
    # Check both warm pink color bias and local petal texture
    pink_score = smoothstep(0.012, 0.055, r - g * 0.96) * smoothstep(0.012, 0.058, r - b)
    petal_tex = smoothstep(0.008, 0.028, blossom_texture)
    blossom_lum = smoothstep(0.36, 0.58, lum)
    left_canopy = (1.0 - smoothstep(0.43, 0.52, xn)) * (1.0 - smoothstep(0.55, 0.63, yn))
    right_canopy = (
        smoothstep(0.68, 0.74, xn)
        * smoothstep(0.34, 0.40, yn)
        * (1.0 - smoothstep(0.57, 0.63, yn))
    )
    mid_canopy = ellipse_mask(yn, xn, 0.50, 0.54, 0.065, 0.055)
    canopy_zone = np.clip(left_canopy + right_canopy + mid_canopy, 0.0, 1.0)
    blossom_mask = np.clip(
        pink_score * petal_tex * blossom_lum * canopy_zone * (1.0 - sky_mask) * open_view * 1.8,
        0.0,
        1.0,
    )
    blossom_mask = blur_mask(blossom_mask, 0.8)

    # 6. Green / Spring Foliage mask (willow shoots, mid-shore trees, right hillside)
    green_score = smoothstep(-0.010, 0.036, g - r * 0.96) * smoothstep(0.01, 0.075, g - b)
    willow_zone = (1.0 - smoothstep(0.35, 0.42, xn)) * smoothstep(0.48, 0.56, yn)
    tree_zone = smoothstep(0.16, 0.24, yn) * (1.0 - smoothstep(0.63, 0.69, yn))
    foliage_mask = np.clip(
        (green_score * tree_zone + 0.55 * willow_zone * smoothstep(0.15, 0.42, lum) * smoothstep(0.008, 0.028, blossom_texture))
        * (1.0 - blossom_mask)
        * (1.0 - sky_mask)
        * open_view,
        0.0,
        1.0,
    )
    foliage_mask = blur_mask(foliage_mask, 1.0)

    # 7. Pavilion roof mask (dark curved slate tile roof)
    roof_box = (
        smoothstep(0.51, 0.535, xn)
        * (1.0 - smoothstep(0.775, 0.805, xn))
        * smoothstep(0.33, 0.355, yn)
        * (1.0 - smoothstep(0.48, 0.505, yn))
    )
    slate_neutral = (
        (1.0 - smoothstep(0.10, 0.25, sat))
        * smoothstep(0.12, 0.24, lum)
        * (1.0 - smoothstep(0.56, 0.72, lum))
    )
    roof_mask = np.clip(roof_box * slate_neutral * open_view, 0.0, 1.0)
    roof_mask = blur_mask(roof_mask, 0.8)

    # 8. Architectural shoji paper panes + porch bounce + vertical lake reflection (G channel)
    front_bay = (
        smoothstep(0.634, 0.638, xn)
        * (1.0 - smoothstep(0.704, 0.708, xn))
        * smoothstep(0.503, 0.507, yn)
        * (1.0 - smoothstep(0.560, 0.564, yn))
    )
    side_bay = (
        smoothstep(0.602, 0.606, xn)
        * (1.0 - smoothstep(0.623, 0.626, xn))
        * smoothstep(0.505, 0.509, yn)
        * (1.0 - smoothstep(0.558, 0.562, yn))
    )
    local_paper = smoothstep(-0.025, 0.025, lum - blur_mask(lum, 2.2) * 0.92)
    bright_paper = smoothstep(0.19, 0.34, lum)
    paper_mask = np.clip(bright_paper * (0.35 + 0.65 * local_paper), 0.0, 1.0)
    lamp_grad = 0.58 + 0.42 * ellipse_mask(yn, xn, 0.538, 0.672, 0.042, 0.052)
    shoji_paper = np.clip((front_bay + side_bay * 0.45) * paper_mask * lamp_grad, 0.0, 1.0)
    shoji_paper = blur_mask(shoji_paper, 0.4)

    # Soft warm ambient bounce around open porch columns, railings & eaves underside
    porch_spill = (
        ellipse_mask(yn, xn, 0.548, 0.668, 0.068, 0.088)
        * (1.0 - shoji_paper * 0.75)
        * smoothstep(0.08, 0.45, lum)
    )
    porch_spill = blur_mask(porch_spill, 2.2)

    # Realistic vertical water reflection streaks directly beneath the shoji doors (NO round circle!)
    horiz_col = np.exp(-((xn - 0.670) / 0.036) ** 2)
    vert_ref = smoothstep(0.635, 0.675, yn) * (1.0 - smoothstep(0.76, 0.88, yn))
    ripple_mod = 0.55 + 0.45 * smoothstep(0.18, 0.45, lum)
    water_glow_ref = np.clip(horiz_col * vert_ref * lake_mask * ripple_mod * 0.65, 0.0, 1.0)

    glow_mask = np.clip(shoji_paper * 0.95 + porch_spill * 0.28 + water_glow_ref * 0.75, 0.0, 1.0)
    glow_mask = blur_mask(glow_mask, 0.6)

    # 9. Directional Top-Surface Snow Accumulation Mask (R channel)
    # Only outdoors (zeroed on interior window frame, sky, and open lake)
    lum_smooth = blur_mask(lum, 1.0)
    top_edge = np.zeros_like(lum)
    top_edge[2:, :] = np.maximum(0.0, lum_smooth[2:, :] - lum_smooth[:-2, :])
    top_normal = smoothstep(0.012, 0.068, top_edge)

    roof_snow = np.clip(
        roof_mask * (0.55 + 0.65 * top_normal + 0.35 * smoothstep(0.32, 0.50, lum)),
        0.0,
        1.0,
    )
    terrace_band = (
        smoothstep(0.555, 0.575, xn)
        * (1.0 - smoothstep(0.81, 0.83, xn))
        * smoothstep(0.55, 0.57, yn)
        * (1.0 - smoothstep(0.64, 0.66, yn))
    )
    terrace_snow = terrace_band * smoothstep(0.38, 0.62, lum) * (0.45 + 0.55 * top_normal)

    # Branch & blossom upper surfaces (excluding bare smooth sky)
    branch_zone = smoothstep(0.10, 0.14, yn) * (1.0 - smoothstep(0.62, 0.68, yn))
    canopy_snow = (
        (blossom_mask * 0.72 + foliage_mask * 0.45)
        * (0.35 + 0.65 * top_normal)
        * branch_zone
    )
    # Also crisp upper snow dusting on bare dark twigs in upper left/right corners
    dark_twigs = (1.0 - smoothstep(0.18, 0.36, lum)) * (1.0 - sky_mask) * branch_zone * open_view
    twig_snow = blur_mask(dark_twigs, 1.0) * top_normal * 0.55

    # Distant mountain sunlit upper slopes
    mtn_snow = mtn_mask * (0.25 + 0.75 * top_normal) * smoothstep(0.46, 0.74, lum)

    snow_mask = np.clip(
        np.maximum.reduce([roof_snow, terrace_snow, canopy_snow, twig_snow, mtn_snow])
        * (1.0 - lake_mask * 0.95)
        * (1.0 - sky_mask * 0.96)
        * open_view,
        0.0,
        1.0,
    )
    snow_mask = blur_mask(snow_mask, 0.8)

    return {
        "xn": xn,
        "yn": yn,
        "lum": lum,
        "frame": frame_mask,
        "open": open_view,
        "sky": sky_mask,
        "mtn": mtn_mask,
        "lake": lake_mask,
        "blossom": blossom_mask,
        "foliage": foliage_mask,
        "roof": roof_mask,
        "shoji_paper": shoji_paper,
        "porch_spill": porch_spill,
        "water_glow_ref": water_glow_ref,
        "glow": glow_mask,
        "snow": snow_mask,
    }


def color_grade(
    img: np.ndarray, gamma: float = 1.0, contrast: float = 1.0, sat_mult: float = 1.0
) -> np.ndarray:
    x = np.clip(img, 0.0, 1.0)
    if gamma != 1.0:
        x = np.power(x, gamma)
    if contrast != 1.0:
        x = np.clip((x - 0.5) * contrast + 0.5, 0.0, 1.0)
    if sat_mult != 1.0:
        l = 0.299 * x[:, :, 0:1] + 0.587 * x[:, :, 1:2] + 0.114 * x[:, :, 2:3]
        x = np.clip(l + (x - l) * sat_mult, 0.0, 1.0)
    return x


def make_spring_dawn(base: np.ndarray, m: dict[str, np.ndarray]) -> np.ndarray:
    """01: 春晓 · Spring Dawn — Luminous sakura pink, soft rose-gold morning mist, fresh shoots."""
    out = base.copy()
    yn = m["yn"]

    # Luminous rose-gold dawn sky gradient
    sky_top = np.array([0.85, 0.88, 0.96], dtype=np.float32)
    sky_hor = np.array([1.00, 0.87, 0.79], dtype=np.float32)
    t_sky = smoothstep(0.12, 0.46, yn)[:, :, None]
    dawn_sky = sky_top * (1.0 - t_sky) + sky_hor * t_sky
    out = out * (1.0 - m["sky"][:, :, None] * 0.45) + dawn_sky * (m["sky"][:, :, None] * 0.45)

    # Enhance cherry blossoms into airy luminous sakura pink
    sakura_tint = np.array([1.00, 0.78, 0.86], dtype=np.float32)
    b_w = m["blossom"][:, :, None]
    out = out * (1.0 - b_w * 0.48) + (out * 0.35 + sakura_tint * 0.70) * (b_w * 0.48)

    # Fresh tender spring green on willow/foliage
    spring_green = np.stack(
        [out[:, :, 0] * 0.85, np.minimum(1.0, out[:, :, 1] * 1.12), out[:, :, 2] * 0.80],
        axis=-1,
    )
    f_w = m["foliage"][:, :, None]
    out = out * (1.0 - f_w * 0.65) + spring_green * (f_w * 0.65)

    # Soft morning mist band over distant shoreline
    mist_band = smoothstep(0.38, 0.50, yn) * (1.0 - smoothstep(0.55, 0.66, yn)) * m["open"]
    mist_col = np.array([0.96, 0.90, 0.87], dtype=np.float32)
    out = out * (1.0 - mist_band[:, :, None] * 0.14) + mist_col * (mist_band[:, :, None] * 0.14)

    out = out * (1.0 - m["frame"][:, :, None]) + base * m["frame"][:, :, None] * np.array(
        [1.02, 0.99, 0.96], dtype=np.float32
    )
    return color_grade(out, gamma=0.98, contrast=1.03, sat_mult=1.08)


def make_summer_rain(base: np.ndarray, m: dict[str, np.ndarray]) -> np.ndarray:
    """02: 夏霖 · Summer Rain — Lush viridian foliage replacing blossoms, overcast slate rain sky."""
    out = base.copy()
    yn = m["yn"]
    lum = m["lum"]

    # Transform textured pink blossoms into lush summer jade/viridian canopy leaves
    leaf_base = np.stack(
        [
            np.clip(lum * 0.34 + 0.04, 0.0, 1.0),
            np.clip(lum * 0.60 + 0.10, 0.0, 1.0),
            np.clip(lum * 0.36 + 0.05, 0.0, 1.0),
        ],
        axis=-1,
    )
    b_w = np.clip(m["blossom"] * 1.15, 0.0, 1.0)[:, :, None]
    out = out * (1.0 - b_w) + leaf_base * b_w

    # Deepen existing spring foliage to saturated summer emerald
    summer_fol = np.stack(
        [
            out[:, :, 0] * 0.60,
            np.minimum(1.0, out[:, :, 1] * 0.96 + 0.03),
            out[:, :, 2] * 0.65,
        ],
        axis=-1,
    )
    f_w = m["foliage"][:, :, None]
    out = out * (1.0 - f_w * 0.85) + summer_fol * (f_w * 0.85)

    # Overcast slate-teal monsoon rain sky (soft cloud modulation)
    cloud_wave = 0.5 + 0.5 * np.sin(m["xn"] * 6.5 + yn * 8.0) * np.cos(m["xn"] * 3.2 - yn * 4.5)
    rain_top = np.array([0.34, 0.42, 0.50], dtype=np.float32)
    rain_hor = np.array([0.56, 0.64, 0.69], dtype=np.float32)
    t_sky = smoothstep(0.10, 0.48, yn)[:, :, None]
    rain_sky = (rain_top * (1.0 - t_sky) + rain_hor * t_sky) * (0.92 + 0.14 * cloud_wave[:, :, None])
    out = out * (1.0 - m["sky"][:, :, None] * 0.88) + rain_sky * (m["sky"][:, :, None] * 0.88)

    # Cool misty blue-slate mountains & distant shoreline
    mtn_cool = np.stack(
        [out[:, :, 0] * 0.66, out[:, :, 1] * 0.78, out[:, :, 2] * 0.88], axis=-1
    )
    m_w = m["mtn"][:, :, None]
    out = out * (1.0 - m_w * 0.78) + mtn_cool * (m_w * 0.78)

    # Cool rain-mist lake surface
    lake_cool = np.stack(
        [out[:, :, 0] * 0.65, out[:, :, 1] * 0.78, out[:, :, 2] * 0.87], axis=-1
    )
    l_w = m["lake"][:, :, None]
    out = out * (1.0 - l_w * 0.76) + lake_cool * (l_w * 0.76)

    # Dark wet slate roof tiles
    roof_wet = out * np.array([0.65, 0.72, 0.82], dtype=np.float32)
    r_w = m["roof"][:, :, None]
    out = out * (1.0 - r_w * 0.72) + roof_wet * (r_w * 0.72)

    # Cool ambient cast + soft rain haze + gentle interior pavilion lamp glow
    out = out * np.array([0.84, 0.91, 0.96], dtype=np.float32)
    warm_lamp = np.array([1.0, 0.74, 0.40], dtype=np.float32)
    out = np.clip(out + warm_lamp * (m["glow"][:, :, None] * 0.15), 0.0, 1.0)

    frame_summer = base * np.array([0.82, 0.88, 0.96], dtype=np.float32)
    out = out * (1.0 - m["frame"][:, :, None]) + frame_summer * m["frame"][:, :, None]
    return color_grade(out, gamma=1.04, contrast=1.06, sat_mult=1.04)


def make_autumn_dusk(base: np.ndarray, m: dict[str, np.ndarray]) -> np.ndarray:
    """03: 秋暝 · Autumn Dusk — Crimson/amber maple canopy, vermilion sunset, kindling pavilion glow."""
    out = base.copy()
    yn, xn = m["yn"], m["xn"]
    lum = m["lum"]

    # Transform textured blossoms & foliage into crimson maple & golden ginkgo
    patch_wave = 0.5 + 0.5 * np.sin(xn * 14.0 + yn * 9.0) * np.cos(xn * 7.0 - yn * 11.0)
    crimson_leaf = np.stack(
        [
            np.clip(lum * 0.96 + 0.14, 0.0, 1.0),
            np.clip(lum * 0.34 + 0.04, 0.0, 1.0),
            np.clip(lum * 0.14 + 0.02, 0.0, 1.0),
        ],
        axis=-1,
    )
    amber_leaf = np.stack(
        [
            np.clip(lum * 1.00 + 0.12, 0.0, 1.0),
            np.clip(lum * 0.62 + 0.06, 0.0, 1.0),
            np.clip(lum * 0.16 + 0.02, 0.0, 1.0),
        ],
        axis=-1,
    )
    maple = crimson_leaf * (1.0 - patch_wave[:, :, None] * 0.65) + amber_leaf * (
        patch_wave[:, :, None] * 0.65
    )

    b_w = np.clip(m["blossom"] * 1.18, 0.0, 1.0)[:, :, None]
    f_w = np.clip(m["foliage"] * 0.92, 0.0, 1.0)[:, :, None]
    canopy_w = np.clip(b_w + f_w * 0.85, 0.0, 1.0)
    out = out * (1.0 - canopy_w) + maple * canopy_w

    # Dramatic autumn dusk sky: twilight violet-indigo zenith -> burnt tangerine-gold horizon
    dusk_top = np.array([0.30, 0.24, 0.42], dtype=np.float32)
    dusk_mid = np.array([0.84, 0.45, 0.30], dtype=np.float32)
    dusk_hor = np.array([0.99, 0.70, 0.36], dtype=np.float32)
    t1 = smoothstep(0.10, 0.28, yn)[:, :, None]
    t2 = smoothstep(0.26, 0.48, yn)[:, :, None]
    dusk_sky = dusk_top * (1.0 - t1) + dusk_mid * t1
    dusk_sky = dusk_sky * (1.0 - t2) + dusk_hor * t2
    out = out * (1.0 - m["sky"][:, :, None] * 0.84) + dusk_sky * (m["sky"][:, :, None] * 0.84)

    # Warm golden-magenta twilight haze on mountains
    mtn_dusk = out * np.array([1.06, 0.76, 0.64], dtype=np.float32)
    m_w = m["mtn"][:, :, None]
    out = out * (1.0 - m_w * 0.72) + mtn_dusk * (m_w * 0.72)

    # Lake reflecting warm amber-rose dusk sky
    lake_dusk = np.stack(
        [
            np.clip(out[:, :, 0] * 1.06 + 0.04, 0.0, 1.0),
            np.clip(out[:, :, 1] * 0.78 + 0.01, 0.0, 1.0),
            np.clip(out[:, :, 2] * 0.64 + 0.04, 0.0, 1.0),
        ],
        axis=-1,
    )
    l_w = m["lake"][:, :, None]
    out = out * (1.0 - l_w * 0.76) + lake_dusk * (l_w * 0.76)

    # Warm dusk directional grade + architectural backlit shoji screens
    out = out * np.array([1.05, 0.89, 0.74], dtype=np.float32)
    sp = m["shoji_paper"][:, :, None]
    ps = m["porch_spill"][:, :, None]
    wr = m["water_glow_ref"][:, :, None]
    shoji_honey = np.array([1.00, 0.74, 0.38], dtype=np.float32)
    spill_amber = np.array([0.96, 0.62, 0.26], dtype=np.float32)
    out = np.clip(
        out + shoji_honey * sp * 0.34 * (1.0 - out * 0.45) + spill_amber * (ps * 0.14 + wr * 0.18),
        0.0,
        1.0,
    )

    frame_autumn = base * np.array([1.08, 0.86, 0.68], dtype=np.float32)
    out = out * (1.0 - m["frame"][:, :, None]) + frame_autumn * m["frame"][:, :, None]
    return color_grade(out, gamma=1.01, contrast=1.07, sat_mult=1.15)


def make_winter_night(base: np.ndarray, m: dict[str, np.ndarray]) -> np.ndarray:
    """04: 冬夜 · Winter Night — Moonlit indigo night, crisp snow along upper surfaces, blazing warm shoji."""
    out = base.copy()
    yn, xn = m["yn"], m["xn"]
    lum = m["lum"]

    # Deep serene moonlit winter night sky
    night_top = np.array([0.04, 0.07, 0.16], dtype=np.float32)
    night_hor = np.array([0.16, 0.25, 0.40], dtype=np.float32)
    t_sky = smoothstep(0.10, 0.48, yn)[:, :, None]
    night_sky = night_top * (1.0 - t_sky) + night_hor * t_sky

    moon_glow = ellipse_mask(yn, xn, 0.24, 0.41, 0.18, 0.16) * m["sky"]
    night_sky = np.clip(
        night_sky + np.array([0.36, 0.48, 0.68], dtype=np.float32) * moon_glow[:, :, None] * 0.55,
        0.0,
        1.0,
    )
    out = out * (1.0 - m["sky"][:, :, None] * 0.94) + night_sky * (m["sky"][:, :, None] * 0.94)

    # Thin/cool blossoms & foliage into dark winter twigs + icy frost blue
    bare_twig = np.stack([lum * 0.22, lum * 0.26, lum * 0.38], axis=-1)
    canopy_w = np.clip(m["blossom"] * 0.90 + m["foliage"] * 0.88, 0.0, 1.0)[:, :, None]
    out = out * (1.0 - canopy_w) + bare_twig * canopy_w

    # Cool moonlit night grading across mountains, roof & lake
    night_grade = np.array([0.28, 0.38, 0.58], dtype=np.float32)
    out = out * (m["sky"][:, :, None] + (1.0 - m["sky"][:, :, None]) * night_grade)

    # Deepen lake water into dark obsidian-cobalt mirror
    lake_night = np.stack(
        [
            out[:, :, 0] * 0.54,
            out[:, :, 1] * 0.64,
            out[:, :, 2] * 0.88 + 0.02,
        ],
        axis=-1,
    )
    out = out * (1.0 - m["lake"][:, :, None] * 0.72) + lake_night * (m["lake"][:, :, None] * 0.72)

    # Crisp moonlit snow accumulation along directional upper surfaces (R mask)
    snow_blue_white = np.array([0.80, 0.88, 0.98], dtype=np.float32)
    s_w = m["snow"][:, :, None]
    out = out * (1.0 - s_w * 0.88) + snow_blue_white * (s_w * 0.88)

    # Architectural backlit washi shoji paper + veranda bounce + rippled lake reflection
    sp = m["shoji_paper"][:, :, None]
    ps = m["porch_spill"][:, :, None]
    wr = m["water_glow_ref"][:, :, None]
    lamp_core = ellipse_mask(yn, xn, 0.538, 0.672, 0.032, 0.040)[:, :, None]
    washi_ivory = np.array([1.00, 0.82, 0.48], dtype=np.float32)
    washi_amber = np.array([0.95, 0.54, 0.16], dtype=np.float32)
    paper_tint = washi_amber * (1.0 - lamp_core) + washi_ivory * lamp_core
    spill_warm = np.array([0.92, 0.52, 0.18], dtype=np.float32)
    lake_warm = np.array([0.96, 0.62, 0.22], dtype=np.float32)
    out = np.clip(
        out * (1.0 - sp * 0.42) + paper_tint * (sp * 0.84) + spill_warm * (ps * 0.24) + lake_warm * (wr * 0.52),
        0.0,
        1.0,
    )

    frame_night = base * np.array([0.36, 0.44, 0.62], dtype=np.float32)
    out = out * (1.0 - m["frame"][:, :, None]) + frame_night * m["frame"][:, :, None]
    return color_grade(out, gamma=0.98, contrast=1.12, sat_mult=1.08)


def save_jpg(arr: np.ndarray, path: Path, quality: int = 93) -> None:
    img = Image.fromarray(np.clip(arr * 255.0, 0, 255).astype(np.uint8), mode="RGB")
    img.save(path, format="JPEG", quality=quality, optimize=True)


def build_cover(plates: list[np.ndarray], out_path: Path) -> None:
    """Create 1280x800 4-column accordion seasonal slice cover.jpg."""
    slice_w = COVER_W // 4
    canvas = np.zeros((COVER_H, COVER_W, 3), dtype=np.float32)

    for i, plate in enumerate(plates):
        im = Image.fromarray(np.clip(plate * 255.0, 0, 255).astype(np.uint8), mode="RGB")
        resized = im.resize((COVER_W, COVER_H), Image.Resampling.LANCZOS)
        arr = np.asarray(resized, dtype=np.float32) / 255.0
        x0 = i * slice_w
        x1 = (i + 1) * slice_w if i < 3 else COVER_W
        canvas[:, x0:x1, :] = arr[:, x0:x1, :]

    for i in range(1, 4):
        x = i * slice_w
        canvas[:, x - 2 : x, :] *= 0.25
        canvas[:, x : x + 1, :] = np.clip(
            canvas[:, x : x + 1, :] * 0.50
            + np.array([0.45, 0.92, 0.87], dtype=np.float32) * 0.50,
            0.0,
            1.0,
        )

    save_jpg(canvas, out_path, quality=94)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Build seasonal plates and masks for Cartridge #14"
    )
    parser.add_argument(
        "--source",
        type=Path,
        default=DEFAULT_SOURCE,
        help="Path to source scenic window image",
    )
    args = parser.parse_args()

    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    if not args.source.exists():
        raise FileNotFoundError(f"Source image not found: {args.source}")

    base = load_locked_base(args.source)
    masks = build_semantic_masks(base)

    spring = make_spring_dawn(base, masks)
    summer = make_summer_rain(base, masks)
    autumn = make_autumn_dusk(base, masks)
    winter = make_winter_night(base, masks)

    save_jpg(spring, ASSETS_DIR / "01_spring_dawn.jpg")
    save_jpg(summer, ASSETS_DIR / "02_summer_rain.jpg")
    save_jpg(autumn, ASSETS_DIR / "03_autumn_dusk.jpg")
    save_jpg(winter, ASSETS_DIR / "04_winter_night.jpg")

    mask_rgb = np.stack([masks["snow"], masks["glow"], masks["lake"]], axis=-1)
    mask_img = Image.fromarray(
        np.clip(mask_rgb * 255.0, 0, 255).astype(np.uint8), mode="RGB"
    )
    mask_img.save(ASSETS_DIR / "surface_snow_glow_mask.png", format="PNG", optimize=True)

    build_cover([spring, summer, autumn, winter], OUT_DIR / "cover.jpg")
    print("Generated all 1440x900 seasonal plates, surface_snow_glow_mask.png, and 1280x800 cover.jpg.")


if __name__ == "__main__":
    main()
