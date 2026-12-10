#!/usr/bin/env python3
"""Asset builder for Bravo Banana Cartridge #12: 华州灯影 · 牵线戏台."""

from collections import deque
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

ROOT = Path(__file__).resolve().parent
ASSETS_DIR = ROOT / "assets"

STAGE_SRC = Path(
    "/Users/danielpan/.gemini/antigravity/brain/dc9455e0-3abf-4e48-a28e-af9da15ace6e/"
    "huazhou_shadow_stage_screen_1796921662649.jpg"
)
PUPPET_SRC = Path(
    "/Users/danielpan/.gemini/antigravity/brain/dc9455e0-3abf-4e48-a28e-af9da15ace6e/"
    "huazhou_shadow_puppet_sprite_kit_1796921695789.jpg"
)

# Verified non-overlapping crop regions on (1248, 832) sprite kit
PART_CROPS = {
    "puppet_head.png": (32, 40, 448, 404),
    "puppet_torso.png": (504, 44, 752, 420),
    "puppet_arm_front.png": (804, 132, 1176, 348),
    "puppet_weapon_sleeve.png": (184, 420, 652, 784),
    "puppet_legs_skirt.png": (656, 392, 1108, 816),
}


def flood_exterior_white(neutral_white: np.ndarray) -> np.ndarray:
    """Return boolean mask of white pixels reachable from crop borders."""
    h, w = neutral_white.shape
    ext = np.zeros((h, w), dtype=bool)
    q = deque()
    for x in range(w):
        if neutral_white[0, x]:
            ext[0, x] = True
            q.append((0, x))
        if neutral_white[h - 1, x] and not ext[h - 1, x]:
            ext[h - 1, x] = True
            q.append((h - 1, x))
    for y in range(h):
        if neutral_white[y, 0] and not ext[y, 0]:
            ext[y, 0] = True
            q.append((y, 0))
        if neutral_white[y, w - 1] and not ext[y, w - 1]:
            ext[y, w - 1] = True
            q.append((y, w - 1))
    while q:
        cy, cx = q.popleft()
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < h and 0 <= nx < w and neutral_white[ny, nx] and not ext[ny, nx]:
                ext[ny, nx] = True
                q.append((ny, nx))
    return ext


def large_interior_holes(interior_white: np.ndarray, min_area: int = 1800) -> np.ndarray:
    """Identify large enclosed white regions (e.g. hollow-carved face cheek)."""
    h, w = interior_white.shape
    vis = np.zeros((h, w), dtype=bool)
    large = np.zeros((h, w), dtype=bool)
    for y in range(h):
        for x in range(w):
            if interior_white[y, x] and not vis[y, x]:
                q = deque([(y, x)])
                vis[y, x] = True
                pts = [(y, x)]
                while q:
                    cy, cx = q.popleft()
                    for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
                        if 0 <= ny < h and 0 <= nx < w and interior_white[ny, nx] and not vis[ny, nx]:
                            vis[ny, nx] = True
                            q.append((ny, nx))
                            pts.append((ny, nx))
                if len(pts) >= min_area:
                    for py, px in pts:
                        large[py, px] = True
    return large


