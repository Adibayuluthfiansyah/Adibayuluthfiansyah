#!/usr/bin/env python3
"""
MORN1NGST4R — Omarchy / Hyprland Rice v3 Preview Generator.
Extracts the exact aesthetic DNA from the user's Omarchy + Hyprland + fish terminal:
  - Frosted dark obsidian glass (#0A0C10) with subtle atmospheric bottom-left bokeh/mist
  - Razor-thin 1px crimson-terracotta active Hyprland border (#A8453E), rx=10
  - Bold-Italic wide-tracked Fira Code header: M O R N 1 N G S T 4 R
  - Bi-color fastfetch readout (crimson keys #D65D54, bone-white values #D8DCE2)
  - 3-tone luminous terminal ASCII (Bone #EAE6E1 -> Crimson #D15B52 -> Smoke #564E54)
  - Authentic fish prompt with animated blinking cursor

Generates 3 distinct previews in rice-lab/rice-v3/ (zero edits to production):
  - V3-A: Omarchy Fastfetch x Luminous 3-Tone Portrait ASCII (unified window)
  - V3-B: Morningstar Star/Nebula ASCII x Minimal Terminal Fetch (direct screenshot soul)
  - V3-C: Hyprland Dual-Pane Tiling (Active Terminal Fetch + Crimson-Lit Intaglio Portrait)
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
OUT = REPO / "rice-lab" / "rice-v3"
OUT.mkdir(parents=True, exist_ok=True)

BAYER4 = (np.array([
    [0,  8,  2, 10],
    [12, 4, 14,  6],
    [3, 11,  1,  9],
    [15, 7, 13,  5]
], dtype=np.float32) + 0.5) / 16.0


def load_gray_cropped(path: Path, w: int, h: int, crop_pct: int = 86) -> np.ndarray:
    cmd = [
        "magick", str(path),
        "-background", "black", "-alpha", "remove", "-alpha", "off",
        "-gravity", "North", "-crop", f"100%x{crop_pct}%+0+0", "+repage",
        "-resize", f"{w}x{h}!",
        "-colorspace", "Gray", "-depth", "8", "gray:-"
    ]
    raw = subprocess.check_output(cmd)
    return np.frombuffer(raw, dtype=np.uint8).reshape((h, w)).astype(np.float32) / 255.0


def load_alpha_cropped(path: Path, w: int, h: int, crop_pct: int = 86) -> np.ndarray:
    cmd = [
        "magick", str(path),
        "-alpha", "extract",
        "-gravity", "North", "-crop", f"100%x{crop_pct}%+0+0", "+repage",
        "-resize", f"{w}x{h}!",
        "-depth", "8", "gray:-"
    ]
    raw = subprocess.check_output(cmd)
    return np.frombuffer(raw, dtype=np.uint8).reshape((h, w)).astype(np.float32) / 255.0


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


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def glass_window_defs() -> str:
    """Shared atmospheric frosted-obsidian Hyprland glass backdrop + subtle bokeh mist."""
    return '''  <defs>
    <linearGradient id="glass-bg" x1="0" y1="0" x2="0.4" y2="1">
      <stop offset="0%" stop-color="#0D1015"/>
      <stop offset="55%" stop-color="#0A0C10"/>
      <stop offset="100%" stop-color="#080A0D"/>
    </linearGradient>
    <radialGradient id="mist-bl" cx="0.22" cy="0.96" r="0.42">
      <stop offset="0%" stop-color="#3E4954" stop-opacity="0.28"/>
      <stop offset="55%" stop-color="#1A2028" stop-opacity="0.10"/>
      <stop offset="100%" stop-color="#080A0D" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="mist-crimson" cx="0.72" cy="0.34" r="0.38">
      <stop offset="0%" stop-color="#C9534B" stop-opacity="0.09"/>
      <stop offset="60%" stop-color="#7A2D28" stop-opacity="0.03"/>
      <stop offset="100%" stop-color="#080A0D" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="border-rim" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#C9564E" stop-opacity="0.82"/>
      <stop offset="50%" stop-color="#8A3732" stop-opacity="0.52"/>
      <stop offset="100%" stop-color="#B84B44" stop-opacity="0.75"/>
    </linearGradient>
    <clipPath id="win-clip">
      <rect x="0.5" y="0.5" width="819" height="339" rx="10"/>
    </clipPath>
  </defs>'''


def build_portrait_ascii_svg_lines(x0: float, y0: float, cols: int = 56, rows: int = 34, cell_h: float = 9.0) -> str:
    """
    Convert Adibayu's portrait into luminous 3-tone Omarchy Terminal ASCII:
      - Bright facial highlights: Bone White (#EAE6E1) dense glyphs (W, M, 8, 0, X)
      - Midtones & structural contours: Crimson-Rust (#D15B52) (+, x, o, :)
      - Shadows / hair / hoodie: Smoky dim (#5B5258) (;, :, .)
    Grouped into compact <text>/<tspan> lines in Fira Code / monospace so SVG stays lightweight & razor-sharp.
    """
    lum = load_gray_cropped(INPUTS / "source-photo.png", cols, rows, crop_pct=86)
    alpha = load_alpha_cropped(INPUTS / "source-photo.png", cols, rows, crop_pct=86)
    edges = load_gray_cropped(INPUTS / "hero-edges.png", cols, rows, crop_pct=86)
    depth = load_gray_cropped(INPUTS / "hero-depth.png", cols, rows, crop_pct=86)

    ramp_bright = "oX08MW"
    ramp_mid = ":+x"
    ramp_dim = ".;:"

    out_lines = []
    # Add a tiny Morningstar '-*-' star flare to the top-left of the portrait silhouette (signature echo!)
    star_rows = {1: (4, "|"), 2: (3, "-*-"), 3: (4, "|")}

    for r in range(rows):
        y = y0 + r * cell_h
        # Fade out bottom 5 rows smoothly
        bust = 1.0 if r < rows - 5 else max(0.0, (rows - 1 - r) / 5.0)
        spans = []
        cur_color = None
        cur_buf = []

        def flush():
            nonlocal cur_color, cur_buf
            if cur_buf:
                txt = esc("".join(cur_buf))
                if cur_color is None:
                    spans.append(txt)
                else:
                    spans.append(f'<tspan fill="{cur_color}">{txt}</tspan>')
                cur_buf = []

        for c in range(cols):
            # Star flare override
            if r in star_rows:
                sc, stxt = star_rows[r]
                if sc <= c < sc + len(stxt):
                    ch = stxt[c - sc]
                    col = "#EAE6E1" if ch == "*" else "#D15B52"
                    if col != cur_color:
                        flush(); cur_color = col
                    cur_buf.append(ch)
                    continue

            a = alpha[r, c] * bust
            if a < 0.22:
                if cur_color is not None:
                    flush(); cur_color = None
                cur_buf.append(" ")
                continue

            v = float(np.clip((lum[r, c] - 0.04) * 1.25, 0.0, 1.0))
            e = float(edges[r, c])
            d = float(depth[r, c])

            if v >= 0.50:
                idx = min(len(ramp_bright) - 1, int((v - 0.50) / 0.50 * len(ramp_bright)))
                ch = ramp_bright[idx]
                col = "#EAE6E1"
            elif v >= 0.24 or (e > 0.32 and d > 0.35):
                idx = min(len(ramp_mid) - 1, int(min(1.0, (v + e * 0.4) * 1.4) * len(ramp_mid)))
                ch = ramp_mid[idx]
                col = "#D15B52"
            else:
                idx = min(len(ramp_dim) - 1, int(v / 0.25 * len(ramp_dim)))
                ch = ramp_dim[idx]
                col = "#5B5258"

            if col != cur_color:
                flush(); cur_color = col
            cur_buf.append(ch)
        flush()

        line_str = "".join(spans)
        if line_str.strip():
            out_lines.append(f'    <text x="{x0:.1f}" y="{y:.1f}" xml:space="preserve">{line_str}</text>')

    return '  <g font-family="Fira Code, DejaVu Sans Mono, monospace" font-size="8.6" font-weight="500" letter-spacing="0.2">\n' + "\n".join(out_lines) + "\n  </g>"


def build_nebula_star_ascii(x0: float, y0: float) -> str:
    """
    Direct tribute to the user's Omarchy terminal ASCII star/nebula sculpture:
    Bright bone-white core (MW80X), crimson-rust energetic wisps (++xxx::), smoky tail (;;ii..),
    plus the iconic '-*-' morningstar flare!
    """
    art = [
        "          |              :oxXXOOXxoi:                         ",
        "         -*-           iXMWMMM88800XXXxi:       .::::..       ",
        "          |          i8WWWWWM8800XXXxooooii::+++++++++++++:-: ",
        "                   xWWWWWWWWWM80XXXxooooiii:::::::::+++++++:+.",
        "                 :xWMMWWWWWWWM80XXxooooii;;ii- ... ::    +++xXX++",
        "             .:+++WMMMWWWWWMM8XXXxoooii;;;;ii    +  .:  :+xXXX+:",
        "          .:: +++ ::.+M8888880XXXxoooiii;;;;iiii-::.:+xXXx+-.",
        "        .:+++::. :: .oM880XXXXxooooii;;;;i---:::::+xXXx++.",
        "       ::++++:: .: +  :80XXXxxooooiii-----:::::++xXX++-.",
        "      ::++++++:  :++-----::::::+++++xxxx++--..",
        "     .+:XXXXXXXx+++::::::++++++xXXx+++----iiio;",
        "     .-+XXXXXXXXXXXx++++++-----iiiiiiiiiiiooi:",
        "          :......:       :;iiiiiiiiiooooi:",
        "                           .:iiiiiii;.",
    ]
    out_lines = []
    for r, row in enumerate(art):
        y = y0 + r * 14.5
        spans = []
        cur_col = None
        buf = []

        def flush():
            nonlocal cur_col, buf
            if buf:
                t = esc("".join(buf))
                spans.append(t if cur_col is None else f'<tspan fill="{cur_col}">{t}</tspan>')
                buf = []

        for ch in row:
            if ch == " ":
                col = None
            elif ch in "WM80O*":
                col = "#EAE6E1"
            elif ch in "Xx+|-":
                col = "#D45D54"
            else:
                col = "#685C62"
            if col != cur_col:
                flush(); cur_col = col
            buf.append(ch)
        flush()
        out_lines.append(f'    <text x="{x0:.1f}" y="{y:.1f}" xml:space="preserve">{"".join(spans)}</text>')

    return '  <g font-family="Fira Code, DejaVu Sans Mono, monospace" font-size="10.2" font-weight="500">\n' + "\n".join(out_lines) + "\n  </g>"


def build_fetch_column(x_key: float, x_val: float, y_start: float, rows_top: list[tuple[str, str]], rows_bot: list[tuple[str, str]]) -> str:
    """Build crisp vector-outlined fastfetch key/value lines + crimson divider + fish prompt."""
    parts = []
    y = y_start
    for k, v in rows_top:
        parts.append(render_text_paths(k, "Fira Code 9.2", "#D65D54", x_key, y))
        parts.append(render_text_paths(v, "Fira Code 9.2", "#D8DCE2", x_val, y))
        y += 20
    div_y = y + 8
    parts.append(f'  <line x1="{x_key}" y1="{div_y}" x2="{x_key + 264}" y2="{div_y}" stroke="#C9534B" stroke-width="1" opacity="0.55"/>')
    y = div_y + 18
    for k, v in rows_bot:
        parts.append(render_text_paths(k, "Fira Code 9.2", "#D65D54", x_key, y))
        parts.append(render_text_paths(v, "Fira Code 9.2", "#D8DCE2", x_val, y))
        y += 20

    # Authentic fish prompt at bottom of fetch
    py = y + 14
    parts.append(f'''  <g transform="translate({x_key},{py})">
    <path d="M10 2 H2 V16 H10" fill="none" stroke="#D65D54" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/>
    <rect x="14" y="0" width="9" height="6.5" rx="1" fill="#D65D54"/>
    <path d="M15 11 L19 14.5 L15 18" fill="none" stroke="#9AA3AE" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/>
    <rect x="26" y="7" width="6.5" height="12" fill="#D8DCE2" class="cursor"/>
  </g>''')
    parts.append(render_text_paths("~", "Fira Code 8.5", "#D8DCE2", x_key + 25, py - 2))
    return "\n".join(parts)


def build_dock_badges(prefix: str, style_mode: str):
    """Build 4 sleek 200x40 Hyprland/Waybar-style floating glass badges (total width ~820px)."""
    items = [
        ("portfolio", "01", "portfolio", "adibayuluthfiansyah.dev"),
        ("linkedin",  "02", "linkedin",  "/in/adibayuluthfiansyah"),
        ("instagram", "03", "instagram", "@adibayuluthfiansyah"),
        ("email",     "04", "email",     "gmail.com"),
    ]
    for slug, num, label, sub in items:
        if style_mode == "waybar":
            g_num = render_text_paths(f"[{num}]", "Fira Code 8", "#D65D54", 14, 13.5)
            g_lbl = render_text_paths(label, "Fira Code 9", "#E6E2DC", 48, 13)
            g_arr = render_text_paths("->", "Fira Code 8", "#6C6468", 184, 13.5, align="right")
            svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="198" height="40" viewBox="0 0 198 40" role="img" aria-label="{label}">
  <title>{label}</title>
  <rect x="0.5" y="0.5" width="197" height="39" rx="7" fill="#0B0E13" stroke="#9B3E38" stroke-opacity="0.55" stroke-width="1"/>
  <rect x="0.5" y="10" width="2" height="20" rx="1" fill="#D65D54"/>
{g_num}
{g_lbl}
{g_arr}
</svg>'''
        elif style_mode == "cmd":
            cmd_txt = f"open {label}" if slug != "email" else "mail adibayu"
            g_pr  = render_text_paths("❯", "Fira Code 9", "#D65D54", 14, 13)
            g_cmd = render_text_paths(cmd_txt, "Fira Code 8.5", "#D8DCE2", 30, 13.5)
            svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="198" height="40" viewBox="0 0 198 40" role="img" aria-label="{label}">
  <title>{label}</title>
  <rect x="0.5" y="0.5" width="197" height="39" rx="7" fill="#0A0C10" stroke="#2A2428" stroke-width="1"/>
  <line x1="14" y1="39.5" x2="46" y2="39.5" stroke="#D65D54" stroke-width="1.5"/>
{g_pr}
{g_cmd}
</svg>'''
        else:  # tiled
            g_num = render_text_paths(num, "Fira Code 7.5", "#D65D54", 14, 14)
            g_lbl = render_text_paths(label.upper(), "Fira Code 8.5", "#EAE6E1", 38, 13.5, letter_spacing_px=0.8)
            g_dot = '<circle cx="182" cy="20" r="2.2" fill="#D65D54" opacity="0.75"/>'
            svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="198" height="40" viewBox="0 0 198 40" role="img" aria-label="{label}">
  <title>{label}</title>
  <rect x="0.5" y="0.5" width="197" height="39" rx="6" fill="#0B0D11" stroke="#36282A" stroke-width="1"/>
  <rect x="0.5" y="0.5" width="197" height="1.5" rx="1" fill="#B84B44" opacity="0.5"/>
{g_num}
{g_lbl}
  {g_dot}
</svg>'''
        (OUT / f"{prefix}-badge-{slug}.svg").write_text(svg, encoding="utf-8")


def build_v3_a():
    """V3-A: Unified Omarchy Terminal Window — Fastfetch + Luminous 3-Tone Portrait ASCII."""
    g_title = render_text_paths("M O R N 1 N G S T 4 R", "Fira Code Bold Italic 10.5", "#EDE9E3", 30, 26, letter_spacing_px=0.6)
    fetch = build_fetch_column(
        30, 114, 66,
        [
            ("User",   "Adibayu Luthfiansyah"),
            ("Role",   "Software & Security"),
            ("System", "Omarchy · Hyprland"),
            ("Shell",  "fish"),
            ("Focus",  "Systems · Web · UI"),
        ],
        [
            ("Alias",  "morn1ngst4r"),
            ("Base",   "Indonesia · UTC+7"),
            ("Status", "Building & Ricing"),
        ]
    )
    ascii_art = build_portrait_ascii_svg_lines(452, 28, cols=56, rows=33, cell_h=9.2)

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="820" height="340" viewBox="0 0 820 340" role="img" aria-label="MORN1NGST4R — Omarchy Terminal Profile">
  <title>MORN1NGST4R — Omarchy Fastfetch x Portrait ASCII</title>
  <style>
    .cursor {{ animation: blink 1.15s steps(1) infinite; }}
    @keyframes blink {{ 0%, 54% {{ opacity: 1; }} 55%, 100% {{ opacity: 0.15; }} }}
    @media (prefers-reduced-motion: reduce) {{ .cursor {{ animation: none; opacity: 1; }} }}
  </style>
{glass_window_defs()}
  <g clip-path="url(#win-clip)">
    <rect width="820" height="340" fill="url(#glass-bg)"/>
    <rect width="820" height="340" fill="url(#mist-bl)"/>
    <rect width="820" height="340" fill="url(#mist-crimson)"/>
  </g>
  <rect x="0.5" y="0.5" width="819" height="339" rx="10" fill="none" stroke="url(#border-rim)" stroke-width="1.2"/>
{g_title}
{fetch}
{ascii_art}
</svg>'''
    (OUT / "v3-a-hero.svg").write_text(svg, encoding="utf-8")
    build_dock_badges("v3-a", "waybar")
    print("Built Rice V3-A (Omarchy Fastfetch x Portrait ASCII).")


def build_v3_b():
    """V3-B: Morningstar Star/Nebula ASCII x Minimal Terminal Fetch (exact screenshot soul)."""
    g_title = render_text_paths("M O R N 1 N G S T 4 R", "Fira Code Bold Italic 11", "#EDE9E3", 30, 26, letter_spacing_px=0.8)
    g_sub   = render_text_paths("adibayu luthfiansyah setyawan", "Fira Code 8", "#6C6468", 790, 29, align="right")
    fetch = build_fetch_column(
        30, 112, 68,
        [
            ("System",  "Omarchy"),
            ("Desktop", "Hyprland"),
            ("Shell",   "fish"),
            ("Role",    "Software & Security"),
            ("Craft",   "Systems · Web · DSP"),
        ],
        [
            ("Handle",  "@Adibayuluthfiansyah"),
            ("Site",    "adibayuluthfiansyah.dev"),
            ("Base",    "Indonesia (UTC+7)"),
        ]
    )
    nebula = build_nebula_star_ascii(365, 58)

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="820" height="340" viewBox="0 0 820 340" role="img" aria-label="MORN1NGST4R — Morningstar Nebula Terminal">
  <title>MORN1NGST4R — Morningstar Nebula x Minimal Fetch</title>
  <style>
    .cursor {{ animation: blink 1.15s steps(1) infinite; }}
    @keyframes blink {{ 0%, 54% {{ opacity: 1; }} 55%, 100% {{ opacity: 0.15; }} }}
    @media (prefers-reduced-motion: reduce) {{ .cursor {{ animation: none; opacity: 1; }} }}
  </style>
{glass_window_defs()}
  <g clip-path="url(#win-clip)">
    <rect width="820" height="340" fill="url(#glass-bg)"/>
    <rect width="820" height="340" fill="url(#mist-bl)"/>
    <rect width="820" height="340" fill="url(#mist-crimson)"/>
  </g>
  <rect x="0.5" y="0.5" width="819" height="339" rx="10" fill="none" stroke="url(#border-rim)" stroke-width="1.2"/>
{g_title}
{g_sub}
{fetch}
{nebula}
</svg>'''
    (OUT / "v3-b-hero.svg").write_text(svg, encoding="utf-8")
    build_dock_badges("v3-b", "cmd")
    print("Built Rice V3-B (Morningstar Nebula x Minimal Fetch).")


def build_v3_c():
    """V3-C: Hyprland Dual-Pane Tiling (Active Crimson-Bordered Terminal + Crimson-Lit Intaglio Portrait)."""
    # Left tiled window: 516 x 340
    g_title = render_text_paths("M O R N 1 N G S T 4 R", "Fira Code Bold Italic 11", "#EDE9E3", 28, 26, letter_spacing_px=0.8)
    g_ws    = render_text_paths("ws:01", "Fira Code 8", "#D65D54", 488, 28, align="right")
    fetch = build_fetch_column(
        28, 114, 68,
        [
            ("User",    "Adibayu Luthfiansyah Setyawan"),
            ("System",  "Omarchy · Hyprland"),
            ("Shell",   "fish"),
            ("Role",    "Software & Security Engineer"),
            ("Focus",   "Systems · Web · Audio DSP"),
        ],
        [
            ("Site",    "adibayuluthfiansyah.dev"),
            ("Base",    "Indonesia · UTC+7"),
            ("Mode",    "Dark Glass // Crimson"),
        ]
    )

    left_svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="516" height="340" viewBox="0 0 516 340" role="img" aria-label="MORN1NGST4R — Hyprland Terminal Pane">
  <title>MORN1NGST4R — Hyprland Dual-Pane Left</title>
  <style>
    .cursor {{ animation: blink 1.15s steps(1) infinite; }}
    @keyframes blink {{ 0%, 54% {{ opacity: 1; }} 55%, 100% {{ opacity: 0.15; }} }}
    @media (prefers-reduced-motion: reduce) {{ .cursor {{ animation: none; opacity: 1; }} }}
  </style>
  <defs>
    <linearGradient id="g-bg" x1="0" y1="0" x2="0.4" y2="1">
      <stop offset="0%" stop-color="#0D1015"/>
      <stop offset="100%" stop-color="#080A0D"/>
    </linearGradient>
    <radialGradient id="g-mist" cx="0.25" cy="0.95" r="0.5">
      <stop offset="0%" stop-color="#3E4954" stop-opacity="0.28"/>
      <stop offset="100%" stop-color="#080A0D" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="c-left"><rect x="0.5" y="0.5" width="515" height="339" rx="10"/></clipPath>
  </defs>
  <g clip-path="url(#c-left)">
    <rect width="516" height="340" fill="url(#g-bg)"/>
    <rect width="516" height="340" fill="url(#g-mist)"/>
  </g>
  <rect x="0.5" y="0.5" width="515" height="339" rx="10" fill="none" stroke="#C4524A" stroke-opacity="0.78" stroke-width="1.2"/>
{g_title}
{g_ws}
{fetch}
</svg>'''
    (OUT / "v3-c-left.svg").write_text(left_svg, encoding="utf-8")

    # Right tiled window: 294 x 340 Crimson-Lit Moody Portrait PNG (with rounded Hyprland border!)
    W, H = 294, 340
    pw, ph = 276, 326
    ox, oy = (W - pw) // 2, H - ph
    lum = load_gray_cropped(INPUTS / "source-photo.png", pw, ph, crop_pct=86)
    alpha = load_alpha_cropped(INPUTS / "source-photo.png", pw, ph, crop_pct=86)
    depth = load_gray_cropped(INPUTS / "hero-depth.png", pw, ph, crop_pct=86)
    edges = load_gray_cropped(INPUTS / "hero-edges.png", pw, ph, crop_pct=86)

    bayer = np.tile(BAYER4, (ph // 4 + 1, pw // 4 + 1))[:ph, :pw]
    yy = np.arange(ph, dtype=np.float32)[:, None]
    yn = yy / float(ph - 1)
    bust = np.where(yn < 0.80, 1.0, np.clip(1.0 - (np.maximum(0.0, yn - 0.80) / 0.20) ** 1.35, 0.0, 1.0))

    bg = np.array([10, 12, 16], dtype=np.float32)
    bone = np.array([234, 230, 225], dtype=np.float32)
    crim = np.array([214, 93, 84], dtype=np.float32)

    lum_c = np.clip((lum - 0.02) * 1.24, 0.0, 1.0) * alpha
    tone = (lum_c * 0.84 + (lum_c > bayer * 0.75).astype(np.float32) * 0.16) * bust
    rim = np.clip(edges * depth * 0.72 * bust, 0, 1)

    sub = (
        bg[None, None, :] * (1.0 - tone[:, :, None]) +
        bone[None, None, :] * (tone[:, :, None] * 0.92) +
        crim[None, None, :] * (rim[:, :, None] * 0.85)
    )
    canvas = np.broadcast_to(bg, (H, W, 3)).copy()
    canvas[oy:oy + ph, ox:ox + pw] = np.clip(sub, 0, 255)

    raw_png = OUT / "v3-c-right-raw.png"
    out_png = OUT / "v3-c-right.png"
    subprocess.run([
        "magick", "-size", f"{W}x{H}", "-depth", "8", "rgb:-", "-strip", str(raw_png)
    ], input=canvas.astype(np.uint8).tobytes(), check=True)
    # Apply authentic 10px rounded Hyprland window corners + subtle dim inactive window border
    subprocess.run([
        "magick", str(raw_png),
        "(", "+clone", "-alpha", "extract", "-draw", f"fill black polygon 0,0 0,10 10,0 fill white circle 10,10 10,0",
        "(", "+clone", "-flip", ")", "-compose", "Multiply", "-composite",
        "(", "+clone", "-flop", ")", "-compose", "Multiply", "-composite", ")",
        "-alpha", "off", "-compose", "CopyOpacity", "-composite",
        "-fill", "none", "-stroke", "#5C3030", "-strokewidth", "1.2",
        "-draw", f"roundrectangle 0.5,0.5 {W-1.5},{H-1.5} 10,10",
        str(out_png)
    ], check=True)
    raw_png.unlink(missing_ok=True)
    build_dock_badges("v3-c", "tiled")
    print("Built Rice V3-C (Hyprland Dual-Pane Tiling).")


if __name__ == "__main__":
    build_v3_a()
    build_v3_b()
    build_v3_c()
    print(f"All 3 Omarchy/Hyprland Rice v3 previews built in {OUT}")
