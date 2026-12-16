#!/usr/bin/env python3
"""
MORN1NGST4R — Reproducible Computational Portrait & Animation Generator
Uses only Python stdlib + NumPy + ImageMagick (`magick`) + FFmpeg (`ffmpeg`).
Reads real portrait inputs from rice-lab/inputs/ without modifying source files.
"""

import math
import os
import subprocess
import tempfile
from pathlib import Path
import numpy as np

ROOT = Path("/home/adibayu/Projects/Adibayuluthfiansyah/rice-lab")
INPUTS = ROOT / "inputs"
ASSETS = ROOT / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)


def load_gray(path: Path, w: int, h: int) -> np.ndarray:
    """Load an image as float32 grayscale [0, 1] resized to (h, w) via ImageMagick."""
    cmd = [
        "magick", str(path),
        "-background", "black", "-alpha", "remove", "-alpha", "off",
        "-resize", f"{w}x{h}!",
        "-colorspace", "Gray", "-depth", "8", "gray:-"
    ]
    raw = subprocess.check_output(cmd)
    return np.frombuffer(raw, dtype=np.uint8).reshape((h, w)).astype(np.float32) / 255.0


def load_alpha(path: Path, w: int, h: int) -> np.ndarray:
    """Extract alpha channel as float32 [0, 1] resized to (h, w)."""
    cmd = [
        "magick", str(path),
        "-alpha", "extract",
        "-resize", f"{w}x{h}!",
        "-depth", "8", "gray:-"
    ]
    raw = subprocess.check_output(cmd)
    return np.frombuffer(raw, dtype=np.uint8).reshape((h, w)).astype(np.float32) / 255.0


def save_rgb_png(arr: np.ndarray, out_path: Path) -> None:
    """Save uint8 (H, W, 3) array as PNG via ImageMagick."""
    h, w, _ = arr.shape
    cmd = [
        "magick", "-size", f"{w}x{h}", "-depth", "8", "rgb:-",
        "-strip", str(out_path)
    ]
    subprocess.run(cmd, input=arr.astype(np.uint8).tobytes(), check=True)


def frames_to_gif(frames: list[np.ndarray], out_gif: Path, fps: int = 18, max_colors: int = 96) -> None:
    """Encode a list of uint8 (H, W, 3) RGB frames to an optimized palette GIF via FFmpeg."""
    h, w, _ = frames[0].shape
    with tempfile.TemporaryDirectory() as td:
        raw_path = Path(td) / "frames.raw"
        pal_path = Path(td) / "palette.png"
        with open(raw_path, "wb") as f:
            for fr in frames:
                f.write(fr.astype(np.uint8).tobytes())

        # Pass 1: generate optimal palette
        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error",
            "-f", "rawvideo", "-pix_fmt", "rgb24",
            "-s", f"{w}x{h}", "-r", str(fps), "-i", str(raw_path),
            "-vf", f"palettegen=max_colors={max_colors}:stats_mode=diff",
            str(pal_path)
        ], check=True)

        # Pass 2: apply palette with Bayer dithering for crisp darks & tiny file size
        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error",
            "-f", "rawvideo", "-pix_fmt", "rgb24",
            "-s", f"{w}x{h}", "-r", str(fps), "-i", str(raw_path),
            "-i", str(pal_path),
            "-lavfi", "paletteuse=dither=bayer:bayer_scale=3:diff_mode=rectangle",
            str(out_gif)
        ], check=True)


# 4x4 Bayer threshold matrix normalized to [0, 1)
BAYER4 = (np.array([
    [0,  8,  2, 10],
    [12, 4, 14,  6],
    [3, 11,  1,  9],
    [15, 7, 13,  5]
], dtype=np.float32) + 0.5) / 16.0