def extract_translucent_part(crop_rgb: Image.Image, keep_face_parchment: bool = False) -> Image.Image:
    """Convert white background & filigree holes to transparent RGBA with halo decontamination."""
    arr = np.array(crop_rgb.convert("RGB"), dtype=np.float32)
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    cmin = np.minimum(np.minimum(r, g), b)
    cmax = np.maximum(np.maximum(r, g), b)
    sat = cmax - cmin
    lum = 0.299 * r + 0.587 * g + 0.114 * b

    # Neutral bright pixels (background + filigree cutouts)
    neutral = (sat < 26.0) & (cmin > 218.0)
    exterior = flood_exterior_white(neutral)
    interior = neutral & (~exterior)

    # Smooth alpha ramp on neutral/near-white transitions
    # Fully opaque when lum <= 198 or sat >= 28; smoothly fades to 0 by cmin >= 242
    t_white = np.clip((cmin - 196.0) / (242.0 - 196.0), 0.0, 1.0)
    t_sat = np.clip(1.0 - sat / 30.0, 0.0, 1.0)
    hole_strength = t_white * t_sat
    alpha = 1.0 - hole_strength

    # Ensure exterior white is cleanly zeroed
    alpha[exterior & (cmin > 224.0)] = 0.0
    # Ensure interior filigree cutouts are crisp transparent perforations
    alpha[interior & (cmin > 228.0)] = 0.0

    # For the warrior's hollow-carved face cheek, leave subtle warm parchment translucency
    # so it reads clearly against both bright paper and dark peel backdrop.
    face_mask = None
    if keep_face_parchment:
        face_mask = large_interior_holes(interior & (cmin > 224.0), min_area=1800)
        alpha[face_mask] = np.maximum(alpha[face_mask], 0.18)

    # Decontaminate edge RGB against white background so dark outlines have no white halo
    safe_alpha = np.maximum(alpha, 0.08)[:, :, None]
    fg = (arr - (1.0 - alpha[:, :, None]) * 255.0) / safe_alpha
    fg = np.clip(fg, 0.0, 255.0)

    if face_mask is not None:
        # Warm parchment tint for the face area
        fg[face_mask, 0] = 252.0
        fg[face_mask, 1] = 238.0
        fg[face_mask, 2] = 210.0

    # Zero RGB on fully transparent pixels for clean PNG compression
    fg[alpha < 0.01] = 0.0

    rgba = np.dstack([fg, np.clip(alpha * 255.0, 0.0, 255.0)]).astype(np.uint8)
    out = Image.fromarray(rgba, mode="RGBA")

    # Trim transparent margins with 8px padding
    bbox = out.getbbox()
    if bbox:
        pad = 8
        x0 = max(0, bbox[0] - pad)
        y0 = max(0, bbox[1] - pad)
        x1 = min(out.width, bbox[2] + pad)
        y1 = min(out.height, bbox[3] + pad)
        out = out.crop((x0, y0, x1, y1))
    return out


def build_stage_screen() -> Image.Image:
    """Process stage screen image with warm #0C0806 outer vignette."""
    im = Image.open(STAGE_SRC).convert("RGB")
    arr = np.array(im, dtype=np.float32)
    h, w = arr.shape[:2]

    # Subtle outer vignette into #0C0806 (12, 8, 6) at extreme studio edges
    yy, xx = np.mgrid[0:h, 0:w]
    dx = np.abs(xx - w * 0.5) / (w * 0.5)
    dy = np.abs(yy - h * 0.5) / (h * 0.5)
    edge = np.maximum((dx - 0.88) / 0.12, (dy - 0.90) / 0.10)
    edge = np.clip(edge, 0.0, 1.0) ** 1.5
    bg = np.array([12.0, 8.0, 6.0], dtype=np.float32)
    arr = arr * (1.0 - edge[:, :, None] * 0.85) + bg * (edge[:, :, None] * 0.85)

    out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGB")
    out.save(ASSETS_DIR / "stage_screen.jpg", "JPEG", quality=92, optimize=True)
    return out


def fit_cover_crop(im: Image.Image, target_w: int, target_h: int) -> Image.Image:
    """Scale and center-crop image to exact target_w x target_h."""
    src_ratio = im.width / im.height
    dst_ratio = target_w / target_h
    if src_ratio > dst_ratio:
        new_h = target_h
        new_w = round(target_h * src_ratio)
    else:
        new_w = target_w
        new_h = round(target_w / src_ratio)
    resized = im.resize((new_w, new_h), Image.Resampling.LANCZOS)
    left = (new_w - target_w) // 2
    top = (new_h - target_h) // 2
    return resized.crop((left, top, left + target_w, top + target_h))


