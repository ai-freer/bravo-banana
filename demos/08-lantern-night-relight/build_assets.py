#!/usr/bin/env python3
"""
Build pixel-aligned assets and dramatically relit cover for Bravo Banana #08
(demos/08-lantern-night-relight).

Outputs (inside demos/08-lantern-night-relight/):
  - assets/alley_albedo.jpg       (1440x900) Evenly lit twilight base albedo
  - assets/alley_depth.png        (1440x900) Corridor perspective + local relief depth (near=white, far=black)
  - assets/alley_normal.png       (1440x900) Tangent-space XYZ normal map (OpenGL +X right, +Y up, +Z out)
  - assets/alley_specular_ao.png  (1440x900) Packed R=wet specular, G=crevice AO, B=lattice window glow
  - cover.jpg                     (1280x800) Relit showcase cover matching the WebGL2 shader
"""

import os
from collections import deque
import numpy as np
from PIL import Image, ImageFilter

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
SOURCE_IMG = "/Users/danielpan/.gemini/antigravity/brain/417263c5-f0c6-4819-b1f4-2ccfd3750feb/jiangnan_stone_alley_twilight_1796920777895.jpg"

W, H = 1440, 900
COVER_W, COVER_H = 1280, 800


def gaussian_blur(arr: np.ndarray, radius: float) -> np.ndarray:
    """Fast 2D Gaussian blur via PIL on float32 [0,1] arrays."""
    clipped = np.clip(arr * 255.0, 0, 255).astype(np.uint8)
    im = Image.fromarray(clipped, mode="L").filter(ImageFilter.GaussianBlur(radius=radius))
    return np.asarray(im, dtype=np.float32) / 255.0


