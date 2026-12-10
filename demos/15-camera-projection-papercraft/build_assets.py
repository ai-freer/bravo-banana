#!/usr/bin/env python3
"""
Build assets for Bravo Banana Cartridge #15:
  demos/15-camera-projection-papercraft/

Generates:
  - assets/facade_elevations_raw.jpg      (1024x1024 source orthographic plate)
  - assets/uv_diecut_sheet.png            (1024x1024 architectural papercraft UV net)
  - assets/uv_crease_ao_mask.png          (1024x1024 fold crease & ambient occlusion mask)
  - assets/camera_projection_guide.png    (1024x1024 orthographic projection diagram)
  - cover.jpg                             (1280x800 split-view 2D<->3D workbench cover)
"""

import os
import shutil
import math
import textwrap
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(ROOT, "assets")
os.makedirs(ASSETS_DIR, exist_ok=True)

RAW_SOURCE = (
    "/Users/danielpan/.gemini/antigravity/brain/"
    "e8006d97-9f62-4812-b566-2f6486c14276/"
    "bravo_banana_papercraft_elevations_1796921660993.jpg"
)
RAW_COPY = os.path.join(ASSETS_DIR, "facade_elevations_raw.jpg")

# Shared UV layout on 1024x1024 sheet (matches index.html geometry)
SHEET_SIZE = 1024

PANELS = {
    "left":       (70,  440, 254, 646),   # 184 x 206
    "front":      (254, 440, 512, 646),   # 258 x 206
    "right":      (512, 440, 696, 646),   # 184 x 206
    "back":       (696, 440, 954, 646),   # 258 x 206
    "base":       (254, 646, 512, 830),   # 258 x 184
    "awning":     (254, 396, 512, 440),   # 258 x 44 (slim crisp visor canopy)
    "roof_back":  (696, 333, 954, 440),   # 258 x 107
    "roof_front": (696, 226, 954, 333),   # 258 x 107
}

GABLES = {
    "gable_left":  [(70, 440), (254, 440), (162, 386)],
    "gable_right": [(512, 440), (696, 440), (604, 386)],
}

TABS = [
    ([(70, 440), (46, 452), (46, 634), (70, 646)], "TAB A"),
    ([(954, 440), (978, 452), (978, 634), (954, 646)], "TAB B"),
    ([(254, 830), (268, 854), (498, 854), (512, 830)], "TAB C"),
    ([(254, 646), (230, 658), (230, 818), (254, 830)], "TAB D"),
    ([(512, 646), (536, 658), (536, 818), (512, 830)], "TAB E"),
    ([(696, 226), (710, 202), (940, 202), (954, 226)], "TAB F"),
]


def load_font(size, bold=False):
    candidates = [
        "/System/Library/Fonts/SFNSMono.ttf",
        "/System/Library/Fonts/Menlo.ttc",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
    ]
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                pass
    return ImageFont.load_default()


def draw_pill(draw, xy, text, bg_color, fg_color, font, pad_x=14, pad_y=8, align="left"):
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    bw = tw + pad_x * 2
    bh = th + pad_y * 2
    x0, y0 = xy
    if align == "right":
        x0 = x0 - bw
    draw.rectangle([(x0, y0), (x0 + bw, y0 + bh)], fill=bg_color)
    draw.text((x0 + pad_x, y0 + pad_y - bbox[1]), text, fill=fg_color, font=font)
    return (x0, y0, x0 + bw, y0 + bh)


def clean_front_crop(src_img):
    crop = src_img.crop((101, 106, 424, 435)).convert("RGB")
    arr = np.array(crop)
    h, w, _ = arr.shape
    cream = np.array([247, 243, 232])
    dist = np.abs(arr.astype(int) - cream).sum(axis=2)
    mask = dist < 42
    edge_mask = np.zeros((h, w), dtype=bool)
    edge_mask[72:, :16] = True
    edge_mask[72:, w - 16:] = True
    edge_mask[:6, :8] = True
    edge_mask[:6, w - 8:] = True
    arr[mask & edge_mask] = np.array([158, 170, 174], dtype=np.uint8)
    return Image.fromarray(arr)


def clean_roof_texture(src_img, box, target_size):
    crop = src_img.crop(box).convert("RGB")
    return crop.resize(target_size, Image.Resampling.LANCZOS)