def rotate_about_pivot(
    part: Image.Image, pivot_xy: tuple[float, float], angle_deg: float, scale: float = 1.0
) -> tuple[Image.Image, tuple[float, float]]:
    """Scale and rotate an RGBA part around a local pivot, returning image and pivot offset."""
    sw = max(1, round(part.width * scale))
    sh = max(1, round(part.height * scale))
    scaled = part.resize((sw, sh), Image.Resampling.LANCZOS)
    px, py = pivot_xy[0] * scale, pivot_xy[1] * scale

    pad = max(sw, sh)
    canvas = Image.new("RGBA", (sw + pad * 2, sh + pad * 2), (0, 0, 0, 0))
    canvas.paste(scaled, (pad, pad))
    cx, cy = pad + px, pad + py
    rotated = canvas.rotate(
        -angle_deg,
        resample=Image.Resampling.BICUBIC,
        center=(cx, cy),
        expand=False,
    )
    return rotated, (cx, cy)


def paste_at_joint(
    dst: Image.Image, part: Image.Image, part_pivot: tuple[float, float], world_xy: tuple[float, float],
    angle_deg: float, scale: float
) -> None:
    """Composite an RGBA part so its local pivot aligns with world_xy."""
    rot, (cx, cy) = rotate_about_pivot(part, part_pivot, angle_deg, scale)
    dx = round(world_xy[0] - cx)
    dy = round(world_xy[1] - cy)
    dst.alpha_composite(rot, (dx, dy))


def draw_bamboo_rod(draw: ImageDraw.ImageDraw, x0: float, y0: float, x1: float, y1: float) -> None:
    """Draw a slender traditional bamboo control rod with brass ferrule and twine knot."""
    # Soft drop shadow
    draw.line([(x0 + 3, y0 + 4), (x1 + 3, y1 + 4)], fill=(20, 12, 8, 90), width=6)
    # Main bamboo shaft
    draw.line([(x0, y0), (x1, y1)], fill=(196, 152, 86, 235), width=4)
    # Highlight edge
    draw.line([(x0 - 1, y0), (x1 - 1, y1)], fill=(240, 206, 138, 210), width=1)
    # Bamboo nodes along rod
    for t in (0.32, 0.68):
        nx = x0 + (x1 - x0) * t
        ny = y0 + (y1 - y0) * t
        draw.ellipse((nx - 3, ny - 3, nx + 3, ny + 3), fill=(138, 92, 42, 240))
    # Joint binding ring & handle grip
    draw.ellipse((x0 - 5, y0 - 5, x0 + 5, y0 + 5), fill=(214, 168, 72, 245), outline=(60, 32, 16, 230), width=1)
    draw.ellipse((x1 - 6, y1 - 6, x1 + 6, y1 + 6), fill=(122, 62, 30, 245), outline=(235, 190, 118, 230), width=2)