def smoothstep(edge0, edge1, x: np.ndarray) -> np.ndarray:
    denom = np.maximum(np.asarray(edge1, dtype=np.float32) - np.asarray(edge0, dtype=np.float32), 1e-6)
    t = np.clip((x - edge0) / denom, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def ellipse_mask(u: np.ndarray, v: np.ndarray, cx: float, cy: float, rx: float, ry: float, softness: float = 0.25) -> np.ndarray:
    d = np.sqrt(((u - cx) / rx) ** 2 + ((v - cy) / ry) ** 2)
    return 1.0 - smoothstep(1.0 - softness, 1.0 + softness, d)


def box_mask(u: np.ndarray, v: np.ndarray, u0: float, u1: float, v0: float, v1: float, pad: float = 0.015) -> np.ndarray:
    mu = smoothstep(u0 - pad, u0 + pad, u) * (1.0 - smoothstep(u1 - pad, u1 + pad, u))
    mv = smoothstep(v0 - pad, v0 + pad, v) * (1.0 - smoothstep(v1 - pad, v1 + pad, v))
    return mu * mv


def build_sky_mask(rgb: np.ndarray, lum: np.ndarray, u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """
    Connected-component flood-fill sky mask starting from top sky & upper archway portal gap.
    Prevents bright plaster walls or carved archway stone from ever being misclassified as sky.
    """
    b_minus_r = rgb[:, :, 2] - rgb[:, :, 0]
    chroma = np.max(rgb, axis=-1) - np.min(rgb, axis=-1)
    # Candidate sky pixels: bright cool twilight sky (lum ~0.65-0.78, B-R ~0.18), upper 50% of frame
    cand = (
        (lum > 0.52)
        & (b_minus_r > 0.115)
        & (chroma < 0.28)
        & (v < 0.48)
        & (u > 0.22)
        & (u < 0.88)
    )

    # Flood fill on half-res grid (720x450) for speed & clean anti-aliased edge
    sh, sw = H // 2, W // 2
    cand_s = cand[::2, ::2]
    visited = np.zeros((sh, sw), dtype=bool)
    q = deque()

    # Seed across top edge (row 2) where candidate holds, plus portal sky opening
    for x in range(int(0.30 * sw), int(0.84 * sw)):
        if cand_s[2, x]:
            visited[2, x] = True
            q.append((2, x))
    # Seed inside archway portal sky (u ~ 0.46..0.58, v ~ 0.38..0.44)
    for y in range(int(0.38 * sh), int(0.45 * sh)):
        for x in range(int(0.46 * sw), int(0.58 * sw)):
            if cand_s[y, x] and not visited[y, x]:
                visited[y, x] = True
                q.append((y, x))

    while q:
        cy, cx = q.popleft()
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < sh and 0 <= nx < sw and not visited[ny, nx] and cand_s[ny, nx]:
                visited[ny, nx] = True
                q.append((ny, nx))

    sky_s = Image.fromarray((visited.astype(np.uint8) * 255), mode="L")
    sky_full = sky_s.resize((W, H), Image.BILINEAR)
    sky = np.asarray(sky_full, dtype=np.float32) / 255.0
    sky = gaussian_blur(sky, 1.2)
    return np.clip(sky, 0.0, 1.0)


def build_depth_map(rgb: np.ndarray, lum: np.ndarray, sky: np.ndarray, u: np.ndarray, v: np.ndarray):
    """
    Construct physically coherent corridor depth (near=1.0, far=0.0):
      1. 3D perspective street canyon (cobblestone floor + receding left/right building walls)
      2. Midground stone archway silhouette with receding open portal behind it
      3. Foreground stone guardian lion + pedestal sculptural volume (tight silhouette)
      4. Foreground right mossy stone steps (smooth bank transition)
      5. Multi-scale local surface relief
    """
    vp_v = 0.555

    # 1. Perspective floor depth (v > vp_v)
    floor_t = np.clip((v - vp_v) / (1.0 - vp_v), 0.0, 1.0)
    floor_depth = 0.14 + 0.82 * (floor_t ** 0.72)
    floor_w = smoothstep(0.53, 0.58, v)
    floor_d = floor_depth * floor_w

    # 2. Perspective side walls (left & right buildings receding toward vanishing point)
    left_t = np.clip((0.49 - u) / 0.49, 0.0, 1.0)
    left_wall_d = (0.18 + 0.76 * (left_t ** 0.78)) * (1.0 - smoothstep(0.42, 0.50, u))

    right_t = np.clip((u - 0.57) / 0.43, 0.0, 1.0)
    right_wall_d = (0.18 + 0.76 * (right_t ** 0.78)) * smoothstep(0.56, 0.64, u)

    corridor_d = np.maximum(floor_d, np.maximum(left_wall_d, right_wall_d))
    corridor_d = np.maximum(corridor_d, 0.16 * (1.0 - sky))

    # 3. Midground carved stone archway (石牌坊)
    left_pillar = box_mask(u, v, 0.386, 0.438, 0.245, 0.710, pad=0.010)
    right_pillar = box_mask(u, v, 0.586, 0.636, 0.240, 0.710, pad=0.010)
    left_finial = box_mask(u, v, 0.396, 0.434, 0.162, 0.255, pad=0.008)
    right_finial = box_mask(u, v, 0.590, 0.628, 0.155, 0.250, pad=0.008)
    lintel = box_mask(u, v, 0.358, 0.665, 0.232, 0.386, pad=0.010)
    arch_geo = np.clip(np.maximum.reduce([left_pillar, right_pillar, left_finial, right_finial, lintel]), 0.0, 1.0)
    arch_stone = arch_geo * (1.0 - sky * 0.96)
    arch_depth = 0.55 + 0.025 * gaussian_blur(lum, 2.0)
    depth = corridor_d * (1.0 - arch_stone) + np.maximum(corridor_d, arch_depth) * arch_stone

    # Open portal inside archway: push background behind archway cleanly back (0.14..0.30)
    portal = box_mask(u, v, 0.440, 0.584, 0.388, 0.695, pad=0.012)
    portal_depth = 0.13 + 0.18 * smoothstep(0.55, 0.70, v)
    depth = depth * (1.0 - portal * 0.86) + np.minimum(depth, portal_depth) * (portal * 0.86)

    # 4. Foreground stone guardian lion + pedestal (tight silhouette)
    lion_head = ellipse_mask(u, v, 0.144, 0.512, 0.062, 0.095, softness=0.20)
    lion_body = ellipse_mask(u, v, 0.132, 0.650, 0.078, 0.115, softness=0.20)
    lion_pedestal = box_mask(u, v, 0.048, 0.232, 0.735, 0.940, pad=0.012)
    lion_region = np.clip(np.maximum.reduce([lion_head, lion_body, lion_pedestal]), 0.0, 1.0)
    # Stone lion is brighter than the dark wooden doorway behind it
    stone_cue = smoothstep(0.14, 0.28, lum)
    lion_sil = np.clip(lion_region * stone_cue, 0.0, 1.0)
    lion_sil = gaussian_blur(lion_sil, 1.8)
    lion_vol = 0.89 + 0.08 * np.clip(lion_head + 0.65 * lion_body + 0.55 * lion_pedestal, 0.0, 1.0)
    depth = depth * (1.0 - lion_sil) + np.maximum(depth, lion_vol) * lion_sil

    # 5. Foreground right mossy stone steps (smooth feathered transition along canal edge)
    steps_edge_u = 0.73 + 0.06 * smoothstep(0.68, 0.98, v)
    steps_mask = smoothstep(steps_edge_u - 0.05, steps_edge_u + 0.05, u) * smoothstep(0.64, 0.74, v)
    steps_d = 0.76 + 0.18 * smoothstep(0.68, 0.98, v)
    depth = depth * (1.0 - steps_mask * 0.5) + np.maximum(depth, steps_d) * (steps_mask * 0.5)

    # 6. Multi-scale local surface relief (cobblestones, lion curls, carved eaves, tiles)
    lum_smooth = gaussian_blur(lum, 12.0)
    relief = (lum - lum_smooth) * 0.085
    depth = np.clip(depth + relief * (1.0 - sky), 0.0, 1.0)

    depth = depth * (1.0 - sky)
    depth = gaussian_blur(depth, 1.1)
    depth = np.clip(depth * (1.0 - sky * 0.99), 0.0, 1.0)

    masks = {
        "lion": lion_sil,
        "arch": arch_stone,
        "portal": portal,
        "steps": steps_mask,
    }
    return depth, masks


def build_normal_map(rgb: np.ndarray, lum: np.ndarray, depth: np.ndarray, sky: np.ndarray, masks: dict, u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """
    Build OpenGL tangent-space XYZ normal map combining macro architectural orientations
    and multi-scale surface relief.
    """
    nx_m = np.zeros_like(lum)
    ny_m = np.zeros_like(lum)
    nz_m = np.ones_like(lum)

    # Floor & canal & steps face UP (+Y)
    floor_zone = smoothstep(0.55, 0.62, v) * smoothstep(0.24, 0.36, u) * (1.0 - smoothstep(0.72, 0.84, u))
    floor_zone = np.maximum(floor_zone, masks["steps"] * 0.85)
    ny_m += 0.58 * floor_zone

    # Left building wall faces RIGHT (+X)
    left_zone = (1.0 - smoothstep(0.32, 0.42, u)) * (1.0 - smoothstep(0.56, 0.72, v)) * (1.0 - masks["lion"])
    nx_m += 0.52 * left_zone

    # Right building wall faces LEFT (-X)
    right_zone = smoothstep(0.64, 0.74, u) * (1.0 - smoothstep(0.56, 0.72, v))
    nx_m -= 0.52 * right_zone

    # Stone lion sculptural curvature
    lion_dx = (u - 0.138) / 0.085
    lion_dy = (0.620 - v) / 0.240
    nx_m += masks["lion"] * np.clip(lion_dx, -0.65, 0.65) * 0.55
    ny_m += masks["lion"] * np.clip(lion_dy, -0.45, 0.45) * 0.30

    l_fine = gaussian_blur(lum, 0.7)
    l_med = gaussian_blur(lum, 2.0)
    l_coarse = gaussian_blur(lum, 4.8)

    def central_grad(arr):
        gx = np.zeros_like(arr)
        gy = np.zeros_like(arr)
        gx[:, 1:-1] = (arr[:, 2:] - arr[:, :-2]) * 0.5
        gy[1:-1, :] = (arr[2:, :] - arr[:-2, :]) * 0.5
        return gx, gy

    gx_f, gy_f = central_grad(l_fine)
    gx_m, gy_m = central_grad(l_med)
    gx_c, gy_c = central_grad(l_coarse)
    gx_d, gy_d = central_grad(depth)

    canal_mask = box_mask(u, v, 0.58, 0.84, 0.57, 0.83, pad=0.03) * smoothstep(0.18, 0.40, 0.35 - lum)
    micro_atten = (1.0 - sky) * (1.0 - 0.72 * canal_mask)

    slope_x = (gx_f * 10.5 + gx_m * 14.0 + gx_c * 9.0 + gx_d * 20.0) * micro_atten
    slope_y = (gy_f * 10.5 + gy_m * 14.0 + gy_c * 9.0 + gy_d * 20.0) * micro_atten

    yy = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    water_wave = np.sin(yy * 280.0 + u * 24.0) * 0.08 * canal_mask

    nx = nx_m - slope_x
    ny = ny_m + slope_y + water_wave
    nz = nz_m * 1.15

    nx = nx * (1.0 - sky)
    ny = ny * (1.0 - sky)
    nz = nz * (1.0 - sky) + sky

    norm = np.sqrt(nx * nx + ny * ny + nz * nz + 1e-8)
    nx /= norm
    ny /= norm
    nz /= norm

    normal_rgb = np.stack([nx * 0.5 + 0.5, ny * 0.5 + 0.5, nz * 0.5 + 0.5], axis=-1)
    return np.clip(normal_rgb, 0.0, 1.0)


def build_specular_ao_glow(rgb: np.ndarray, lum: np.ndarray, sky: np.ndarray, masks: dict, u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """
    Packed 3-channel auxiliary map:
      R = Wet cobblestone / puddle / canal specular reflectivity
      G = Multi-scale crevice Ambient Occlusion (AO)
      B = Warm interior lattice window glow mask
    """
    alley_floor = box_mask(u, v, 0.25, 0.78, 0.57, 1.0, pad=0.05)
    smooth_puddle = 1.0 - smoothstep(0.012, 0.055, np.abs(lum - gaussian_blur(lum, 2.5)))
    # Emphasize specular on foreground puddles (v > 0.70) & center flagstones
    puddle_boost = box_mask(u, v, 0.35, 0.58, 0.72, 0.87, pad=0.04) * smooth_puddle
    wet_cobble = alley_floor * (0.36 + 0.52 * smooth_puddle * smoothstep(0.18, 0.45, lum)) + 0.35 * puddle_boost

    canal = box_mask(u, v, 0.59, 0.85, 0.57, 0.84, pad=0.03) * (1.0 - smoothstep(0.24, 0.36, lum))
    stone_sheen = (masks["lion"] * 0.42 + masks["arch"] * 0.32) * smoothstep(0.22, 0.42, lum)
    specular = np.clip(np.maximum.reduce([wet_cobble, canal * 0.90, stone_sheen]) * (1.0 - sky), 0.04, 1.0)

    l_med = gaussian_blur(lum, 10.0)
    l_wide = gaussian_blur(lum, 28.0)
    crevice = 0.84 + 2.2 * (lum - l_med) + 0.9 * (l_med - l_wide)
    ao = np.clip(crevice, 0.16, 1.0)
    eave_shadow = 1.0 - 0.25 * (1.0 - smoothstep(0.05, 0.25, lum))
    ao = np.clip(ao * eave_shadow * (1.0 - sky) + sky, 0.14, 1.0)

    # Lattice window panes (warm dark wood frames, excluding stone & plaster)
    warm_wood = smoothstep(-0.01, 0.04, rgb[:, :, 0] - rgb[:, :, 2]) * (1.0 - smoothstep(0.18, 0.29, lum))
    win_l_upper = box_mask(u, v, 0.01, 0.10, 0.02, 0.24, pad=0.012)
    win_l_mid = box_mask(u, v, 0.245, 0.308, 0.315, 0.435, pad=0.010)
    win_r_upper = box_mask(u, v, 0.795, 0.905, 0.11, 0.22, pad=0.012)
    win_r_lower = box_mask(u, v, 0.825, 0.928, 0.33, 0.47, pad=0.012)
    win_dist_l = box_mask(u, v, 0.455, 0.488, 0.455, 0.555, pad=0.008)
    win_regions = np.clip(
        0.70 * win_l_upper + 1.0 * win_l_mid + 0.80 * win_r_upper + 0.95 * win_r_lower + 0.65 * win_dist_l,
        0.0,
        1.0,
    )
    window_glow = np.clip(win_regions * warm_wood * (1.0 - sky) * (1.0 - masks["lion"]), 0.0, 1.0)
    window_glow = gaussian_blur(window_glow, 1.6)

    return np.stack([specular, ao, window_glow], axis=-1)


def render_cover_relight(
    albedo: np.ndarray,
    depth: np.ndarray,
    normal_rgb: np.ndarray,
    spec_ao_glow: np.ndarray,
    u: np.ndarray,
    v: np.ndarray,
) -> np.ndarray:
    """
    Software reference matching the WebGL2 relighting shader to produce a dramatic 1280x800 cover.jpg.
    """
    n = normal_rgb * 2.0 - 1.0
    n_len = np.sqrt(np.sum(n * n, axis=-1, keepdims=True) + 1e-8)
    n = n / n_len

    spec_mask = spec_ao_glow[:, :, 0]
    ao = spec_ao_glow[:, :, 1]
    win_glow = spec_ao_glow[:, :, 2]
    is_sky = 1.0 - smoothstep(0.01, 0.06, depth)

    vx = (0.5 - u) * 0.4
    vy = (v - 0.5) * 0.4
    vz = np.ones_like(u)
    v_norm = np.sqrt(vx * vx + vy * vy + vz * vz)
    vx, vy, vz = vx / v_norm, vy / v_norm, vz / v_norm

    # Hero Lantern suspended in the open alley space in front of the archway
    lx, ly, lz = 0.48, 0.58, 0.82

    dx = (lx - u) * 1.6
    dy = (v - ly) * 1.0
    dz = np.clip(lz - depth, -0.35, 1.2)
    dist2 = dx * dx + dy * dy + dz * dz + 0.018
    dist = np.sqrt(dist2)
    ldx, ldy, ldz = dx / dist, dy / dist, dz / dist

    ndotl = np.clip(n[:, :, 0] * ldx + n[:, :, 1] * ldy + n[:, :, 2] * ldz, -0.2, 1.0)
    diffuse = np.clip((ndotl + 0.16) / 1.16, 0.0, 1.0)
    atten = 1.0 / (1.0 + 3.0 * dist2)

    shadow = np.ones_like(u)
    for step_t in [0.035, 0.075, 0.125]:
        su = np.clip((u + (lx - u) * step_t) * (W - 1), 0, W - 1).astype(np.int32)
        sv = np.clip((v + (ly - v) * step_t) * (H - 1), 0, H - 1).astype(np.int32)
        sample_d = depth[sv, su]
        ray_d = depth + (lz - depth) * step_t
        occ = smoothstep(0.018, 0.088, sample_d - ray_d)
        shadow *= (1.0 - 0.26 * occ)

    hx, hy, hz = ldx + vx, ldy + vy, ldz + vz
    h_len = np.sqrt(hx * hx + hy * hy + hz * hz + 1e-8)
    hx, hy, hz = hx / h_len, hy / h_len, hz / h_len
    ndoth = np.clip(n[:, :, 0] * hx + n[:, :, 1] * hy + n[:, :, 2] * hz, 0.0, 1.0)
    spec = (ndoth ** 24.0) * spec_mask * atten * 2.2 * shadow

    # Secondary gentle warm fill near foreground stone lion so its face & mane glint dramatically
    lx2, ly2, lz2 = 0.24, 0.56, 0.96
    dx2, dy2, dz2 = (lx2 - u) * 1.6, (v - ly2) * 1.0, np.clip(lz2 - depth, -0.3, 1.0)
    d2_2 = dx2 * dx2 + dy2 * dy2 + dz2 * dz2 + 0.025
    d2 = np.sqrt(d2_2)
    ndotl2 = np.clip(n[:, :, 0] * (dx2 / d2) + n[:, :, 1] * (dy2 / d2) + n[:, :, 2] * (dz2 / d2), 0.0, 1.0)
    atten2 = 0.42 / (1.0 + 4.8 * d2_2)

    # Cool moonlight rim from upper sky
    mx, my, mz = 0.22, 0.72, 0.65
    m_diff = np.clip(n[:, :, 0] * mx + n[:, :, 1] * my + n[:, :, 2] * mz, 0.0, 1.0)

    warm_col = np.array([1.0, 0.61, 0.23], dtype=np.float32)
    moon_col = np.array([0.16, 0.26, 0.45], dtype=np.float32)
    amb_col = np.array([0.045, 0.068, 0.12], dtype=np.float32)

    lit = (
        albedo * (
            amb_col[None, None, :] * ao[:, :, None]
            + moon_col[None, None, :] * (0.30 * m_diff[:, :, None] * ao[:, :, None])
            + warm_col[None, None, :] * (
                (3.15 * diffuse * atten * shadow + 1.65 * ndotl2 * atten2) * ao
            )[:, :, None]
        )
        + warm_col[None, None, :] * spec[:, :, None]
        + np.array([1.0, 0.56, 0.18], dtype=np.float32)[None, None, :] * (win_glow[:, :, None] * 0.95)
    )

    night_sky = albedo * np.array([0.13, 0.19, 0.34], dtype=np.float32)[None, None, :]
    out = lit * (1.0 - is_sky[:, :, None]) + night_sky * is_sky[:, :, None]

    # Volumetric lantern halo + delicate warm lantern orb at (lx, ly)
    r_screen = np.sqrt(((u - lx) * 1.6) ** 2 + (v - ly) ** 2)
    halo = np.exp(-r_screen * 4.8) * 0.42 + np.exp(-r_screen * 16.0) * 0.58
    core = np.exp(-(r_screen / 0.020) ** 2)
    out += warm_col[None, None, :] * halo[:, :, None]
    out += np.array([1.0, 0.92, 0.74], dtype=np.float32)[None, None, :] * (core[:, :, None] * 0.95)

    # Floating firefly embers
    rng = np.random.default_rng(42)
    for _ in range(38):
        fx = rng.uniform(0.16, 0.88)
        fy = rng.uniform(0.28, 0.88)
        fr = rng.uniform(0.0022, 0.0052)
        fb = rng.uniform(0.35, 1.0)
        d_f = np.sqrt(((u - fx) * 1.6) ** 2 + (v - fy) ** 2)
        glow_f = np.exp(-(d_f / fr) ** 2) * fb
        out += np.array([1.0, 0.74, 0.30], dtype=np.float32)[None, None, :] * glow_f[:, :, None]

    # ACES tone map + subtle vignette
    out = (out * (2.51 * out + 0.03)) / (out * (2.43 * out + 0.59) + 0.14)
    vig = 1.0 - 0.32 * ((u - 0.5) ** 2 + (v - 0.5) ** 2)
    out = np.clip(out * vig[:, :, None], 0.0, 1.0)
    return out


def main():
    os.makedirs(ASSETS_DIR, exist_ok=True)
    if not os.path.exists(SOURCE_IMG):
        raise FileNotFoundError(f"Source image missing: {SOURCE_IMG}")

    src = Image.open(SOURCE_IMG).convert("RGB")
    cropped = src.crop((36, 0, 1246, 756)).resize((W, H), Image.LANCZOS)
    albedo_arr = np.asarray(cropped, dtype=np.float32) / 255.0
    lum = 0.299 * albedo_arr[:, :, 0] + 0.587 * albedo_arr[:, :, 1] + 0.114 * albedo_arr[:, :, 2]

    uu = np.linspace(0.0, 1.0, W, dtype=np.float32)[None, :]
    vv = np.linspace(0.0, 1.0, H, dtype=np.float32)[:, None]
    u = np.broadcast_to(uu, (H, W))
    v = np.broadcast_to(vv, (H, W))

    sky = build_sky_mask(albedo_arr, lum, u, v)
    depth, masks = build_depth_map(albedo_arr, lum, sky, u, v)
    normal_rgb = build_normal_map(albedo_arr, lum, depth, sky, masks, u, v)
    spec_ao_glow = build_specular_ao_glow(albedo_arr, lum, sky, masks, u, v)

    albedo_path = os.path.join(ASSETS_DIR, "alley_albedo.jpg")
    cropped.save(albedo_path, quality=94, subsampling=0)

    depth_u8 = np.clip(depth * 255.0, 0, 255).astype(np.uint8)
    depth_path = os.path.join(ASSETS_DIR, "alley_depth.png")
    Image.fromarray(np.stack([depth_u8, depth_u8, depth_u8], axis=-1), mode="RGB").save(depth_path, optimize=True)

    normal_u8 = np.clip(normal_rgb * 255.0, 0, 255).astype(np.uint8)
    normal_path = os.path.join(ASSETS_DIR, "alley_normal.png")
    Image.fromarray(normal_u8, mode="RGB").save(normal_path, optimize=True)

    spec_u8 = np.clip(spec_ao_glow * 255.0, 0, 255).astype(np.uint8)
    spec_path = os.path.join(ASSETS_DIR, "alley_specular_ao.png")
    Image.fromarray(spec_u8, mode="RGB").save(spec_path, optimize=True)

    cover_arr = render_cover_relight(albedo_arr, depth, normal_rgb, spec_ao_glow, u, v)
    cover_img = Image.fromarray(np.clip(cover_arr * 255.0, 0, 255).astype(np.uint8), mode="RGB")
    cover_img = cover_img.resize((COVER_W, COVER_H), Image.LANCZOS)
    cover_path = os.path.join(BASE_DIR, "cover.jpg")
    cover_img.save(cover_path, quality=93, subsampling=0)

    print("Generated assets successfully:")
    for p in [albedo_path, depth_path, normal_path, spec_path, cover_path]:
        im = Image.open(p)
        print(f"  {os.path.relpath(p, BASE_DIR)}: {im.size} ({os.path.getsize(p)} bytes)")


if __name__ == "__main__":
    main()