def draw_dashed_line(draw, p0, p1, color, width=2, dash=8, gap=6):
    x0, y0 = p0
    x1, y1 = p1
    dx, dy = x1 - x0, y1 - y0
    length = math.hypot(dx, dy)
    if length < 1e-3:
        return
    ux, uy = dx / length, dy / length
    pos = 0.0
    while pos < length:
        end = min(pos + dash, length)
        sx, sy = x0 + ux * pos, y0 + uy * pos
        ex, ey = x0 + ux * end, y0 + uy * end
        draw.line([(sx, sy), (ex, ey)], fill=color, width=width)
        pos += dash + gap


def draw_paper_grain(size, seed=15, strength=5.0):
    rng = np.random.default_rng(seed)
    noise = rng.normal(0.0, strength, (size[1], size[0], 1)).astype(np.float32)
    return np.repeat(noise, 3, axis=2)


def make_uv_diecut_sheet(src_img):
    base = Image.new("RGB", (SHEET_SIZE, SHEET_SIZE), (245, 241, 232))
    draw = ImageDraw.Draw(base)

    grid_color = (233, 227, 214)
    for gx in range(32, SHEET_SIZE, 32):
        draw.line([(gx, 32), (gx, SHEET_SIZE - 32)], fill=grid_color, width=1)
    for gy in range(32, SHEET_SIZE, 32):
        draw.line([(32, gy), (SHEET_SIZE - 32, gy)], fill=grid_color, width=1)

    draw.rectangle([(24, 24), (1000, 1000)], outline=(188, 180, 165), width=2)
    for cx, cy in [(24, 24), (1000, 24), (24, 1000), (1000, 1000)]:
        draw.ellipse([(cx - 6, cy - 6), (cx + 6, cy + 6)], outline=(140, 134, 122), width=1)

    tab_fill = (250, 247, 240)
    tab_hatch = (218, 211, 198)
    font_xs = load_font(10, bold=True)
    for poly, label in TABS:
        draw.polygon(poly, fill=tab_fill, outline=(62, 68, 78))
        xs = [p[0] for p in poly]
        ys = [p[1] for p in poly]
        bx0, by0, bx1, by1 = min(xs), min(ys), max(xs), max(ys)
        cx, cy = (bx0 + bx1) // 2, (by0 + by1) // 2
        if (bx1 - bx0) > (by1 - by0):
            for hx in range(bx0 + 16, bx1 - 12, 14):
                draw.line([(hx, by0 + 4), (hx - 8, by1 - 4)], fill=tab_hatch, width=1)
        else:
            for hy in range(by0 + 16, by1 - 12, 14):
                draw.line([(bx0 + 4, hy), (bx1 - 4, hy - 8)], fill=tab_hatch, width=1)
        draw.text((cx - 14, cy - 6), "GLUE", fill=(135, 130, 120), font=font_xs)

    p_left = src_img.crop((594, 130, 882, 435)).resize((184, 206), Image.Resampling.LANCZOS)
    p_front = clean_front_crop(src_img).resize((258, 206), Image.Resampling.LANCZOS)
    p_right = src_img.crop((141, 628, 429, 933)).resize((184, 206), Image.Resampling.LANCZOS)
    p_back = src_img.crop((606, 708, 915, 933)).resize((258, 206), Image.Resampling.LANCZOS)
    p_awning = src_img.crop((102, 180, 422, 236)).resize((258, 44), Image.Resampling.LANCZOS)
    p_roof_back = clean_roof_texture(src_img, (774, 553, 967, 674), (258, 107))
    p_roof_front = clean_roof_texture(src_img, (554, 553, 747, 674), (258, 107))

    p_base = Image.new("RGB", (258, 184), (218, 214, 206))
    bdraw = ImageDraw.Draw(p_base)
    for tx in range(0, 258, 26):
        bdraw.line([(tx, 0), (tx, 184)], fill=(196, 192, 184), width=1)
    for ty in range(0, 184, 26):
        bdraw.line([(0, ty), (258, ty)], fill=(196, 192, 184), width=1)
    bdraw.rectangle([(18, 16), (240, 168)], outline=(64, 72, 82), width=2)
    bdraw.rectangle([(28, 26), (230, 86)], fill=(198, 205, 196), outline=(88, 98, 94), width=2)
    bdraw.rectangle([(28, 102), (126, 158)], fill=(235, 224, 202), outline=(145, 128, 104), width=2)
    bdraw.rectangle([(136, 102), (230, 158)], fill=(208, 220, 218), outline=(72, 124, 120), width=2)
    font_sm = load_font(12, bold=True)
    bdraw.text((44, 48), "KITCHEN & NOODLE BAR", fill=(62, 70, 78), font=font_sm)
    bdraw.text((40, 122), "SEATING", fill=(95, 80, 62), font=font_sm)
    bdraw.text((146, 122), "ARCADE BAY", fill=(45, 88, 86), font=font_sm)

    panels_img = {
        "left": p_left,
        "front": p_front,
        "right": p_right,
        "back": p_back,
        "base": p_base,
        "awning": p_awning,
        "roof_back": p_roof_back,
        "roof_front": p_roof_front,
    }
    for name, img in panels_img.items():
        x0, y0, x1, y1 = PANELS[name]
        base.paste(img, (x0, y0))

    gable_fill = (205, 208, 206)
    gable_stripe = (232, 120, 74)
    for gname, pts in GABLES.items():
        draw.polygon(pts, fill=gable_fill, outline=(36, 42, 48))
        (ax, ay), (bx, by), (cx, cy) = pts
        draw.polygon([(ax + 18, ay - 4), (bx - 18, by - 4), (cx, cy + 12)], outline=(122, 130, 134), fill=(224, 226, 222))
        draw.ellipse([(cx - 10, ay - 26), (cx + 10, ay - 6)], fill=gable_stripe, outline=(36, 42, 48), width=2)

    cut_col = (34, 40, 48)
    fold_col = (255, 107, 53)
    valley_col = (46, 196, 182)

    outer_lines = [
        ((70, 440), (70, 646)),
        ((70, 646), (254, 646)),
        ((70, 440), (162, 386)),
        ((162, 386), (254, 440)),
        ((254, 440), (254, 396)),
        ((254, 396), (512, 396)),
        ((512, 396), (512, 440)),
        ((512, 646), (696, 646)),
        ((512, 440), (604, 386)),
        ((604, 386), (696, 440)),
        ((696, 646), (954, 646)),
        ((954, 646), (954, 440)),
        ((696, 440), (696, 226)),
        ((696, 226), (954, 226)),
        ((954, 226), (954, 440)),
        ((254, 646), (254, 830)),
        ((254, 830), (512, 830)),
        ((512, 830), (512, 646)),
    ]
    for p0, p1 in outer_lines:
        draw.line([p0, p1], fill=cut_col, width=3)

    fold_lines = [
        ((254, 440), (254, 646), fold_col),
        ((512, 440), (512, 646), fold_col),
        ((696, 440), (696, 646), fold_col),
        ((254, 646), (512, 646), fold_col),
        ((254, 440), (512, 440), valley_col),
        ((696, 440), (954, 440), fold_col),
        ((696, 333), (954, 333), fold_col),
        ((70, 440), (254, 440), valley_col),
        ((512, 440), (696, 440), valley_col),
    ]
    for p0, p1, col in fold_lines:
        draw_dashed_line(draw, p0, p1, col, width=2, dash=8, gap=5)

    font_title = load_font(22, bold=True)
    font_sub = load_font(12, bold=True)
    font_mono = load_font(11, bold=False)

    draw.rectangle([(52, 52), (642, 178)], fill=(251, 248, 241), outline=(170, 164, 152), width=2)
    draw.rectangle([(52, 52), (642, 86)], fill=(30, 36, 48))
    draw.text((68, 62), "BRAVO BANANA // PAPERCRAFT UV DIE-CUT SHEET #15", fill=(255, 209, 102), font=font_sub)
    draw.text((68, 98), "CYBER RAMEN & ARCADE KIOSK", fill=(30, 36, 48), font=font_title)
    draw.text((68, 130), "ORTHOGRAPHIC PROJECTION NET  ·  1024×1024 UV  ·  300GSM CARDSTOCK", fill=(96, 102, 112), font=font_mono)

    draw.line([(68, 158), (104, 158)], fill=cut_col, width=3)
    draw.text((112, 152), "CUT LINE", fill=(45, 50, 58), font=font_mono)
    draw_dashed_line(draw, (206, 158), (242, 158), fold_col, width=2, dash=7, gap=4)
    draw.text((250, 152), "MOUNTAIN FOLD (90°/60°)", fill=(210, 80, 35), font=font_mono)
    draw_dashed_line(draw, (430, 158), (466, 158), valley_col, width=2, dash=7, gap=4)
    draw.text((474, 152), "CANOPY / GABLE SCORE", fill=(32, 145, 135), font=font_mono)

    callouts = [
        (82,  658, "02 · LEFT ARCADE"),
        (332, 864, "05 · BASE FLOOR"),
        (332, 372, "06 · STRIPED AWNING"),
        (548, 658, "03 · RIGHT VENDING"),
        (764, 658, "04 · REAR SERVICE"),
        (752, 178, "07 · TERRACOTTA ROOF"),
    ]
    for cx, cy, txt in callouts:
        draw.text((cx, cy), txt, fill=(96, 92, 84), font=font_sub)

    draw.rectangle([(52, 916), (972, 972)], fill=(250, 247, 240), outline=(192, 185, 172), width=1)
    draw.text((70, 938), "UNIT SCALE: 184 PX = 1.00 M  |  2D<->3D LIVE UV PROJECTION  |  CLICK ANY PANEL TO STAMP DECALS", fill=(88, 86, 80), font=font_mono)
    for rx in range(750, 950, 10):
        th = 12 if (rx - 750) % 50 == 0 else 6
        draw.line([(rx, 972 - th), (rx, 972)], fill=(90, 88, 82), width=1)

    arr = np.array(base).astype(np.float32) + draw_paper_grain((SHEET_SIZE, SHEET_SIZE), seed=15, strength=3.2)
    out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    out.save(os.path.join(ASSETS_DIR, "uv_diecut_sheet.png"), optimize=True)
    return out


