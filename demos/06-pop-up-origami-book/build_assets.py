#!/usr/bin/env python3
"""
Build asset pipeline for Bravo Banana Cartridge #06: 江南折桂 · 立体绘本 (06-pop-up-origami-book).
Processes the 2 Banana 3 source plates into:
  - assets/layer_01_book_spread.png       (RGBA open washi book spread)
  - assets/layer_02_mountains_back.png     (RGBA die-cut mountains with deckle ivory rim)
  - assets/layer_03_arch_bridge.png        (RGBA die-cut stone arch bridge & willow)
  - assets/layer_04_crimson_pavilion.png   (RGBA die-cut vermilion double-eave pavilion)
  - assets/layer_05_cranes_front.png       (RGBA die-cut soaring cranes, clouds & osmanthus)
  - cover.jpg                              (1280x800 gallery cover)
  - cover-fg.png                           (1280x800 RGBA parallax foreground)
"""

from pathlib import Path
from collections import deque
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)

BRAIN_DIR = Path("/Users/danielpan/.gemini/antigravity/brain/5257396c-3851-4a17-b5e0-6fd78d640ccf")
SRC_BOOK = BRAIN_DIR / "ivory_washi_book_spread_1796920817504.jpg"
SRC_SPRITE = BRAIN_DIR / "jiangnan_papercraft_spritesheet_1796920772947.jpg"

CARDSTOCK_RGB = np.array([251, 247, 238], dtype=np.float32)  # #FBF7EE warm ivory paper
EDGE_BEVEL_RGB = np.array([218, 208, 190], dtype=np.float32)  # subtle cut-thickness edge


def add_paper_grain(rgb: np.ndarray, seed: int = 42, strength: float = 3.2) -> np.ndarray:
    rng = np.random.default_rng(seed)
    h, w, _ = rgb.shape
    noise = rng.normal(0.0, strength, (h, w, 1)).astype(np.float32)
    return np.clip(rgb + noise, 0, 255)


def extract_book_spread(src_path: Path, out_path: Path) -> Image.Image:
    """Crop the open book spread symmetrically around its spine and cleanly isolate RGBA."""
    im = Image.open(src_path).convert("RGB")
    arr = np.array(im, dtype=np.float32)

    # Measured book spine center x=668, cover bounds x=[39..1305], y=[43..715]
    spine_x = 668
    half_w = 636  # symmetric half-width -> 1272px total width
    top, bot = 42, 715
    left = spine_x - half_w
    right = spine_x + half_w

    # Pad gently if left < 0 (here left=32 >= 0, right=1304 <= 1344)
    crop = arr[top:bot, left:right].copy()
    ch, cw, _ = crop.shape

    # Create clean alpha mask with crisp book silhouette (slightly inset 6px from desk border)
    # Detect desk vs cover border along outer 18px perimeter by brightness/color, or clean rounded cover box
    mask = Image.new("L", (cw, ch), 0)
    draw = ImageDraw.Draw(mask)
    # Book cover covers [6..cw-6, 2..ch-2] cleanly
    draw.rounded_rectangle([5, 2, cw - 6, ch - 3], radius=8, fill=255)
    mask_arr = np.array(mask, dtype=np.float32) / 255.0

    # Soften 1px anti-aliased edge
    mask_img = Image.fromarray((mask_arr * 255).astype(np.uint8), "L").filter(ImageFilter.GaussianBlur(0.8))
    alpha = np.array(mask_img, dtype=np.uint8)

    rgba = np.dstack([np.clip(crop, 0, 255).astype(np.uint8), alpha])
    out = Image.fromarray(rgba, "RGBA")
    # Save high-res canonical spread (1272x673 -> resize neatly to 1280x678 for even spine=640)
    out = out.resize((1280, 678), Image.Resampling.LANCZOS)
    out.save(out_path, "PNG", optimize=True)
    return out


