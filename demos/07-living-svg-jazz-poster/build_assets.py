#!/usr/bin/env python3
"""
Procedural SVG + Layered PNG + Cover generator for Bravo Banana Cartridge #07
(`07-living-svg-jazz-poster`).

Generates:
  - assets/jazz_poster.svg          (semantic multi-layer <g> vector poster)
  - assets/layer_01_grid.png        (800x1000 RGBA transparent Peel layer)
  - assets/layer_02_soundwaves.png  (800x1000 RGBA transparent Peel layer)
  - assets/layer_03_brass_horns.png (800x1000 RGBA transparent Peel layer)
  - assets/layer_04_starburst_keys.png (800x1000 RGBA transparent Peel layer)
  - assets/layer_05_typography.png  (800x1000 RGBA transparent Peel layer)
  - cover.jpg                       (1280x800 RGB gallery cover)
  - cover-fg.png                    (1280x800 RGBA 2.5D pop-out foreground cutout)
"""

from __future__ import annotations

import math
import os
from pathlib import Path
from typing import Iterable, List, Sequence, Tuple

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent
ASSETS_DIR = ROOT / "assets"
ASSETS_DIR.mkdir(parents=True, exist_ok=True)

W, H = 800, 1000
SS = 2  # 2x supersampling for razor-sharp anti-aliased layer PNGs

# Default colorway ("Blue Note Cobalt") used for static assets & Peel layers
PALETTE = {
    "paper": (244, 240, 230, 255),     # #F4F0E6
    "ink": (18, 23, 34, 255),          # #121722
    "accent1": (22, 72, 154, 255),     # #16489A Blue Note Cobalt
    "accent2": (230, 57, 70, 255),     # #E63946 Swiss Vermilion
    "accent3": (217, 119, 6, 255),     # #D97706 Brass Ochre
    "muted": (122, 117, 108, 255),     # #7A756C Warm Graphite
    "grid": (18, 23, 34, 64),
}

HEX = {
    "paper": "#F4F0E6",
    "ink": "#121722",
    "accent1": "#16489A",
    "accent2": "#E63946",
    "accent3": "#D97706",
    "muted": "#7A756C",
}


# ---------------------------------------------------------------------------
# Font helpers (macOS system fonts with graceful fallback)
# ---------------------------------------------------------------------------
def load_font(candidates: Sequence[Tuple[str, int]], size: int) -> ImageFont.FreeTypeFont:
    for path, idx in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size, index=idx)
            except Exception:
                pass
    return ImageFont.load_default()


FONT_DISPLAY = [
    ("/System/Library/Fonts/Supplemental/Futura.ttc", 4),            # Condensed ExtraBold
    ("/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf", 0),
    ("/System/Library/Fonts/HelveticaNeue.ttc", 4),
]
FONT_BOLD = [
    ("/System/Library/Fonts/Supplemental/Futura.ttc", 2),            # Bold
    ("/System/Library/Fonts/HelveticaNeue.ttc", 1),
]
FONT_MONO = [
    ("/System/Library/Fonts/Menlo.ttc", 1),
    ("/System/Library/Fonts/Menlo.ttc", 0),
    ("/System/Library/Fonts/HelveticaNeue.ttc", 0),
]


# ---------------------------------------------------------------------------
# Geometry & Bezier sampling helpers (shared between SVG & PIL rasterizer)
# ---------------------------------------------------------------------------
Pt = Tuple[float, float]


def cubic_bezier(p0: Pt, p1: Pt, p2: Pt, p3: Pt, steps: int = 36) -> List[Pt]:
    pts: List[Pt] = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        x = (
            mt**3 * p0[0]
            + 3 * mt**2 * t * p1[0]
            + 3 * mt * t**2 * p2[0]
            + t**3 * p3[0]
        )
        y = (
            mt**3 * p0[1]
            + 3 * mt**2 * t * p1[1]
            + 3 * mt * t**2 * p2[1]
            + t**3 * p3[1]
        )
        pts.append((x, y))
    return pts


def quad_bezier(p0: Pt, p1: Pt, p2: Pt, steps: int = 28) -> List[Pt]:
    pts: List[Pt] = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        x = mt**2 * p0[0] + 2 * mt * t * p1[0] + t**2 * p2[0]
        y = mt**2 * p0[1] + 2 * mt * t * p1[1] + t**2 * p2[1]
        pts.append((x, y))
    return pts


def starburst_points(cx: float, cy: float, r_out: float, r_in: float, spikes: int, rot_deg: float = -90.0) -> List[Pt]:
    pts: List[Pt] = []
    total = spikes * 2
    rot = math.radians(rot_deg)
    for i in range(total):
        ang = rot + (i * math.pi / spikes)
        r = r_out if i % 2 == 0 else r_in
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    return pts


def pts_to_svg_poly(pts: Iterable[Pt], closed: bool = True) -> str:
    items = list(pts)
    if not items:
        return ""
    d = [f"M {items[0][0]:.2f} {items[0][1]:.2f}"]
    for x, y in items[1:]:
        d.append(f"L {x:.2f} {y:.2f}")
    if closed:
        d.append("Z")
    return " ".join(d)


def rotated_ellipse_points(cx: float, cy: float, rx: float, ry: float, angle_deg: float, steps: int = 48) -> List[Pt]:
    ang_rad = math.radians(angle_deg)
    ca, sa = math.cos(ang_rad), math.sin(ang_rad)
    pts: List[Pt] = []
    for i in range(steps):
        t = (2 * math.pi * i) / steps
        lx = rx * math.cos(t)
        ly = ry * math.sin(t)
        pts.append((cx + lx * ca - ly * sa, cy + lx * sa + ly * ca))
    return pts


def wave_points(y_base: float, amp: float, freq: float, phase: float, x0: float = 56.0, x1: float = 744.0, steps: int = 120) -> List[Pt]:
    pts: List[Pt] = []
    for i in range(steps + 1):
        t = i / steps
        x = x0 + (x1 - x0) * t
        env = math.sin(math.pi * t) ** 0.55
        y = y_base + amp * env * math.sin(t * freq * math.pi * 2.0 + phase)
        pts.append((x, y))
    return pts