def make_crease_ao_mask():
    ao = np.ones((SHEET_SIZE, SHEET_SIZE), dtype=np.float32)
    yy, xx = np.mgrid[0:SHEET_SIZE, 0:SHEET_SIZE].astype(np.float32)

    def add_crease_shadow(x0, y0, x1, y1, radius=24.0, depth=0.38):
        vx, vy = x1 - x0, y1 - y0
        l2 = vx * vx + vy * vy
        if l2 < 1e-6:
            return
        t = np.clip(((xx - x0) * vx + (yy - y0) * vy) / l2, 0.0, 1.0)
        px = x0 + t * vx
        py = y0 + t * vy
        d = np.hypot(xx - px, yy - py)
        falloff = np.exp(-(d ** 2) / (2.0 * (radius * 0.42) ** 2))
        ao[:] *= (1.0 - depth * falloff)

    for x in [70, 254, 512, 696, 954]:
        add_crease_shadow(x, 440, x, 646, radius=18.0, depth=0.30)

    add_crease_shadow(70, 646, 954, 646, radius=22.0, depth=0.34)
    add_crease_shadow(254, 830, 512, 830, radius=18.0, depth=0.28)
    add_crease_shadow(254, 646, 254, 830, radius=16.0, depth=0.25)
    add_crease_shadow(512, 646, 512, 830, radius=16.0, depth=0.25)

    add_crease_shadow(254, 440, 512, 440, radius=22.0, depth=0.34)
    add_crease_shadow(696, 440, 954, 440, radius=18.0, depth=0.28)
    add_crease_shadow(696, 333, 954, 333, radius=20.0, depth=0.32)
    add_crease_shadow(696, 226, 954, 226, radius=16.0, depth=0.24)

    for name in ["left", "front", "right", "back", "base"]:
        x0, y0, x1, y1 = PANELS[name]
        w, h = x1 - x0, y1 - y0
        cx, cy = (x0 + x1) * 0.5, (y0 + y1) * 0.5
        nx = (xx[y0:y1, x0:x1] - cx) / (w * 0.5)
        ny = (yy[y0:y1, x0:x1] - cy) / (h * 0.5)
        edge_ao = 1.0 - 0.10 * np.clip(nx ** 4 + ny ** 4, 0.0, 1.0)
        ao[y0:y1, x0:x1] *= edge_ao

    rng = np.random.default_rng(2026)
    grain = rng.normal(1.0, 0.018, (SHEET_SIZE, SHEET_SIZE)).astype(np.float32)
    ao = np.clip(ao * grain, 0.25, 1.0)

    rgb = np.stack([ao * 255.0, ao * 252.0, ao * 246.0], axis=2)
    img = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))

    draw = ImageDraw.Draw(img)
    font_b = load_font(13, bold=True)
    draw_pill(draw, (48, 48), "CREASE & AMBIENT OCCLUSION CHANNEL (1024×1024)", (38, 42, 48), (245, 241, 232), font_b, pad_x=14, pad_y=10)

    img.save(os.path.join(ASSETS_DIR, "uv_crease_ao_mask.png"), optimize=True)
    return img


