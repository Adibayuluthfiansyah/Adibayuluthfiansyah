#!/usr/bin/env python3
"""
Copperplate Circuit v2 (Refined Pass) — Fine Directional ASCII Engraving,
5 Minimal Copywriting Variations, and 4 Custom Archival Social Banners.

Zero external dependencies beyond stdlib + NumPy + ImageMagick (`magick`).
All output SVGs are 100% GitHub-compatible (no JS, no external URLs,
static-safe opacity:1 base state, prefers-reduced-motion support, dark & light pairs).
"""

import html
import subprocess
from pathlib import Path
import numpy as np

ROOT = Path("/home/adibayu/Projects/Adibayuluthfiansyah/rice-lab")
INPUTS = ROOT / "inputs"
OUT = ROOT / "assets" / "copperplate-v2"
OUT.mkdir(parents=True, exist_ok=True)

BAYER4 = (np.array([
    [0,  8,  2, 10],
    [12, 4, 14,  6],
    [3, 11,  1,  9],
    [15, 7, 13,  5]
], dtype=np.float32) + 0.5) / 16.0


def load_gray_cropped(path: Path, w: int, h: int) -> np.ndarray:
    """Crop tightly to head & upper shoulders (top 86%) for refined portrait framing."""
    cmd = [
        "magick", str(path),
        "-background", "black", "-alpha", "remove", "-alpha", "off",
        "-gravity", "North", "-crop", "100%x86%+0+0", "+repage",
        "-resize", f"{w}x{h}!",
        "-colorspace", "Gray", "-depth", "8", "gray:-"
    ]
    raw = subprocess.check_output(cmd)
    return np.frombuffer(raw, dtype=np.uint8).reshape((h, w)).astype(np.float32) / 255.0


def load_alpha_cropped(path: Path, w: int, h: int) -> np.ndarray:
    cmd = [
        "magick", str(path),
        "-alpha", "extract",
        "-gravity", "North", "-crop", "100%x86%+0+0", "+repage",
        "-resize", f"{w}x{h}!",
        "-depth", "8", "gray:-"
    ]
    raw = subprocess.check_output(cmd)
    return np.frombuffer(raw, dtype=np.uint8).reshape((h, w)).astype(np.float32) / 255.0


def compute_sobel(img: np.ndarray):
    p = np.pad(img, 1, mode="edge")
    gx = (
        -p[:-2, :-2] + p[:-2, 2:]
        - 2.0 * p[1:-1, :-2] + 2.0 * p[1:-1, 2:]
        - p[2:, :-2] + p[2:, 2:]
    )
    gy = (
        -p[:-2, :-2] - 2.0 * p[:-2, 1:-1] - p[:-2, 2:]
        + p[2:, :-2] + 2.0 * p[2:, 1:-1] + p[2:, 2:]
    )
    mag = np.hypot(gx, gy)
    mag = mag / (mag.max() + 1e-6)
    ang = (np.degrees(np.arctan2(gy, gx)) + 180.0) % 180.0
    return mag, ang


def dir_char(angle_deg: float) -> str:
    """Tangent engraving stroke matching contour direction."""
    tang = (angle_deg + 90.0) % 180.0
    if tang < 22.5 or tang >= 157.5:
        return "-"
    elif tang < 67.5:
        return "\\"
    elif tang < 112.5:
        return "|"
    else:
        return "/"


