#!/usr/bin/env python3
"""
Copperplate Circuit v3 — Restored Dark Obsidian & Warm Copper Flagship Identity.
Generates:
  1. Upgraded 108x64 4-layer directional intaglio ASCII portrait (local contrast + Sobel + Bayer + bust vignette)
  2. Real portrait-derived topographic signal trace (sampled from hero-depth.png & source-photo.png)
  3. Three structurally distinct Dark Copperplate candidates (+ Light adaptations):
     - Candidate A: Engraved Identity (portrait-focused)
     - Candidate B: Archival Monograph (typography-focused)
     - Candidate C: Copperplate Signal (animated computational intaglio GIF + architectural SVG plate)
  4. Four redesigned custom obsidian social banners (174x50: 4x1 desktop strip, exact 2x2 mobile grid)
"""

import html
import math
import subprocess
import tempfile
from pathlib import Path
import numpy as np

ROOT = Path("/home/adibayu/Projects/Adibayuluthfiansyah/rice-lab")
INPUTS = ROOT / "inputs"
OUT = ROOT / "assets" / "copperplate-v3"
OUT.mkdir(parents=True, exist_ok=True)

BAYER4 = (np.array([
    [0,  8,  2, 10],
    [12, 4, 14,  6],
    [3, 11,  1,  9],
    [15, 7, 13,  5]
], dtype=np.float32) + 0.5) / 16.0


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
    gx = (
        -p[:-2, :-2] + p[:-2, 2:]
        - 2.0 * p[1:-1, :-2] + 2.0 * p[1:-1, 2:]
        - p[2:, :-2] + p[2:, 2:]
    )
    gy = (
        -p[:-2, :-2] - 2.0 * p[1:-1, :-2] * 0 - p[:-2, 2:]
        - 2.0 * p[:-2, 1:-1]
        + p[2:, :-2] + 2.0 * p[2:, 1:-1] + p[2:, 2:]
    )
    # Clean standard Sobel gy
    gy = (
        -p[:-2, :-2] - 2.0 * p[:-2, 1:-1] - p[:-2, 2:]
        + p[2:, :-2] + 2.0 * p[2:, 1:-1] + p[2:, 2:]
    )
    mag = np.hypot(gx, gy)
    mag = mag / (mag.max() + 1e-6)
    ang = (np.degrees(np.arctan2(gy, gx)) + 180.0) % 180.0
    return mag, ang


def dir_char(angle_deg: float) -> str:
    tang = (angle_deg + 90.0) % 180.0
    if tang < 22.5 or tang >= 157.5:
        return "-"
    elif tang < 67.5:
        return "\\"
    elif tang < 112.5:
        return "|"
    else:
        return "/"


def extract_portrait_signal_path(x0: float, y_mid: float, width: float, amp: float) -> str:
    """
    Extract an authentic topographic signal trace directly from Adibayu's portrait
    depth + luminance profile across the brow/eye/nose axis (y = 0.43).
    """
    w_s, h_s = 120, 60
    lum = load_gray_cropped(INPUTS / "source-photo.png", w_s, h_s)
    depth = load_gray_cropped(INPUTS / "hero-depth.png", w_s, h_s)
    edges = load_gray_cropped(INPUTS / "hero-edges.png", w_s, h_s)

    row_y = int(h_s * 0.43)
    prof = (
        depth[row_y - 2:row_y + 3, :].mean(axis=0) * 0.55 +
        lum[row_y - 2:row_y + 3, :].mean(axis=0) * 0.30 +
        edges[row_y - 2:row_y + 3, :].mean(axis=0) * 0.45
    )
    # Center & modulate smoothly
    prof = prof - prof.min()
    if prof.max() > 1e-5:
        prof = prof / prof.max()

    pts = []
    n = 64
    for i in range(n):
        u = i / float(n - 1)
        idx = int(u * (w_s - 1))
        # Modulate with alternating signed engraving impulse scaled by portrait relief
        v = prof[idx]
        if v < 0.08:
            dy = 0.0
        else:
            wave = math.sin(i * 1.45) * 0.42 + 0.58
            dy = -v * amp * wave
        px = x0 + u * width
        py = y_mid + dy
        pts.append(f"{px:.1f},{py:.1f}")
    return "M" + " L".join(pts)


