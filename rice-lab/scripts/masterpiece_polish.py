#!/usr/bin/env python3
"""
MORN1NGST4R — Copperplate Signal Masterpiece Polish Lab.
Builds targeted high-craft refinement experiments to compare directly against
the approved Candidate C production baseline before promoting winners:
  1. Hybrid Computational ASCII + Intaglio Portrait (16fps & 24fps comparison)
  2. Vector-outlined Liberation Serif (SIL OFL 1.1) typography + unified diptych + 3-strata topographic relief signal
  3. Refined engraved archival social banners (zero dashboard chevrons, vector serif labels)
"""

import math
import re
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np

REPO = Path("/home/adibayu/Projects/Adibayuluthfiansyah")
INPUTS = REPO / "rice-lab" / "inputs"
EXP = REPO / "rice-lab" / "masterpiece-exp"
EXP.mkdir(parents=True, exist_ok=True)

BAYER4 = (np.array([
    [0,  8,  2, 10],
    [12, 4, 14,  6],
    [3, 11,  1,  9],
    [15, 7, 13,  5]
], dtype=np.float32) + 0.5) / 16.0

# Crisp 5x7 micro-engraving ASCII bitmap glyphs (pure procedural, zero external font needed)
GLYPHS_5X7 = {
    " ": ["00000","00000","00000","00000","00000","00000","00000"],
    ".": ["00000","00000","00000","00000","00000","00100","00000"],
    ":": ["00000","00000","00100","00000","00100","00000","00000"],
    ";": ["00000","00000","00100","00000","00100","01000","00000"],
    "-": ["00000","00000","00000","01110","00000","00000","00000"],
    "|": ["00100","00100","00100","00100","00100","00100","00000"],
    "/": ["00001","00010","00010","00100","01000","01000","10000"],
    "\\": ["10000","01000","01000","00100","00010","00010","00001"],
    "+": ["00000","00100","00100","11111","00100","00100","00000"],
    "x": ["00000","10001","01010","00100","01010","10001","00000"],
}
GLYPH_MATS = {
    k: np.array([[1.0 if ch == "1" else 0.0 for ch in row] for row in rows], dtype=np.float32)
    for k, rows in GLYPHS_5X7.items()
}


def load_gray_cropped(path: Path, w: int, h: int, crop_pct: int = 88) -> np.ndarray:
    cmd = [
        "magick", str(path),
        "-background", "black", "-alpha", "remove", "-alpha", "off",
        "-gravity", "North", "-crop", f"100%x{crop_pct}%+0+0", "+repage",
        "-resize", f"{w}x{h}!",
        "-colorspace", "Gray", "-depth", "8", "gray:-"
    ]
    raw = subprocess.check_output(cmd)
    return np.frombuffer(raw, dtype=np.uint8).reshape((h, w)).astype(np.float32) / 255.0


def load_alpha_cropped(path: Path, w: int, h: int, crop_pct: int = 88) -> np.ndarray:
    cmd = [
        "magick", str(path),
        "-alpha", "extract",
        "-gravity", "North", "-crop", f"100%x{crop_pct}%+0+0", "+repage",
        "-resize", f"{w}x{h}!",
        "-depth", "8", "gray:-"
    ]
    raw = subprocess.check_output(cmd)
    return np.frombuffer(raw, dtype=np.uint8).reshape((h, w)).astype(np.float32) / 255.0


def box_blur(img: np.ndarray, passes: int = 2) -> np.ndarray:
    out = img.copy()
    for _ in range(passes):
        p = np.pad(out, 1, mode="edge")
        out = (
            p[:-2, :-2] + p[:-2, 1:-1] + p[:-2, 2:] +
            p[1:-1, :-2] + p[1:-1, 1:-1] + p[1:-1, 2:] +
            p[2:, :-2] + p[2:, 1:-1] + p[2:, 2:]
        ) / 9.0
    return out