def pts_to_smooth_svg(pts: Sequence[Pt]) -> str:
    if not pts:
        return ""
    d = [f"M {pts[0][0]:.2f} {pts[0][1]:.2f}"]
    for x, y in pts[1:]:
        d.append(f"L {x:.2f} {y:.2f}")
    return " ".join(d)


# ---------------------------------------------------------------------------
# Shared geometry definitions for Saxophone & Trumpet
# ---------------------------------------------------------------------------
def build_saxophone_geometry():
    # Outer silhouette of a stylized Blue Note Tenor Saxophone
    # Mouthpiece -> curved neck -> main body -> U-bow -> rising flared bell -> inner rim back down
    outer_curve: List[Pt] = []
    # Mouthpiece tip at (228, 286)
    outer_curve.extend([(224, 282), (242, 276)])
    # Gooseneck top curve
    outer_curve.extend(cubic_bezier((242, 276), (282, 268), (308, 294), (314, 344), 24))
    # Main descending bore outer-right edge
    outer_curve.extend(cubic_bezier((314, 344), (326, 445), (344, 560), (358, 636), 24))
    # U-bow bottom curve
    outer_curve.extend(cubic_bezier((358, 636), (370, 712), (446, 706), (464, 622), 28))
    # Ascending bell back-side
    outer_curve.extend(cubic_bezier((464, 622), (476, 562), (492, 502), (540, 446), 24))
    # Bell lip flare (top-right to bottom-left of bell opening)
    outer_curve.extend([(540, 446), (448, 412)])
    # Inner bell throat down to U-bow inner
    outer_curve.extend(cubic_bezier((448, 412), (452, 476), (434, 558), (422, 608), 24))
    # U-bow inner saddle
    outer_curve.extend(cubic_bezier((422, 608), (412, 646), (392, 644), (384, 602), 20))
    # Inner descending bore left edge back up to neck
    outer_curve.extend(cubic_bezier((384, 602), (372, 535), (350, 425), (336, 336), 24))
    # Inner gooseneck back to mouthpiece
    outer_curve.extend(cubic_bezier((336, 336), (326, 274), (288, 250), (242, 264), 20))
    outer_curve.append((224, 282))

    # Clean pen-drawing path along spine + outline (shifted +24px Y to clear title baseline)
    dy = 24.0
    outer_curve = [(x, y + dy) for x, y in outer_curve]
    outline_d = pts_to_svg_poly(outer_curve, closed=True)

    # Bell opening ellipse
    bell_rim = rotated_ellipse_points(494.0, 429.0 + dy, 49.0, 16.0, 20.0, 48)
    bell_rim_d = pts_to_svg_poly(bell_rim, closed=True)

    # Key cups along spine
    key_cups = [
        (334, 386 + dy, 10.5),
        (341, 422 + dy, 11.5),
        (348, 460 + dy, 12.5),
        (355, 502 + dy, 13.0),
        (363, 544 + dy, 13.5),
        (372, 586 + dy, 12.0),
    ]
    # Brace & bow guard lines
    brace_lines = [
        [(377, 504 + dy), (442, 520 + dy)],
        [(382, 542 + dy), (436, 554 + dy)],
        [(324, 344 + dy), (344, 340 + dy)],
    ]
    return {
        "fill_poly": outer_curve,
        "outline_d": outline_d,
        "bell_rim_poly": bell_rim,
        "bell_rim_d": bell_rim_d,
        "key_cups": key_cups,
        "brace_lines": brace_lines,
    }


def build_trumpet_geometry():
    # Modernist Muted Trumpet pointing up-right in upper-right quadrant
    # Rotation -22 deg around (560, 235)
    ang = math.radians(-22.0)
    ca, sa = math.cos(ang), math.sin(ang)

    def xform(lx: float, ly: float) -> Pt:
        return (565.0 + lx * ca - ly * sa, 240.0 + lx * sa + ly * ca)

    # Main bell & leadpipe body polygon in local coords
    bell_local = [
        (-135, -7), (-120, -4), (25, -5),
        (72, -8), (112, -18), (144, -44),
        (148, 42),
        (112, 16), (72, 7), (25, 4),
        (-120, 4), (-135, 7),
    ]
    bell_poly = [xform(x, y) for x, y in bell_local]

    # Lower tuning slide loop
    slide_local = [
        (-68, 4), (-68, 28), (38, 28), (38, 4),
        (28, 4), (28, 19), (-58, 19), (-58, 4),
    ]
    slide_poly = [xform(x, y) for x, y in slide_local]

    # 3 piston valve casings
    valves = []
    for vx in (-24, -6, 12):
        v_box = [
            xform(vx - 5, -24),
            xform(vx + 5, -24),
            xform(vx + 5, 22),
            xform(vx - 5, 22),
        ]
        cap = xform(vx, -29)
        valves.append((v_box, cap))

    bell_mouth = rotated_ellipse_points(*xform(146, 0), 11.0, 42.0, -22.0, 40)
    mouthpiece = [xform(-148, -11), xform(-135, -5), xform(-135, 5), xform(-148, 11)]

    return {
        "bell_poly": bell_poly,
        "slide_poly": slide_poly,
        "valves": valves,
        "bell_mouth": bell_mouth,
        "mouthpiece": mouthpiece,
    }