def generate_intaglio_ascii(cols: int, rows: int, theme: str = "dark"):
    """
    High-density 4-layer directional intaglio ASCII engraving:
      - layer_under: deep slate sculptural hair & shoulder crosshatch silhouette
      - layer_mid:   steel/graphite tonal transitions & facial shadow planes
      - layer_hi:    luminous warm ivory facial highlights & fine anatomy
      - layer_cop:   burnished copper oxide high-relief contours (hairline, brow, nose, ear, jaw)
    """
    lum = load_gray_cropped(INPUTS / "source-photo.png", cols, rows, crop_pct=88)
    alpha = load_alpha_cropped(INPUTS / "source-photo.png", cols, rows, crop_pct=88)
    depth = load_gray_cropped(INPUTS / "hero-depth.png", cols, rows, crop_pct=88)
    edges = load_gray_cropped(INPUTS / "hero-edges.png", cols, rows, crop_pct=88)

    # Local contrast enhancement (unsharp mask) so eyes, brows, nose, lips pop crisply
    blurred = box_blur(lum, passes=2)
    lum_sharp = np.clip(lum + (lum - blurred) * 0.95, 0.0, 1.0)
    # Rich S-curve tonal separation
    lum_c = np.clip((lum_sharp - 0.03) * 1.28, 0.0, 1.0)

    sobel_mag, sobel_ang = compute_sobel(lum_c * alpha)
    bayer = np.tile(BAYER4, (rows // 4 + 1, cols // 4 + 1))[:rows, :cols]

    under_lines, mid_lines, hi_lines, cop_lines = [], [], [], []
    ramp_mid = " .·:;-=+x"
    ramp_hi  = "+xX#%#"

    for r in range(rows):
        yn = r / float(rows - 1)
        # Graceful archival bust fade at bottom 22% of hoodie
        bust_fade = 1.0 if yn < 0.78 else max(0.0, 1.0 - ((yn - 0.78) / 0.22) ** 1.3)

        ru, rm, rh, rc = [], [], [], []
        for c in range(cols):
            xn = c / float(cols - 1)
            a = alpha[r, c]
            if a < 0.22 or bust_fade < 0.05:
                ru.append(" "); rm.append(" "); rh.append(" "); rc.append(" ")
                continue

            fade = bust_fade
            if yn > 0.75:
                lat = 1.0 - max(0.0, (abs(xn - 0.47) - 0.36) / 0.20)
                fade *= np.clip(lat, 0.0, 1.0)

            l = lum_c[r, c]
            d = depth[r, c]
            e = max(edges[r, c] * 0.92, sobel_mag[r, c])
            ang = sobel_ang[r, c]
            b = (bayer[r, c] - 0.5) * 0.11

            if theme == "dark":
                # 1. Burnished Copper Relief: strong anatomical edges on lit head/face
                is_copper = (d > 0.36 and e > 0.30 and l > 0.14 and yn < 0.78) or (d > 0.58 and e > 0.24 and 0.30 < l < 0.78)
                # 2. Luminous Warm Ivory: bright facial planes (cheek, forehead, nose bridge, ear, neck)
                val = np.clip((l * 1.05 + b) * fade, 0.0, 1.0)

                if is_copper:
                    ch = dir_char(ang) if e > 0.36 else ("+" if val > 0.45 else ":")
                    ru.append(" "); rm.append(" "); rh.append(" "); rc.append(ch)
                elif val > 0.48:
                    # High ivory sculptural plane with directional edge awareness
                    if e > 0.38:
                        ch = dir_char(ang)
                    else:
                        idx = int(round(((val - 0.48) / 0.52) * (len(ramp_hi) - 1)))
                        ch = ramp_hi[max(0, min(len(ramp_hi) - 1, idx))]
                    ru.append(" "); rm.append(" "); rh.append(ch); rc.append(" ")
                elif val > 0.14:
                    # Steel midtone engraving
                    if e > 0.35:
                        ch = dir_char(ang)
                    else:
                        idx = int(round((val / 0.48) * (len(ramp_mid) - 1)))
                        ch = ramp_mid[max(1, min(len(ramp_mid) - 1, idx))]
                    ru.append(" "); rm.append(ch); rh.append(" "); rc.append(" ")
                else:
                    # Rich Deep Slate Under-Plate for dark hair & hoodie silhouette!
                    if yn < 0.65:
                        # Hair flow directional crosshatch
                        ch = dir_char(ang) if e > 0.14 else ("/" if (r + c) % 2 == 0 else ":")
                    else:
                        # Hoodie drapery diagonal intaglio hatch fading smoothly
                        if fade > 0.55:
                            ch = "/" if (r + c) % 2 == 0 else ("x" if (r + c) % 4 == 1 else "-")
                        elif fade > 0.25:
                            ch = ":" if (r + c) % 2 == 0 else "·"
                        else:
                            ch = "·" if (r + c) % 3 == 0 else " "
                    ru.append(ch); rm.append(" "); rh.append(" "); rc.append(" ")
            else:
                # Light Archival adaptation (Deep Prussian ink + Warm Slate + Copper Oxide)
                ink = np.clip(((1.0 - l) * 0.95 + b) * fade, 0.0, 1.0)
                is_copper = (d > 0.38 and e > 0.30 and 0.18 < l < 0.82 and yn < 0.78)
                if is_copper:
                    ch = dir_char(ang) if e > 0.36 else "+"
                    ru.append(" "); rm.append(" "); rh.append(" "); rc.append(ch)
                elif ink > 0.58:
                    ch = dir_char(ang) if e > 0.36 else ("/" if (yn > 0.66 and (r + c) % 2 == 0) else ("#" if ink > 0.80 else "x"))
                    ru.append(" "); rm.append(" "); rh.append(ch); rc.append(" ")
                elif ink > 0.22:
                    ch = dir_char(ang) if e > 0.38 else ramp_mid[max(1, min(len(ramp_mid) - 1, int(ink * len(ramp_mid))))]
                    ru.append(" "); rm.append(ch); rh.append(" "); rc.append(" ")
                elif ink > 0.06:
                    ru.append("·" if (r + c) % 2 == 0 else "."); rm.append(" "); rh.append(" "); rc.append(" ")
                else:
                    ru.append(" "); rm.append(" "); rh.append(" "); rc.append(" ")

        under_lines.append("".join(ru))
        mid_lines.append("".join(rm))
        hi_lines.append("".join(rh))
        cop_lines.append("".join(rc))

    return under_lines, mid_lines, hi_lines, cop_lines


def svg_text_block(lines, cls, x, y0, dy):
    out = []
    for i, ln in enumerate(lines):
        if ln.strip():
            out.append(f'    <text x="{x}" y="{y0 + i * dy:.1f}" class="ascii {cls}" xml:space="preserve">{html.escape(ln)}</text>')
    return "\n".join(out)


def build_candidate_a_engraved_identity():
    """
    Candidate A — Engraved Identity (Portrait-Focused, 880x410).
    Commanding 104x62 high-density intaglio portrait in architectural dark slate plate on left;
    editorial serif name + italic surname + copper hairline + MORN1NGST4R + real portrait signal trace on right.
    """
    sig_path = extract_portrait_signal_path(472, 304, 360, 26.0)

    for theme in ("dark", "light"):
        layers = generate_intaglio_ascii(104, 62, theme)
        u_blk = svg_text_block(layers[0], "under", 34, 34, 5.65)
        m_blk = svg_text_block(layers[1], "mid",   34, 34, 5.65)
        h_blk = svg_text_block(layers[2], "hi",    34, 34, 5.65)
        c_blk = svg_text_block(layers[3], "cop",   34, 34, 5.65)

        if theme == "dark":
            bg, plate, border = "#0A0E14", "#10161F", "#202C3B"
            under, mid, hi, cop = "#283647", "#6B8094", "#F2ECE1", "#E07A47"
            muted = "#8596A8"
        else:
            bg, plate, border = "#F3EFE6", "#EBE5D8", "#D0C8B8"
            under, mid, hi, cop = "#9DA4AD", "#505E6E", "#151F2B", "#B85627"
            muted = "#5E6B78"

        svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="880" height="410" viewBox="0 0 880 410" role="img" aria-label="Adibayu Luthfiansyah Setyawan — Morn1ngst4r">
  <style>
    .bg {{ fill: {bg}; }}
    .plate {{ fill: {plate}; }}
    .rule {{ stroke: {border}; stroke-width: 1; }}
    .under {{ fill: {under}; }}
    .mid {{ fill: {mid}; }}
    .hi {{ fill: {hi}; }}
    .cop {{ fill: {cop}; }}
    .muted {{ fill: {muted}; }}
    .ascii {{ font-family: "Fira Code", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 5.7px; letter-spacing: 0.12px; }}
    .serif {{ font-family: Georgia, "Times New Roman", "C059", serif; letter-spacing: -0.015em; }}
    .mono {{ font-family: "Fira Code", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; letter-spacing: 0.14em; }}
    .p1 {{ animation: press 0.7s cubic-bezier(0.23, 1, 0.32, 1) 0.05s both; }}
    .p2 {{ animation: press 0.75s cubic-bezier(0.23, 1, 0.32, 1) 0.28s both; }}
    .p3 {{ animation: press 0.8s cubic-bezier(0.23, 1, 0.32, 1) 0.52s both; }}
    .p4 {{ animation: press 0.85s cubic-bezier(0.23, 1, 0.32, 1) 0.78s both; }}
    .sig {{ stroke-dasharray: 700; stroke-dashoffset: 0; animation: drawSig 1.5s cubic-bezier(0.23, 1, 0.32, 1) 0.65s both; }}
    .type-in {{ animation: rise 0.75s cubic-bezier(0.23, 1, 0.32, 1) 0.42s both; }}
    @keyframes press {{ from {{ opacity: 0; }} to {{ opacity: 1; }} }}
    @keyframes rise {{ from {{ opacity: 0; transform: translateY(7px); }} to {{ opacity: 1; transform: translateY(0); }} }}
    @keyframes drawSig {{ from {{ stroke-dashoffset: 700; opacity: 0.3; }} to {{ stroke-dashoffset: 0; opacity: 1; }} }}
    @media (prefers-reduced-motion: reduce) {{
      .p1, .p2, .p3, .p4, .sig, .type-in {{ animation: none; opacity: 1; transform: none; stroke-dashoffset: 0; }}
    }}
  </style>

  <!-- Deep Obsidian Ground & Architectural Frame -->
  <rect class="bg" width="880" height="410"/>
  <rect x="0.5" y="0.5" width="879" height="409" fill="none" class="rule"/>

  <!-- Left Engraved Slate Portrait Plate -->
  <rect class="plate" x="18" y="18" width="414" height="374"/>
  <rect x="18.5" y="18.5" width="413" height="373" fill="none" class="rule"/>
  <!-- Restrained copper corner index marks -->
  <line x1="18" y1="18" x2="34" y2="18" stroke="{cop}" stroke-width="1.5"/>
  <line x1="18" y1="18" x2="18" y2="34" stroke="{cop}" stroke-width="1.5"/>
  <line x1="416" y1="392" x2="432" y2="392" stroke="{cop}" stroke-width="1.5"/>
  <line x1="432" y1="376" x2="432" y2="392" stroke="{cop}" stroke-width="1.5"/>

  <g class="p1">
{u_blk}
  </g>
  <g class="p2">
{m_blk}
  </g>
  <g class="p3">
{h_blk}
  </g>
  <g class="p4">
{c_blk}
  </g>

  <!-- Right Editorial Identity & Portrait-Derived Copper Signal -->
  <g class="type-in">
    <text x="472" y="128" class="mono cop" font-size="11">MORN1NGST4R</text>
    <line x1="472" y1="142" x2="832" y2="142" class="rule"/>

    <text x="472" y="196" class="serif hi" font-size="38">Adibayu Luthfiansyah</text>
    <text x="472" y="232" class="serif muted" font-size="27" font-style="italic">Setyawan</text>
  </g>

  <!-- Authentic Portrait-Derived Relief Signal Trace -->
  <line x1="472" y1="304" x2="832" y2="304" class="rule" stroke-dasharray="2 4"/>
  <path class="sig" d="{sig_path}" fill="none" stroke="{cop}" stroke-width="1.45" stroke-linecap="round" stroke-linejoin="round"/>
  <circle cx="472" cy="304" r="2.2" class="cop"/>
  <circle cx="832" cy="304" r="2.2" class="cop"/>
</svg>'''
        (OUT / f"v3-a-engraved-{theme}.svg").write_text(svg, encoding="utf-8")
    print("Generated Candidate A: v3-a-engraved-{dark,light}.svg")


def build_candidate_b_archival_monograph():
    """
    Candidate B — Archival Monograph (Typography-Focused, 880x410).
    Monumental asymmetric editorial serif display on the left; tightly framed tall sculptural
    intaglio ASCII portrait on the right; restrained dark obsidian & copper architectural rules.
    """
    for theme in ("dark", "light"):
        layers = generate_intaglio_ascii(84, 62, theme)
        u_blk = svg_text_block(layers[0], "under", 540, 34, 5.65)
        m_blk = svg_text_block(layers[1], "mid",   540, 34, 5.65)
        h_blk = svg_text_block(layers[2], "hi",    540, 34, 5.65)
        c_blk = svg_text_block(layers[3], "cop",   540, 34, 5.65)

        if theme == "dark":
            bg, plate, border = "#0A0E14", "#10161F", "#202C3B"
            under, mid, hi, cop = "#283647", "#6B8094", "#F2ECE1", "#E07A47"
            muted = "#8596A8"
        else:
            bg, plate, border = "#F3EFE6", "#EBE5D8", "#D0C8B8"
            under, mid, hi, cop = "#9DA4AD", "#505E6E", "#151F2B", "#B85627"
            muted = "#5E6B78"

        svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="880" height="410" viewBox="0 0 880 410" role="img" aria-label="Adibayu Luthfiansyah Setyawan — Archival Monograph">
  <style>
    .bg {{ fill: {bg}; }}
    .plate {{ fill: {plate}; }}
    .rule {{ stroke: {border}; stroke-width: 1; }}
    .under {{ fill: {under}; }}
    .mid {{ fill: {mid}; }}
    .hi {{ fill: {hi}; }}
    .cop {{ fill: {cop}; }}
    .muted {{ fill: {muted}; }}
    .ascii {{ font-family: "Fira Code", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 5.6px; letter-spacing: 0.1px; }}
    .serif-disp {{ font-family: Georgia, "Times New Roman", "C059", serif; letter-spacing: -0.025em; }}
    .mono {{ font-family: "Fira Code", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }}
    .r-draw {{ stroke-dasharray: 520; animation: rDraw 0.9s cubic-bezier(0.23, 1, 0.32, 1) 0.1s both; }}
    .t-in {{ animation: rise 0.75s cubic-bezier(0.23, 1, 0.32, 1) 0.25s both; }}
    .p1 {{ animation: press 0.7s cubic-bezier(0.23, 1, 0.32, 1) 0.2s both; }}
    .p2 {{ animation: press 0.75s cubic-bezier(0.23, 1, 0.32, 1) 0.45s both; }}
    .p3 {{ animation: press 0.8s cubic-bezier(0.23, 1, 0.32, 1) 0.68s both; }}
    .p4 {{ animation: press 0.85s cubic-bezier(0.23, 1, 0.32, 1) 0.90s both; }}
    @keyframes rDraw {{ from {{ stroke-dashoffset: 520; }} to {{ stroke-dashoffset: 0; }} }}
    @keyframes rise {{ from {{ opacity: 0; transform: translateY(8px); }} to {{ opacity: 1; transform: translateY(0); }} }}
    @keyframes press {{ from {{ opacity: 0; }} to {{ opacity: 1; }} }}
    @media (prefers-reduced-motion: reduce) {{
      .r-draw, .t-in, .p1, .p2, .p3, .p4 {{ animation: none; opacity: 1; transform: none; stroke-dashoffset: 0; }}
    }}
  </style>

  <rect class="bg" width="880" height="410"/>
  <rect x="0.5" y="0.5" width="879" height="409" fill="none" class="rule"/>

  <!-- Left Monumental Editorial Typography -->
  <line x1="36" y1="62" x2="492" y2="62" class="rule r-draw"/>
  <rect x="36" y="61" width="54" height="2" class="cop"/>

  <g class="t-in">
    <text x="36" y="48" class="mono cop" font-size="11.5" letter-spacing="0.16em">MORN1NGST4R</text>
    <text x="34" y="154" class="serif-disp hi" font-size="68">Adibayu</text>
    <text x="36" y="212" class="serif-disp muted" font-size="40" font-style="italic">Luthfiansyah</text>
    <text x="36" y="256" class="serif-disp muted" font-size="40" font-style="italic">Setyawan</text>
  </g>

  <line x1="36" y1="322" x2="492" y2="322" class="rule r-draw"/>
  <g class="t-in">
    <text x="36" y="354" class="mono muted" font-size="11.5" letter-spacing="0.08em">systems · web</text>
    <text x="492" y="354" class="mono cop" font-size="11.5" text-anchor="end">adibayuluthfiansyah.dev</text>
  </g>

  <!-- Right Sculptural Portrait Plate -->
  <rect class="plate" x="524" y="18" width="338" height="374"/>
  <rect x="524.5" y="18.5" width="337" height="373" fill="none" class="rule"/>
  <g class="p1">
{u_blk}
  </g>
  <g class="p2">
{m_blk}
  </g>
  <g class="p3">
{h_blk}
  </g>
  <g class="p4">
{c_blk}
  </g>
</svg>'''
        (OUT / f"v3-b-monograph-{theme}.svg").write_text(svg, encoding="utf-8")
    print("Generated Candidate B: v3-b-monograph-{dark,light}.svg")


def build_candidate_c_copperplate_signal():
    """
    Candidate C — Copperplate Signal (Animated Computational Artwork-Focused).
    Generates:
      - v3-c-copperplate-signal.gif (360x390, 16fps, 3.2s seamless loop):
        Procedural intaglio crosshatching + stipple relief in Deep Obsidian, Ivory, and Burnished Copper.
        A smooth depth-contour copper illumination wave travels across the portrait's 3D relief
        (hairline -> brow -> nose -> jaw) before settling calmly back to the resting engraving.
      - v3-c-signal-static.png (crisp resting frame fallback)
      - v3-c-plate-{dark,light}.svg (504x390 architectural identity + real portrait signal plate)
    """
    W, H = 360, 390
    pw, ph = 320, 366
    ox, oy = (W - pw) // 2, H - ph

    lum = load_gray_cropped(INPUTS / "source-photo.png", pw, ph, crop_pct=88)
    alpha = load_alpha_cropped(INPUTS / "source-photo.png", pw, ph, crop_pct=88)
    depth = load_gray_cropped(INPUTS / "hero-depth.png", pw, ph, crop_pct=88)
    edges = load_gray_cropped(INPUTS / "hero-edges.png", pw, ph, crop_pct=88)

    blurred = box_blur(lum, passes=2)
    lum_c = np.clip((lum + (lum - blurred) * 0.85 - 0.03) * 1.26, 0.0, 1.0) * alpha
    edges_c = np.clip(edges * 1.35, 0.0, 1.0) * alpha
    bayer = np.tile(BAYER4, (ph // 4 + 1, pw // 4 + 1))[:ph, :pw]

    # Procedural intaglio crosshatch texture (two angled engraving plate passes)
    yy = np.arange(ph, dtype=np.float32)[:, None]
    xx = np.arange(pw, dtype=np.float32)[None, :]
    hatch1 = (np.sin((yy * 1.15 + xx * 0.65) * 1.35) > -0.15).astype(np.float32)
    hatch2 = (np.sin((yy * 1.15 - xx * 0.65) * 1.35) > 0.25).astype(np.float32)

    # Graceful bust vignette at bottom 18%
    yn = yy / float(ph - 1)
    bust = np.where(yn < 0.80, 1.0, np.clip(1.0 - (np.maximum(0.0, yn - 0.80) / 0.20) ** 1.35, 0.0, 1.0))

    # Palette
    bg = np.array([10, 14, 20], dtype=np.float32)
    plate_bg = np.array([16, 22, 31], dtype=np.float32)
    slate = np.array([42, 56, 73], dtype=np.float32)
    ivory = np.array([242, 236, 225], dtype=np.float32)
    copper = np.array([224, 122, 71], dtype=np.float32)
    copper_hot = np.array([246, 168, 114], dtype=np.float32)

    # Quantized intaglio tone
    tone = (lum_c * 0.86 + (lum_c > bayer * 0.72).astype(np.float32) * 0.14) * bust
    sil_hatch = ((alpha > 0.35) & (lum_c < 0.14)).astype(np.float32) * (hatch1 * 0.65 + hatch2 * 0.35) * bust

    # Resting portrait surface
    base_sub = (
        plate_bg[None, None, :] * (1.0 - np.clip(tone + sil_hatch * 0.55, 0, 1)[:, :, None]) +
        slate[None, None, :] * (sil_hatch[:, :, None] * 0.65) +
        ivory[None, None, :] * (tone[:, :, None] * (0.76 + 0.24 * hatch1[:, :, None])) +
        copper[None, None, :] * (edges_c[:, :, None] * depth[:, :, None] * 0.55 * bust[:, :, None])
    )

    # Build base frame with crisp dark border & copper corner ticks
    frame_tpl = np.broadcast_to(plate_bg, (H, W, 3)).copy()
    frame_tpl[0, :] = [32, 44, 59]; frame_tpl[-1, :] = [32, 44, 59]
    frame_tpl[:, 0] = [32, 44, 59]; frame_tpl[:, -1] = [32, 44, 59]
    frame_tpl[0, :18] = copper; frame_tpl[:18, 0] = copper
    frame_tpl[-1, -18:] = copper; frame_tpl[-18:, -1] = copper

    total_frames = 50  # 3.1s at 16fps
    frames = []
    for i in range(total_frames):
        u = i / float(total_frames)
        canvas = frame_tpl.copy()

        # Calm resting hold (0..0.22 and 0.82..1.0), smooth depth-contour copper wave in between
        if 0.22 <= u <= 0.82:
            t = (u - 0.22) / 0.60
            # Wave moves cleanly across depth iso-values 0.15 -> 0.95 -> settles
            d_wave = 0.12 + math.sin(t * math.pi) * 0.82
            ring = np.exp(-((depth - d_wave) / 0.085) ** 2) * alpha * bust
            # Illuminate contours and crosshatch along the active depth contour
            ill = ring[:, :, None] * (0.35 + 0.85 * edges_c[:, :, None] + 0.25 * hatch1[:, :, None])
            sub = base_sub * (1.0 - ring[:, :, None] * 0.22) + copper_hot[None, None, :] * (ill * 0.58)
        else:
            sub = base_sub

        canvas[oy:oy + ph, ox:ox + pw] = np.clip(sub, 0, 255)
        frames.append(canvas.astype(np.uint8))

    # Save static PNG fallback (frame 0 = crisp resting engraving)
    subprocess.run([
        "magick", "-size", f"{W}x{H}", "-depth", "8", "rgb:-", "-strip",
        str(OUT / "v3-c-signal-static.png")
    ], input=frames[0].tobytes(), check=True)

    # Encode optimized GIF via 2-pass FFmpeg palettegen/paletteuse
    with tempfile.TemporaryDirectory() as td:
        raw_p = Path(td) / "f.raw"
        pal_p = Path(td) / "p.png"
        with open(raw_p, "wb") as f:
            for fr in frames:
                f.write(fr.tobytes())
        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "16", "-i", str(raw_p),
            "-vf", "palettegen=max_colors=80:stats_mode=diff", str(pal_p)
        ], check=True)
        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "16", "-i", str(raw_p),
            "-i", str(pal_p),
            "-lavfi", "paletteuse=dither=bayer:bayer_scale=3:diff_mode=rectangle",
            str(OUT / "v3-c-copperplate-signal.gif")
        ], check=True)

    # Companion left-side architectural SVG plate (504x390)
    sig_path = extract_portrait_signal_path(34, 296, 434, 28.0)
    for theme in ("dark", "light"):
        if theme == "dark":
            bg_h, border_h, hi_h, muted_h, cop_h = "#0A0E14", "#202C3B", "#F2ECE1", "#8596A8", "#E07A47"
        else:
            bg_h, border_h, hi_h, muted_h, cop_h = "#F3EFE6", "#D0C8B8", "#151F2B", "#5E6B78", "#B85627"

        svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="504" height="390" viewBox="0 0 504 390" role="img" aria-label="Adibayu Luthfiansyah Setyawan — Copperplate Signal">
  <style>
    .bg {{ fill: {bg_h}; }}
    .rule {{ stroke: {border_h}; stroke-width: 1; }}
    .hi {{ fill: {hi_h}; }}
    .muted {{ fill: {muted_h}; }}
    .cop {{ fill: {cop_h}; }}
    .serif {{ font-family: Georgia, "Times New Roman", "C059", serif; letter-spacing: -0.02em; }}
    .mono {{ font-family: "Fira Code", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; letter-spacing: 0.14em; }}
    .sig {{ stroke-dasharray: 760; animation: drawSig 1.6s cubic-bezier(0.23, 1, 0.32, 1) 0.35s both; }}
    @keyframes drawSig {{ from {{ stroke-dashoffset: 760; }} to {{ stroke-dashoffset: 0; }} }}
    @media (prefers-reduced-motion: reduce) {{ .sig {{ animation: none; stroke-dashoffset: 0; }} }}
  </style>
  <rect class="bg" width="504" height="390"/>
  <rect x="0.5" y="0.5" width="503" height="389" fill="none" class="rule"/>
  <rect x="34" y="54" width="42" height="2" class="cop"/>
  <text x="34" y="42" class="mono cop" font-size="11">MORN1NGST4R</text>
  <text x="34" y="138" class="serif hi" font-size="44">Adibayu</text>
  <text x="34" y="182" class="serif hi" font-size="34">Luthfiansyah</text>
  <text x="34" y="218" class="serif muted" font-size="26" font-style="italic">Setyawan</text>
  <line x1="34" y1="296" x2="468" y2="296" class="rule" stroke-dasharray="2 4"/>
  <path class="sig" d="{sig_path}" fill="none" stroke="{cop_h}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
  <circle cx="34" cy="296" r="2.2" class="cop"/>
  <circle cx="468" cy="296" r="2.2" class="cop"/>
