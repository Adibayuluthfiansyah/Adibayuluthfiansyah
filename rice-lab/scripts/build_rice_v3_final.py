#!/usr/bin/env python3
"""
MORN1NGST4R — Production Omarchy / Hyprland 3D ASCII Banner Generator (Fullstack Developer).
Builds:
  - 3-plane 3D depth-parallax ASCII portrait derived from hero-depth.png (deep / mid / foreground crest)
  - Crisp crimson volumetric 3D depth extrusion behind foreground/mid planes
  - Subtle suspended bust floor shadow + calm crimson volumetric light sweep
  - Zero '-*-' star flare (removed per user request)
  - Typography-audited 3-tier Fira Code hierarchy + authentic blinking fish prompt
  - 4 zero-wrap 186x40 Waybar-style social badges (768px row under 800px hero)
"""

import re
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np

REPO = Path("/home/adibayu/Projects/Adibayuluthfiansyah")
INPUTS = REPO / "rice-lab" / "inputs"
OUT = REPO / "rice-lab" / "rice-v3-final"
OUT.mkdir(parents=True, exist_ok=True)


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
                      letter_spacing_px: float = 0.0, align: str = "left",
                      cls: str = "", opacity: float = 1.0) -> str:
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

    c_attr = f' class="{cls}"' if cls else ""
    op_attr = f' opacity="{opacity:.2f}"' if opacity < 0.999 else ""
    return f'  <g fill="{fill}"{c_attr}{op_attr}>\n' + "\n".join(placed) + "\n  </g>"


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def build_3d_ascii_planes(x0: float, y0: float, cols: int = 54, rows: int = 32, cell_h: float = 9.0) -> str:
    """
    Build a true 3-plane 3D depth-parallax ASCII portrait from hero-depth.png:
      - Plane 0 (Deep / Back): hair, hoodie, rear silhouette -> subtle rear parallax drift
      - Plane 1 (Mid-Relief): cheek, jaw, crimson structural contours -> mid parallax + subtle depth shadow
      - Plane 2 (Foreground Crest): lit facial relief closest to camera -> crimson volumetric extrusion + foreground parallax
    """
    lum = load_gray_cropped(INPUTS / "source-photo.png", cols, rows, crop_pct=86)
    alpha = load_alpha_cropped(INPUTS / "source-photo.png", cols, rows, crop_pct=86)
    edges = load_gray_cropped(INPUTS / "hero-edges.png", cols, rows, crop_pct=86)
    depth = load_gray_cropped(INPUTS / "hero-depth.png", cols, rows, crop_pct=86)

    ramp_bright = "oX08MW"
    ramp_mid = ":+x"
    ramp_dim = ".;:"

    # 3 depth planes: 0=back, 1=mid, 2=front, plus extrusion shadows for mid & front
    plane_lines = {0: [], 1: [], 2: []}
    extrude_lines = {1: [], 2: []}

    for r in range(rows):
        y = y0 + r * cell_h
        bust = 1.0 if r < rows - 5 else max(0.0, (rows - 1 - r) / 5.0)

        # Buffers per plane for this row
        row_chars = {0: [], 1: [], 2: []}
        ext_chars = {1: [], 2: []}

        for c in range(cols):
            a = alpha[r, c] * bust
            if a < 0.22:
                for p in (0, 1, 2):
                    row_chars[p].append((None, " "))
                ext_chars[1].append(" ")
                ext_chars[2].append(" ")
                continue

            v = float(np.clip((lum[r, c] - 0.04) * 1.25, 0.0, 1.0))
            e = float(edges[r, c])
            d = float(depth[r, c])

            # Assign glyph & color by luminance + edge, and assign 3D plane by depth + highlight
            if v >= 0.48:
                idx = min(len(ramp_bright) - 1, int((v - 0.48) / 0.52 * len(ramp_bright)))
                ch = ramp_bright[idx]
                col = "#F4F0EA" if d >= 0.52 else "#E2DDD6"
                plane = 2 if (d >= 0.46 or v >= 0.62) else 1
            elif v >= 0.23 or (e > 0.30 and d > 0.34):
                idx = min(len(ramp_mid) - 1, int(min(1.0, (v + e * 0.4) * 1.4) * len(ramp_mid)))
                ch = ramp_mid[idx]
                col = "#D96259"
                plane = 1 if d >= 0.30 else 0
            else:
                idx = min(len(ramp_dim) - 1, int(v / 0.24 * len(ramp_dim)))
                ch = ramp_dim[idx]
                col = "#595057"
                plane = 0

            for p in (0, 1, 2):
                if p == plane:
                    row_chars[p].append((col, ch))
                else:
                    row_chars[p].append((None, " "))

            ext_chars[1].append(ch if plane == 1 else " ")
            ext_chars[2].append(ch if plane == 2 else " ")

        # Emit compact <text> lines per plane
        for p in (0, 1, 2):
            spans = []
            cur_col = None
            buf = []

            def flush():
                nonlocal cur_col, buf
                if buf:
                    t = esc("".join(buf))
                    spans.append(t if cur_col is None else f'<tspan fill="{cur_col}">{t}</tspan>')
                    buf = []

            for col, ch in row_chars[p]:
                if col != cur_col:
                    flush(); cur_col = col
                buf.append(ch)
            flush()
            joined = "".join(spans)
            if any(col is not None for col, _ in row_chars[p]):
                plane_lines[p].append(f'      <text x="{x0:.1f}" y="{y:.1f}" xml:space="preserve">{joined}</text>')

        for p in (1, 2):
            s = "".join(ext_chars[p])
            if s.strip():
                extrude_lines[p].append(f'      <text x="{x0:.1f}" y="{y:.1f}" xml:space="preserve">{esc(s)}</text>')

    font_attrs = 'font-family="Fira Code, DejaVu Sans Mono, monospace" font-size="8.5" font-weight="500" letter-spacing="0.2"'
    return f'''  <g class="ascii-in" {font_attrs}>
    <!-- 3D Plane 0: Deep Background Silhouette (rear parallax) -->
    <g class="p3d-back">
{chr(10).join(plane_lines[0])}
    </g>

    <!-- 3D Plane 1: Mid-Relief Extrusion Shadow + Crimson Contours -->
    <g class="p3d-mid">
      <g transform="translate(2.0,1.4)" fill="#5E201D" opacity="0.52">
{chr(10).join(extrude_lines[1])}
      </g>
{chr(10).join(plane_lines[1])}
    </g>

    <!-- 3D Plane 2: Foreground Crest (2-step volumetric crimson/umber extrusion + luminous bone highlight) -->
    <g class="p3d-front">
      <g transform="translate(3.4,2.4)" fill="#4D1715" opacity="0.55">
{chr(10).join(extrude_lines[2])}
      </g>
      <g transform="translate(1.7,1.2)" fill="#B5463E" opacity="0.65">
{chr(10).join(extrude_lines[2])}
      </g>
      <g class="crest-glow">
{chr(10).join(plane_lines[2])}
      </g>
    </g>
  </g>'''