def build_piano_keys():
    # Syncopated vertical/staggered Swiss piano keyboard block at bottom-right (520..744, 738..912)
    keys_white = []
    keys_black = []
    start_x = 524
    kw = 21.5
    for i in range(10):
        # Syncopated rhythmic y-offset
        jitter = [0, -14, 6, -10, 12, -18, 4, -8, 14, -4][i]
        x0 = start_x + i * kw
        y0 = 762 + jitter
        y1 = 898 + (jitter // 2)
        keys_white.append((x0, y0, x0 + kw - 2.5, y1))

    # Black sharp keys (classic 2-3 piano grouping over 10 keys)
    black_slots = [0, 1, 3, 4, 5, 7, 8]
    for slot in black_slots:
        jitter = [0, -14, 6, -10, 12, -18, 4, -8, 14, -4][slot]
        x0 = start_x + (slot + 0.62) * kw
        y0 = 752 + jitter
        keys_black.append((x0, y0, x0 + kw * 0.68, y0 + 82))

    return keys_white, keys_black


# ---------------------------------------------------------------------------
# PIL Supersampled Drawing Context
# ---------------------------------------------------------------------------
def new_ss_layer() -> Tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    return img, ImageDraw.Draw(img)


def spt(p: Pt) -> Tuple[float, float]:
    return (p[0] * SS, p[1] * SS)


def spts(pts: Iterable[Pt]) -> List[Tuple[float, float]]:
    return [(x * SS, y * SS) for x, y in pts]


def add_screenprint_grain(img: Image.Image, seed: int, strength: float = 0.06) -> Image.Image:
    """Apply subtle silkscreen ink porosity onto non-transparent pixels."""
    arr = np.array(img, dtype=np.float32)
    alpha = arr[..., 3]
    mask = alpha > 12
    if not np.any(mask):
        return img
    rng = np.random.default_rng(seed)
    noise = rng.normal(1.0, strength, size=(arr.shape[0], arr.shape[1])).astype(np.float32)
    noise = np.clip(noise, 0.84, 1.06)
    arr[..., 3] = np.where(mask, np.clip(alpha * noise, 0, 255), alpha)
    return Image.fromarray(arr.astype(np.uint8), mode="RGBA")


def draw_registration_mark(draw: ImageDraw.ImageDraw, cx: float, cy: float, r: float, color: Tuple[int, int, int, int]):
    scx, scy, sr = cx * SS, cy * SS, r * SS
    draw.ellipse([scx - sr, scy - sr, scx + sr, scy + sr], outline=color, width=int(1.6 * SS))
    draw.line([scx - sr * 1.45, scy, scx + sr * 1.45, scy], fill=color, width=int(1.4 * SS))
    draw.line([scx, scy - sr * 1.45, scx, scy + sr * 1.45], fill=color, width=int(1.4 * SS))


# ---------------------------------------------------------------------------
# Render each of the 5 Layers (PNG) + collect SVG fragments simultaneously
# ---------------------------------------------------------------------------
def render_layer_1_grid() -> Tuple[Image.Image, str]:
    img, draw = new_ss_layer()
    svg: List[str] = ['  <g id="layer-grid" data-layer="1" data-label="01 · Swiss Registration Grid">']

    # Geometric color-field blocks (screenprint base blocks)
    blocks = [
        (56, 272, 224, 268, "accent1", 0.90),   # Blue Note Cobalt block behind vinyl
        (520, 72, 224, 42, "accent2", 0.92),    # Top-right Swiss Vermilion strip
        (280, 820, 240, 108, "accent3", 0.86),  # Bottom-center Brass Ochre block
    ]
    for x, y, w, h, cname, op in blocks:
        if op <= 0:
            continue
        col = PALETTE[cname]
        fill_col = (col[0], col[1], col[2], int(255 * op))
        draw.rectangle([x * SS, y * SS, (x + w) * SS, (y + h) * SS], fill=fill_col)
        svg.append(
            f'    <rect class="ink-fill" x="{x}" y="{y}" width="{w}" height="{h}" '
            f'fill="var(--{cname}, {HEX[cname]})" fill-opacity="{op:.2f}" />'
        )

    # Outer Swiss print frame & column dividers
    v_lines = [56, 280, 520, 744]
    h_lines = [72, 272, 540, 820, 928]
    # Outer border box
    draw.rectangle([56 * SS, 72 * SS, 744 * SS, 928 * SS], outline=PALETTE["ink"], width=int(2.2 * SS))
    svg.append(
        f'    <path class="draw-path" d="M 56 72 L 744 72 L 744 928 L 56 928 Z" '
        f'fill="none" stroke="var(--ink, {HEX["ink"]})" stroke-width="2.2" />'
    )

    for vx in v_lines[1:-1]:
        draw.line([vx * SS, 72 * SS, vx * SS, 928 * SS], fill=PALETTE["grid"], width=int(1.2 * SS))
        svg.append(
            f'    <path class="draw-path" d="M {vx} 72 L {vx} 928" '
            f'fill="none" stroke="var(--ink, {HEX["ink"]})" stroke-opacity="0.28" stroke-width="1.2" />'
        )
    for hy in h_lines[1:-1]:
        draw.line([56 * SS, hy * SS, 744 * SS, hy * SS], fill=PALETTE["grid"], width=int(1.2 * SS))
        svg.append(
            f'    <path class="draw-path" d="M 56 {hy} L 744 {hy}" '
            f'fill="none" stroke="var(--ink, {HEX["ink"]})" stroke-opacity="0.28" stroke-width="1.2" />'
        )

    # Diagonal modernist grid lines & compass construction circle
    draw.line([56 * SS, 540 * SS, 520 * SS, 72 * SS], fill=(18, 23, 34, 48), width=int(1.1 * SS))
    draw.line([280 * SS, 928 * SS, 744 * SS, 464 * SS], fill=(18, 23, 34, 48), width=int(1.1 * SS))
    svg.append(
        f'    <path class="draw-path" d="M 56 540 L 520 72" fill="none" stroke="var(--ink, {HEX["ink"]})" stroke-opacity="0.22" stroke-width="1.1" stroke-dasharray="6 6" />'
    )
    svg.append(
        f'    <path class="draw-path" d="M 280 928 L 744 464" fill="none" stroke="var(--ink, {HEX["ink"]})" stroke-opacity="0.22" stroke-width="1.1" stroke-dasharray="6 6" />'
    )

    # 5-line musical stave across mid-lower band (y=564..604)
    for idx in range(5):
        sy = 564 + idx * 10
        draw.line([56 * SS, sy * SS, 744 * SS, sy * SS], fill=(18, 23, 34, 72), width=int(1.0 * SS))
        svg.append(
            f'    <path class="draw-path" d="M 56 {sy} L 744 {sy}" fill="none" stroke="var(--ink, {HEX["ink"]})" stroke-opacity="0.30" stroke-width="1.0" />'
        )

    # Registration crosshairs at 4 corners
    for cx, cy in [(32, 36), (768, 36), (32, 964), (768, 964)]:
        draw_registration_mark(draw, cx, cy, 9, PALETTE["ink"])
        svg.append(
            f'    <path class="draw-path" d="M {cx-9} {cy} A 9 9 0 1 0 {cx+9} {cy} A 9 9 0 1 0 {cx-9} {cy} '
            f'M {cx-13} {cy} L {cx+13} {cy} M {cx} {cy-13} L {cx} {cy+13}" '
            f'fill="none" stroke="var(--ink, {HEX["ink"]})" stroke-width="1.4" stroke-opacity="0.75" />'
        )

    # Screenprint swatch chips at bottom-left
    swatches = [("ink", 56), ("accent1", 80), ("accent2", 104), ("accent3", 128)]
    for cname, sx in swatches:
        draw.rectangle([sx * SS, 944 * SS, (sx + 16) * SS, 960 * SS], fill=PALETTE[cname])
        svg.append(
            f'    <rect class="ink-fill" x="{sx}" y="944" width="16" height="16" fill="var(--{cname}, {HEX[cname]})" />'
        )

    svg.append("  </g>")
    out = img.resize((W, H), Image.Resampling.LANCZOS)
    out = add_screenprint_grain(out, seed=101, strength=0.05)
    return out, "\n".join(svg)


def render_layer_2_soundwaves() -> Tuple[Image.Image, str]:
    img, draw = new_ss_layer()
    svg: List[str] = ['  <g id="layer-soundwaves" data-layer="2" data-label="02 · Vinyl &amp; Harmonic Waves">']

    # Vinyl LP disc centered inside the Cobalt block at (172, 406)
    vcx, vcy = 172.0, 406.0
    # Outer dark vinyl disc
    r_disc = 126.0
    draw.ellipse(
        [(vcx - r_disc) * SS, (vcy - r_disc) * SS, (vcx + r_disc) * SS, (vcy + r_disc) * SS],
        fill=(18, 23, 34, 235),
        outline=PALETTE["paper"],
        width=int(2.0 * SS),
    )
    svg.append(
        f'    <circle class="ink-fill" cx="{vcx}" cy="{vcy}" r="{r_disc}" fill="var(--ink, {HEX["ink"]})" fill-opacity="0.93" />'
    )

    # Concentric vinyl grooves
    for r in [126, 114, 102, 90, 78, 66]:
        col = PALETTE["paper"] if r == 126 else (244, 240, 230, 125)
        draw.ellipse(
            [(vcx - r) * SS, (vcy - r) * SS, (vcx + r) * SS, (vcy + r) * SS],
            outline=col,
            width=int(1.4 * SS),
        )
        svg.append(
            f'    <path class="draw-path groove-ring" d="M {vcx-r} {vcy} A {r} {r} 0 1 0 {vcx+r} {vcy} A {r} {r} 0 1 0 {vcx-r} {vcy}" '
            f'fill="none" stroke="var(--paper, {HEX["paper"]})" stroke-opacity="{0.9 if r==126 else 0.48}" stroke-width="1.4" />'
        )

    # Vinyl center vermilion label + spindle hole
    draw.ellipse(
        [(vcx - 42) * SS, (vcy - 42) * SS, (vcx + 42) * SS, (vcy + 42) * SS],
        fill=PALETTE["accent2"],
        outline=PALETTE["paper"],
        width=int(1.8 * SS),
    )
    draw.ellipse(
        [(vcx - 8) * SS, (vcy - 8) * SS, (vcx + 8) * SS, (vcy + 8) * SS],
        fill=PALETTE["paper"],
    )
    svg.append(
        f'    <circle class="ink-fill" cx="{vcx}" cy="{vcy}" r="42" fill="var(--accent2, {HEX["accent2"]})" />'
    )
    svg.append(
        f'    <circle class="ink-fill" cx="{vcx}" cy="{vcy}" r="8" fill="var(--paper, {HEX["paper"]})" />'
    )

    # Acoustic harmonic wave ribbons across lower-mid (y=680..750)
    waves_spec = [
        (686.0, 32.0, 2.5, 0.0, "accent1", 3.6),
        (704.0, 24.0, 3.5, 1.1, "ink", 2.6),
        (722.0, 38.0, 2.0, 2.2, "accent2", 3.2),
        (740.0, 18.0, 4.5, 0.7, "accent3", 2.4),
        (756.0, 28.0, 3.0, 3.4, "ink", 1.8),
    ]
    for idx, (yb, amp, freq, phase, cname, sw) in enumerate(waves_spec):
        pts = wave_points(yb, amp, freq, phase, x0=56.0, x1=744.0, steps=140)
        draw.line(spts(pts), fill=PALETTE[cname], width=int(sw * SS), joint="curve")
        d_str = pts_to_smooth_svg(pts)
        svg.append(
            f'    <path class="draw-path wave-path" data-wave="{idx}" data-y="{yb}" data-amp="{amp}" data-freq="{freq}" data-phase="{phase}" '
            f'd="{d_str}" fill="none" stroke="var(--{cname}, {HEX[cname]})" stroke-width="{sw}" stroke-linecap="round" />'
        )

    # Radial acoustic ripple arcs emanating from saxophone bell (494, 453)
    for rr, a_deg0, a_deg1, cname in [
        (68, -55, 25, "accent2"),
        (92, -62, 32, "accent1"),
        (116, -50, 20, "ink"),
    ]:
        arc_pts = []
        for i in range(33):
            a = math.radians(a_deg0 + (a_deg1 - a_deg0) * (i / 32.0))
            arc_pts.append((494 + rr * math.cos(a), 453 + rr * math.sin(a)))
        draw.line(spts(arc_pts), fill=PALETTE[cname], width=int(2.4 * SS))
        svg.append(
            f'    <path class="draw-path" d="{pts_to_smooth_svg(arc_pts)}" fill="none" '
            f'stroke="var(--{cname}, {HEX[cname]})" stroke-width="2.4" stroke-linecap="round" />'
        )

    svg.append("  </g>")
    out = img.resize((W, H), Image.Resampling.LANCZOS)
    out = add_screenprint_grain(out, seed=202, strength=0.05)
    return out, "\n".join(svg)


def render_layer_3_brass_horns() -> Tuple[Image.Image, str]:
    img, draw = new_ss_layer()
    svg: List[str] = ['  <g id="layer-brass-horns" data-layer="3" data-label="03 · Brass Sax &amp; Trumpet">']

    sax = build_saxophone_geometry()
    trp = build_trumpet_geometry()

    # Screenprint offset shadow under Saxophone (signature silkscreen misregistration)
    sax_shadow = [(x + 8, y + 8) for x, y in sax["fill_poly"]]
    draw.polygon(spts(sax_shadow), fill=(22, 72, 154, 90))
    svg.append(
        f'    <path class="ink-fill" d="{pts_to_svg_poly(sax_shadow)}" fill="var(--accent1, {HEX["accent1"]})" fill-opacity="0.34" />'
    )

    # Trumpet (drawn behind Saxophone neck for depth overlap)
    # Trumpet screenprint fills
    draw.polygon(spts(trp["bell_poly"]), fill=PALETTE["accent1"])
    draw.polygon(spts(trp["slide_poly"]), fill=PALETTE["accent3"])
    draw.polygon(spts(trp["mouthpiece"]), fill=PALETTE["ink"])
    svg.append(
        f'    <path class="ink-fill" d="{pts_to_svg_poly(trp["bell_poly"])}" fill="var(--accent1, {HEX["accent1"]})" />'
    )
    svg.append(
        f'    <path class="ink-fill" d="{pts_to_svg_poly(trp["slide_poly"])}" fill="var(--accent3, {HEX["accent3"]})" />'
    )
    svg.append(
        f'    <path class="ink-fill" d="{pts_to_svg_poly(trp["mouthpiece"])}" fill="var(--ink, {HEX["ink"]})" />'
    )

    # Trumpet crisp vector outlines
    for poly, sw in [(trp["bell_poly"], 3.0), (trp["slide_poly"], 2.4), (trp["mouthpiece"], 2.2)]:
        draw.line(spts(poly + [poly[0]]), fill=PALETTE["ink"], width=int(sw * SS), joint="curve")
        svg.append(
            f'    <path class="draw-path" d="{pts_to_svg_poly(poly)}" fill="none" stroke="var(--ink, {HEX["ink"]})" stroke-width="{sw}" stroke-linejoin="round" />'
        )

    # Trumpet piston valves & caps
    for v_box, cap in trp["valves"]:
        draw.polygon(spts(v_box), fill=PALETTE["paper"], outline=PALETTE["ink"], width=int(2.2 * SS))
        draw.line(spts(v_box + [v_box[0]]), fill=PALETTE["ink"], width=int(2.2 * SS))
        cx, cy = cap
        draw.ellipse([(cx - 4.5) * SS, (cy - 4.5) * SS, (cx + 4.5) * SS, (cy + 4.5) * SS], fill=PALETTE["accent2"], outline=PALETTE["ink"], width=int(1.8 * SS))
        svg.append(
            f'    <path class="ink-fill" d="{pts_to_svg_poly(v_box)}" fill="var(--paper, {HEX["paper"]})" />'
        )
        svg.append(
            f'    <path class="draw-path" d="{pts_to_svg_poly(v_box)}" fill="none" stroke="var(--ink, {HEX["ink"]})" stroke-width="2.2" />'
        )
        svg.append(
            f'    <circle class="ink-fill" cx="{cx:.2f}" cy="{cy:.2f}" r="4.5" fill="var(--accent2, {HEX["accent2"]})" stroke="var(--ink, {HEX["ink"]})" stroke-width="1.8" />'
        )

    # Trumpet bell mouth interior
    draw.polygon(spts(trp["bell_mouth"]), fill=PALETTE["accent2"])
    draw.line(spts(trp["bell_mouth"] + [trp["bell_mouth"][0]]), fill=PALETTE["ink"], width=int(2.4 * SS))
    svg.append(
        f'    <path class="ink-fill" d="{pts_to_svg_poly(trp["bell_mouth"])}" fill="var(--accent2, {HEX["accent2"]})" />'
    )
    svg.append(
        f'    <path class="draw-path" d="{pts_to_svg_poly(trp["bell_mouth"])}" fill="none" stroke="var(--ink, {HEX["ink"]})" stroke-width="2.4" />'
    )

    # Saxophone main body screenprint brass fill
    draw.polygon(spts(sax["fill_poly"]), fill=PALETTE["accent3"])
    svg.append(
        f'    <path class="ink-fill" d="{sax["outline_d"]}" fill="var(--accent3, {HEX["accent3"]})" />'
    )

    # Saxophone bell inner vermilion throat
    draw.polygon(spts(sax["bell_rim_poly"]), fill=PALETTE["accent2"])
    svg.append(
        f'    <path class="ink-fill" d="{sax["bell_rim_d"]}" fill="var(--accent2, {HEX["accent2"]})" />'
    )

    # Saxophone continuous vector stroke outline
    draw.line(spts(sax["fill_poly"]), fill=PALETTE["ink"], width=int(3.6 * SS), joint="curve")
    draw.line(spts(sax["bell_rim_poly"] + [sax["bell_rim_poly"][0]]), fill=PALETTE["ink"], width=int(2.8 * SS), joint="curve")
    svg.append(
        f'    <path class="draw-path" d="{sax["outline_d"]}" fill="none" stroke="var(--ink, {HEX["ink"]})" stroke-width="3.6" stroke-linejoin="round" stroke-linecap="round" />'
    )
    svg.append(
        f'    <path class="draw-path" d="{sax["bell_rim_d"]}" fill="none" stroke="var(--ink, {HEX["ink"]})" stroke-width="2.8" />'
    )

    # Saxophone key cups & struts
    for kx, ky, kr in sax["key_cups"]:
        draw.ellipse([(kx - kr) * SS, (ky - kr) * SS, (kx + kr) * SS, (ky + kr) * SS], fill=PALETTE["paper"], outline=PALETTE["ink"], width=int(2.4 * SS))
        svg.append(
            f'    <circle class="ink-fill" cx="{kx}" cy="{ky}" r="{kr}" fill="var(--paper, {HEX["paper"]})" />'
        )
        svg.append(
            f'    <path class="draw-path" d="M {kx-kr} {ky} A {kr} {kr} 0 1 0 {kx+kr} {ky} A {kr} {kr} 0 1 0 {kx-kr} {ky}" '
            f'fill="none" stroke="var(--ink, {HEX["ink"]})" stroke-width="2.4" />'
        )

    for p0, p1 in sax["brace_lines"]:
        draw.line([spt(p0), spt(p1)], fill=PALETTE["ink"], width=int(2.8 * SS))
        svg.append(
            f'    <path class="draw-path" d="M {p0[0]} {p0[1]} L {p1[0]} {p1[1]}" fill="none" stroke="var(--ink, {HEX["ink"]})" stroke-width="2.8" stroke-linecap="round" />'
        )

    svg.append("  </g>")
    out = img.resize((W, H), Image.Resampling.LANCZOS)
    out = add_screenprint_grain(out, seed=303, strength=0.05)
    return out, "\n".join(svg)


def render_layer_4_starburst_keys() -> Tuple[Image.Image, str]:
    img, draw = new_ss_layer()
    svg: List[str] = ['  <g id="layer-starburst-keys" data-layer="4" data-label="04 · Starbursts &amp; Piano Keys">']

    # Atomic Mid-Century Starbursts
    stars = [
        (638, 396, 76, 19, 12, -90, "accent2"),  # Hero vermilion 12-point starburst
        (486, 198, 26, 7.5, 8, -68, "accent3"),    # Upper-center ochre 8-point starburst
        (338, 316, 24, 7, 8, -45, "accent1"),    # Accent cobalt 8-point star
    ]
    for cx, cy, ro, ri, sp, rot, cname in stars:
        pts = starburst_points(cx, cy, ro, ri, sp, rot)
        draw.polygon(spts(pts), fill=PALETTE[cname])
        draw.line(spts(pts + [pts[0]]), fill=PALETTE["ink"], width=int(2.2 * SS), joint="curve")
        d_str = pts_to_svg_poly(pts, closed=True)
        svg.append(f'    <path class="ink-fill" d="{d_str}" fill="var(--{cname}, {HEX[cname]})" />')
        svg.append(f'    <path class="draw-path" d="{d_str}" fill="none" stroke="var(--ink, {HEX["ink"]})" stroke-width="2.2" stroke-linejoin="round" />')

    # Syncopated Piano Keyboard Block
    keys_w, keys_b = build_piano_keys()
    for x0, y0, x1, y1 in keys_w:
        draw.rectangle([x0 * SS, y0 * SS, x1 * SS, y1 * SS], fill=PALETTE["paper"], outline=PALETTE["ink"], width=int(2.2 * SS))
        d_str = f"M {x0:.1f} {y0:.1f} L {x1:.1f} {y0:.1f} L {x1:.1f} {y1:.1f} L {x0:.1f} {y1:.1f} Z"
        svg.append(f'    <path class="ink-fill" d="{d_str}" fill="var(--paper, {HEX["paper"]})" />')
        svg.append(f'    <path class="draw-path" d="{d_str}" fill="none" stroke="var(--ink, {HEX["ink"]})" stroke-width="2.2" />')

    for idx, (x0, y0, x1, y1) in enumerate(keys_b):
        cname = "accent1" if idx in (2, 6) else "ink"
        draw.rectangle([x0 * SS, y0 * SS, x1 * SS, y1 * SS], fill=PALETTE[cname], outline=PALETTE["ink"], width=int(1.8 * SS))
        d_str = f"M {x0:.1f} {y0:.1f} L {x1:.1f} {y0:.1f} L {x1:.1f} {y1:.1f} L {x0:.1f} {y1:.1f} Z"
        svg.append(f'    <path class="ink-fill" d="{d_str}" fill="var(--{cname}, {HEX[cname]})" />')
        svg.append(f'    <path class="draw-path" d="{d_str}" fill="none" stroke="var(--ink, {HEX["ink"]})" stroke-width="1.8" />')

    # Beamed Eighth-Note Pair near (112, 845) inside bottom-left card quadrant
    n1x, n1y = 112, 876
    n2x, n2y = 158, 862
    for nx, ny in [(n1x, n1y), (n2x, n2y)]:
        ell = rotated_ellipse_points(nx, ny, 14, 10, -22, 32)
        draw.polygon(spts(ell), fill=PALETTE["ink"])
        svg.append(f'    <path class="ink-fill" d="{pts_to_svg_poly(ell)}" fill="var(--ink, {HEX["ink"]})" />')
        svg.append(f'    <path class="draw-path" d="{pts_to_svg_poly(ell)}" fill="none" stroke="var(--ink, {HEX["ink"]})" stroke-width="2.2" />')

    beam_d = f"M {n1x+11} {n1y-4} L {n1x+11} {n1y-64} L {n2x+11} {n2y-64} L {n2x+11} {n2y-4}"
    draw.line(spts([(n1x + 11, n1y - 4), (n1x + 11, n1y - 64), (n2x + 11, n2y - 64), (n2x + 11, n2y - 4)]), fill=PALETTE["ink"], width=int(4.0 * SS))
    draw.polygon(spts([(n1x + 11, n1y - 66), (n2x + 11, n2y - 66), (n2x + 11, n2y - 54), (n1x + 11, n1y - 54)]), fill=PALETTE["accent2"])
    svg.append(f'    <path class="draw-path" d="{beam_d}" fill="none" stroke="var(--ink, {HEX["ink"]})" stroke-width="4.0" stroke-linecap="round" stroke-linejoin="round" />')
    svg.append(f'    <path class="ink-fill" d="M {n1x+11} {n1y-66} L {n2x+11} {n2y-66} L {n2x+11} {n2y-54} L {n1x+11} {n1y-54} Z" fill="var(--accent2, {HEX["accent2"]})" />')

    svg.append("  </g>")
    out = img.resize((W, H), Image.Resampling.LANCZOS)
    out = add_screenprint_grain(out, seed=404, strength=0.05)
    return out, "\n".join(svg)


def render_layer_5_typography() -> Tuple[Image.Image, str]:
    img, draw = new_ss_layer()
    svg: List[str] = ['  <g id="layer-typography" data-layer="5" data-label="05 · Reid Miles Typography">']

    f_cat = load_font(FONT_MONO, 13 * SS)
    f_strip = load_font(FONT_MONO, 11 * SS)
    f_title = load_font(FONT_DISPLAY, 84 * SS)
    f_sub = load_font(FONT_BOLD, 18 * SS)
    f_meta = load_font(FONT_MONO, 15 * SS)
    f_small = load_font(FONT_MONO, 12 * SS)

    # Top-left catalog stamp
    cat_txt = "BN-LP 1959  ·  HIGH FIDELITY  ·  33⅓ RPM"
    draw.text((66 * SS, 82 * SS), cat_txt, font=f_cat, fill=PALETTE["ink"])
    svg.append(
        f'    <text class="poster-text" x="66" y="95" font-family="Menlo, Monaco, monospace" font-size="13" font-weight="700" letter-spacing="1.4" fill="var(--ink, {HEX["ink"]})">{cat_txt}</text>'
    )

    # Top-right strip label (inside Vermilion block)
    strip_txt = "SWISS ATELIER · NO.07"
    draw.text((536 * SS, 86 * SS), strip_txt, font=f_strip, fill=PALETTE["paper"])
    svg.append(
        f'    <text class="poster-text" x="536" y="98" font-family="Menlo, Monaco, monospace" font-size="11.5" font-weight="700" letter-spacing="1.2" fill="var(--paper, {HEX["paper"]})">{strip_txt}</text>'
    )

    # Giant Display Title Line 1 & Line 2 (editable in index.html!)
    t1 = "MIDNIGHT"
    t2 = "BLUE NOTE"
    draw.text((66 * SS, 102 * SS), t1, font=f_title, fill=PALETTE["ink"])
    draw.text((66 * SS, 174 * SS), t2, font=f_title, fill=PALETTE["accent1"])
    svg.append(
        f'    <text id="poster-title-1" class="poster-text poster-display" x="66" y="172" '
        f'font-family="\'Futura\', \'DIN Condensed\', \'Helvetica Neue\', sans-serif" font-size="82" font-weight="900" letter-spacing="2" '
        f'fill="var(--ink, {HEX["ink"]})">{t1}</text>'
    )
    svg.append(
        f'    <text id="poster-title-2" class="poster-text poster-display" x="66" y="244" '
        f'font-family="\'Futura\', \'DIN Condensed\', \'Helvetica Neue\', sans-serif" font-size="82" font-weight="900" letter-spacing="2" '
        f'fill="var(--accent1, {HEX["accent1"]})">{t2}</text>'
    )

    # Quartet & Venue Block (mid-right / lower-mid)
    q_label = "THE QUARTET LIVE"
    city_txt = "ZÜRICH · TONHALLE"
    date_txt = "OCT 24 · 21:30"
    draw.text((534 * SS, 500 * SS), q_label, font=f_cat, fill=PALETTE["accent2"])
    draw.text((534 * SS, 522 * SS), city_txt, font=f_sub, fill=PALETTE["ink"])
    draw.text((296 * SS, 846 * SS), date_txt, font=f_sub, fill=PALETTE["paper"])
    draw.text((296 * SS, 882 * SS), "DOORS 20:30 · VINYL SET", font=f_cat, fill=PALETTE["ink"])

    svg.append(
        f'    <text class="poster-text" x="534" y="512" font-family="Menlo, monospace" font-size="12.5" font-weight="700" letter-spacing="1.2" fill="var(--accent2, {HEX["accent2"]})">{q_label}</text>'
    )
    svg.append(
        f'    <text id="poster-city" class="poster-text" x="534" y="538" font-family="\'Futura\', \'Helvetica Neue\', sans-serif" font-size="18.5" font-weight="800" fill="var(--ink, {HEX["ink"]})">{city_txt}</text>'
    )
    svg.append(
        f'    <text id="poster-date" class="poster-text" x="296" y="866" font-family="\'Futura\', \'Helvetica Neue\', sans-serif" font-size="22" font-weight="800" fill="var(--paper, {HEX["paper"]})">{date_txt}</text>'
    )
    svg.append(
        f'    <text class="poster-text" x="296" y="898" font-family="Menlo, monospace" font-size="13" font-weight="700" fill="var(--ink, {HEX["ink"]})">DOORS 20:30 · VINYL SET</text>'
    )

    # Footer micro-credits
    draw.text((160 * SS, 945 * SS), "ORIGINAL SCREENPRINT · VECTOR PATHS & AUDIO FFT", font=f_small, fill=PALETTE["muted"])
    draw.text((560 * SS, 945 * SS), "BRAVO BANANA // #07", font=f_small, fill=PALETTE["ink"])
    svg.append(
        f'    <text class="poster-text" x="160" y="956" font-family="Menlo, monospace" font-size="11.5" font-weight="600" fill="var(--muted, {HEX["muted"]})">ORIGINAL SCREENPRINT · VECTOR PATHS &amp; AUDIO FFT</text>'
    )
    svg.append(
        f'    <text class="poster-text" x="560" y="956" font-family="Menlo, monospace" font-size="11.5" font-weight="700" fill="var(--ink, {HEX["ink"]})">BRAVO BANANA // #07</text>'
    )

    svg.append("  </g>")
    out = img.resize((W, H), Image.Resampling.LANCZOS)
    return out, "\n".join(svg)


# ---------------------------------------------------------------------------
# Paper background & Cover composer (1280x800 cover.jpg + cover-fg.png)
# ---------------------------------------------------------------------------
def make_paper_canvas(width: int, height: int, seed: int = 42) -> Image.Image:
    base = np.zeros((height, width, 3), dtype=np.float32)
    base[..., 0] = 244
    base[..., 1] = 240
    base[..., 2] = 230
    rng = np.random.default_rng(seed)
    grain = rng.normal(0.0, 3.2, size=(height, width, 1)).astype(np.float32)
    fibers = rng.normal(0.0, 1.8, size=(height // 2, width // 2, 1)).astype(np.float32)
    fibers_up = np.repeat(np.repeat(fibers, 2, axis=0), 2, axis=1)
    arr = np.clip(base + grain + fibers_up, 0, 255).astype(np.uint8)
    return Image.fromarray(arr, mode="RGB")


def compose_covers(layers: List[Image.Image]):
    CW, CH = 1280, 800
    bg = make_paper_canvas(CW, CH, seed=77).convert("RGBA")
    draw_bg = ImageDraw.Draw(bg)

    # Subtle Swiss printmaker mat lines & palette swatch bars on the 1280x800 canvas
    draw_bg.rectangle([36, 36, CW - 36, CH - 36], outline=(18, 23, 34, 42), width=2)
    for x in range(540, CW, 160):
        draw_bg.line([x, 36, x, CH - 36], fill=(18, 23, 34, 16), width=1)
    for y in range(440, CH, 160):
        draw_bg.line([36, y, CW - 36, y], fill=(18, 23, 34, 16), width=1)

    # Left Swiss editorial side notes on cover
    f_side = load_font(FONT_MONO, 16)
    f_big = load_font(FONT_DISPLAY, 64)
    draw_bg.text((78, 86), "CARTRIDGE 07  //  VECTOR & SCALE", font=f_side, fill=PALETTE["accent2"])
    draw_bg.text((78, 122), "LIVING SVG", font=f_big, fill=PALETTE["ink"])
    draw_bg.text((78, 186), "JAZZ POSTER", font=f_big, fill=PALETTE["accent1"])
    draw_bg.text((78, 276), "BLUE NOTE SCREENPRINT", font=f_side, fill=PALETTE["muted"])
    draw_bg.text((78, 306), "5 VECTOR LAYERS · WEBAUDIO FFT", font=f_side, fill=PALETTE["muted"])

    # Ink swatch chips on left
    for i, cname in enumerate(["ink", "accent1", "accent2", "accent3"]):
        sx = 78 + i * 44
        draw_bg.rectangle([sx, 356, sx + 32, 388], fill=PALETTE[cname])

    # Place background poster layers (1, 2, 5) on right-center
    pw, ph = 560, 700
    poster_base = Image.new("RGBA", (W, H), PALETTE["paper"])
    for idx in [0, 1, 4]:  # grid, soundwaves, typography
        poster_base.alpha_composite(layers[idx])

    poster_base_sm = poster_base.resize((pw, ph), Image.Resampling.LANCZOS)
    # Drop shadow for poster sheet
    shadow = Image.new("RGBA", (pw + 40, ph + 40), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rectangle([20, 20, pw + 20, ph + 20], fill=(18, 23, 34, 65))
    shadow = shadow.filter(ImageFilter.GaussianBlur(14))

    px, py = 580, 50
    bg.alpha_composite(shadow, (px - 14, py - 10))
    bg.alpha_composite(poster_base_sm, (px, py))

    # Create cover-fg.png (1280x800 RGBA cutout) containing Brass Horns + Starbursts/Keys floating cleanly!
    fg_poster = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    fg_poster.alpha_composite(layers[2])  # Brass horns
    fg_poster.alpha_composite(layers[3])  # Starbursts & keys
    fg_sm = fg_poster.resize((pw, ph), Image.Resampling.LANCZOS)

    cover_fg = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    # Subtle soft drop shadow under the floating brass horns so 2.5D parallax pops
    fg_alpha = fg_sm.split()[3]
    fg_shadow = Image.new("RGBA", (pw, ph), (18, 23, 34, 0))
    fg_shadow.putalpha(fg_alpha.point(lambda a: int(a * 0.28)))
    fg_shadow = fg_shadow.filter(ImageFilter.GaussianBlur(6))
    cover_fg.alpha_composite(fg_shadow, (px + 8, py + 10))
    cover_fg.alpha_composite(fg_sm, (px, py))

    # Full flat cover.jpg composites background + foreground seamlessly
    cover_full = bg.copy()
    cover_full.alpha_composite(fg_sm, (px, py))
    cover_full.convert("RGB").save(ROOT / "cover.jpg", quality=93, optimize=True)
    cover_fg.save(ROOT / "cover-fg.png", optimize=True)


def main():
    l1, svg1 = render_layer_1_grid()
    l2, svg2 = render_layer_2_soundwaves()
    l3, svg3 = render_layer_3_brass_horns()
    l4, svg4 = render_layer_4_starburst_keys()
    l5, svg5 = render_layer_5_typography()

    layers = [l1, l2, l3, l4, l5]
    filenames = [
        "layer_01_grid.png",
        "layer_02_soundwaves.png",
        "layer_03_brass_horns.png",
        "layer_04_starburst_keys.png",
        "layer_05_typography.png",
    ]
    for img, fname in zip(layers, filenames):
        img.save(ASSETS_DIR / fname, optimize=True)

    svg_text = "\n".join([
        f'<svg id="jazz-poster-svg" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" height="100%" role="img" aria-label="Midnight Blue Note Living SVG Jazz Poster">',
        f'  <rect id="poster-paper-bg" x="0" y="0" width="{W}" height="{H}" fill="var(--paper, {HEX["paper"]})" />',
        svg1,
        svg2,
        svg3,
        svg4,
        svg5,
        "</svg>",
        "",
    ])
    (ASSETS_DIR / "jazz_poster.svg").write_text(svg_text, encoding="utf-8")

    # Emit lightweight local fallback script so file:// opening also works cleanly without CORS
    import json
    (ASSETS_DIR / "poster_inline.js").write_text(
        f"window.__JAZZ_POSTER_SVG__ = {json.dumps(svg_text)};\n",
        encoding="utf-8",
    )

    compose_covers(layers)
    print("Generated Cartridge #07 assets successfully.")


if __name__ == "__main__":
    main()