def bayer_tile(h: int, w: int) -> np.ndarray:
    return np.tile(BAYER4, (h // 4 + 1, w // 4 + 1))[:h, :w]


def ease_in_out_cubic(t: float) -> float:
    return 4 * t * t * t if t < 0.5 else 1 - pow(-2 * t + 2, 3) / 2


def generate_study1_depth_decomposition():
    """
    Study 1: 2.5D Spatial Depth Decomposition & Phosphor Relief (360x420 GIF + static fallback).
    Slices real portrait by depth strata, orbits slightly with depth parallax,
    sweeps a subtle contour light, and settles back to a crisp resting portrait.
    """
    W, H = 360, 420
    # Portrait region centered nicely inside canvas
    pw, ph = 300, 400
    ox, oy = (W - pw) // 2, H - ph

    lum = load_gray(INPUTS / "source-photo.png", pw, ph)
    alpha = load_alpha(INPUTS / "source-photo.png", pw, ph)
    depth = load_gray(INPUTS / "hero-depth.png", pw, ph)
    edges = load_gray(INPUTS / "hero-edges.png", pw, ph)

    # Boost contrast slightly for sculptural readability
    lum_c = np.clip((lum - 0.08) * 1.25, 0.0, 1.0) * alpha
    edges_c = np.clip(edges * 1.35, 0.0, 1.0) * alpha

    # Palette (Obsidian + Ivory + Ice Cyan + Subtle Amber key)
    bg_col = np.array([7, 9, 12], dtype=np.float32)
    ivory = np.array([234, 236, 239], dtype=np.float32)
    cyan = np.array([126, 232, 250], dtype=np.float32)
    amber = np.array([232, 168, 56], dtype=np.float32)
    grid_col = np.array([24, 30, 38], dtype=np.float32)

    # Pre-build subtle coordinate grid backdrop
    base_bg = np.broadcast_to(bg_col, (H, W, 3)).copy()
    for gx in range(24, W, 36):
        base_bg[:, gx] = base_bg[:, gx] * 0.65 + grid_col * 0.35
    for gy in range(24, H, 36):
        base_bg[gy, :] = base_bg[gy, :] * 0.65 + grid_col * 0.35
    # Corner registration ticks
    tick = np.array([75, 88, 104], dtype=np.float32)
    for (tx, ty, dx, dy) in [(12, 12, 10, 10), (W-13, 12, -10, 10), (12, H-13, 10, -10), (W-13, H-13, -10, -10)]:
        x0, x1 = min(tx, tx+dx), max(tx, tx+dx)
        y0, y1 = min(ty, ty+dy), max(ty, ty+dy)
        base_bg[ty, x0:x1+1] = tick
        base_bg[y0:y1+1, tx] = tick

    # 5 Depth strata masks
    strata_bounds = [(0.02, 0.22), (0.22, 0.42), (0.42, 0.62), (0.62, 0.80), (0.80, 1.05)]
    strata_masks = [((depth >= lo) & (depth < hi) & (alpha > 0.15)) for lo, hi in strata_bounds]

    bayer = bayer_tile(ph, pw)
    total_frames = 54  # 3.0s at 18 fps (starts & ends on crisp resting frame)
    frames = []

    for i in range(total_frames):
        u = i / total_frames  # 0..1
        # Envelope: hold resting (0..0.15), decompose & orbit (0.15..0.82), settle & hold (0.82..1.0)
        if u < 0.15:
            amp = 0.0
            scan_y = -0.2
        elif u < 0.48:
            t = ease_in_out_cubic((u - 0.15) / 0.33)
            amp = t
            scan_y = t * 1.15 - 0.08
        elif u < 0.82:
            t = ease_in_out_cubic((u - 0.48) / 0.34)
            amp = 1.0 - t
            scan_y = 1.07 - t * 1.25
        else:
            amp = 0.0
            scan_y = -0.2

        canvas = base_bg.copy()

        # Draw each depth stratum back-to-front with horizontal & vertical Z-parallax
        for s_idx, mask in enumerate(strata_masks):
            # Stratum parallax offset
            z = (s_idx - 1.5) / 3.5  # -0.43 .. +0.71
            shift_x = int(round(amp * z * 22.0 * math.sin(u * math.pi * 2.0 + 0.4)))
            shift_y = int(round(-amp * z * 7.0))

            ys, xs = np.where(mask)
            if ys.size == 0:
                continue

            tx = xs + ox + shift_x
            ty = ys + oy + shift_y
            valid = (tx >= 0) & (tx < W) & (ty >= 0) & (ty < H)
            ys, xs, tx, ty = ys[valid], xs[valid], tx[valid], ty[valid]

            v_lum = lum_c[ys, xs]
            v_edge = edges_c[ys, xs]
            v_dith = (v_lum > bayer[ys, xs] * 0.55).astype(np.float32) * 0.14
            tone = np.clip(v_lum * 0.90 + v_dith, 0.0, 1.0)

            # Vertical scan band proximity
            y_norm = ys / float(ph)
            band = np.exp(-((y_norm - scan_y) / 0.055) ** 2) * (1.0 if amp > 0.05 else 0.0)

            # Layer color: crisp monochrome sculpture + cyan edge highlight during split + amber scan crest
            col = (
                bg_col[None, :] * (1.0 - tone[:, None]) +
                ivory[None, :] * tone[:, None]
            )
            # Subtle cyan wireframe accent on displaced strata edges
            col = col + cyan[None, :] * (v_edge[:, None] * (0.14 + 0.48 * amp))
            # Warm amber crest on the active scan plane
            col = col + amber[None, :] * (band[:, None] * (0.18 + 0.55 * v_edge[:, None]))

            # Subtle stratum contour rim when decomposed
            if amp > 0.12 and s_idx >= 2:
                col = col * (0.92 + 0.08 * (s_idx / 4.0))

            canvas[ty, tx] = np.clip(col, 0, 255)

        # Crisp subtle scanline hairline across active scan_y
        if amp > 0.08 and 0.0 <= scan_y <= 1.0:
            sy = int(oy + scan_y * ph)
            if 0 <= sy < H:
                canvas[sy, 14:W-14] = np.clip(canvas[sy, 14:W-14] * 0.72 + amber * 0.35, 0, 255)

        frames.append(canvas.astype(np.uint8))

    frames_to_gif(frames, ASSETS / "study1-depth-decomposition.gif", fps=18, max_colors=80)
    save_rgb_png(frames[0], ASSETS / "study1-depth-static.png")
    print("Generated study1-depth-decomposition.gif")


def generate_study2_phosphor_scan():
    """
    Study 2: Phosphor Scan & Bayer Dither Reconstruction (340x360 GIF + static fallback).
    Ordered 4x4 Bayer dithering + Sobel edge luminescence in Cool Obsidian & Phosphor Amber.
    """
    W, H = 340, 360
    pw, ph = 280, 350
    ox, oy = (W - pw) // 2, H - ph

    lum = load_gray(INPUTS / "source-photo.png", pw, ph)
    alpha = load_alpha(INPUTS / "source-photo.png", pw, ph)
    edges = load_gray(INPUTS / "hero-edges.png", pw, ph)

    lum_c = np.clip((lum - 0.06) * 1.28, 0.0, 1.0) * alpha
    edges_c = np.clip(edges * 1.4, 0.0, 1.0) * alpha
    bayer = bayer_tile(ph, pw)

    # Quantize with 4-level ordered Bayer dithering for authentic engraving look
    levels = 4.0
    dithered = np.floor(np.clip(lum_c * levels + (bayer - 0.5) * 0.85, 0.0, levels)) / levels
    dithered = dithered * alpha

    # Palette: Cool Obsidian + Warm Bone + Phosphor Amber + Crimson signal dot
    bg = np.array([7, 8, 10], dtype=np.float32)
    bone = np.array([236, 234, 228], dtype=np.float32)
    amber = np.array([232, 168, 56], dtype=np.float32)
    amber_deep = np.array([92, 62, 18], dtype=np.float32)

    # Resting frame (crisp dithered bone portrait + faint amber rim on edges)
    resting = np.broadcast_to(bg, (H, W, 3)).copy()
    sub_rest = (
        bg[None, None, :] * (1.0 - dithered[:, :, None]) +
        bone[None, None, :] * dithered[:, :, None] +
        amber[None, None, :] * (edges_c[:, :, None] * 0.16)
    )
    resting[oy:oy+ph, ox:ox+pw] = np.clip(sub_rest, 0, 255)

    # Edge-only phosphor wireframe state (before scanline passes)
    wire = np.broadcast_to(bg, (H, W, 3)).copy()
    sub_wire = (
        bg[None, None, :] +
        amber_deep[None, None, :] * (dithered[:, :, None] * 0.45) +
        amber[None, None, :] * (edges_c[:, :, None] * 0.72)
    )
    wire[oy:oy+ph, ox:ox+pw] = np.clip(sub_wire, 0, 255)

    # Build frames: hold resting -> amber phosphor sweep top-to-bottom revealing high-energy contours -> settle back to resting
    total_frames = 48  # 3.0s at 16 fps
    frames = []
    yy = np.linspace(0.0, 1.0, ph, dtype=np.float32)[:, None]

    for i in range(total_frames):
        u = i / total_frames
        canvas = resting.copy()

        if 0.12 <= u <= 0.78:
            t = (u - 0.12) / 0.66
            scan_y = ease_in_out_cubic(t) * 1.18 - 0.09
            # Narrow phosphor beam with trailing decay
            dist = yy - scan_y
            beam = np.exp(-((dist) / 0.035) ** 2)
            trail = np.where((dist < 0) & (dist > -0.22), np.exp(dist / 0.09), 0.0) * 0.55

            mix = np.clip(beam * 0.85 + trail, 0.0, 1.0)[:, :, None]
            sub = (
                sub_rest * (1.0 - mix * 0.55) +
                sub_wire * (mix * 0.55) +
                amber[None, None, :] * (beam[:, :, None] * (0.28 + 0.85 * edges_c[:, :, None]))
            )
            canvas[oy:oy+ph, ox:ox+pw] = np.clip(sub, 0, 255)

            # Subtle horizontal beam line
            sy = int(oy + scan_y * ph)
            if 0 <= sy < H:
                canvas[sy, 10:W-10] = np.clip(canvas[sy, 10:W-10] * 0.55 + amber * 0.55, 0, 255)

        # Subtle CRT micro-scanline modulation (very restrained, 4% depth)
        canvas[::3, :, :] = (canvas[::3, :, :] * 0.94)
        frames.append(canvas.astype(np.uint8))

    frames_to_gif(frames, ASSETS / "study2-phosphor-scan.gif", fps=16, max_colors=64)
    save_rgb_png(frames[0], ASSETS / "study2-phosphor-static.png")
    print("Generated study2-phosphor-scan.gif")


def marching_squares_segments(grid: np.ndarray, level: float):
    """Extract line segments for iso-contour at `level` using marching squares."""
    h, w = grid.shape
    segs = []
    for y in range(h - 1):
        for x in range(w - 1):
            v0 = grid[y, x]
            v1 = grid[y, x + 1]
            v2 = grid[y + 1, x + 1]
            v3 = grid[y + 1, x]
            idx = (1 if v0 >= level else 0) | (2 if v1 >= level else 0) | (4 if v2 >= level else 0) | (8 if v3 >= level else 0)
            if idx == 0 or idx == 15:
                continue

            def interp(va, vb):
                d = vb - va
                return 0.5 if abs(d) < 1e-6 else (level - va) / d

            pts = {}
            if (idx & 1) != ((idx >> 1) & 1):
                pts[0] = (x + interp(v0, v1), float(y))
            if ((idx >> 1) & 1) != ((idx >> 2) & 1):
                pts[1] = (float(x + 1), y + interp(v1, v2))
            if ((idx >> 2) & 1) != ((idx >> 3) & 1):
                pts[2] = (x + interp(v3, v2), float(y + 1))
            if ((idx >> 3) & 1) != (idx & 1):
                pts[3] = (float(x), y + interp(v0, v3))

            vals = list(pts.values())
            if len(vals) == 2:
                segs.append((vals[0], vals[1]))
            elif len(vals) == 4:
                segs.append((vals[0], vals[1]))
                segs.append((vals[2], vals[3]))
    return segs


def chain_segments(segs, tol=0.05):
    """Chain tiny segments into continuous polylines for compact SVG paths."""
    if not segs:
        return []

    def key(pt):
        return (round(pt[0] / tol), round(pt[1] / tol))

    adj = {}
    for idx, (a, b) in enumerate(segs):
        ka, kb = key(a), key(b)
        adj.setdefault(ka, []).append((idx, a, b, kb))
        adj.setdefault(kb, []).append((idx, b, a, ka))

    used = [False] * len(segs)
    paths = []

    for idx, (a, b) in enumerate(segs):
        if used[idx]:
            continue
        used[idx] = True
        poly = [a, b]

        # Extend forward
        while True:
            cur_k = key(poly[-1])
            found = False
            for n_idx, p0, p1, nk in adj.get(cur_k, []):
                if not used[n_idx]:
                    used[n_idx] = True
                    poly.append(p1)
                    found = True
                    break
            if not found:
                break

        # Extend backward
        while True:
            cur_k = key(poly[0])
            found = False
            for n_idx, p0, p1, nk in adj.get(cur_k, []):
                if not used[n_idx]:
                    used[n_idx] = True
                    poly.insert(0, p1)
                    found = True
                    break
            if not found:
                break

        if len(poly) >= 4:
            paths.append(poly)
    return paths


def generate_study3_topographic_svg():
    """
    Study 3: Vector Topographic Engraving + Choreographed Kinetic Typography (Pure SVG).
    Extracts real iso-contour paths from hero-depth.png + source-photo.png.
    Generates both Dark and Light theme self-contained animated SVGs with prefers-reduced-motion.
    """
    gw, gh = 68, 86
    lum = load_gray(INPUTS / "source-photo.png", gw, gh)
    alpha = load_alpha(INPUTS / "source-photo.png", gw, gh)
    depth = load_gray(INPUTS / "hero-depth.png", gw, gh)

    # Blend smooth depth + portrait luminance for unmistakable facial contours
    field = (depth * 0.58 + lum * 0.42) * alpha
    # Light 3x3 box blur for graceful engraving lines
    padded = np.pad(field, 1, mode="edge")
    smooth = (
        padded[:-2, :-2] + padded[:-2, 1:-1] + padded[:-2, 2:] +
        padded[1:-1, :-2] + padded[1:-1, 1:-1]*2 + padded[1:-1, 2:] +
        padded[2:, :-2] + padded[2:, 1:-1] + padded[2:, 2:]
    ) / 10.0

    levels = [0.10, 0.18, 0.27, 0.36, 0.46, 0.56, 0.66, 0.76, 0.85]
    scale_x, scale_y = 3.55, 3.55
    off_x, off_y = 32.0, 26.0

    level_paths = []
    for lv_idx, lv in enumerate(levels):
        segs = marching_squares_segments(smooth, lv)
        polys = chain_segments(segs, tol=0.08)
        d_parts = []
        for poly in polys:
            # Subsample every 2nd vertex for sleek vector weight
            pts = poly[::2] if len(poly) > 8 else poly
            if pts[-1] != poly[-1]:
                pts.append(poly[-1])
            coords = [f"{off_x + p[0]*scale_x:.1f},{off_y + p[1]*scale_y:.1f}" for p in pts]
            d_parts.append("M" + "L".join(coords))
        if d_parts:
            level_paths.append((lv_idx, lv, " ".join(d_parts)))

    def build_svg(theme: str) -> str:
        if theme == "dark":
            bg, surface, border = "#0B0C0E", "#121418", "#25282E"
            ink, muted, accent = "#F2F0EB", "#90969F", "#E04832"
            contour_hi, contour_lo = "#F2F0EB", "#4B515C"
        else:
            bg, surface, border = "#F7F5EF", "#EFECE3", "#D5D1C7"
            ink, muted, accent = "#111214", "#595D64", "#C93622"
            contour_hi, contour_lo = "#111214", "#A4A097"

        path_elems = []
        for lv_idx, lv, d_str in level_paths:
            is_accent = (lv_idx == 6)
            stroke = accent if is_accent else (contour_hi if lv_idx >= 4 else contour_lo)
            sw = 1.35 if is_accent else (1.05 if lv_idx >= 5 else 0.75)
            op = 0.95 if is_accent else (0.35 + lv * 0.60)
            delay = 0.15 + lv_idx * 0.11
            path_elems.append(
                f'  <path class="contour c{lv_idx}" d="{d_str}" fill="none" stroke="{stroke}" '
                f'stroke-width="{sw:.2f}" stroke-linecap="round" stroke-linejoin="round" '
                f'stroke-opacity="{op:.2f}" style="--d:{delay:.2f}s"/>'
            )

        contours_markup = "\n".join(path_elems)
        return f'''<svg xmlns="http://www.w3.org/2000/svg" width="880" height="360" viewBox="0 0 880 360" role="img" aria-label="Adibayu Luthfiansyah Setyawan — Morn1ngst4r topographic contour monograph">
  <style>
    .bg {{ fill: {bg}; }}
    .surf {{ fill: {surface}; }}
    .rule {{ stroke: {border}; stroke-width: 1; }}
    .ink {{ fill: {ink}; }}
    .muted {{ fill: {muted}; }}
    .accent {{ fill: {accent}; }}
    .display {{ font-family: "Helvetica Neue", "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; font-weight: 700; letter-spacing: -0.035em; }}
    .mono {{ font-family: "Fira Code", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }}
    .contour {{
      stroke-dasharray: 1600;
      stroke-dashoffset: 1600;
      animation: drawContour 1.35s cubic-bezier(0.23, 1, 0.32, 1) var(--d) forwards;
    }}
    .reveal {{
      opacity: 0;
      transform: translateY(10px);
      animation: riseIn 0.65s cubic-bezier(0.23, 1, 0.32, 1) var(--d) forwards;
    }}
    .rule-draw {{
      stroke-dasharray: 900;
      stroke-dashoffset: 900;
      animation: drawRule 0.9s cubic-bezier(0.23, 1, 0.32, 1) var(--d) forwards;
    }}
    .pulse-dot {{
      animation: breathe 3.6s ease-in-out 1.6s infinite;
    }}
    @keyframes drawContour {{
      to {{ stroke-dashoffset: 0; }}
    }}
    @keyframes drawRule {{
      to {{ stroke-dashoffset: 0; }}
    }}
    @keyframes riseIn {{
      to {{ opacity: 1; transform: translateY(0); }}
    }}
    @keyframes breathe {{
      0%, 100% {{ opacity: 1; }}
      50% {{ opacity: 0.35; }}
    }}
    @media (prefers-reduced-motion: reduce) {{
      .contour, .rule-draw {{ stroke-dashoffset: 0; animation: none; }}
      .reveal {{ opacity: 1; transform: none; animation: none; }}
      .pulse-dot {{ animation: none; }}
    }}
  </style>

  <!-- Canvas & Swiss structural grid -->
  <rect class="bg" width="880" height="360"/>
  <rect class="surf" x="18" y="18" width="276" height="324"/>
  <rect x="0.5" y="0.5" width="879" height="359" fill="none" class="rule"/>
  <line x1="312" y1="18" x2="312" y2="342" class="rule rule-draw" style="--d:0.05s"/>
  <line x1="312" y1="186" x2="862" y2="186" class="rule rule-draw" style="--d:0.25s"/>
  <line x1="312" y1="286" x2="862" y2="286" class="rule rule-draw" style="--d:0.40s"/>

  <!-- Left Plate: Real Marching-Squares Topographic Portrait -->
  <g>
{contours_markup}
  </g>
  <text x="30" y="332" class="mono muted" font-size="9.5">FIG.01  ISO-RELIEF  9 STRATA  0.517,0.417</text>

  <!-- Top Right: Monumental Swiss Display Typography -->
  <g class="reveal" style="--d:0.18s">
    <circle class="accent pulse-dot" cx="340" cy="42" r="3.5"/>
    <text x="354" y="46" class="mono muted" font-size="11">MORN1NGST4R  /  PONTIANAK, ID</text>
  </g>
  <g class="reveal" style="--d:0.30s">
    <text x="336" y="114" class="display ink" font-size="56">ADIBAYU</text>
  </g>
  <g class="reveal" style="--d:0.42s">
    <text x="338" y="160" class="display muted" font-size="34">LUTHFIANSYAH SETYAWAN</text>
  </g>

  <!-- Middle Right: Concise positioning -->
  <g class="reveal" style="--d:0.55s">
    <text x="338" y="218" class="mono ink" font-size="13.5">Full-stack &amp; systems engineer. Rust, Go, TypeScript.</text>
    <text x="338" y="242" class="mono muted" font-size="12.5">Building web applications, CLI security tooling, and audio DSP.</text>
    <text x="338" y="264" class="mono muted" font-size="12.5">Web security researcher — BMKG CSIRT acknowledged.</text>
  </g>

  <!-- Bottom Right: Structured Colophon -->
  <g class="reveal" style="--d:0.70s">
    <text x="338" y="312" class="mono muted" font-size="10.5">STACK</text>
    <text x="338" y="330" class="mono ink" font-size="12">Rust · Go · TypeScript · Next.js · PostgreSQL · Linux</text>
    <text x="724" y="312" class="mono muted" font-size="10.5">ENV</text>
    <text x="724" y="330" class="mono accent" font-size="12">nvim · tmux · arch</text>
  </g>
</svg>'''

    (ASSETS / "study3-topo-kinetic-dark.svg").write_text(build_svg("dark"))
    (ASSETS / "study3-topo-kinetic-light.svg").write_text(build_svg("light"))
    print("Generated study3-topo-kinetic-{dark,light}.svg")


def generate_derivative_portraits():
    """
    Generate high-craft derivative portraits for Direction C (Braille/ASCII) and Direction E (Copperplate Stipple).
    """
    # 1. Copperplate Duotone Engraving / Stipple (Light & Dark) for Direction E
    W, H = 260, 320
    lum = load_gray(INPUTS / "source-photo.png", W, H)
    alpha = load_alpha(INPUTS / "source-photo.png", W, H)
    edges = load_gray(INPUTS / "hero-edges.png", W, H)
    bayer = bayer_tile(H, W)

    # Fine engraving line pattern modulated by portrait darkness
    yy = np.arange(H, dtype=np.float32)[:, None]
    xx = np.arange(W, dtype=np.float32)[None, :]
    hatch = 0.5 + 0.5 * np.sin((yy * 1.45 + xx * 0.25) * 1.55)
    darkness = (1.0 - np.clip(lum * 1.15, 0.0, 1.0)) * alpha
    # Combine ordered stipple + engraving hatch + Sobel edge ink
    ink_mask = ((darkness * 0.72 + edges * 0.45) > (bayer * 0.58 + hatch * 0.28)).astype(np.float32) * alpha
    copper_mask = ((edges > 0.38) & (alpha > 0.3)).astype(np.float32)

    # Light plate (Archival Cotton + Prussian Ink + Copper Oxide)
    bg_l = np.array([234, 228, 215], dtype=np.float32)
    ink_l = np.array([22, 33, 46], dtype=np.float32)
    cop_l = np.array([184, 90, 43], dtype=np.float32)
    img_l = (
        bg_l[None, None, :] * (1.0 - ink_mask[:, :, None]) +
        ink_l[None, None, :] * ink_mask[:, :, None]
    )
    img_l = img_l * (1.0 - copper_mask[:, :, None] * 0.55) + cop_l[None, None, :] * (copper_mask[:, :, None] * 0.55)
    save_rgb_png(np.clip(img_l, 0, 255), ASSETS / "portrait-copperplate-light.png")

    # Dark plate (Prussian Night + Parchment Ink + Bright Copper)
    bg_d = np.array([19, 28, 38], dtype=np.float32)
    ink_d = np.array([237, 232, 220], dtype=np.float32)
    cop_d = np.array([223, 122, 71], dtype=np.float32)
    light_mask = ((np.clip(lum * 1.25, 0, 1) * 0.78 + edges * 0.35) > (bayer * 0.55 + hatch * 0.22)).astype(np.float32) * alpha
    img_d = (
        bg_d[None, None, :] * (1.0 - light_mask[:, :, None]) +
        ink_d[None, None, :] * light_mask[:, :, None]
    )
    img_d = img_d * (1.0 - copper_mask[:, :, None] * 0.6) + cop_d[None, None, :] * (copper_mask[:, :, None] * 0.6)
    save_rgb_png(np.clip(img_d, 0, 255), ASSETS / "portrait-copperplate-dark.png")

    # 2. High-Density Unicode Braille Portrait text lines for Direction C (Obsidian Blade)
    # Each Braille char represents a 2x4 pixel cell!
    cols, rows = 44, 28
    bw, bh = cols * 2, rows * 4
    bl = load_gray(INPUTS / "source-photo.png", bw, bh)
    ba = load_alpha(INPUTS / "source-photo.png", bw, bh)
    bb = bayer_tile(bh, bw)
    bits = ((bl * ba) > (0.18 + bb * 0.48))

    braille_lines = []
    # Unicode Braille dot bit mapping: (row, col) -> bit
    dot_map = [
        (0, 0, 0x01), (1, 0, 0x02), (2, 0, 0x04), (3, 0, 0x40),
        (0, 1, 0x08), (1, 1, 0x10), (2, 1, 0x20), (3, 1, 0x80),
    ]
    for r in range(rows):
        line_chars = []
        for c in range(cols):
            code = 0x2800
            for dr, dc, bit in dot_map:
                if bits[r * 4 + dr, c * 2 + dc]:
                    code |= bit
            line_chars.append(chr(code))
        braille_lines.append("".join(line_chars))

    (ASSETS / "portrait-braille.txt").write_text("\n".join(braille_lines), encoding="utf-8")
    print("Generated derivative portraits (copperplate + braille)")


if __name__ == "__main__":
    generate_study1_depth_decomposition()
    generate_study2_phosphor_scan()
    generate_study3_topographic_svg()
    generate_derivative_portraits()