def compute_sobel(img: np.ndarray):
    p = np.pad(img, 1, mode="edge")
    gx = -p[:-2, :-2] + p[:-2, 2:] - 2*p[1:-1, :-2] + 2*p[1:-1, 2:] - p[2:, :-2] + p[2:, 2:]
    gy = -p[:-2, :-2] - 2*p[:-2, 1:-1] - p[:-2, 2:] + p[2:, :-2] + 2*p[2:, 1:-1] + p[2:, 2:]
    mag = np.hypot(gx, gy)
    mag = mag / (mag.max() + 1e-6)
    ang = (np.degrees(np.arctan2(gy, gx)) + 180.0) % 180.0
    return mag, ang


def dir_glyph(angle_deg: float) -> str:
    tang = (angle_deg + 90.0) % 180.0
    if tang < 22.5 or tang >= 157.5:
        return "-"
    elif tang < 67.5:
        return "\\"
    elif tang < 112.5:
        return "|"
    else:
        return "/"


def render_text_to_svg_paths(text: str, font_spec: str, fill: str, tx: float, ty: float, letter_spacing_px: float = 0.0) -> str:
    """
    Convert text into 100% self-contained inline SVG <path> outlines using pango-view (Cairo backend).
    Uses SIL OFL 1.1 licensed system fonts (Liberation Serif / Fira Code) so rendering is
    pixel-identical across Linux, macOS, Windows, and mobile with zero external font requests.
    """
    with tempfile.TemporaryDirectory() as td:
        out_svg = Path(td) / "g.svg"
        subprocess.run([
            "pango-view", "--backend=cairo", "--no-display",
            f"--font={font_spec}", "--margin=0", f"--text={text}",
            "-o", str(out_svg)
        ], check=True)
        root = ET.fromstring(out_svg.read_text(encoding="utf-8"))

    ns = {"svg": "http://www.w3.org/2000/svg", "xlink": "http://www.w3.org/1999/xlink"}
    # Collect glyph path strings by id
    glyph_paths = {}
    for g in root.findall(".//svg:defs//svg:g[@id]", ns):
        gid = g.attrib["id"]
        p = g.find("svg:path", ns)
        if p is not None and "d" in p.attrib:
            glyph_paths[gid] = p.attrib["d"]

    # Collect <use> placements
    uses = root.findall(".//svg:use", ns)
    placed = []
    for idx, u in enumerate(uses):
        href = u.attrib.get("{http://www.w3.org/1999/xlink}href") or u.attrib.get("href", "")
        gid = href.lstrip("#")
        if gid not in glyph_paths:
            continue
        ux = float(u.attrib.get("x", "0")) + idx * letter_spacing_px
        uy = float(u.attrib.get("y", "0"))
        # Compact path numbers to 1 decimal place to keep SVG tiny
        d_raw = glyph_paths[gid]
        d_compact = re.sub(r"-?\d+\.\d+", lambda m: f"{float(m.group(0)):.1f}", d_raw)
        placed.append(f'    <path d="{d_compact}" transform="translate({tx + ux:.1f},{ty + uy:.1f})"/>')

    return f'  <g fill="{fill}">\n' + "\n".join(placed) + "\n  </g>"