def build_hero():
    g_title = render_text_paths("M O R N 1 N G S T 4 R", "Fira Code Bold Italic 12.2", "#F2EEE8", 32, 28, letter_spacing_px=1.0, cls="row-0")

    top_rows = [
        ("Name",  "Adibayu Luthfiansyah Setyawan"),
        ("Role",  "Fullstack Developer"),
        ("Focus", "Web Apps · APIs · UI Systems"),
    ]
    bot_rows = [
        ("Craft", "Frontend · Backend · Architecture"),
        ("Site",  "adibayuluthfiansyah.dev"),
        ("Base",  "Indonesia · UTC+7"),
    ]

    x_key, x_val = 32, 114
    parts = []
    y = 78
    for i, (k, v) in enumerate(top_rows, 1):
        val_col = "#F2EEE8" if k in ("Name", "Role") else "#D6DCE4"
        parts.append(f'  <g class="row-{i}">')
        parts.append(render_text_paths(k, "Fira Code Medium 9.2", "#D96259", x_key, y, letter_spacing_px=0.35))
        parts.append(render_text_paths(v, "Fira Code Medium 9.8", val_col, x_val, y - 0.5, letter_spacing_px=0.2))
        parts.append('  </g>')
        y += 24

    div_y = y + 8
    parts.append(f'  <line x1="{x_key}" y1="{div_y}" x2="{x_key + 318}" y2="{div_y}" stroke="#C9534B" stroke-width="1" opacity="0.6" class="div-draw"/>')
    y = div_y + 20

    for j, (k, v) in enumerate(bot_rows, 4):
        parts.append(f'  <g class="row-{j}">')
        parts.append(render_text_paths(k, "Fira Code Medium 9.0", "#C85A52", x_key, y, letter_spacing_px=0.35))
        parts.append(render_text_paths(v, "Fira Code 9.4", "#BDC6D1", x_val, y - 0.3, letter_spacing_px=0.2))
        parts.append('  </g>')
        y += 23

    py = y + 16
    parts.append(f'''  <g class="row-7" transform="translate({x_key},{py})">
    <path d="M10 2 H2 V16 H10" fill="none" stroke="#D96259" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/>
    <rect x="14" y="0" width="9" height="6.5" rx="1" fill="#D96259"/>
    <path d="M15 11 L19 14.5 L15 18" fill="none" stroke="#9AA3AE" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/>
    <rect x="26" y="7" width="6.5" height="12" fill="#EAE6E1" class="cursor"/>
  </g>''')
    parts.append(render_text_paths("~", "Fira Code Medium 8.5", "#EAE6E1", x_key + 25, py - 2, cls="row-7"))

    ascii_3d = build_3d_ascii_planes(442, 26, cols=54, rows=32, cell_h=9.0)

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="800" height="332" viewBox="0 0 800 332" role="img" aria-label="Adibayu Luthfiansyah Setyawan — Fullstack Developer (MORN1NGST4R)">
  <title>MORN1NGST4R — Adibayu Luthfiansyah Setyawan · Fullstack Developer</title>
  <style>
    .row-0 {{ animation: rise 0.45s cubic-bezier(0.23, 1, 0.32, 1) 0.04s both; }}
    .row-1 {{ animation: rise 0.45s cubic-bezier(0.23, 1, 0.32, 1) 0.10s both; }}
    .row-2 {{ animation: rise 0.45s cubic-bezier(0.23, 1, 0.32, 1) 0.15s both; }}
    .row-3 {{ animation: rise 0.45s cubic-bezier(0.23, 1, 0.32, 1) 0.20s both; }}
    .row-4 {{ animation: rise 0.45s cubic-bezier(0.23, 1, 0.32, 1) 0.28s both; }}
    .row-5 {{ animation: rise 0.45s cubic-bezier(0.23, 1, 0.32, 1) 0.33s both; }}
    .row-6 {{ animation: rise 0.45s cubic-bezier(0.23, 1, 0.32, 1) 0.38s both; }}
    .row-7 {{ animation: rise 0.45s cubic-bezier(0.23, 1, 0.32, 1) 0.44s both; }}
    .div-draw {{ stroke-dasharray: 320; animation: draw 0.55s cubic-bezier(0.23, 1, 0.32, 1) 0.24s both; }}
    .ascii-in {{ animation: fadeIn 0.72s cubic-bezier(0.23, 1, 0.32, 1) 0.14s both; }}

    /* True 3-Plane 3D Depth Parallax Sway (gentle orbital camera shift) */
    .p3d-back  {{ animation: swayBack  6.8s ease-in-out 0.6s infinite; }}
    .p3d-mid   {{ animation: swayMid   6.8s ease-in-out 0.6s infinite; }}
    .p3d-front {{ animation: swayFront 6.8s ease-in-out 0.6s infinite; }}
    .crest-glow {{ animation: shimmer  4.4s ease-in-out 0.8s infinite; }}
    .scan-band {{ opacity: 0; animation: sweep 7.6s cubic-bezier(0.4, 0, 0.2, 1) 1.0s infinite both; }}
    .cursor {{ animation: blink 1.1s steps(1) infinite; }}

    @keyframes rise {{ from {{ opacity: 0; transform: translateY(4px); }} to {{ opacity: 1; transform: translateY(0); }} }}
    @keyframes fadeIn {{ from {{ opacity: 0; }} to {{ opacity: 1; }} }}
    @keyframes draw {{ from {{ stroke-dashoffset: 320; }} to {{ stroke-dashoffset: 0; }} }}
    @keyframes swayBack {{
      0%, 100% {{ transform: translate(-1.6px, 0.5px); }}
      50%      {{ transform: translate( 1.6px,-0.5px); }}
    }}
    @keyframes swayMid {{
      0%, 100% {{ transform: translate( 0.6px,-0.2px); }}
      50%      {{ transform: translate(-0.6px, 0.2px); }}
    }}
    @keyframes swayFront {{
      0%, 100% {{ transform: translate( 2.8px,-1.1px); }}
      50%      {{ transform: translate(-2.8px, 1.1px); }}
    }}
    @keyframes shimmer {{
      0%, 100% {{ opacity: 0.90; }}
      50%      {{ opacity: 1.00; }}
    }}
    @keyframes sweep {{
      0%   {{ transform: translateY(-42px); opacity: 0; }}
      7%   {{ opacity: 1; }}
      34%  {{ transform: translateY(332px); opacity: 0.9; }}
      40%  {{ opacity: 0; }}
      100% {{ transform: translateY(332px); opacity: 0; }}
    }}
    @keyframes blink {{ 0%, 54% {{ opacity: 1; }} 55%, 100% {{ opacity: 0.12; }} }}

    @media (prefers-reduced-motion: reduce) {{
      .row-0, .row-1, .row-2, .row-3, .row-4, .row-5, .row-6, .row-7,
      .div-draw, .ascii-in, .p3d-back, .p3d-mid, .p3d-front, .crest-glow, .scan-band, .cursor {{
        animation: none; opacity: 1; transform: none; stroke-dashoffset: 0;
      }}
      .scan-band {{ opacity: 0; }}
    }}
  </style>
  <defs>
    <linearGradient id="glass-bg" x1="0" y1="0" x2="0.4" y2="1">
      <stop offset="0%" stop-color="#0D1015"/>
      <stop offset="55%" stop-color="#0A0C10"/>
      <stop offset="100%" stop-color="#080A0D"/>
    </linearGradient>
    <radialGradient id="mist-bl" cx="0.22" cy="0.96" r="0.44">
      <stop offset="0%" stop-color="#3E4954" stop-opacity="0.28"/>
      <stop offset="55%" stop-color="#1A2028" stop-opacity="0.10"/>
      <stop offset="100%" stop-color="#080A0D" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="mist-crimson" cx="0.74" cy="0.44" r="0.34">
      <stop offset="0%" stop-color="#C9534B" stop-opacity="0.13"/>
      <stop offset="55%" stop-color="#7A2D28" stop-opacity="0.04"/>
      <stop offset="100%" stop-color="#080A0D" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="floor-shadow" cx="0.5" cy="0.5" r="0.5">
      <stop offset="0%" stop-color="#000000" stop-opacity="0.75"/>
      <stop offset="100%" stop-color="#000000" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="border-rim" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#C9564E" stop-opacity="0.82"/>
      <stop offset="50%" stop-color="#8A3732" stop-opacity="0.52"/>
      <stop offset="100%" stop-color="#B84B44" stop-opacity="0.75"/>
    </linearGradient>
    <linearGradient id="scan-grad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#D65D54" stop-opacity="0"/>
      <stop offset="50%" stop-color="#E87A70" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#D65D54" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="win-clip">
      <rect x="0.5" y="0.5" width="799" height="331" rx="10"/>
    </clipPath>
    <clipPath id="portrait-clip">
      <rect x="430" y="8" width="360" height="316"/>
    </clipPath>
  </defs>

  <g clip-path="url(#win-clip)">
    <rect width="800" height="332" fill="url(#glass-bg)"/>
    <rect width="800" height="332" fill="url(#mist-bl)"/>
    <rect width="800" height="332" fill="url(#mist-crimson)"/>
    <!-- Subtle suspended 3D floor shadow under bust -->
    <ellipse cx="608" cy="312" rx="118" ry="12" fill="url(#floor-shadow)"/>
  </g>
  <rect x="0.5" y="0.5" width="799" height="331" rx="10" fill="none" stroke="url(#border-rim)" stroke-width="1.2"/>