def build_covers(stage_im: Image.Image, parts: dict[str, Image.Image]) -> None:
    """Build 1280x800 cover.jpg (stage + soft shadow) and cover-fg.png (floating RGBA puppet)."""
    w, h = 1280, 800
    cover_bg = fit_cover_crop(stage_im, w, h).convert("RGBA")

    # Subtle warm oil-lamp glow boost in center of paper screen
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    g_arr = np.zeros((h, w, 4), dtype=np.float32)
    yy, xx = np.mgrid[0:h, 0:w]
    dist = np.sqrt(((xx - w * 0.5) / 360.0) ** 2 + ((yy - h * 0.44) / 230.0) ** 2)
    radial = np.clip(1.0 - dist, 0.0, 1.0) ** 1.8
    g_arr[:, :, 0] = 255.0
    g_arr[:, :, 1] = 198.0
    g_arr[:, :, 2] = 112.0
    g_arr[:, :, 3] = radial * 54.0
    glow = Image.fromarray(g_arr.astype(np.uint8), mode="RGBA")
    cover_bg = Image.alpha_composite(cover_bg, glow)

    # Assemble puppet hero in dynamic 亮相 martial pose onto transparent cover-fg
    fg = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    scale = 0.70
    hip_xy = (636.0, 470.0)
    shoulder_f_xy = (615.0, 344.0)
    shoulder_b_xy = (644.0, 338.0)
    neck_xy = (639.0, 304.0)

    head = parts["puppet_head.png"]
    torso = parts["puppet_torso.png"]
    arm_f = parts["puppet_arm_front.png"]
    arm_w = parts["puppet_weapon_sleeve.png"]
    legs = parts["puppet_legs_skirt.png"]

    # Back arm (sword & sleeve) raised dynamically high in martial guard
    paste_at_joint(
        fg, arm_w, (108.0, 53.0),
        shoulder_b_xy, angle_deg=-48, scale=scale
    )
    # Lower legs & armored skirt
    paste_at_joint(
        fg, legs, (legs.width * 0.55, legs.height * 0.11),
        hip_xy, angle_deg=-3, scale=scale
    )
    # Armored torso (waist belt aligns over legs belt)
    paste_at_joint(
        fg, torso, (torso.width * 0.50, torso.height * 0.76),
        hip_xy, angle_deg=2, scale=scale
    )
    # Profile warrior head with pheasant feathers
    paste_at_joint(
        fg, head, (head.width * 0.72, head.height * 0.90),
        neck_xy, angle_deg=-2, scale=scale
    )
    # Front open-hand arm poised lower-forward, well clear of sword hilt
    paste_at_joint(
        fg, arm_f, (34.2, 45.2),
        shoulder_f_xy, angle_deg=44, scale=scale
    )

    # Add 3 slender bamboo control rods attached to head/neck, front wrist, and sword hilt
    rod_overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(rod_overlay)
    import math
    def rot_pt(pivot, pt, ang_deg, world):
        rad = math.radians(ang_deg)
        vx = (pt[0] - pivot[0]) * scale
        vy = (pt[1] - pivot[1]) * scale
        rx = vx * math.cos(rad) - vy * math.sin(rad)
        ry = vx * math.sin(rad) + vy * math.cos(rad)
        return (world[0] + rx, world[1] + ry)

    wrist_f = rot_pt((34.2, 45.2), (248.0, 72.0), 44, shoulder_f_xy)
    wrist_w = rot_pt((108.0, 53.0), (166.0, 250.0), -48, shoulder_b_xy)
    draw_bamboo_rod(draw, neck_xy[0] + 4, neck_xy[1] + 10, neck_xy[0] - 28, 765)
    draw_bamboo_rod(draw, wrist_f[0], wrist_f[1], wrist_f[0] + 44, 760)
    draw_bamboo_rod(draw, wrist_w[0], wrist_w[1], wrist_w[0] + 66, 755)
    fg = Image.alpha_composite(fg, rod_overlay)

    # Create soft diffused shadow on cover_bg from fg alpha for optical depth
    shadow_alpha = fg.split()[3]
    shadow = Image.new("RGBA", (w, h), (28, 14, 6, 0))
    shadow_arr = np.array(shadow_alpha, dtype=np.float32) * 0.42
    s_rgba = np.zeros((h, w, 4), dtype=np.uint8)
    s_rgba[:, :, 0] = 36
    s_rgba[:, :, 1] = 16
    s_rgba[:, :, 2] = 6
    s_rgba[:, :, 3] = np.clip(shadow_arr, 0, 255).astype(np.uint8)
    shadow = Image.fromarray(s_rgba, mode="RGBA").filter(ImageFilter.GaussianBlur(radius=9))
    cover_bg.alpha_composite(shadow, (14, 12))

    # Boost slight warmth on cover_bg and save
    cover_rgb = ImageEnhance.Color(cover_bg.convert("RGB")).enhance(1.06)
    cover_rgb.save(ROOT / "cover.jpg", "JPEG", quality=92, optimize=True)
    fg.save(ROOT / "cover-fg.png", "PNG", optimize=True)


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    stage_im = build_stage_screen()
    print(f"stage_screen.jpg: {stage_im.size}")

    sprite_sheet = Image.open(PUPPET_SRC).convert("RGB")
    parts: dict[str, Image.Image] = {}
    for fname, box in PART_CROPS.items():
        crop = sprite_sheet.crop(box)
        part_rgba = extract_translucent_part(crop, keep_face_parchment=(fname == "puppet_head.png"))
        out_path = ASSETS_DIR / fname
        part_rgba.save(out_path, "PNG", optimize=True)
        parts[fname] = part_rgba
        print(f"{fname}: {part_rgba.size} ({part_rgba.mode})")

    build_covers(stage_im, parts)
    print("cover.jpg and cover-fg.png built at 1280x800.")


if __name__ == "__main__":
    main()
