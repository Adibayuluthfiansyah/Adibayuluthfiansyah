#!/usr/bin/env python3
"""
MORN1NGST4R — Final C x B x A Hybrid Synthesis Builder.
  - Candidate C: Primary diptych composition, dark obsidian/copper palette, 3-strata relief signal
  - Candidate B: Monumental editorial serif scale & tighter optical rhythm (with high-contrast readable surname)
  - Candidate A: Authentic directional computational ASCII engraving woven into a 5-stage choreographed animation:
      Resting Hybrid -> Fine ASCII Engraving -> Crosshatch Transition -> Detailed Intaglio -> Copper Relief -> Resting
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
OUT = REPO / "rice-lab" / "hybrid-cba"
OUT.mkdir(parents=True, exist_ok=True)

BAYER4 = (np.array([
    [0,  8,  2, 10],
    [12, 4, 14,  6],
    [3, 11,  1,  9],
    [15, 7, 13,  5]
], dtype=np.float32) + 0.5) / 16.0

# Crisp 5x7 engraving ASCII glyph bitmaps
GLYPHS_5X7 = {
    " ": ["00000","00000","00000","00000","00000","00000","00000"],
    ".": ["00000","00000","00000","00000","00000","00100","00000"],
    ":": ["00000","00000","00100","00000","00100","00000","00000"],
    ";": ["00000","00000","00100","00000","00100","01000","00000"],
    "-": ["00000","00000","00000","01110","00000","00000","00000"],
    "|": ["00100","00100","00100","00100","00100","00100","00000"],
    "/": ["00001","00010","00010","00100","01000","01000","10000"],
    "\\": ["10000","01000","01000","00100","00010","00010","00001"],
    "=": ["00000","00000","11111","00000","11111","00000","00000"],
    "+": ["00000","00100","00100","11111","00100","00100","00000"],
    "x": ["00000","10001","01010","00100","01010","10001","00000"],
    "#": ["01010","11111","01010","01010","11111","01010","00000"],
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
    with tempfile.TemporaryDirectory() as td:
        out_svg = Path(td) / "g.svg"
        subprocess.run([
            "pango-view", "--backend=cairo", "--no-display",
            f"--font={font_spec}", "--margin=0", f"--text={text}",
            "-o", str(out_svg)
        ], check=True)
        root = ET.fromstring(out_svg.read_text(encoding="utf-8"))

    ns = {"svg": "http://www.w3.org/2000/svg", "xlink": "http://www.w3.org/1999/xlink"}
    glyph_paths = {}
    for g in root.findall(".//svg:defs//svg:g[@id]", ns):
        gid = g.attrib["id"]
        p = g.find("svg:path", ns)
        if p is not None and "d" in p.attrib:
            glyph_paths[gid] = p.attrib["d"]

    uses = root.findall(".//svg:use", ns)
    placed = []
    for idx, u in enumerate(uses):
        href = u.attrib.get("{http://www.w3.org/1999/xlink}href") or u.attrib.get("href", "")
        gid = href.lstrip("#")
        if gid not in glyph_paths:
            continue
        ux = float(u.attrib.get("x", "0")) + idx * letter_spacing_px
        uy = float(u.attrib.get("y", "0"))
        d_compact = re.sub(r"-?\d+\.\d+", lambda m: f"{float(m.group(0)):.1f}", glyph_paths[gid])
        placed.append(f'    <path d="{d_compact}" transform="translate({tx + ux:.1f},{ty + uy:.1f})"/>')

    return f'  <g fill="{fill}">\n' + "\n".join(placed) + "\n  </g>"


def smooth_cubic_path(pts: list[tuple[float, float]]) -> str:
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
    w_s, h_s = 96, 64
    depth = load_gray_cropped(INPUTS / "hero-depth.png", w_s, h_s)
    lum = load_gray_cropped(INPUTS / "source-photo.png", w_s, h_s)

    slices = [
        (0.32, 19.0, -5.0),
        (0.45, 28.0,  0.0),
        (0.57, 22.0,  4.0),
    ]
    paths = []
    for y_frac, amp, y_off in slices:
        ry = int(h_s * y_frac)
        prof = depth[ry - 2:ry + 3, :].mean(axis=0) * 0.78 + lum[ry - 2:ry + 3, :].mean(axis=0) * 0.22
        k = np.array([0.1, 0.2, 0.4, 0.2, 0.1], dtype=np.float32)
        prof = np.convolve(np.pad(prof, 2, mode="edge"), k, mode="valid")
        prof = np.convolve(np.pad(prof, 2, mode="edge"), k, mode="valid")
        prof = np.clip((prof - prof.min()) / (prof.max() - prof.min() + 1e-6), 0.0, 1.0)

        n_pts = 28
        pts = []
        for i in range(n_pts):
            u = i / float(n_pts - 1)
            v = prof[int(u * (w_s - 1))]
            edge_taper = math.sin(u * math.pi) ** 0.5
            pts.append((x0 + u * width, y_base + y_off - v * amp * edge_taper))
        paths.append(smooth_cubic_path(pts))
    return paths


def build_hybrid_typography_svg():
    """
    C x B Typography Plate (504x390):
      - Candidate B's monumental editorial scale & expressive italic rhythm:
        Adibayu (54pt Roman, #F5EFE4) / Luthfiansyah (34pt Italic, #D2CBC0) / Setyawan (34pt Italic, #A9B6C4)
        -> Fills plate width purposefully with high readability (fixing B's dim surname)
      - Intentional MORN1NGST4R Fira Code vector placement above copper architectural rule
      - Unified #0C1118 obsidian ground, top-left copper registration corner, connected y=326 seam tick
      - 3-strata topographic relief signal (zero ECG look, zero extra copy)
    """
    strata = extract_topographic_strata(38, 326, 428)

    g_alias = render_text_to_svg_paths("MORN1NGST4R", "Fira Code 8.5", "#E07A47", 38, 30, letter_spacing_px=1.8)
    g_first = render_text_to_svg_paths("Adibayu", "Liberation Serif 54", "#F5EFE4", 34, 88, letter_spacing_px=-1.2)
    g_mid   = render_text_to_svg_paths("Luthfiansyah", "Liberation Serif Italic 33", "#D2CBC0", 38, 166, letter_spacing_px=-0.4)
    g_last  = render_text_to_svg_paths("Setyawan", "Liberation Serif Italic 33", "#A4B2C0", 38, 214, letter_spacing_px=-0.3)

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

  <rect class="bg" width="504" height="390"/>
  <rect x="0.5" y="0.5" width="503" height="389" fill="none" class="rule"/>

  <!-- Top-left copper registration corner -->
  <line x1="0" y1="0.75" x2="18" y2="0.75" stroke="#E07A47" stroke-width="1.5"/>
  <line x1="0.75" y1="0" x2="0.75" y2="18" stroke="#E07A47" stroke-width="1.5"/>

  <!-- Shared right-seam copper horizon tick at y=326 -->
  <line x1="494" y1="326" x2="504" y2="326" stroke="#E07A47" stroke-width="1.2"/>

  <!-- Alias & architectural rule -->
{g_alias}
  <line x1="38" y1="58" x2="466" y2="58" class="rule r-in"/>
  <rect x="38" y="57" width="46" height="2" class="cop"/>

  <!-- Monumental Candidate B Editorial Name Block (100% vector outlines) -->
  <g class="t-in">
{g_first}
{g_mid}
{g_last}
  </g>

  <!-- 3-Strata Topographic Relief Profile -->
  <line x1="38" y1="326" x2="466" y2="326" class="rule" stroke-dasharray="2 4"/>
  <path class="s1" d="{strata[0]}" fill="none" stroke="#28384A" stroke-width="0.9" stroke-linecap="round"/>
  <path class="s2" d="{strata[1]}" fill="none" stroke="#8C4B2C" stroke-width="1.05" stroke-linecap="round"/>
  <path class="s3" d="{strata[2]}" fill="none" stroke="#E07A47" stroke-width="1.45" stroke-linecap="round"/>
  <circle cx="38" cy="326" r="2.1" class="cop"/>
  <circle cx="466" cy="326" r="2.1" class="cop"/>
</svg>'''
    out_p = OUT / "hybrid-cba-signal.svg"
    out_p.write_text(svg, encoding="utf-8")
    print(f"Built {out_p.name} ({out_p.stat().st_size / 1024:.1f} KB)")


def build_hybrid_cba_portrait_gif():
    """
    C x A Choreographed 5-Stage Computational Portrait GIF (360x390, 20fps, 84 frames = 4.2s):
      Stage 1 (0.00-0.24): Calm Resting State (hybrid ASCII hair/shoulders + razor-sharp fine intaglio face)
      Stage 2 (0.24-0.46): Fine Computational ASCII State (depth-aware wave reveals full directional ASCII glyphs across face & silhouette at full brightness!)
      Stage 3 (0.46-0.68): Crosshatch -> Detailed Intaglio Reconstruction (ASCII glyphs knit through diagonal crosshatch back into detailed facial anatomy)
      Stage 4 (0.68-0.88): Copper Contour Illumination (burnished copper light glides across 3D depth relief)
      Stage 5 (0.88-1.00): Return to Calm Resting State (seamless loop)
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
    hatch2 = (np.sin((yy * 1.15 - xx * 0.65) * 1.35) > 0.25).astype(np.float32)

    yn = yy / float(ph - 1)
    bust = np.where(yn < 0.80, 1.0, np.clip(1.0 - (np.maximum(0.0, yn - 0.80) / 0.20) ** 1.35, 0.0, 1.0))

    # Palette (unified #0C1118 obsidian ground)
    plate_bg = np.array([12, 17, 24], dtype=np.float32)
    slate_glyph = np.array([62, 82, 106], dtype=np.float32)
    steel = np.array([126, 146, 168], dtype=np.float32)
    ivory = np.array([245, 239, 228], dtype=np.float32)
    copper = np.array([224, 122, 71], dtype=np.float32)
    copper_hot = np.array([250, 180, 126], dtype=np.float32)

    # Precompute TWO high-craft visual surfaces:
    # Surface A: Full-portrait bright computational ASCII engraving (never dark or muddy!)
    ascii_full = np.broadcast_to(plate_bg, (ph, pw, 3)).copy()
    # Surface B: Selective hair/shoulder/contour ASCII mask for the resting hybrid state
    glyph_sil = np.zeros((ph, pw), dtype=np.float32)
    glyph_cop_mask = np.zeros((ph, pw), dtype=np.float32)

    cw, ch = 5, 7
    for gy in range(0, ph - ch, ch):
        for gx in range(0, pw - cw, cw):
            ca = alpha[gy:gy+ch, gx:gx+cw].mean()
            if ca < 0.24:
                continue
            cl = lum_c[gy:gy+ch, gx:gx+cw].mean()
            cd = depth[gy:gy+ch, gx:gx+cw].mean()
            ce = max(edges_c[gy:gy+ch, gx:gx+cw].mean(), sobel_mag[gy:gy+ch, gx:gx+cw].mean())
            cb = bust[gy + 3, 0]
            if cb < 0.08:
                continue
            ang = sobel_ang[gy + 3, gx + 2]

            # Full-brightness computational ASCII surface (Stage 2)
            if cd > 0.34 and ce > 0.28 and cl > 0.16:
                gch = dir_glyph(ang) if ce > 0.34 else "+"
                col = copper * (0.85 + 0.15 * cl)
            elif cl > 0.56:
                gch = "#" if cl > 0.78 else ("x" if cl > 0.66 else "+")
                col = ivory * (0.78 + 0.22 * cl)
            elif cl > 0.26:
                gch = dir_glyph(ang) if ce > 0.30 else ("=" if cl > 0.42 else "+")
                col = steel * 0.55 + ivory * (0.45 * cl / 0.56)
            elif cl > 0.14:
                gch = dir_glyph(ang) if ce > 0.24 else ":"
                col = steel * 0.75
            else:
                if gy / ph < 0.62:
                    gch = dir_glyph(ang) if ce > 0.14 else ("/" if ((gy//ch + gx//cw) % 2 == 0) else ":")
                else:
                    gch = "/" if ((gy//ch + gx//cw) % 2 == 0) else ("x" if cb > 0.55 else ":")
                col = slate_glyph * (0.85 * cb)

            gmat = GLYPH_MATS[gch][:, :, None] * cb
            # Keep subtle underlying tonal luminance behind ASCII glyphs so face NEVER loses clarity or turns dark!
            under_glow = (plate_bg + ivory * (cl * 0.22 * cb))
            ascii_full[gy:gy+ch, gx:gx+cw] = under_glow * (1.0 - gmat) + col[None, None, :] * gmat

            # Selective silhouette/shadow/rim glyphs for Resting Hybrid State
            if cl < 0.17:
                glyph_sil[gy:gy+ch, gx:gx+cw] = GLYPH_MATS[gch] * (0.74 * cb)
            elif cl < 0.42 and ce > 0.22:
                g2 = dir_glyph(ang) if ce > 0.30 else "+"
                if cd > 0.35:
                    glyph_cop_mask[gy:gy+ch, gx:gx+cw] = GLYPH_MATS[g2] * (0.78 * cb)
                else:
                    glyph_sil[gy:gy+ch, gx:gx+cw] = GLYPH_MATS[g2] * (0.65 * cb)

    # Surface C: Resting Hybrid Intaglio (crisp fine intaglio face + directional ASCII hair/shoulders/rim)
    face_mask = np.clip((lum_c - 0.12) / 0.22, 0.0, 1.0)
    tone = (lum_c * 0.88 + (lum_c > bayer * 0.72).astype(np.float32) * 0.12) * bust
    resting_sub = (
        plate_bg[None, None, :] * (1.0 - np.clip(tone * face_mask + glyph_sil * 0.65, 0, 1)[:, :, None]) +
        slate_glyph[None, None, :] * (glyph_sil[:, :, None] * (1.0 - face_mask[:, :, None] * 0.65)) +
        ivory[None, None, :] * (tone[:, :, None] * face_mask[:, :, None] * (0.80 + 0.20 * hatch1[:, :, None])) +
        copper[None, None, :] * np.clip(edges_c * depth * 0.48 * bust + glyph_cop_mask * 0.44, 0, 1)[:, :, None]
    )

    # Surface D: Crosshatch intermediate bridge (stronger dual-angle copperplate crosshatch)
    cross_sub = (
        plate_bg[None, None, :] * (1.0 - np.clip(tone * 0.92 + glyph_sil * 0.55, 0, 1)[:, :, None]) +
        slate_glyph[None, None, :] * (glyph_sil[:, :, None] * 0.85) +
        ivory[None, None, :] * (tone[:, :, None] * (0.55 + 0.30 * hatch1[:, :, None] + 0.15 * hatch2[:, :, None])) +
        copper[None, None, :] * np.clip(edges_c * 0.55 * bust, 0, 1)[:, :, None]
    )

    # Diptych frame (#0C1118 ground, #1F2B3A hairline, bottom-right copper corner + shared y=326 left seam tick)
    frame_tpl = np.broadcast_to(plate_bg, (H, W, 3)).copy()
    frame_tpl[0, :] = [31, 43, 58]; frame_tpl[-1, :] = [31, 43, 58]
    frame_tpl[:, 0] = [31, 43, 58]; frame_tpl[:, -1] = [31, 43, 58]
    frame_tpl[-1, -18:] = copper; frame_tpl[-18:, -1] = copper
    frame_tpl[-2, -18:] = copper; frame_tpl[-18:, -2] = copper
    frame_tpl[326, 0:10] = copper
    frame_tpl[325, 0:2] = copper; frame_tpl[327, 0:2] = copper

    fps = 16
    total_frames = 68  # 4.25s seamless 5-stage cycle
    frames = []

    for i in range(total_frames):
        u = i / float(total_frames)
        canvas = frame_tpl.copy()

        if u < 0.24 or u >= 0.90:
            # Stage 1 & 5: Calm Resting Hybrid Intaglio
            sub = resting_sub
        elif u < 0.46:
            # Stage 2: Smooth depth-wave transition into Fine Computational ASCII Engraving
            t = (u - 0.24) / 0.22
            w_env = 0.5 - 0.5 * math.cos(math.pi * t)  # 0 -> 1
            # Blend smoothly via depth front so ASCII glyphs emerge organically across contours
            front = np.clip((w_env * 1.35 - (1.0 - depth) * 0.45), 0.0, 1.0)[:, :, None]
            sub = resting_sub * (1.0 - front * 0.85) + ascii_full * (front * 0.85)
        elif u < 0.68:
            # Stage 3: ASCII -> Crosshatch -> Detailed Intaglio Reconstruction
            t = (u - 0.46) / 0.22
            w_cross = math.sin(math.pi * t)          # peaks at mid-transition
            w_rest = 0.5 - 0.5 * math.cos(math.pi * t)
            sub = (
                ascii_full * ((1.0 - w_rest) * (1.0 - 0.45 * w_cross)) +
                cross_sub * (0.45 * w_cross) +
                resting_sub * (w_rest * (1.0 - 0.25 * w_cross))
            )
            # Subtle copper glint along reconstructing edges
            sub = sub + copper_hot[None, None, :] * (edges_c[:, :, None] * w_cross * 0.16 * bust[:, :, None])
        else:
            # Stage 4: Burnished Copper Contour Illumination Wave -> settles into Resting
            t = (u - 0.68) / 0.22
            d_wave = 0.14 + t * 0.84
            ring = np.exp(-((depth - d_wave) / 0.088) ** 2) * alpha * bust
            amp = math.sin(math.pi * t)
            ill = ring[:, :, None] * amp * (0.30 + 0.88 * edges_c[:, :, None] + 0.50 * glyph_sil[:, :, None])
            sub = resting_sub * (1.0 - ring[:, :, None] * amp * 0.18) + copper_hot[None, None, :] * (ill * 0.62)

        canvas[oy:oy + ph, ox:ox + pw] = np.clip(sub, 0, 255)
        frames.append(canvas.astype(np.uint8))

    # Save 3 keyframe stills for direct visual verification (Resting, Peak ASCII, Peak Copper)
    for name, idx in [("stage-resting.png", 0), ("stage-ascii.png", int(0.44 * total_frames)), ("stage-copper.png", int(0.78 * total_frames))]:
        subprocess.run([
            "magick", "-size", f"{W}x{H}", "-depth", "8", "rgb:-", "-strip",
            str(OUT / name)
        ], input=frames[idx].tobytes(), check=True)

    out_gif = OUT / "hybrid-cba-portrait.gif"
    with tempfile.TemporaryDirectory() as td:
        raw_p = Path(td) / "f.raw"
        pal_p = Path(td) / "p.png"
        with open(raw_p, "wb") as f:
            for fr in frames:
                f.write(fr.tobytes())
        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", str(raw_p),
            "-vf", "palettegen=max_colors=80:stats_mode=diff", str(pal_p)
        ], check=True)
        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", str(raw_p),
            "-i", str(pal_p),
            "-lavfi", "paletteuse=dither=bayer:bayer_scale=2:diff_mode=rectangle",
            str(out_gif)
        ], check=True)

    print(f"Built {out_gif.name} ({fps}fps, {total_frames} frames, {out_gif.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    build_hybrid_typography_svg()
    build_hybrid_cba_portrait_gif()