def remove_black_bg_and_add_deckle(
    quad_rgb: np.ndarray,
    pad: int = 24,
    scale: float = 1.6,
    border_px: int = 5,
    seed: int = 10,
    keep_interior_holes_above: int = 22,
) -> Image.Image:
    """
    Extract paper-craft layer from matte black background, remove dark fringe,
    and mount onto a crisp warm-ivory deckle-cut cardstock border.
    """
    # Upscale source quadrant first for smoother curves & sharp deckle rim
    h0, w0, _ = quad_rgb.shape
    w1, h1 = int(round(w0 * scale)), int(round(h0 * scale))
    up_img = Image.fromarray(quad_rgb, "RGB").resize((w1, h1), Image.Resampling.LANCZOS)
    rgb = np.array(up_img, dtype=np.float32)

    # Pad canvas so dilated white border never clips
    rgb = np.pad(rgb, ((pad, pad), (pad, pad), (0, 0)), mode="constant", constant_values=0.0)
    h, w, _ = rgb.shape

    mx = rgb.max(axis=2)
    mn = rgb.min(axis=2)
    sat = mx - mn
    # Core opaque foreground mask: removes near-black matte & JPEG fringe while keeping dark charcoal feathers (70+)
    fg = (mx > 36.0) | ((mx > 24.0) & (sat > 14.0))

    # Light morphological closing (3x3) only for 1px pinholes
    fg_img = Image.fromarray((fg.astype(np.uint8) * 255), "L")
    fg_closed = fg_img.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MinFilter(3))
    fg_mask = np.array(fg_closed) > 127

    # Also detect exterior + large interior black holes (e.g. under bridge arch) via flood fill / hole size
    bg_cand = ~fg_mask
    visited = np.zeros((h, w), dtype=bool)
    keep_fg = fg_mask.copy()

    # Keep small enclosed holes filled (pinholes), keep large holes (> keep_interior_holes_above px) transparent
    for sy in range(h):
        for sx in range(w):
            if bg_cand[sy, sx] and not visited[sy, sx]:
                q = deque([(sy, sx)])
                visited[sy, sx] = True
                comp = []
                touches_border = False
                while q:
                    cy, cx = q.popleft()
                    comp.append((cy, cx))
                    if cy == 0 or cy == h - 1 or cx == 0 or cx == w - 1:
                        touches_border = True
                    for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
                        if 0 <= ny < h and 0 <= nx < w and bg_cand[ny, nx] and not visited[ny, nx]:
                            visited[ny, nx] = True
                            q.append((ny, nx))
                if not touches_border and len(comp) < keep_interior_holes_above:
                    for py, px in comp:
                        keep_fg[py, px] = True

    # Remove tiny isolated dust specks (< 25 px) in foreground
    fg_vis = np.zeros((h, w), dtype=bool)
    for sy in range(h):
        for sx in range(w):
            if keep_fg[sy, sx] and not fg_vis[sy, sx]:
                q = deque([(sy, sx)])
                fg_vis[sy, sx] = True
                comp = []
                while q:
                    cy, cx = q.popleft()
                    comp.append((cy, cx))
                    for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
                        if 0 <= ny < h and 0 <= nx < w and keep_fg[ny, nx] and not fg_vis[ny, nx]:
                            fg_vis[ny, nx] = True
                            q.append((ny, nx))
                if len(comp) < 25:
                    for py, px in comp:
                        keep_fg[py, px] = False

    # Build crisp ivory deckle-cut border mask around keep_fg
    fg_u8 = (keep_fg.astype(np.uint8) * 255)
    fg_pil = Image.fromarray(fg_u8, "L")

    # Dilate for cardstock contour (round-ish via iterative 3x3 + 5x5 MaxFilter)
    card_pil = fg_pil.filter(ImageFilter.MaxFilter(border_px * 2 + 1))
    # Smooth cardstock outer contour slightly
    card_smooth = card_pil.filter(ImageFilter.GaussianBlur(1.4))
    card_arr = np.array(card_smooth, dtype=np.float32) / 255.0

    # Add subtle micro-deckle paper irregularity along the outer border edge
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    deckle_wave = (
        0.045 * np.sin(xx * 0.42 + yy * 0.19 + seed)
        + 0.035 * np.cos(yy * 0.51 - xx * 0.27 + seed * 1.7)
    )
    card_alpha = np.clip((card_arr + deckle_wave - 0.42) * 3.6, 0.0, 1.0)

    # Outer 1.5px bevel rim for paper thickness feel
    inner_card = np.array(
        Image.fromarray((card_alpha * 255).astype(np.uint8), "L").filter(ImageFilter.MinFilter(3)),
        dtype=np.float32,
    ) / 255.0
    bevel_factor = np.clip(card_alpha - inner_card, 0.0, 1.0)

    card_rgb = np.ones((h, w, 3), dtype=np.float32) * CARDSTOCK_RGB[None, None, :]
    card_rgb = card_rgb * (1.0 - 0.55 * bevel_factor[:, :, None]) + EDGE_BEVEL_RGB[None, None, :] * (0.55 * bevel_factor[:, :, None])
    card_rgb = add_paper_grain(card_rgb, seed=seed, strength=2.6)

    # De-fringe artwork onto the ivory cardstock:
    # Erode 1px from keep_fg for solid core, keep smooth 1.2px transition over bright/medium pixels only
    core_fg = np.array(fg_pil.filter(ImageFilter.MinFilter(3)), dtype=np.float32) / 255.0
    soft_fg = np.array(fg_pil.filter(ImageFilter.GaussianBlur(0.8)), dtype=np.float32) / 255.0

    # Un-premultiply edge pixels gently (boost rgb where mx is low-medium so black fringe vanishes)
    edge_band = np.clip(soft_fg - core_fg, 0.0, 1.0)
    # Estimate true luminance factor at boundary; avoid boosting pure black holes
    luma_ratio = np.clip(mx / 64.0, 0.0, 1.0)
    art_alpha = np.clip(core_fg + edge_band * luma_ratio * 0.88, 0.0, 1.0)

    # Composite artwork over ivory cardstock
    comp_rgb = art_alpha[:, :, None] * rgb + (1.0 - art_alpha[:, :, None]) * card_rgb
    comp_rgb = np.clip(comp_rgb, 0, 255).astype(np.uint8)
    comp_a = np.clip(np.maximum(card_alpha, art_alpha) * 255.0, 0, 255).astype(np.uint8)

    full = Image.fromarray(np.dstack([comp_rgb, comp_a]), "RGBA")

    # Trim tightly with clean 14px transparent padding
    bbox = full.getbbox()
    if bbox:
        l, t, r, b = bbox
        l = max(0, l - 14)
        t = max(0, t - 14)
        r = min(w, r + 14)
        b = min(h, b + 14)
        full = full.crop((l, t, r, b))

    return full