</svg>'''
        (OUT / f"v3-c-plate-{theme}.svg").write_text(svg, encoding="utf-8")
    print("Generated Candidate C: v3-c-copperplate-signal.gif + v3-c-plate-{dark,light}.svg")


def build_redesigned_social_banners():
    """
    Redesigned 4 custom obsidian social banners (174x50 each):
      - Desktop (830-896px): 4 x 174 + gaps = 720px -> ONE coherent horizontal strip!
      - Mobile (390px, ~358px inner): 2 x 174 + 6 = 354px -> EXACT balanced 2x2 grid!
      - Deep obsidian surfaces, custom 1.35px engraved monochrome icons, copper top-left accent,
        readable label ONLY (no full URLs, no handles, no Shields.io look).
    """
    icons = {
        # Compass / architectural globe mark
        "portfolio": '''<circle cx="24" cy="25" r="7.5" fill="none" stroke="currentColor" stroke-width="1.3"/>
    <ellipse cx="24" cy="25" rx="3.4" ry="7.5" fill="none" stroke="currentColor" stroke-width="1.15"/>
    <line x1="16.5" y1="25" x2="31.5" y2="25" stroke="currentColor" stroke-width="1.15"/>''',
        # Engraved geometric 'in' monogram frame
        "linkedin": '''<rect x="17" y="18" width="14" height="14" rx="1.5" fill="none" stroke="currentColor" stroke-width="1.3"/>
    <circle cx="20.7" cy="21.5" r="0.9" fill="currentColor"/>
    <line x1="20.7" y1="24" x2="20.7" y2="29" stroke="currentColor" stroke-width="1.35"/>
    <path d="M23.8 29 V24 M23.8 25.7 C23.8 24.1 27.6 24.1 27.6 25.9 V29" fill="none" stroke="currentColor" stroke-width="1.35" stroke-linecap="round"/>''',
        # Engraved camera aperture frame
        "instagram": '''<rect x="17" y="18" width="14" height="14" rx="3.2" fill="none" stroke="currentColor" stroke-width="1.3"/>
    <circle cx="24" cy="25" r="3.2" fill="none" stroke="currentColor" stroke-width="1.3"/>
    <circle cx="27.8" cy="21.2" r="0.85" fill="currentColor"/>''',
        # Engraved folded archival envelope
        "email": '''<rect x="16.5" y="19.5" width="15" height="11" rx="1" fill="none" stroke="currentColor" stroke-width="1.3"/>
    <path d="M17 20 L24 25.8 L31 20" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linejoin="round"/>''',
    }

    labels = [
        ("portfolio", "Portfolio"),
        ("linkedin",  "LinkedIn"),
        ("instagram", "Instagram"),
        ("email",     "Email"),
    ]

    for slug, label in labels:
        for theme in ("dark", "light"):
            if theme == "dark":
                bg, plate, border, ink, cop = "#0A0E14", "#111822", "#223040", "#EFEAE0", "#E07A47"
            else:
                bg, plate, border, ink, cop = "#F3EFE6", "#EAE4D7", "#CFC7B6", "#16212E", "#B85627"

            svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="174" height="50" viewBox="0 0 174 50" role="img" aria-label="{label}">
  <style>
    .plate {{ fill: {plate}; }}
    .rule {{ stroke: {border}; stroke-width: 1; }}
    .ink {{ fill: {ink}; }}
    .cop {{ fill: {cop}; }}
    .icon {{ color: {cop}; }}
    .label {{ font-family: Georgia, "Times New Roman", "C059", serif; font-size: 14.5px; letter-spacing: 0.01em; }}
  </style>
  <rect class="plate" width="174" height="50"/>
  <rect x="0.5" y="0.5" width="173" height="49" fill="none" class="rule"/>
  <rect class="cop" x="0" y="0" width="22" height="2"/>
  <g class="icon">
    {icons[slug]}
  </g>
  <text x="44" y="29.5" class="label ink">{label}</text>
  <path d="M153 22 L157.5 25 L153 28" fill="none" stroke="{border}" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"/>
</svg>'''
            (OUT / f"banner-v3-{slug}-{theme}.svg").write_text(svg, encoding="utf-8")

    print("Generated 4 redesigned custom obsidian social banners (174x50, dark + light)")


def main():
    build_candidate_a_engraved_identity()
    build_candidate_b_archival_monograph()
    build_candidate_c_copperplate_signal()
    build_redesigned_social_banners()


if __name__ == "__main__":
    main()