def generate_directional_ascii_layers(theme: str):
    """
    Fine-resolution 92 cols x 56 rows directional ASCII copperplate engraving.
    Features:
      - Smooth elliptical bust vignette (shoulders dissolve gracefully into fine stipple)
      - Directional Sobel tangent strokes along jawline, brow, nose, ear, and hair
      - Restrained Copper Oxide highlights strictly on highest-relief lit facial edges
      - Clean separation into 3 ink-press layers (structure, midtone stipple, copper relief)
    """
    cols, rows = 92, 56
    lum = load_gray_cropped(INPUTS / "source-photo.png", cols, rows)
    alpha = load_alpha_cropped(INPUTS / "source-photo.png", cols, rows)
    depth = load_gray_cropped(INPUTS / "hero-depth.png", cols, rows)
    edges = load_gray_cropped(INPUTS / "hero-edges.png", cols, rows)

    sobel_mag, sobel_ang = compute_sobel(lum * alpha)
    bayer = np.tile(BAYER4, (rows // 4 + 1, cols // 4 + 1))[:rows, :cols]

    # Gentle S-curve contrast for crisp facial anatomy
    lum_s = np.clip((lum - 0.04) * 1.24, 0.0, 1.0)

    # Fine engraving ramp (no noisy @, &, $, W, M)
    ramp = " .·:;-=+x#"

    base_lines, mid_lines, copper_lines = [], [], []

    for r in range(rows):
        yn = r / float(rows - 1)  # 0 (top) .. 1 (bottom)
        # Graceful archival bust fade on the lower hoodie (rows 72%..100%)
        bust_fade = 1.0 if yn < 0.72 else max(0.0, 1.0 - ((yn - 0.72) / 0.28) ** 1.35)

        row_base, row_mid, row_cop = [], [], []
        for c in range(cols):
            xn = c / float(cols - 1)
            a = alpha[r, c]
            if a < 0.25 or bust_fade < 0.06:
                row_base.append(" ")
                row_mid.append(" ")
                row_cop.append(" ")
                continue

            # Subtle lateral shoulder taper near bottom
            if yn > 0.70:
                lat = 1.0 - max(0.0, (abs(xn - 0.46) - 0.34) / 0.22)
                fade = bust_fade * np.clip(lat, 0.0, 1.0)
            else:
                fade = bust_fade

            l = lum_s[r, c]
            d = depth[r, c]
            e = max(edges[r, c] * 0.9, sobel_mag[r, c])
            ang = sobel_ang[r, c]
            b = (bayer[r, c] - 0.5) * 0.12

            if theme == "light":
                # Ink density on archival cotton: dark hair/shadows = denser engraving; lit skin = delicate stipple
                ink_val = np.clip(((1.0 - l) * 0.90 + b) * fade, 0.0, 1.0)
                # Keep Copper Oxide disciplined: ONLY crisp high-relief facial edges (brow, eyes, nose, ear, jaw)
                is_copper = (d > 0.42 and e > 0.34 and 0.22 < l < 0.80 and yn < 0.74)
                if is_copper:
                    ch = dir_char(ang) if e > 0.42 else "+"
                    row_base.append(" ")
                    row_mid.append(" ")
                    row_cop.append(ch)
                elif e > 0.40 and ink_val > 0.22 and yn < 0.80:
                    row_base.append(dir_char(ang))
                    row_mid.append(" ")
                    row_cop.append(" ")
                else:
                    idx = int(round(ink_val * (len(ramp) - 1)))
                    # Soften hoodie solid black into diagonal engraving hatch rather than flat # block
                    if yn > 0.64 and l < 0.12 and idx >= 7:
                        ch = "/" if (r + c) % 2 == 0 else "x"
                        row_base.append(ch if fade > 0.55 else " ")
                        row_mid.append(" " if fade > 0.55 else (":" if fade > 0.28 else "·"))
                        row_cop.append(" ")
                    else:
                        ch = ramp[max(0, min(len(ramp) - 1, idx))]
                        if idx >= 6:
                            row_base.append(ch)
                            row_mid.append(" ")
                        elif idx >= 1:
                            row_base.append(" ")
                            row_mid.append(ch)
                        else:
                            row_base.append(" ")
                            row_mid.append(" ")
                        row_cop.append(" ")
            else:
                # Prussian Night: Ivory ink captures lit facial sculpture; muted slate captures hair & shoulder silhouette
                lit_val = np.clip((l * 0.96 + e * 0.16 + b) * fade, 0.0, 1.0)
                is_hair_silhouette = (l < 0.15 and yn < 0.62 and (e > 0.16 or (r + c) % 3 == 0))
                is_shoulder_hatch = (l < 0.15 and yn >= 0.62 and fade > 0.22 and (r + c) % 3 == 0 and b > -0.02)
                is_copper = (d > 0.42 and e > 0.32 and l > 0.18 and yn < 0.74)

                if is_copper:
                    ch = dir_char(ang) if e > 0.40 else "+"
                    row_base.append(" ")
                    row_mid.append(" ")
                    row_cop.append(ch)
                elif e > 0.38 and lit_val > 0.24:
                    row_base.append(dir_char(ang))
                    row_mid.append(" ")
                    row_cop.append(" ")
                elif is_hair_silhouette:
                    row_base.append(" ")
                    row_mid.append(dir_char(ang) if e > 0.24 else "·")
                    row_cop.append(" ")
                elif is_shoulder_hatch:
                    row_base.append(" ")
                    row_mid.append("·" if fade < 0.55 else ":")
                    row_cop.append(" ")
                else:
                    idx = int(round(lit_val * (len(ramp) - 1)))
                    ch = ramp[max(0, min(len(ramp) - 1, idx))]
                    if idx >= 5:
                        row_base.append(ch)
                        row_mid.append(" ")
                    elif idx >= 1:
                        row_base.append(" ")
                        row_mid.append(ch)
                    else:
                        row_base.append(" ")
                        row_mid.append(" ")
                    row_cop.append(" ")

        base_lines.append("".join(row_base))
        mid_lines.append("".join(row_mid))
        copper_lines.append("".join(row_cop))

    return base_lines, mid_lines, copper_lines


def render_copperplate_variation(var_id: str, theme: str, layers, copy_cfg: dict) -> str:
    base_lines, mid_lines, copper_lines = layers

    if theme == "light":
        bg = "#F3EFE6"
        ink = "#17212C"
        mid_ink = "#55616E"
        muted = "#6E7884"
        copper = "#B35428"
        hairline = "#D7D0C2"
    else:
        bg = "#0D1218"
        ink = "#EAE4D7"
        mid_ink = "#758291"
        muted = "#6E7B8A"
        copper = "#D97A4A"
        hairline = "#202A36"

    def make_text_group(lines, cls, x=34, y0=28, dy=6.25):
        out = []
        for i, ln in enumerate(lines):
            if ln.strip():
                y = y0 + i * dy
                out.append(f'    <text x="{x}" y="{y:.1f}" class="ascii {cls}" xml:space="preserve">{html.escape(ln)}</text>')
        return "\n".join(out)

    g_base = make_text_group(base_lines, "ink")
    g_mid = make_text_group(mid_lines, "mid")
    g_cop = make_text_group(copper_lines, "copper")

    tx = 468
    type_elems = []
    if copy_cfg.get("layout") == "colophon":
        type_elems.append(f'    <text x="{tx}" y="274" class="serif ink" font-size="30">{html.escape(copy_cfg["name1"])}</text>')
        type_elems.append(f'    <text x="{tx}" y="302" class="serif muted" font-size="22" font-style="italic">{html.escape(copy_cfg["name2"])}</text>')
        type_elems.append(f'    <line x1="{tx}" y1="322" x2="{tx + 36}" y2="322" stroke="{copper}" stroke-width="1.2"/>')
        type_elems.append(f'    <text x="{tx}" y="344" class="mono muted" font-size="12">{html.escape(copy_cfg["alias"])}</text>')
    else:
        type_elems.append(f'    <text x="{tx}" y="176" class="serif ink" font-size="36">{html.escape(copy_cfg["name1"])}</text>')
        if copy_cfg.get("name2"):
            type_elems.append(f'    <text x="{tx}" y="210" class="serif muted" font-size="24" font-style="italic">{html.escape(copy_cfg["name2"])}</text>')
            rule_y = 232
        else:
            rule_y = 198

        type_elems.append(f'    <line x1="{tx}" y1="{rule_y}" x2="{tx + 34}" y2="{rule_y}" stroke="{copper}" stroke-width="1.2"/>')
        type_elems.append(f'    <text x="{tx}" y="{rule_y + 24}" class="mono copper" font-size="12.5">{html.escape(copy_cfg["alias"])}</text>')

        if copy_cfg.get("sub"):
            type_elems.append(f'    <text x="{tx}" y="{rule_y + 52}" class="mono muted" font-size="12.5">{html.escape(copy_cfg["sub"])}</text>')

    type_markup = "\n".join(type_elems)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="880" height="390" viewBox="0 0 880 390" role="img" aria-label="Adibayu Luthfiansyah Setyawan — morn1ngst4r">
  <style>
    .bg {{ fill: {bg}; }}
    .ink {{ fill: {ink}; }}
    .mid {{ fill: {mid_ink}; }}
    .muted {{ fill: {muted}; }}
    .copper {{ fill: {copper}; }}
    .hair {{ stroke: {hairline}; stroke-width: 1; }}
    .ascii {{
      font-family: "Fira Code", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
      font-size: 6.3px;
      letter-spacing: 0.22px;
    }}
    .serif {{
      font-family: Georgia, "Times New Roman", "C059", serif;
      letter-spacing: -0.015em;
    }}
    .mono {{
      font-family: "Fira Code", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
      letter-spacing: 0.02em;
    }}
    /* Deliberate 3-pass copperplate ink-press settlement — base opacity:1 for static fallbacks */
    .pass-1 {{ animation: pressIn 0.75s cubic-bezier(0.23, 1, 0.32, 1) 0.08s both; }}
    .pass-2 {{ animation: pressIn 0.75s cubic-bezier(0.23, 1, 0.32, 1) 0.38s both; }}
    .pass-3 {{ animation: pressIn 0.85s cubic-bezier(0.23, 1, 0.32, 1) 0.72s both; }}
    .pass-type {{ animation: typeSettle 0.7s cubic-bezier(0.23, 1, 0.32, 1) 0.48s both; }}
    @keyframes pressIn {{
      from {{ opacity: 0; }}
      to {{ opacity: 1; }}
    }}
    @keyframes typeSettle {{
      from {{ opacity: 0; transform: translateY(6px); }}
      to {{ opacity: 1; transform: translateY(0); }}
    }}
    @media (prefers-reduced-motion: reduce) {{
      .pass-1, .pass-2, .pass-3, .pass-type {{ animation: none; opacity: 1; transform: none; }}
    }}
  </style>

  <!-- Open archival ground with a single quiet bottom hairline -->
  <rect class="bg" width="880" height="390"/>
  <line x1="0" y1="389.5" x2="880" y2="389.5" class="hair"/>

  <!-- Left: Fine Directional ASCII Copperplate Engraving (3-pass impression) -->
  <g class="pass-1">
{g_base}
  </g>
  <g class="pass-2">
{g_mid}
  </g>
  <g class="pass-3">
{g_cop}
  </g>

  <!-- Right: Restrained Editorial Identity -->
  <g class="pass-type">
{type_markup}
  </g>
</svg>'''


def generate_social_banners():
    items = [
        ("portfolio", "Portfolio", "adibayuluthfiansyah.dev", 206),
        ("linkedin",  "LinkedIn",  "/in/adibayuluthfiansyah", 206),
        ("instagram", "Instagram", "@adibayuluthfiansyah",    206),
        ("email",     "Email",     "adibayuluthfiansyah@gmail.com", 224),
    ]

    for slug, label, sub, width in items:
        for theme in ("light", "dark"):
            if theme == "light":
                bg, border, ink, muted, copper = "#F3EFE6", "#D7D0C2", "#17212C", "#6E7884", "#B35428"
            else:
                bg, border, ink, muted, copper = "#0D1218", "#202A36", "#EAE4D7", "#7B8794", "#D97A4A"

            svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="46" viewBox="0 0 {width} 46" role="img" aria-label="{label} — {sub}">
  <style>
    .bg {{ fill: {bg}; }}
    .ink {{ fill: {ink}; }}
    .muted {{ fill: {muted}; }}
    .copper {{ fill: {copper}; }}
    .rule {{ stroke: {border}; stroke-width: 1; }}
    .serif {{ font-family: Georgia, "Times New Roman", "C059", serif; font-size: 13.5px; }}
    .mono {{ font-family: "Fira Code", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 10px; }}
  </style>
  <rect class="bg" width="{width}" height="46"/>
  <line x1="0" y1="45.5" x2="{width}" y2="45.5" class="rule"/>
  <rect class="copper" x="0" y="13" width="2" height="19"/>
  <text x="12" y="21" class="serif ink">{html.escape(label)}</text>
  <text x="12" y="36" class="mono muted">{html.escape(sub)}</text>
</svg>'''
            (OUT / f"banner-{slug}-{theme}.svg").write_text(svg, encoding="utf-8")


def main():
    copy_variations = {
        "a": {"name1": "Adibayu Luthfiansyah", "name2": "Setyawan", "alias": "morn1ngst4r", "sub": ""},
        "b": {"name1": "Adibayu Luthfiansyah", "name2": "Setyawan", "alias": "morn1ngst4r", "sub": "systems & web"},
        "c": {"name1": "Adibayu Luthfiansyah", "name2": "Setyawan", "alias": "morn1ngst4r", "sub": "Software and security tooling."},
        "d": {"name1": "Adibayu Luthfiansyah", "name2": "",         "alias": "morn1ngst4r", "sub": "code · tools"},
        "e": {"layout": "colophon", "name1": "Adibayu Luthfiansyah", "name2": "Setyawan", "alias": "morn1ngst4r"},
    }

    for theme in ("light", "dark"):
        layers = generate_directional_ascii_layers(theme)
        for var_id, cfg in copy_variations.items():
            svg = render_copperplate_variation(var_id, theme, layers, cfg)
            (OUT / f"copperplate-v2-{var_id}-{theme}.svg").write_text(svg, encoding="utf-8")

    generate_social_banners()
    print("Regenerated refined Copperplate Circuit v2 (92x56 fine directional engraving + bust vignette)")


if __name__ == "__main__":
    main()