def perspective_coeffs(src_pts, dst_pts):
    """Compute 8-tuple PIL perspective transform coefficients mapping dst -> src."""
    matrix = []
    for p1, p2 in zip(dst_pts, src_pts):
        matrix.append([p1[0], p1[1], 1, 0, 0, 0, -p2[0] * p1[0], -p2[0] * p1[1]])
        matrix.append([0, 0, 0, p1[0], p1[1], 1, -p2[1] * p1[0], -p2[1] * p1[1]])
    A = np.array(matrix, dtype=np.float64)
    B = np.array(src_pts, dtype=np.float64).reshape(8)
    res = np.linalg.solve(A, B)
    return tuple(res.tolist())


def paste_with_shadow(canvas: Image.Image, layer: Image.Image, xy: tuple[int, int], shadow_offset=(12, 16), blur=12, opacity=0.22):
    """Composite an RGBA pop-up layer onto canvas with a soft directional paper cast shadow."""
    alpha = layer.split()[3]
    shadow_mask = alpha.point(lambda p: int(p * opacity))
    shadow = Image.new("RGBA", layer.size, (46, 36, 26, 0))
    shadow.putalpha(shadow_mask)
    shadow = shadow.filter(ImageFilter.GaussianBlur(blur))

    sx, sy = xy[0] + shadow_offset[0], xy[1] + shadow_offset[1]
    canvas.alpha_composite(shadow, (sx, sy))
    canvas.alpha_composite(layer, xy)