def project_point(pt, yaw_deg, pitch_deg, fov_dist=6.2, scale=290.0, cx=640.0, cy=400.0):
    x, y, z = pt
    y -= 0.58
    yaw = math.radians(yaw_deg)
    pitch = math.radians(pitch_deg)
    x1 = x * math.cos(yaw) - z * math.sin(yaw)
    z1 = x * math.sin(yaw) + z * math.cos(yaw)
    y2 = y * math.cos(pitch) - z1 * math.sin(pitch)
    z2 = y * math.sin(pitch) + z1 * math.cos(pitch)
    d = fov_dist / max(0.8, (fov_dist - z2))
    sx = cx + x1 * scale * d
    sy = cy - y2 * scale * d
    return (sx, sy, z2)


def find_homography(src_pts, dst_pts):
    matrix = []
    for (sx, sy), (dx, dy) in zip(src_pts, dst_pts):
        matrix.append([dx, dy, 1, 0, 0, 0, -sx * dx, -sx * dy])
        matrix.append([0, 0, 0, dx, dy, 1, -sy * dx, -sy * dy])
    A = np.array(matrix, dtype=np.float64)
    B = np.array([c for pt in src_pts for c in pt], dtype=np.float64)
    res = np.linalg.solve(A, B)
    return tuple(res.tolist())


