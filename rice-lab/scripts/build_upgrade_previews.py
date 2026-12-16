#!/usr/bin/env python3
"""
MORN1NGST4R — GitHub Banner Upgrade v2 Preview Generator.
Generates 3 distinct, high-craft preview directions in rice-lab/upgrade-v2/
without touching production assets/ or README.md:
  - Option A: Copperplate v2 "Archival Specimen" (Dark + Adaptive Light)
  - Option B: Unified Editorial Monolith (Dark, dramatic poster composition)
  - Option C: Swiss Technical Instrument / Spec Plate (Complete Re-theme, Cobalt + Graphite)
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
OUT = REPO / "rice-lab" / "upgrade-v2"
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


def render_text_paths(text: str, font_spec: str, fill: str, tx: float, ty: float,
                      letter_spacing_px: float = 0.0, align: str = "left", opacity: float = 1.0) -> str:
    """Convert text into 100% self-contained inline SVG <path> outlines using pango-view (Cairo)."""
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
    raw_w = float(root.attrib.get("width", "0").replace("pt", "").replace("px", ""))
    total_w = raw_w + max(0, len(uses) - 1) * letter_spacing_px
    x_shift = -total_w if align == "right" else (-total_w / 2.0 if align == "center" else 0.0)

    placed = []
    for idx, u in enumerate(uses):
        href = u.attrib.get("{http://www.w3.org/1999/xlink}href") or u.attrib.get("href", "")
        gid = href.lstrip("#")
        if gid not in glyph_paths:
            continue
        ux = float(u.attrib.get("x", "0")) + idx * letter_spacing_px + x_shift
        uy = float(u.attrib.get("y", "0"))
        d_compact = re.sub(r"-?\d+\.\d+", lambda m: f"{float(m.group(0)):.1f}", glyph_paths[gid])
        placed.append(f'    <path d="{d_compact}" transform="translate({tx + ux:.1f},{ty + uy:.1f})"/>')

    op_attr = f' opacity="{opacity:.2f}"' if opacity < 0.999 else ""
    return f'  <g fill="{fill}"{op_attr}>\n' + "\n".join(placed) + "\n  </g>"


def smooth_cubic_path(pts: list[tuple[float, float]]) -> str:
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


def extract_strata(x0: float, y_base: float, width: float):
    w_s, h_s = 96, 64
    depth = load_gray_cropped(INPUTS / "hero-depth.png", w_s, h_s)
    lum = load_gray_cropped(INPUTS / "source-photo.png", w_s, h_s)
    slices = [
        (0.32, 22.0, -6.0),
        (0.45, 31.0,  0.0),
        (0.57, 24.0,  5.0),
    ]
    paths = []
    for y_frac, amp, y_off in slices:
        ry = int(h_s * y_frac)
        prof = depth[ry - 2:ry + 3, :].mean(axis=0) * 0.78 + lum[ry - 2:ry + 3, :].mean(axis=0) * 0.22
        k = np.array([0.1, 0.2, 0.4, 0.2, 0.1], dtype=np.float32)
        prof = np.convolve(np.pad(prof, 2, mode="edge"), k, mode="valid")
        prof = np.convolve(np.pad(prof, 2, mode="edge"), k, mode="valid")
        prof = np.clip((prof - prof.min()) / (prof.max() - prof.min() + 1e-6), 0.0, 1.0)
        pts = []
        for i in range(28):
            u = i / 27.0
            v = prof[int(u * (w_s - 1))]
            edge_taper = math.sin(u * math.pi) ** 0.55
            pts.append((x0 + u * width, y_base + y_off - v * amp * edge_taper))
        paths.append(smooth_cubic_path(pts))
    return paths


def save_rgb_png(arr: np.ndarray, path: Path):
    h, w, _ = arr.shape
    subprocess.run([
        "magick", "-size", f"{w}x{h}", "-depth", "8", "rgb:-", "-strip", str(path)
    ], input=np.clip(arr, 0, 255).astype(np.uint8).tobytes(), check=True)


def build_portraits():
    """Generate tailored static preview portraits for Option A Light, Option B Monolith, and Option C Instrument."""
    W, H = 360, 390
    pw, ph = 324, 370
    ox, oy = (W - pw) // 2, H - ph

    lum = load_gray_cropped(INPUTS / "source-photo.png", pw, ph, crop_pct=88)
    alpha = load_alpha_cropped(INPUTS / "source-photo.png", pw, ph, crop_pct=88)
    depth = load_gray_cropped(INPUTS / "hero-depth.png", pw, ph, crop_pct=88)
    edges = load_gray_cropped(INPUTS / "hero-edges.png", pw, ph, crop_pct=88)

    blurred = box_blur(lum, passes=2)
    lum_c = np.clip((lum + (lum - blurred) * 0.92 - 0.02) * 1.26, 0.0, 1.0) * alpha
    edges_c = np.clip(edges * 1.35, 0.0, 1.0) * alpha
    bayer = np.tile(BAYER4, (ph // 4 + 1, pw // 4 + 1))[:ph, :pw]

    yy = np.arange(ph, dtype=np.float32)[:, None]
    xx = np.arange(pw, dtype=np.float32)[None, :]
    hatch1 = (np.sin((yy * 1.15 + xx * 0.65) * 1.35) > -0.15).astype(np.float32)
    yn = yy / float(ph - 1)
    bust = np.where(yn < 0.80, 1.0, np.clip(1.0 - (np.maximum(0.0, yn - 0.80) / 0.20) ** 1.35, 0.0, 1.0))

    # 1. Option A Light Portrait (Archival Paper #F6F2E9 + Deep Intaglio Ink #1A2029 + Burnt Copper #C45A28)
    paper = np.array([246, 242, 233], dtype=np.float32)
    ink = np.array([24, 30, 39], dtype=np.float32)
    copper_l = np.array([196, 90, 40], dtype=np.float32)
    rule_l = np.array([214, 207, 193], dtype=np.float32)

    inv_tone = (1.0 - lum_c) * alpha * bust
    dither_ink = (inv_tone * 0.78 + (inv_tone > bayer * 0.75).astype(np.float32) * 0.22) * alpha * bust
    sub_a_l = (
        paper[None, None, :] * (1.0 - dither_ink[:, :, None] * 0.88) +
        ink[None, None, :] * (dither_ink[:, :, None] * 0.88 * (0.85 + 0.15 * hatch1[:, :, None]))
    )
    edge_mix = np.clip(edges_c * depth * 0.55 * bust, 0, 1)[:, :, None]
    sub_a_l = sub_a_l * (1.0 - edge_mix) + copper_l[None, None, :] * edge_mix

    c_al = np.broadcast_to(paper, (H, W, 3)).copy()
    c_al[oy:oy + ph, ox:ox + pw] = sub_a_l
    c_al[0, :] = rule_l; c_al[-1, :] = rule_l; c_al[:, 0] = rule_l; c_al[:, -1] = rule_l
    c_al[-1, -18:] = copper_l; c_al[-18:, -1] = copper_l
    c_al[-2, -18:] = copper_l; c_al[-18:, -2] = copper_l
    c_al[326, 0:10] = copper_l
    save_rgb_png(c_al, OUT / "opt-a-portrait-light.png")

    # 2. Option B Monolith Portrait (#090C11 deep obsidian, crisp bone highlights, champagne copper seam)
    bg_b = np.array([9, 12, 17], dtype=np.float32)
    bone_b = np.array([247, 243, 234], dtype=np.float32)
    cop_b = np.array([229, 138, 84], dtype=np.float32)
    rule_b = np.array([27, 36, 48], dtype=np.float32)

    tone_b = (lum_c * 0.90 + (lum_c > bayer * 0.70).astype(np.float32) * 0.10) * bust
    sub_b = (
        bg_b[None, None, :] * (1.0 - tone_b[:, :, None]) +
        bone_b[None, None, :] * (tone_b[:, :, None] * (0.82 + 0.18 * hatch1[:, :, None])) +
        cop_b[None, None, :] * np.clip(edges_c * depth * 0.52 * bust, 0, 1)[:, :, None]
    )
    c_b = np.broadcast_to(bg_b, (H, W, 3)).copy()
    c_b[oy:oy + ph, ox:ox + pw] = sub_b
    c_b[0, :] = rule_b; c_b[-1, :] = rule_b; c_b[:, 0] = rule_b; c_b[:, -1] = rule_b
    # Continuous top & bottom editorial copper register ticks
    c_b[0:2, 0:28] = cop_b
    c_b[-2:, -28:] = cop_b
    c_b[332, 0:14] = cop_b
    save_rgb_png(c_b, OUT / "opt-b-portrait.png")

    # 3. Option C Swiss Technical Instrument Portrait (Anodized #0B0F14 + Titanium Dither + Cobalt Depth Contour)
    bg_c = np.array([11, 15, 20], dtype=np.float32)
    tit_c = np.array([232, 239, 248], dtype=np.float32)
    cob_c = np.array([76, 154, 255], dtype=np.float32)
    grid_c = np.array([28, 38, 52], dtype=np.float32)

    # Crisp 2x2 Bayer technical halftone + subtle horizontal scan grid
    scan = ((yy % 3) != 0).astype(np.float32)
    dith_c = (lum_c * 0.72 + (lum_c > bayer * 0.78).astype(np.float32) * 0.28) * bust * (0.86 + 0.14 * scan)
    # Single technical depth contour ring at mid-depth
    ring_c = np.exp(-((depth - 0.56) / 0.045) ** 2) * alpha * bust * edges_c
    sub_c = (
        bg_c[None, None, :] * (1.0 - dith_c[:, :, None]) +
        tit_c[None, None, :] * dith_c[:, :, None] +
        cob_c[None, None, :] * np.clip(ring_c * 1.15 + edges_c * depth * 0.30 * bust, 0, 1)[:, :, None]
    )
    c_c = np.broadcast_to(bg_c, (H, W, 3)).copy()
    # Subtle 30px technical grid ticks on background
    for gx in range(30, W, 30):
        for gy in range(30, H, 30):
            c_c[gy, gx] = grid_c * 1.3
    c_c[oy:oy + ph, ox:ox + pw] = np.where(alpha[:, :, None] > 0.12, sub_c, c_c[oy:oy + ph, ox:ox + pw])
    c_c[0, :] = grid_c; c_c[-1, :] = grid_c; c_c[:, 0] = grid_c; c_c[:, -1] = grid_c
    # Precision cobalt corner crosshair bottom-right
    c_c[-14:-6, -10] = cob_c; c_c[-10, -14:-6] = cob_c
    c_c[328, 0:12] = cob_c
    save_rgb_png(c_c, OUT / "opt-c-portrait.png")
    print("Built tailored portraits for Options A (light), B, and C.")


def badge_icons():
    return {
        "portfolio": '''<circle cx="24" cy="25" r="7.0" fill="none" stroke="currentColor" stroke-width="1.25"/>
    <ellipse cx="24" cy="25" rx="3.1" ry="7.0" fill="none" stroke="currentColor" stroke-width="1.1"/>
    <line x1="17.0" y1="25" x2="31.0" y2="25" stroke="currentColor" stroke-width="1.1"/>''',
        "linkedin": '''<rect x="17.5" y="18.5" width="13" height="13" rx="1.2" fill="none" stroke="currentColor" stroke-width="1.25"/>
    <circle cx="20.9" cy="21.7" r="0.85" fill="currentColor"/>
    <line x1="20.9" y1="24.0" x2="20.9" y2="28.6" stroke="currentColor" stroke-width="1.25"/>
    <path d="M23.7 28.6 V24.0 M23.7 25.5 C23.7 24.1 27.3 24.1 27.3 25.7 V28.6" fill="none" stroke="currentColor" stroke-width="1.25" stroke-linecap="round"/>''',
        "instagram": '''<rect x="17.5" y="18.5" width="13" height="13" rx="2.8" fill="none" stroke="currentColor" stroke-width="1.25"/>
    <circle cx="24" cy="25" r="2.9" fill="none" stroke="currentColor" stroke-width="1.25"/>
    <circle cx="27.5" cy="21.4" r="0.8" fill="currentColor"/>''',
        "email": '''<rect x="17" y="19.5" width="14" height="11" rx="0.8" fill="none" stroke="currentColor" stroke-width="1.25"/>
    <path d="M17.5 20 L24 25.4 L30.5 20" fill="none" stroke="currentColor" stroke-width="1.25" stroke-linejoin="round"/>''',
    }


def build_option_a(strata):
    """Option A: Copperplate v2 Archival Specimen (Dark + Adaptive Light)."""
    themes = {
        "dark": {
            "bg": "#0C1118", "rule": "#1F2B3A", "rule_soft": "#28384A",
            "accent": "#E07A47", "accent_mid": "#9E5330", "s1": "#3F556E",
            "ink1": "#F5EFE4", "ink2": "#D8D0C3", "ink3": "#99A8B8", "muted": "#6E8094"
        },
        "light": {
            "bg": "#F6F2E9", "rule": "#D6CFC1", "rule_soft": "#C5BCA9",
            "accent": "#C45A28", "accent_mid": "#D88961", "s1": "#9BA5B0",
            "ink1": "#181E27", "ink2": "#313B49", "ink3": "#5C6878", "muted": "#7A8490"
        }
    }

    for mode, t in themes.items():
        g_alias = render_text_paths("MORN1NGST4R", "Fira Code 8.5", t["accent"], 38, 30, letter_spacing_px=1.6)
        g_plate = render_text_paths("PLATE II // ID-07", "Fira Code 7.5", t["muted"], 466, 31, letter_spacing_px=0.9, align="right")
        g_first = render_text_paths("Adibayu", "Liberation Serif 45", t["ink1"], 35, 108, letter_spacing_px=-0.6)
        g_mid   = render_text_paths("Luthfiansyah", "Liberation Serif 31", t["ink2"], 37, 162, letter_spacing_px=-0.4)
        g_last  = render_text_paths("Setyawan", "Liberation Serif Italic 23", t["ink3"], 38, 203, letter_spacing_px=-0.2)

        # Right-aligned quiet editorial metadata column balancing the right half of the plate
        g_k1 = render_text_paths("FOCUS", "Fira Code 7", t["muted"], 466, 114, letter_spacing_px=1.2, align="right")
        g_v1 = render_text_paths("Systems & Web", "Liberation Serif 11.5", t["ink2"], 466, 130, letter_spacing_px=0.1, align="right")
        g_k2 = render_text_paths("CRAFT", "Fira Code 7", t["muted"], 466, 162, letter_spacing_px=1.2, align="right")
        g_v2 = render_text_paths("Security & UI", "Liberation Serif 11.5", t["ink2"], 466, 178, letter_spacing_px=0.1, align="right")

        # Bottom subtle coordinates label
        g_foot_l = render_text_paths("TOPOGRAPHIC RELIEF · 3-STRATA", "Fira Code 6.5", t["muted"], 38, 355, letter_spacing_px=1.0)
        g_foot_r = render_text_paths("GITHUB PROFILE SPECIMEN", "Fira Code 6.5", t["muted"], 466, 355, letter_spacing_px=0.8, align="right")

        svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="504" height="390" viewBox="0 0 504 390" role="img" aria-label="Adibayu Luthfiansyah Setyawan — Morn1ngst4r">
  <title>Adibayu Luthfiansyah Setyawan — Morn1ngst4r (Option A {mode})</title>
  <style>
    .bg {{ fill: {t["bg"]}; }}
    .rule {{ stroke: {t["rule"]}; stroke-width: 1; }}
    .cop {{ fill: {t["accent"]}; }}
    .t-in {{ animation: rise 0.55s cubic-bezier(0.23, 1, 0.32, 1) 0.05s both; }}
    .s1 {{ stroke-dasharray: 560; animation: draw 0.85s cubic-bezier(0.23, 1, 0.32, 1) 0.12s both; }}
    .s2 {{ stroke-dasharray: 560; animation: draw 0.92s cubic-bezier(0.23, 1, 0.32, 1) 0.20s both; }}
    .s3 {{ stroke-dasharray: 560; animation: draw 1.00s cubic-bezier(0.23, 1, 0.32, 1) 0.28s both; }}
    @keyframes rise {{ from {{ opacity: 0; transform: translateY(4px); }} to {{ opacity: 1; transform: translateY(0); }} }}
    @keyframes draw {{ from {{ stroke-dashoffset: 560; }} to {{ stroke-dashoffset: 0; }} }}
    @media (prefers-reduced-motion: reduce) {{
      .t-in, .s1, .s2, .s3 {{ animation: none; opacity: 1; transform: none; stroke-dashoffset: 0; }}
    }}
  </style>
  <rect class="bg" width="504" height="390"/>
  <rect x="0.5" y="0.5" width="503" height="389" fill="none" class="rule"/>
  <line x1="0" y1="0.75" x2="20" y2="0.75" stroke="{t["accent"]}" stroke-width="1.5"/>
  <line x1="0.75" y1="0" x2="0.75" y2="20" stroke="{t["accent"]}" stroke-width="1.5"/>
  <line x1="494" y1="326" x2="504" y2="326" stroke="{t["accent"]}" stroke-width="1.4"/>

{g_alias}
{g_plate}
  <line x1="38" y1="56" x2="466" y2="56" class="rule"/>
  <rect x="38" y="55" width="52" height="2" class="cop"/>

  <g class="t-in">
{g_first}
{g_mid}
{g_last}
    <line x1="336" y1="112" x2="336" y2="196" stroke="{t["rule"]}" stroke-width="1"/>
    <rect x="335.5" y="112" width="1.5" height="16" class="cop"/>
{g_k1}
{g_v1}
{g_k2}
{g_v2}
  </g>

  <line x1="38" y1="326" x2="466" y2="326" stroke="{t["rule"]}" stroke-width="1" stroke-dasharray="2 4"/>
  <path class="s1" d="{strata[0]}" fill="none" stroke="{t["s1"]}" stroke-width="1.05" stroke-linecap="round"/>
  <path class="s2" d="{strata[1]}" fill="none" stroke="{t["accent_mid"]}" stroke-width="1.2" stroke-linecap="round"/>
  <path class="s3" d="{strata[2]}" fill="none" stroke="{t["accent"]}" stroke-width="1.65" stroke-linecap="round"/>
  <circle cx="38" cy="326" r="2.2" class="cop"/>
  <circle cx="466" cy="326" r="2.2" class="cop"/>
{g_foot_l}
{g_foot_r}
</svg>'''
        (OUT / f"opt-a-signal-{mode}.svg").write_text(svg, encoding="utf-8")

        # 4 Engraved 2-line Social Plates (188x52) — exact 768px aligned grid!
        icons = badge_icons()
        items = [
            ("portfolio", "01", "Portfolio", "adibayuluthfiansyah.dev"),
            ("linkedin",  "02", "LinkedIn",  "/in/adibayuluthfiansyah"),
            ("instagram", "03", "Instagram", "@adibayuluthfiansyah"),
            ("email",     "04", "Email",     "gmail.com"),
        ]
        for slug, num, label, sub in items:
            g_lbl = render_text_paths(label, "Liberation Serif 11", t["ink1"], 44, 12, letter_spacing_px=0.2)
            g_sub = render_text_paths(sub, "Fira Code 6.5", t["muted"], 44, 31, letter_spacing_px=0.1)
            g_num = render_text_paths(num, "Fira Code 7", t["accent"], 178, 12, letter_spacing_px=0.4, align="right")
            bsvg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="188" height="52" viewBox="0 0 188 52" role="img" aria-label="{label}">
  <title>{label}</title>
  <rect fill="{t["bg"]}" width="188" height="52"/>
  <rect x="0.5" y="0.5" width="187" height="51" fill="none" stroke="{t["rule"]}" stroke-width="1"/>
  <rect fill="{t["accent"]}" x="0" y="0" width="20" height="1.5"/>
  <g style="color:{t["accent"]}" transform="translate(0,1)">
    {icons[slug]}
  </g>
{g_lbl}
{g_sub}
{g_num}
</svg>'''
            (OUT / f"opt-a-badge-{slug}-{mode}.svg").write_text(bsvg, encoding="utf-8")
    print("Built Option A (Dark + Light).")


def build_option_b(strata):
    """Option B: Unified Editorial Monolith (Dark, dramatic poster composition)."""
    bg, rule, accent, ink1, ink2, muted = "#090C11", "#1B2430", "#E58A54", "#F7F3EA", "#C9C2B6", "#6D7E91"
    g_rail  = render_text_paths("01", "Fira Code 8", accent, 22, 26, align="center")
    g_alias = render_text_paths("MORN1NGST4R", "Fira Code 8.5", accent, 64, 30, letter_spacing_px=2.2)
    g_tag   = render_text_paths("EDITION · 2026", "Fira Code 7", muted, 470, 31, letter_spacing_px=1.0, align="right")

    g_first = render_text_paths("Adibayu", "Liberation Serif 52", ink1, 61, 102, letter_spacing_px=-1.0)
    g_mid   = render_text_paths("Luthfiansyah", "Liberation Serif 34", ink2, 63, 166, letter_spacing_px=-0.5)
    g_last  = render_text_paths("Setyawan", "Liberation Serif Italic 24", muted, 64, 212, letter_spacing_px=0.2)

    g_role  = render_text_paths("SYSTEMS  ·  SECURITY  ·  INTERFACE CRAFT", "Fira Code 7.5", ink2, 64, 274, letter_spacing_px=1.1)

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="504" height="390" viewBox="0 0 504 390" role="img" aria-label="Adibayu Luthfiansyah Setyawan — Monolith">
  <title>Option B — Unified Editorial Monolith</title>
  <rect fill="{bg}" width="504" height="390"/>
  <rect x="0.5" y="0.5" width="503" height="389" fill="none" stroke="{rule}" stroke-width="1"/>
  <!-- Continuous top copper register bar extending toward portrait seam -->
  <rect fill="{accent}" x="0" y="0" width="44" height="2"/>
  <rect fill="{accent}" x="476" y="0" width="28" height="2"/>

  <!-- Editorial Left Index Rail -->
  <line x1="44" y1="0" x2="44" y2="390" stroke="{rule}" stroke-width="1"/>
{g_rail}
  <line x1="22" y1="54" x2="22" y2="318" stroke="{rule}" stroke-width="1"/>
  <circle cx="22" cy="332" r="2.2" fill="{accent}"/>

{g_alias}
{g_tag}
  <line x1="64" y1="54" x2="470" y2="54" stroke="{rule}" stroke-width="1"/>

{g_first}
{g_mid}
{g_last}

  <line x1="64" y1="262" x2="112" y2="262" stroke="{accent}" stroke-width="1.5"/>
{g_role}

  <!-- Clean Dual-Line Architectural Horizon -->
  <line x1="64" y1="332" x2="504" y2="332" stroke="{rule}" stroke-width="1"/>
  <path d="{strata[1]}" fill="none" stroke="#4A3429" stroke-width="1.1" stroke-linecap="round" transform="translate(18,6) scale(0.95,1)"/>
  <path d="{strata[2]}" fill="none" stroke="{accent}" stroke-width="1.7" stroke-linecap="round" transform="translate(18,6) scale(0.95,1)"/>
  <line x1="488" y1="332" x2="504" y2="332" stroke="{accent}" stroke-width="1.6"/>
</svg>'''
    (OUT / "opt-b-signal.svg").write_text(svg, encoding="utf-8")

    icons = badge_icons()
    for slug, label in [("portfolio", "PORTFOLIO"), ("linkedin", "LINKEDIN"), ("instagram", "INSTAGRAM"), ("email", "EMAIL")]:
        g_lbl = render_text_paths(label, "Fira Code 8.5", ink1, 46, 17, letter_spacing_px=1.3)
        bsvg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="188" height="46" viewBox="0 0 188 46" role="img" aria-label="{label}">
  <title>{label}</title>
  <rect fill="{bg}" width="188" height="46"/>
  <rect x="0.5" y="0.5" width="187" height="45" fill="none" stroke="{rule}" stroke-width="1"/>
  <rect fill="{accent}" x="0" y="0" width="188" height="1.5" opacity="0.75"/>
  <g style="color:{accent}" transform="translate(2,-2)">
    {icons[slug]}
  </g>
{g_lbl}
  <line x1="168" y1="23" x2="176" y2="23" stroke="{muted}" stroke-width="1"/>
</svg>'''
        (OUT / f"opt-b-badge-{slug}.svg").write_text(bsvg, encoding="utf-8")
    print("Built Option B (Monolith).")


def build_option_c(strata):
    """Option C: Swiss Technical Instrument / Spec Plate (Complete Re-theme)."""
    bg, rule, accent, ink1, ink2, muted = "#0B0F14", "#1C2634", "#4C9AFF", "#EDF2F7", "#B8C4D4", "#6E7F94"

    g_sys   = render_text_paths("SYS // MORN1NGST4R", "Fira Code 8.5", accent, 36, 26, letter_spacing_px=1.0)
    g_rev   = render_text_paths("SPEC 02.6", "Fira Code 8", muted, 468, 26, letter_spacing_px=0.8, align="right")

    g_first = render_text_paths("ADIBAYU", "DejaVu Sans Bold 34", ink1, 35, 86, letter_spacing_px=1.2)
    g_last  = render_text_paths("LUTHFIANSYAH SETYAWAN", "Fira Code 11", ink2, 37, 146, letter_spacing_px=1.6)

    # Structured 2x2 Hardware Spec Grid
    specs = [
        ("ROLE",  "Software & Security Eng", 36, 198),
        ("STACK", "Systems · Web · Audio",   264, 198),
        ("ALIAS", "morn1ngst4r",             36, 246),
        ("BASE",  "Indonesia · UTC+7",       264, 246),
    ]
    spec_svg = []
    for k, v, x, y in specs:
        spec_svg.append(render_text_paths(k, "Fira Code 7", muted, x, y, letter_spacing_px=1.2))
        spec_svg.append(render_text_paths(v, "DejaVu Sans 10", ink1, x, y + 16, letter_spacing_px=0.1))

    g_sig = render_text_paths("ELEVATION TRACE // DEPTH-MAP", "Fira Code 6.5", muted, 36, 358, letter_spacing_px=0.8)
    g_ok  = render_text_paths("STATUS: ONLINE", "Fira Code 6.5", accent, 468, 358, letter_spacing_px=0.8, align="right")

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="504" height="390" viewBox="0 0 504 390" role="img" aria-label="Adibayu Luthfiansyah Setyawan — Technical Spec">
  <title>Option C — Swiss Technical Instrument</title>
  <rect fill="{bg}" width="504" height="390"/>
  <rect x="0.5" y="0.5" width="503" height="389" fill="none" stroke="{rule}" stroke-width="1"/>
  <!-- Corner Crosshair Registration -->
  <path d="M12 6 V18 M6 12 H18" stroke="{accent}" stroke-width="1.2"/>
  <rect x="36" y="48" width="432" height="1" fill="{rule}"/>
  <rect x="36" y="48" width="38" height="2" fill="{accent}"/>

{g_sys}
{g_rev}
{g_first}
{g_last}

  <!-- Spec Matrix Hairlines -->
  <line x1="36" y1="184" x2="468" y2="184" stroke="{rule}" stroke-width="1"/>
  <line x1="36" y1="234" x2="468" y2="234" stroke="{rule}" stroke-width="1"/>
  <line x1="36" y1="284" x2="468" y2="284" stroke="{rule}" stroke-width="1"/>
  <line x1="250" y1="184" x2="250" y2="284" stroke="{rule}" stroke-width="1"/>
{chr(10).join(spec_svg)}

  <!-- Precision Cobalt Depth Trace -->
  <line x1="36" y1="328" x2="468" y2="328" stroke="{rule}" stroke-width="1" stroke-dasharray="3 3"/>
  <path d="{strata[0]}" fill="none" stroke="#233750" stroke-width="1.0" stroke-linecap="round" transform="translate(0,2)"/>
  <path d="{strata[2]}" fill="none" stroke="{accent}" stroke-width="1.5" stroke-linecap="round" transform="translate(0,2)"/>
  <rect x="34" y="326" width="4" height="4" fill="{accent}"/>
  <rect x="466" y="326" width="4" height="4" fill="{accent}"/>
  <line x1="492" y1="328" x2="504" y2="328" stroke="{accent}" stroke-width="1.4"/>
{g_sig}
{g_ok}
</svg>'''
    (OUT / "opt-c-signal.svg").write_text(svg, encoding="utf-8")

    for idx, (slug, label) in enumerate([("portfolio", "PORTFOLIO"), ("linkedin", "LINKEDIN"), ("instagram", "INSTAGRAM"), ("email", "EMAIL")], 1):
        g_idx = render_text_paths(f"0{idx}", "Fira Code 7.5", accent, 20, 17, letter_spacing_px=0.5)
        g_lbl = render_text_paths(label, "Fira Code 8.5", ink1, 44, 17, letter_spacing_px=1.0)
        bsvg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="188" height="48" viewBox="0 0 188 48" role="img" aria-label="{label}">
  <title>{label}</title>
  <rect fill="{bg}" width="188" height="48"/>
  <rect x="0.5" y="0.5" width="187" height="47" fill="none" stroke="{rule}" stroke-width="1"/>
  <rect x="10" y="21" width="4" height="4" fill="{accent}"/>
{g_idx}
{g_lbl}
  <path d="M168 27 L174 21 M169 21 H174 V26" fill="none" stroke="{muted}" stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round"/>
</svg>'''
        (OUT / f"opt-c-badge-{slug}.svg").write_text(bsvg, encoding="utf-8")
    print("Built Option C (Swiss Technical Instrument).")


if __name__ == "__main__":
    strata = extract_strata(38, 326, 428)
    build_portraits()
    build_option_a(strata)
    build_option_b(strata)
    build_option_c(strata)
    print(f"All 3 upgrade previews written to {OUT}")