def build_covers(
    book: Image.Image,
    mountains: Image.Image,
    bridge: Image.Image,
    pavilion: Image.Image,
    cranes: Image.Image,
):
    """Compose 1280x800 cover.jpg and 1280x800 cover-fg.png for 2.5D gallery parallax."""
    W, H = 1280, 800

    # Warm washi desk backdrop (#F2ECE1 with subtle warm studio radial gradient)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dx = (xx - W * 0.5) / (W * 0.55)
    dy = (yy - H * 0.48) / (H * 0.55)
    rad = np.clip(np.sqrt(dx * dx + dy * dy), 0.0, 1.4)
    base = np.zeros((H, W, 3), dtype=np.float32)
    base[:, :, 0] = 247 - rad * 15
    base[:, :, 1] = 241 - rad * 17
    base[:, :, 2] = 231 - rad * 20
    base = add_paper_grain(base, seed=77, strength=2.2)
    cover_bg = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8), "RGB").convert("RGBA")

    # Perspective warp the open book spread into clean 3/4 view across lower-center stage
    bw, bh = book.size
    src_pts = [(0, 0), (bw, 0), (bw, bh), (0, bh)]
    dst_pts = [(190, 275), (1090, 275), (1235, 735), (45, 735)]
    coeffs = perspective_coeffs(src_pts, dst_pts)
    warped_book = book.transform((W, H), Image.Transform.PERSPECTIVE, coeffs, Image.Resampling.BICUBIC)

    # Book contact shadow on desk
    bk_alpha = warped_book.split()[3].point(lambda p: int(p * 0.26)).filter(ImageFilter.GaussianBlur(18))
    bk_shadow = Image.new("RGBA", (W, H), (44, 33, 22, 0))
    bk_shadow.putalpha(bk_alpha)
    cover_bg.alpha_composite(bk_shadow, (0, 16))
    cover_bg.alpha_composite(warped_book, (0, 0))

    # Add subtle spine crease darkening down center x=640
    crease = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cdraw = ImageDraw.Draw(crease)
    for ox, a in [(-14, 10), (-8, 18), (-3, 28), (0, 38), (3, 28), (8, 18), (14, 10)]:
        cdraw.line([(640 + ox, 278), (640 + ox, 732)], fill=(70, 52, 36, a), width=3)
    crease = crease.filter(ImageFilter.GaussianBlur(5))
    cover_bg.alpha_composite(crease, (0, 0))

    # Scale & place pop-up layers rising from the open book spread (all bases well inside book bottom edge)
    def fit_layer(img: Image.Image, target_w: int) -> Image.Image:
        tw = target_w
        th = int(round(img.height * (tw / img.width)))
        return img.resize((tw, th), Image.Resampling.LANCZOS)

    mt = fit_layer(mountains, 640)
    br = fit_layer(bridge, 520)
    pv = fit_layer(pavilion, 410)

    paste_with_shadow(cover_bg, mt, (W // 2 - mt.width // 2, 74), shadow_offset=(16, 22), blur=14, opacity=0.18)
    paste_with_shadow(cover_bg, br, (W // 2 - br.width // 2, 168), shadow_offset=(14, 18), blur=12, opacity=0.22)
    paste_with_shadow(cover_bg, pv, (W // 2 - pv.width // 2, 222), shadow_offset=(14, 18), blur=11, opacity=0.24)

    cover_bg.convert("RGB").save(ROOT / "cover.jpg", "JPEG", quality=93, optimize=True)

    # Foreground parallax layer: soaring cranes & auspicious clouds floating forward
    fg = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cr = fit_layer(cranes, 460)
    paste_with_shadow(fg, cr, (W // 2 - cr.width // 2 + 12, 36), shadow_offset=(14, 20), blur=10, opacity=0.18)
    fg.save(ROOT / "cover-fg.png", "PNG", optimize=True)


def main():
    print("Building Cartridge #06 assets...")
    book = extract_book_spread(SRC_BOOK, ASSETS / "layer_01_book_spread.png")
    print("  -> layer_01_book_spread.png", book.size)

    sprite = np.array(Image.open(SRC_SPRITE).convert("RGB"))
    # 2x2 grid quadrants
    tl = sprite[0:512, 0:512]
    tr = sprite[0:512, 512:1024]
    bl = sprite[512:1024, 0:512]
    br = sprite[512:1024, 512:1024]

    mt = remove_black_bg_and_add_deckle(tl, border_px=5, seed=11, keep_interior_holes_above=22)
    mt.save(ASSETS / "layer_02_mountains_back.png", "PNG", optimize=True)
    print("  -> layer_02_mountains_back.png", mt.size)

    br_img = remove_black_bg_and_add_deckle(tr, border_px=5, seed=22, keep_interior_holes_above=22)
    br_img.save(ASSETS / "layer_03_arch_bridge.png", "PNG", optimize=True)
    print("  -> layer_03_arch_bridge.png", br_img.size)

    pv = remove_black_bg_and_add_deckle(bl, border_px=5, seed=33, keep_interior_holes_above=22)
    pv.save(ASSETS / "layer_04_crimson_pavilion.png", "PNG", optimize=True)
    print("  -> layer_04_crimson_pavilion.png", pv.size)

    cr = remove_black_bg_and_add_deckle(br, border_px=5, seed=44, keep_interior_holes_above=22)
    cr.save(ASSETS / "layer_05_cranes_front.png", "PNG", optimize=True)
    print("  -> layer_05_cranes_front.png", cr.size)

    build_covers(book, mt, br_img, pv, cr)
    print("  -> cover.jpg (1280x800) & cover-fg.png (1280x800)")


if __name__ == "__main__":
    main()