def render_folded_kiosk_rgba(uv_sheet, out_size=(760, 760), yaw=-32.0, pitch=15.0, scale=248.0):
    W, D, H = 1.40, 1.00, 1.12
    G_h = 0.2939
    A_len = 0.20  # slim visor awning so BRAVO BANANA sign remains 100% legible
    aw_ang = math.radians(6.0)
    aw_dz = A_len * math.cos(aw_ang)
    aw_dy = -A_len * math.sin(aw_ang)

    # Consistent quad corner order: (tl, tr, br, bl) matching UV image (x0->x1, y0->y1)
    # Note: roof_back & roof_front share X ordering with `back` (left=+W/2, right=-W/2)
    # so when viewed from front (+Z), `roof_front`'s top ridge is (x0=-W/2? No: in 2D sheet,
    # roof_front top is y=226 which hinges to roof_front's front eave!).
    # On roof_front: y=226 is front eave (Z=+D/2, Y=H), y=333 is ridge (Z=0, Y=H+G_h).
    # From front (+Z) looking at roof_front: top-left is (-W/2, ridge), top-right is (+W/2, ridge),
    # bottom-right is (+W/2, front eave), bottom-left is (-W/2, front eave)!
    quads = [
        ("base", [(-W/2, 0.0, -D/2), (W/2, 0.0, -D/2), (W/2, 0.0, D/2), (-W/2, 0.0, D/2)], PANELS["base"], 0.85, False),
        ("back", [(W/2, H, -D/2), (-W/2, H, -D/2), (-W/2, 0.0, -D/2), (W/2, 0.0, -D/2)], PANELS["back"], 0.82, False),
        ("left", [(-W/2, H, -D/2), (-W/2, H, D/2), (-W/2, 0.0, D/2), (-W/2, 0.0, -D/2)], PANELS["left"], 0.90, False),
        ("right", [(W/2, H, D/2), (W/2, H, -D/2), (W/2, 0.0, -D/2), (W/2, 0.0, D/2)], PANELS["right"], 0.88, False),
        ("front", [(-W/2, H, D/2), (W/2, H, D/2), (W/2, 0.0, D/2), (-W/2, 0.0, D/2)], PANELS["front"], 1.00, False),
        ("roof_back", [(W/2, H + G_h, 0.0), (-W/2, H + G_h, 0.0), (-W/2, H, -D/2), (W/2, H, -D/2)], PANELS["roof_back"], 0.90, False),
        ("roof_front", [(-W/2, H + G_h, 0.0), (W/2, H + G_h, 0.0), (W/2, H, D/2), (-W/2, H, D/2)], PANELS["roof_front"], 1.02, False),
        ("awning", [(-W/2, H + aw_dy, D/2 + aw_dz), (W/2, H + aw_dy, D/2 + aw_dz), (W/2, H, D/2), (-W/2, H, D/2)], PANELS["awning"], 1.04, True),
    ]

    cx, cy = out_size[0] * 0.50, out_size[1] * 0.55
    projected = []
    for name, pts, uv_box, shade, force_show in quads:
        p2d = [project_point(p, yaw, pitch, fov_dist=6.2, scale=scale, cx=cx, cy=cy) for p in pts]
        avg_z = sum(p[2] for p in p2d) / 4.0
        x0, y0 = p2d[0][:2]
        x1, y1 = p2d[1][:2]
        x2, y2 = p2d[2][:2]
        area = (x1 - x0) * (y2 - y0) - (y1 - y0) * (x2 - x0)
        if area > 0 or force_show:
            projected.append((avg_z, name, p2d, uv_box, shade))

    g_left_3d = [(-W/2, H, -D/2), (-W/2, H, D/2), (-W/2, H + G_h, 0.0)]
    g_right_3d = [(W/2, H, D/2), (W/2, H, -D/2), (W/2, H + G_h, 0.0)]

    projected.sort(key=lambda item: item[0])

    canvas = Image.new("RGBA", out_size, (0, 0, 0, 0))

    shadow_pts = [
        project_point((-W/2 - 0.10, 0.0, -D/2 - 0.10), yaw, pitch, fov_dist=6.2, scale=scale, cx=cx, cy=cy)[:2],
        project_point((W/2 + 0.14, 0.0, -D/2 - 0.10), yaw, pitch, fov_dist=6.2, scale=scale, cx=cx, cy=cy)[:2],
        project_point((W/2 + 0.14, 0.0, D/2 + 0.16), yaw, pitch, fov_dist=6.2, scale=scale, cx=cx, cy=cy)[:2],
        project_point((-W/2 - 0.10, 0.0, D/2 + 0.16), yaw, pitch, fov_dist=6.2, scale=scale, cx=cx, cy=cy)[:2],
    ]
    sh_layer = Image.new("RGBA", out_size, (0, 0, 0, 0))
    ImageDraw.Draw(sh_layer).polygon(shadow_pts, fill=(45, 40, 34, 58))
    sh_layer = sh_layer.filter(ImageFilter.GaussianBlur(radius=14))
    canvas = Image.alpha_composite(canvas, sh_layer)

    # Render gables BEFORE roof_front using exact UV triangle crop from uv_sheet
    for g_pts, g_uv, shade_col in [
        (g_left_3d, GABLES["gable_left"], (198, 202, 200, 255)),
        (g_right_3d, GABLES["gable_right"], (186, 190, 188, 255)),
    ]:
        gp2d = [project_point(p, yaw, pitch, fov_dist=6.2, scale=scale, cx=cx, cy=cy)[:2] for p in g_pts]
        area = (gp2d[1][0] - gp2d[0][0]) * (gp2d[2][1] - gp2d[0][1]) - (gp2d[1][1] - gp2d[0][1]) * (gp2d[2][0] - gp2d[0][0])
        if area < 0:
            # Map bounding box of gable triangle from uv_sheet onto gp2d
            gx0 = min(p[0] for p in g_uv)
            gy0 = min(p[1] for p in g_uv)
            gx1 = max(p[0] for p in g_uv)
            gy1 = max(p[1] for p in g_uv)
            g_patch = uv_sheet.crop((gx0, gy0, gx1, gy1)).convert("RGBA")
            gw, gh = g_patch.size
            # Source corners correspond to (bl, br, top-mid)
            # Extend to 4-point quad using extrapolated top-left & top-right
            src_quad = [(0, gh), (gw, gh), (gw, 0), (0, 0)]
            # Extrapolate 4th point of parallelogram in 2D screen space
            mid_base = ((gp2d[0][0] + gp2d[1][0]) * 0.5, (gp2d[0][1] + gp2d[1][1]) * 0.5)
            dx_top = gp2d[2][0] - mid_base[0]
            dy_top = gp2d[2][1] - mid_base[1]
            tl2d = (gp2d[0][0] + dx_top, gp2d[0][1] + dy_top)
            tr2d = (gp2d[1][0] + dx_top, gp2d[1][1] + dy_top)
            dst_quad = [gp2d[0], gp2d[1], tr2d, tl2d]
            coeffs = find_homography(src_quad, dst_quad)
            warped_g = g_patch.transform(out_size, Image.Transform.PERSPECTIVE, coeffs, Image.Resampling.BICUBIC)
            g_mask = Image.new("L", out_size, 0)
            ImageDraw.Draw(g_mask).polygon(gp2d, fill=255)
            warped_g.putalpha(g_mask)
            canvas = Image.alpha_composite(canvas, warped_g)

    for _, name, p2d, (ux0, uy0, ux1, uy1), shade in projected:
        patch = uv_sheet.crop((ux0, uy0, ux1, uy1)).convert("RGBA")
        if shade != 1.0:
            arr = np.array(patch, dtype=np.float32)
            arr[:, :, :3] = np.clip(arr[:, :, :3] * shade, 0, 255)
            patch = Image.fromarray(arr.astype(np.uint8), "RGBA")
        pw, ph = patch.size
        src_pts = [(0, 0), (pw, 0), (pw, ph), (0, ph)]
        dst_pts = [(p[0], p[1]) for p in p2d]
        coeffs = find_homography(src_pts, dst_pts)
        warped = patch.transform(out_size, Image.Transform.PERSPECTIVE, coeffs, Image.Resampling.BICUBIC)
        mask = Image.new("L", out_size, 0)
        ImageDraw.Draw(mask).polygon(dst_pts, fill=255)
        warped.putalpha(mask)
        canvas = Image.alpha_composite(canvas, warped)

    return canvas