def smooth_cubic_path(pts: list[tuple[float, float]]) -> str:
    """Convert control points into a smooth Catmull-Rom -> cubic Bezier SVG path (zero spiky ECG look)."""
    if len(pts) < 3:
        return ""
    d = [f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"]
    for i in range(len(pts) - 1):
        p0 = pts[max(0, i - 1)]
        p1 = pts[i]
        p2 = pts[i + 1]
        p3 = pts[min(len(pts) - 1, i + 2)]
        c1x = p1[0] + (p2[0] - p0[0]) / 6.0
        c1y = p1[1] + (p2[1] - p0[1]) / 6.0
        c2x = p2[0] - (p3[0] - p1[0]) / 6.0
        c2y = p2[1] - (p3[1] - p1[1]) / 6.0
        d.append(f"C{c1x:.1f},{c1y:.1f} {c2x:.1f},{c2y:.1f} {p2[0]:.1f},{p2[1]:.1f}")
    return " ".join(d)


def extract_topographic_strata(x0: float, y_base: float, width: float):
    """
    Extract 3 smooth topographic relief elevation strata directly from 3 horizontal
    slices of Adibayu's portrait depth map (brow y=0.33, nose y=0.45, jaw y=0.58).
    """
    w_s, h_s = 96, 64
    depth = load_gray_cropped(INPUTS / "hero-depth.png", w_s, h_s)
    lum = load_gray_cropped(INPUTS / "source-photo.png", w_s, h_s)

    slices = [
        (0.32, 20.0, -5.0),  # brow elevation (rear stratum)
        (0.45, 29.0,  0.0),  # nose-bridge elevation (mid stratum)
        (0.57, 23.0,  4.0),  # jaw elevation (front crest)
    ]
    paths = []
    for y_frac, amp, y_off in slices:
        ry = int(h_s * y_frac)
        prof = depth[ry - 2:ry + 3, :].mean(axis=0) * 0.78 + lum[ry - 2:ry + 3, :].mean(axis=0) * 0.22
        # Smooth with 5-tap Gaussian-like kernel so curves read as graceful relief topography
        k = np.array([0.1, 0.2, 0.4, 0.2, 0.1], dtype=np.float32)
        prof = np.convolve(np.pad(prof, 2, mode="edge"), k, mode="valid")
        prof = np.convolve(np.pad(prof, 2, mode="edge"), k, mode="valid")
        prof = np.clip((prof - prof.min()) / (prof.max() - prof.min() + 1e-6), 0.0, 1.0)

        n_pts = 28
        pts = []
        for i in range(n_pts):
            u = i / float(n_pts - 1)
            v = prof[int(u * (w_s - 1))]
            # Smooth taper at left & right edges into the horizon line
            edge_taper = math.sin(u * math.pi) ** 0.5
            px = x0 + u * width
            py = y_base + y_off - (v * amp * edge_taper)
            pts.append((px, py))
        paths.append(smooth_cubic_path(pts))
    return paths


def build_hybrid_portrait_gif(fps: int, out_gif: Path, out_static: Path | None = None):
    """
    Refined Hybrid Computational ASCII + Intaglio Portrait GIF (360x390).
    Fuses crisp 5x7 procedural ASCII glyphs selectively into hair, shadow transitions,
    clothing silhouette, and rim contours while preserving razor-sharp fine intaglio
    anatomy on the lit face. Unified #0C1118 obsidian ground matching left SVG plate.
    """
    W, H = 360, 390
    pw, ph = 324, 370
    ox, oy = (W - pw) // 2, H - ph

    lum = load_gray_cropped(INPUTS / "source-photo.png", pw, ph, crop_pct=88)
    alpha = load_alpha_cropped(INPUTS / "source-photo.png", pw, ph, crop_pct=88)
    depth = load_gray_cropped(INPUTS / "hero-depth.png", pw, ph, crop_pct=88)
    edges = load_gray_cropped(INPUTS / "hero-edges.png", pw, ph, crop_pct=88)

    blurred = box_blur(lum, passes=2)
    lum_c = np.clip((lum + (lum - blurred) * 0.92 - 0.025) * 1.28, 0.0, 1.0) * alpha
    edges_c = np.clip(edges * 1.38, 0.0, 1.0) * alpha
    sobel_mag, sobel_ang = compute_sobel(lum_c)
    bayer = np.tile(BAYER4, (ph // 4 + 1, pw // 4 + 1))[:ph, :pw]

    yy = np.arange(ph, dtype=np.float32)[:, None]
    xx = np.arange(pw, dtype=np.float32)[None, :]
    hatch1 = (np.sin((yy * 1.15 + xx * 0.65) * 1.35) > -0.15).astype(np.float32)

    yn = yy / float(ph - 1)
    bust = np.where(yn < 0.80, 1.0, np.clip(1.0 - (np.maximum(0.0, yn - 0.80) / 0.20) ** 1.35, 0.0, 1.0))

    # Build selective 5x7 computational ASCII glyph mask for hair, shadows, clothing, and rim transitions
    glyph_layer = np.zeros((ph, pw), dtype=np.float32)
    glyph_copper = np.zeros((ph, pw), dtype=np.float32)
    cw, ch = 5, 7
    for gy in range(0, ph - ch, ch):
        for gx in range(0, pw - cw, cw):
            ca = alpha[gy:gy+ch, gx:gx+cw].mean()
            if ca < 0.25:
                continue
            cl = lum_c[gy:gy+ch, gx:gx+cw].mean()
            cd = depth[gy:gy+ch, gx:gx+cw].mean()
            ce = max(edges_c[gy:gy+ch, gx:gx+cw].mean(), sobel_mag[gy:gy+ch, gx:gx+cw].mean())
            cb = bust[gy + 3, 0]
            if cb < 0.08:
                continue
            ang = sobel_ang[gy + 3, gx + 2]

            # 1. Hair & dark hoodie silhouette: crisp directional ASCII glyph texture
            if cl < 0.17:
                if gy / ph < 0.62:
                    gch = dir_glyph(ang) if ce > 0.14 else ("/" if ((gy//ch + gx//cw) % 2 == 0) else ":")
                    glyph_layer[gy:gy+ch, gx:gx+cw] = GLYPH_MATS[gch] * (0.72 * cb)
                else:
                    gch = "/" if ((gy//ch + gx//cw) % 2 == 0) else ("x" if cb > 0.55 else ":")
                    glyph_layer[gy:gy+ch, gx:gx+cw] = GLYPH_MATS[gch] * (0.62 * cb)
            # 2. Tonal shadow-to-midtone transitions & rim contours: subtle copper/steel engraving glyphs
            elif cl < 0.42 and ce > 0.22:
                gch = dir_glyph(ang) if ce > 0.30 else "+"
                if cd > 0.35:
                    glyph_copper[gy:gy+ch, gx:gx+cw] = GLYPH_MATS[gch] * (0.78 * cb)
                else:
                    glyph_layer[gy:gy+ch, gx:gx+cw] = GLYPH_MATS[gch] * (0.65 * cb)
            elif 0.17 <= cl < 0.30 and (gy//ch + gx//cw) % 2 == 0:
                glyph_layer[gy:gy+ch, gx:gx+cw] = GLYPH_MATS[":"] * (0.45 * cb)

    # Unified Obsidian-Slate Diptych Palette (#0C1118)
    plate_bg = np.array([12, 17, 24], dtype=np.float32)
    slate_glyph = np.array([58, 76, 98], dtype=np.float32)
    ivory = np.array([242, 236, 225], dtype=np.float32)
    copper = np.array([224, 122, 71], dtype=np.float32)
    copper_hot = np.array([248, 176, 122], dtype=np.float32)

    # Lit facial anatomy stays crisp fine intaglio (preserving full facial fidelity!)
    face_mask = np.clip((lum_c - 0.12) / 0.22, 0.0, 1.0)
    tone = (lum_c * 0.88 + (lum_c > bayer * 0.72).astype(np.float32) * 0.12) * bust

    base_sub = (
        plate_bg[None, None, :] * (1.0 - np.clip(tone * face_mask + glyph_layer * 0.65, 0, 1)[:, :, None]) +
        slate_glyph[None, None, :] * (glyph_layer[:, :, None] * (1.0 - face_mask[:, :, None] * 0.65)) +
        ivory[None, None, :] * (tone[:, :, None] * face_mask[:, :, None] * (0.80 + 0.20 * hatch1[:, :, None])) +
        copper[None, None, :] * np.clip(edges_c * depth * 0.48 * bust + glyph_copper * 0.42, 0, 1)[:, :, None]
    )

    # Diptych frame: exact #0C1118 ground, #1F2B3A border, bottom-right copper corner + shared y=316 seam tick
    frame_tpl = np.broadcast_to(plate_bg, (H, W, 3)).copy()
    frame_tpl[0, :] = [31, 43, 58]; frame_tpl[-1, :] = [31, 43, 58]
    frame_tpl[:, 0] = [31, 43, 58]; frame_tpl[:, -1] = [31, 43, 58]
    # Bottom-right copper corner mark
    frame_tpl[-1, -18:] = copper; frame_tpl[-18:, -1] = copper
    frame_tpl[-2, -18:] = copper; frame_tpl[-18:, -2] = copper
    # Shared left-seam horizon registration tick at y=316 (connects optically to left plate's relief baseline!)
    frame_tpl[316, 0:10] = copper
    frame_tpl[315, 0:2] = copper; frame_tpl[317, 0:2] = copper

    # 3.33s seamless loop: generous resting hold + smooth cosine depth-contour copper illumination
    total_frames = int(round(fps * 3.333))
    frames = []
    for i in range(total_frames):
        u = i / float(total_frames)
        canvas = frame_tpl.copy()

        if 0.24 <= u <= 0.78:
            t = (u - 0.24) / 0.54
            env = 0.5 - 0.5 * math.cos(2.0 * math.pi * t)
            d_wave = 0.14 + env * 0.80
            ring = np.exp(-((depth - d_wave) / 0.082) ** 2) * alpha * bust
            amp = math.sin(math.pi * t)
            # Copper illuminates both facial contours AND selective ASCII glyph structures as the wave passes!
            ill = ring[:, :, None] * amp * (0.28 + 0.85 * edges_c[:, :, None] + 0.55 * glyph_layer[:, :, None] + 0.45 * glyph_copper[:, :, None])
            sub = base_sub * (1.0 - ring[:, :, None] * amp * 0.18) + copper_hot[None, None, :] * (ill * 0.58)
        else:
            sub = base_sub

        canvas[oy:oy + ph, ox:ox + pw] = np.clip(sub, 0, 255)
        frames.append(canvas.astype(np.uint8))

    if out_static is not None:
        subprocess.run([
            "magick", "-size", f"{W}x{H}", "-depth", "8", "rgb:-", "-strip", str(out_static)
        ], input=frames[0].tobytes(), check=True)

    with tempfile.TemporaryDirectory() as td:
        raw_p = Path(td) / "f.raw"
        pal_p = Path(td) / "p.png"
        with open(raw_p, "wb") as f:
            for fr in frames:
                f.write(fr.tobytes())
        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", str(raw_p),
            "-vf", "palettegen=max_colors=96:stats_mode=diff", str(pal_p)
        ], check=True)
        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", str(raw_p),
            "-i", str(pal_p),
            "-lavfi", "paletteuse=dither=bayer:bayer_scale=2:diff_mode=rectangle",
            str(out_gif)
        ], check=True)

    print(f"Built {out_gif.name} ({fps}fps, {total_frames} frames, {out_gif.stat().st_size // 1024} KB)")


def build_master_signal_svg(out_path: Path):
    """
    Master-polished 504x390 typography + 3-strata topographic relief signal SVG:
      - 100% vector-outlined Liberation Serif (SIL OFL 1.1) name block (~13% larger monumental scale)
      - 100% vector-outlined Fira Code (SIL OFL 1.1) MORN1NGST4R alias
      - Unified #0C1118 obsidian diptych ground with shared y=316 copper seam tick
      - 3-strata smooth cubic Bezier topographic relief profile (zero ECG heartbeat look!)
    """
    strata = extract_topographic_strata(38, 316, 428)

    # Render exact cross-OS vector glyph outlines (Liberation Serif + Fira Code, SIL OFL 1.1)
    g_alias = render_text_to_svg_paths("MORN1NGST4R", "Fira Code 8.5", "#E07A47", 38, 34, letter_spacing_px=1.6)
    g_first = render_text_to_svg_paths("Adibayu", "Liberation Serif 44", "#F2ECE1", 35, 114, letter_spacing_px=-0.6)
    g_mid   = render_text_to_svg_paths("Luthfiansyah", "Liberation Serif 31", "#EAE3D5", 37, 166, letter_spacing_px=-0.4)
    g_last  = render_text_to_svg_paths("Setyawan", "Liberation Serif Italic 23", "#8C9DB0", 38, 206, letter_spacing_px=-0.2)

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="504" height="390" viewBox="0 0 504 390" role="img" aria-label="Adibayu Luthfiansyah Setyawan — Morn1ngst4r">
  <title>Adibayu Luthfiansyah Setyawan — Morn1ngst4r</title>
  <style>
    .bg {{ fill: #0C1118; }}
    .rule {{ stroke: #1F2B3A; stroke-width: 1; }}
    .cop {{ fill: #E07A47; }}
    .t-in {{ animation: rise 0.55s cubic-bezier(0.23, 1, 0.32, 1) 0.05s both; }}
    .r-in {{ stroke-dasharray: 440; animation: draw 0.65s cubic-bezier(0.23, 1, 0.32, 1) 0.04s both; }}
    .s1 {{ stroke-dasharray: 560; animation: draw 0.9s cubic-bezier(0.23, 1, 0.32, 1) 0.14s both; }}
    .s2 {{ stroke-dasharray: 560; animation: draw 0.95s cubic-bezier(0.23, 1, 0.32, 1) 0.24s both; }}
    .s3 {{ stroke-dasharray: 560; animation: draw 1.05s cubic-bezier(0.23, 1, 0.32, 1) 0.34s both; }}
    @keyframes rise {{ from {{ opacity: 0; transform: translateY(5px); }} to {{ opacity: 1; transform: translateY(0); }} }}
    @keyframes draw {{ from {{ stroke-dashoffset: 560; }} to {{ stroke-dashoffset: 0; }} }}
    @media (prefers-reduced-motion: reduce) {{
      .t-in, .r-in, .s1, .s2, .s3 {{ animation: none; opacity: 1; transform: none; stroke-dashoffset: 0; }}
    }}
  </style>

  <!-- Unified Diptych Obsidian Ground -->
  <rect class="bg" width="504" height="390"/>
  <rect x="0.5" y="0.5" width="503" height="389" fill="none" class="rule"/>

  <!-- Top-left copper registration corner (paired with bottom-right corner on portrait plate) -->
  <line x1="0" y1="0.75" x2="18" y2="0.75" stroke="#E07A47" stroke-width="1.5"/>
  <line x1="0.75" y1="0" x2="0.75" y2="18" stroke="#E07A47" stroke-width="1.5"/>

  <!-- Shared right-seam copper horizon tick at y=316 (connects optically to portrait plate) -->
  <line x1="494" y1="316" x2="504" y2="316" stroke="#E07A47" stroke-width="1.2"/>

  <!-- Alias (vector outlined Fira Code) & architectural top rule -->
{g_alias}
  <line x1="38" y1="62" x2="466" y2="62" class="rule r-in"/>
  <rect x="38" y="61" width="44" height="2" class="cop"/>

  <!-- Monumental Name Block (vector outlined Liberation Serif — identical across all OSes) -->
  <g class="t-in">
{g_first}
{g_mid}
{g_last}
  </g>

  <!-- 3-Strata Topographic Relief Profile derived from portrait depth slices (brow / nose / jaw) -->
  <line x1="38" y1="316" x2="466" y2="316" class="rule" stroke-dasharray="2 4"/>
  <path class="s1" d="{strata[0]}" fill="none" stroke="#28384A" stroke-width="0.9" stroke-linecap="round"/>
  <path class="s2" d="{strata[1]}" fill="none" stroke="#8C4B2C" stroke-width="1.05" stroke-linecap="round"/>
  <path class="s3" d="{strata[2]}" fill="none" stroke="#E07A47" stroke-width="1.45" stroke-linecap="round"/>
  <circle cx="38" cy="316" r="2.1" class="cop"/>
  <circle cx="466" cy="316" r="2.1" class="cop"/>
</svg>'''
    out_path.write_text(svg, encoding="utf-8")
    print(f"Built {out_path.name} ({out_path.stat().st_size // 1024} KB)")


def build_master_social_banners(out_dir: Path):
    """
    Master-polished 174x50 engraved archival social banners:
      - Unified #0C1118 obsidian diptych ground
      - Vector-outlined Liberation Serif labels (pixel-identical across all OSes)
      - Custom 1.25px engraved monochrome copper icons
      - Zero dashboard chevrons (>); subtle bottom-right copper index dot matching diptych language
    """
    icons = {
        "portfolio": '''<circle cx="26" cy="25" r="7.2" fill="none" stroke="currentColor" stroke-width="1.25"/>
    <ellipse cx="26" cy="25" rx="3.2" ry="7.2" fill="none" stroke="currentColor" stroke-width="1.1"/>
    <line x1="18.8" y1="25" x2="33.2" y2="25" stroke="currentColor" stroke-width="1.1"/>''',
        "linkedin": '''<rect x="19" y="18" width="14" height="14" rx="1.2" fill="none" stroke="currentColor" stroke-width="1.25"/>
    <circle cx="22.6" cy="21.4" r="0.9" fill="currentColor"/>
    <line x1="22.6" y1="23.8" x2="22.6" y2="28.8" stroke="currentColor" stroke-width="1.25"/>
    <path d="M25.6 28.8 V23.8 M25.6 25.5 C25.6 24 29.4 24 29.4 25.7 V28.8" fill="none" stroke="currentColor" stroke-width="1.25" stroke-linecap="round"/>''',
        "instagram": '''<rect x="19" y="18" width="14" height="14" rx="3" fill="none" stroke="currentColor" stroke-width="1.25"/>
    <circle cx="26" cy="25" r="3.1" fill="none" stroke="currentColor" stroke-width="1.25"/>
    <circle cx="29.7" cy="21.2" r="0.85" fill="currentColor"/>''',
        "email": '''<rect x="18.5" y="19.5" width="15" height="11" rx="0.8" fill="none" stroke="currentColor" stroke-width="1.25"/>
    <path d="M19 20 L26 25.6 L33 20" fill="none" stroke="currentColor" stroke-width="1.25" stroke-linejoin="round"/>''',
    }

    for slug, label in [("portfolio", "Portfolio"), ("linkedin", "LinkedIn"), ("instagram", "Instagram"), ("email", "Email")]:
        g_label = render_text_to_svg_paths(label, "Liberation Serif 11", "#F2ECE1", 46, 16.5, letter_spacing_px=0.25)
        svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="174" height="50" viewBox="0 0 174 50" role="img" aria-label="{label}">
  <title>{label}</title>
  <style>
    .plate {{ fill: #0C1118; }}
    .rule {{ stroke: #1F2B3A; stroke-width: 1; }}
    .cop {{ fill: #E07A47; }}
    .icon {{ color: #E07A47; }}
  </style>
  <rect class="plate" width="174" height="50"/>
  <rect x="0.5" y="0.5" width="173" height="49" fill="none" class="rule"/>
  <rect class="cop" x="0" y="0" width="18" height="1.5"/>
  <g class="icon">
    {icons[slug]}
  </g>
{g_label}
  <rect class="cop" x="163" y="42" width="3" height="1.2" opacity="0.65"/>
</svg>'''
        (out_dir / f"exp-banner-{slug}.svg").write_text(svg, encoding="utf-8")

    print("Built 4 master-polished archival social banners in masterpiece-exp/")


if __name__ == "__main__":
    build_hybrid_portrait_gif(16, EXP / "exp-portrait-hybrid-16fps.gif", EXP / "exp-portrait-hybrid-static.png")
    build_hybrid_portrait_gif(24, EXP / "exp-portrait-hybrid-24fps.gif")
    build_master_signal_svg(EXP / "exp-signal-master.svg")
    build_master_social_banners(EXP)