{g_title}
{chr(10).join(parts)}
{ascii_3d}
  <g clip-path="url(#portrait-clip)">
    <rect x="430" y="0" width="360" height="38" fill="url(#scan-grad)" class="scan-band"/>
  </g>
</svg>'''
    (OUT / "omarchy-hero.svg").write_text(svg, encoding="utf-8")
    print(f"Built 3D omarchy-hero.svg ({(OUT / 'omarchy-hero.svg').stat().st_size / 1024:.1f} KB)")


def build_badges():
    """4 sleek 186x40 Waybar-style badges (total row ~768px -> ZERO 3+1 orphan wrap on GitHub desktop!)."""
    items = [
        ("portfolio", "01", "portfolio", "0.26s"),
        ("linkedin",  "02", "linkedin",  "0.32s"),
        ("instagram", "03", "instagram", "0.38s"),
        ("email",     "04", "email",     "0.44s"),
    ]
    for slug, num, label, delay in items:
        g_num = render_text_paths(f"[{num}]", "Fira Code Medium 8.0", "#D96259", 14, 13.5, letter_spacing_px=0.2)
        g_lbl = render_text_paths(label, "Fira Code Medium 9.0", "#EAE6E1", 48, 13.0, letter_spacing_px=0.25)
        g_arr = render_text_paths("->", "Fira Code 8.0", "#766D72", 172, 13.5, align="right")
        svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="186" height="40" viewBox="0 0 186 40" role="img" aria-label="{label}">
  <title>{label}</title>
  <style>
    .in {{ animation: rise 0.42s cubic-bezier(0.23, 1, 0.32, 1) {delay} both; }}
    @keyframes rise {{ from {{ opacity: 0; transform: translateY(3px); }} to {{ opacity: 1; transform: translateY(0); }} }}
    @media (prefers-reduced-motion: reduce) {{ .in {{ animation: none; opacity: 1; transform: none; }} }}
  </style>
  <g class="in">
    <rect x="0.5" y="0.5" width="185" height="39" rx="7" fill="#0B0E13" stroke="#9B3E38" stroke-opacity="0.55" stroke-width="1"/>
    <rect x="0.5" y="10" width="2" height="20" rx="1" fill="#D96259"/>
{g_num}
{g_lbl}
{g_arr}
  </g>
</svg>'''
        (OUT / f"omarchy-badge-{slug}.svg").write_text(svg, encoding="utf-8")
    print("Built 4 Waybar badges (186x40).")


if __name__ == "__main__":
    build_hero()
    build_badges()