def make_camera_projection_guide(uv_sheet):
    guide = Image.new("RGB", (SHEET_SIZE, SHEET_SIZE), (242, 238, 229))
    draw = ImageDraw.Draw(guide)

    for gx in range(32, SHEET_SIZE, 32):
        draw.line([(gx, 0), (gx, SHEET_SIZE)], fill=(230, 224, 212), width=1)
    for gy in range(0, SHEET_SIZE, 32):
        draw.line([(0, gy), (SHEET_SIZE, gy)], fill=(230, 224, 212), width=1)

    font_h = load_font(18, bold=True)
    font_m = load_font(12, bold=True)
    font_s = load_font(11, bold=False)

    draw.rectangle([(36, 32), (988, 92)], fill=(30, 36, 48))
    draw.text((54, 44), "CAMERA PROJECTION SWEET-SPOT & ORTHOGRAPHIC UV RAY GUIDE", fill=(255, 209, 102), font=font_h)
    draw.text((54, 70), "CARTRIDGE #15  ·  LOCKED PROJECTION ANGLE: YAW -32.0° / PITCH +15.0°  ·  6-AXIS UV MAPPING", fill=(195, 202, 214), font=font_s)

    kiosk_3d = render_folded_kiosk_rgba(uv_sheet, out_size=(680, 620), yaw=-32.0, pitch=15.0, scale=232.0)
    guide.paste(kiosk_3d, (172, 165), kiosk_3d)

    coral = (255, 107, 53)
    teal = (46, 196, 182)
    ink = (30, 36, 48)

    stations = [
        ((152, 565), (518, 536), coral, "CAM 01 · +Z FRONT", "UV [254..512, 440..646]"),
        ((152, 310), (355, 445), teal, "CAM 02 · -X LEFT", "UV [70..254, 440..646]"),
        ((870, 525), (625, 355), teal, "CAM 03 · AWNING VISOR", "UV [254..512, 396..440]"),
        ((512, 148), (512, 305), coral, "CAM 04 · +Y ROOF", "UV [696..954, 226..440]"),
    ]
    for (cx, cy), (tx, ty), col, title, sub in stations:
        draw_dashed_line(draw, (cx, cy), (tx, ty - 22), col, width=2, dash=7, gap=5)
        draw_dashed_line(draw, (cx, cy), (tx, ty + 22), col, width=2, dash=7, gap=5)
        draw.line([(cx, cy), (tx, ty)], fill=col, width=2)
        draw.ellipse([(tx - 5, ty - 5), (tx + 5, ty + 5)], fill=col, outline=ink)

        bw, bh = 196, 52
        bx = max(44, min(SHEET_SIZE - bw - 44, cx - bw // 2))
        by = max(112, min(SHEET_SIZE - bh - 44, cy - bh // 2))
        draw.rectangle([(bx, by), (bx + bw, by + bh)], fill=(252, 249, 243), outline=col, width=2)
        draw.text((bx + 12, by + 10), title, fill=ink, font=font_m)
        draw.text((bx + 12, by + 29), sub, fill=(102, 106, 114), font=font_s)

    draw.rectangle([(48, 818), (976, 976)], fill=(252, 249, 243), outline=(182, 176, 162), width=2)
    draw.text((70, 838), "BIDIRECTIONAL 2D <-> 3D PROJECTION PIPELINE", fill=ink, font=font_h)
    steps = [
        ("01. ORTHO CAPTURE", "4 straight-on facade elevations + roof tiles"),
        ("02. UV UNWRAP NET", "Zero-overlap 1024x1024 hinged quad tree"),
        ("03. LIVE STAMPING", "2D click or 3D raycast updates GPU texture"),
        ("04. FOLD & LOCK", "0% flat mat -> 100% kiosk + sweet-spot cam"),
    ]
    sx = 70
    for head, body in steps:
        draw.rectangle([(sx, 878), (sx + 208, 954)], fill=(244, 240, 232), outline=(204, 198, 186), width=1)
        draw.text((sx + 10, 889), head, fill=coral, font=font_m)
        lines = textwrap.wrap(body, width=24)
        for idx, line in enumerate(lines[:2]):
            draw.text((sx + 10, 913 + idx * 17), line, fill=ink, font=font_s)
        sx += 222

    guide.save(os.path.join(ASSETS_DIR, "camera_projection_guide.png"), optimize=True)
    return guide


def make_cover(uv_sheet):
    cover = Image.new("RGB", (1280, 800), (237, 234, 226))
    draw = ImageDraw.Draw(cover)

    draw.rectangle([(0, 0), (638, 800)], fill=(244, 240, 232))
    draw.line([(640, 0), (640, 800)], fill=(208, 202, 190), width=2)

    for gx in range(640, 1280, 40):
        draw.line([(gx, 0), (gx, 800)], fill=(228, 224, 214), width=1)
    for gy in range(0, 800, 40):
        draw.line([(640, gy), (1280, gy)], fill=(228, 224, 214), width=1)

    uv_thumb = uv_sheet.resize((544, 544), Image.Resampling.LANCZOS)
    draw.rectangle([(52, 154), (596, 698)], fill=(214, 209, 198))
    cover.paste(uv_thumb, (46, 148))
    draw.rectangle([(46, 148), (590, 692)], outline=(44, 50, 58), width=2)

    kiosk_3d = render_folded_kiosk_rgba(uv_sheet, out_size=(640, 640), yaw=-32.0, pitch=15.0, scale=248.0)
    cover.paste(kiosk_3d, (640, 96), kiosk_3d)

    font_tag = load_font(12, bold=True)
    font_big = load_font(26, bold=True)
    font_sub = load_font(14, bold=False)

    draw_pill(draw, (46, 40), "CARTRIDGE #15  ·  05 VECTOR & SCALE", (255, 107, 53), (255, 255, 255), font_tag, pad_x=14, pad_y=8)
    draw.text((46, 82), "BRAVO BANANA PAPERCRAFT BENCH", fill=(30, 36, 48), font=font_big)
    draw.text((46, 116), "2D UV DIE-CUT NET  <->  REALTIME 3D FOLDING & PROJECTION", fill=(94, 98, 108), font=font_sub)

    draw_pill(draw, (1234, 40), "WEBGL2  ·  FOLD 100%  ·  YAW -32°", (30, 36, 48), (255, 209, 102), font_tag, pad_x=14, pad_y=8, align="right")

    draw.ellipse([(616, 396), (664, 444)], fill=(255, 107, 53), outline=(255, 255, 255), width=3)
    draw.text((627, 413), "<->", fill=(255, 255, 255), font=font_tag)

    draw_pill(draw, (1234, 718), "CYBER RAMEN & ARCADE KIOSK  ·  STAMP DECALS LIVE", (250, 247, 240), (54, 60, 68), font_tag, pad_x=16, pad_y=10, align="right")

    cover.save(os.path.join(ROOT, "cover.jpg"), quality=94, optimize=True)
    return cover


def main():
    if not os.path.exists(RAW_SOURCE):
        raise FileNotFoundError(f"Missing generated source image: {RAW_SOURCE}")

    shutil.copy2(RAW_SOURCE, RAW_COPY)
    src_img = Image.open(RAW_COPY).convert("RGB")

    uv_sheet = make_uv_diecut_sheet(src_img)
    make_crease_ao_mask()
    make_camera_projection_guide(uv_sheet)
    make_cover(uv_sheet)
    print("Successfully built all assets in", ASSETS_DIR, "and cover.jpg in", ROOT)


if __name__ == "__main__":
    main()
