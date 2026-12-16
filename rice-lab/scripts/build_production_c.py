#!/usr/bin/env python3
"""
MORN1NGST4R — Production Build Script for Candidate C (Copperplate Signal).
Generates final, self-contained, GitHub-compatible assets into ./assets/:
  - assets/copperplate-signal.svg       (504x390 dark obsidian typography & portrait-derived signal plate)
  - assets/copperplate-portrait.gif     (360x390 computational intaglio portrait with depth-contour copper wave)
  - assets/banner-portfolio.svg         (174x50 custom obsidian banner)
  - assets/banner-linkedin.svg          (174x50 custom obsidian banner)
  - assets/banner-instagram.svg         (174x50 custom obsidian banner)
  - assets/banner-email.svg             (174x50 custom obsidian banner)
"""

import math
import subprocess
import tempfile
from pathlib import Path
import numpy as np

REPO = Path("/home/adibayu/Projects/Adibayuluthfiansyah")
INPUTS = REPO / "rice-lab" / "inputs"
ASSETS = REPO / "assets"
PREVIEWS = REPO / "rice-lab" / "previews"
ASSETS.mkdir(parents=True, exist_ok=True)
PREVIEWS.mkdir(parents=True, exist_ok=True)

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


def extract_portrait_signal_path(x0: float, y_mid: float, width: float, amp: float) -> str:
    """Real topographic relief signal sampled across the portrait's brow/eye/nose axis."""
    w_s, h_s = 128, 64
    lum = load_gray_cropped(INPUTS / "source-photo.png", w_s, h_s)
    depth = load_gray_cropped(INPUTS / "hero-depth.png", w_s, h_s)
    edges = load_gray_cropped(INPUTS / "hero-edges.png", w_s, h_s)

    row_y = int(h_s * 0.43)
    prof = (
        depth[row_y - 2:row_y + 3, :].mean(axis=0) * 0.56 +
        lum[row_y - 2:row_y + 3, :].mean(axis=0) * 0.30 +
        edges[row_y - 2:row_y + 3, :].mean(axis=0) * 0.44
    )
    prof = prof - prof.min()
    if prof.max() > 1e-5:
        prof = prof / prof.max()

    pts = []
    n = 68
    for i in range(n):
        u = i / float(n - 1)
        idx = int(u * (w_s - 1))
        v = prof[idx]
        if v < 0.08:
            dy = 0.0
        else:
            wave = math.sin(i * 1.42) * 0.40 + 0.60
            dy = -v * amp * wave
        pts.append(f"{x0 + u * width:.1f},{y_mid + dy:.1f}")
    return "M" + " L".join(pts)


def build_signal_svg():
    """Polished 504x390 dark obsidian typography + portrait-derived signal plate."""
    sig_path = extract_portrait_signal_path(38, 318, 428, 28.0)

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="504" height="390" viewBox="0 0 504 390" role="img" aria-label="Adibayu Luthfiansyah Setyawan — Morn1ngst4r">
  <style>
    .bg {{ fill: #0A0E14; }}
    .rule {{ stroke: #1F2B3A; stroke-width: 1; }}
    .hi {{ fill: #F2ECE1; }}
    .muted {{ fill: #8A9BAE; }}
    .cop {{ fill: #E07A47; }}
    .serif {{ font-family: Georgia, "Times New Roman", "C059", serif; }}
    .mono {{ font-family: "Fira Code", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }}
    .t-in {{ animation: rise 0.55s cubic-bezier(0.23, 1, 0.32, 1) 0.05s both; }}
    .r-in {{ stroke-dasharray: 440; animation: draw 0.65s cubic-bezier(0.23, 1, 0.32, 1) 0.04s both; }}
    .sig {{ stroke-dasharray: 760; animation: draw 1.0s cubic-bezier(0.23, 1, 0.32, 1) 0.15s both; }}
    @keyframes rise {{ from {{ opacity: 0; transform: translateY(6px); }} to {{ opacity: 1; transform: translateY(0); }} }}
    @keyframes draw {{ from {{ stroke-dashoffset: 760; }} to {{ stroke-dashoffset: 0; }} }}
    @media (prefers-reduced-motion: reduce) {{
      .t-in, .r-in, .sig {{ animation: none; opacity: 1; transform: none; stroke-dashoffset: 0; }}
    }}
  </style>

  <rect class="bg" width="504" height="390"/>
  <rect x="0.5" y="0.5" width="503" height="389" fill="none" class="rule"/>

  <!-- Subtle top-left copper index corner matching portrait diptych -->
  <line x1="0" y1="0.75" x2="18" y2="0.75" stroke="#E07A47" stroke-width="1.5"/>
  <line x1="0.75" y1="0" x2="0.75" y2="18" stroke="#E07A47" stroke-width="1.5"/>

  <!-- Alias & architectural top rule -->
  <text x="38" y="48" class="mono cop" font-size="11.5" letter-spacing="0.18em">MORN1NGST4R</text>
  <line x1="38" y1="62" x2="466" y2="62" class="rule r-in"/>
  <rect x="38" y="61" width="42" height="2" class="cop"/>

  <!-- Monumental editorial serif hierarchy -->
  <g class="t-in">
    <text x="36" y="148" class="serif hi" font-size="50" letter-spacing="-0.025em">Adibayu</text>
    <text x="38" y="192" class="serif hi" font-size="36" letter-spacing="-0.02em">Luthfiansyah</text>
    <text x="38" y="228" class="serif muted" font-size="26" font-style="italic" letter-spacing="-0.01em">Setyawan</text>
  </g>

  <!-- Authentic portrait-derived topographic signal trace -->
  <line x1="38" y1="318" x2="466" y2="318" class="rule" stroke-dasharray="2 4"/>
  <path class="sig" d="{sig_path}" fill="none" stroke="#E07A47" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
  <circle cx="38" cy="318" r="2.2" class="cop"/>
  <circle cx="466" cy="318" r="2.2" class="cop"/>
</svg>'''
    (ASSETS / "copperplate-signal.svg").write_text(svg, encoding="utf-8")
    print("Built assets/copperplate-signal.svg")


def build_portrait_gif():
    """
    Polished 360x390 Computational Intaglio Portrait GIF.
    96-color optimal FFmpeg palette, seamless cosine depth-contour copper wave,
    long calm resting hold, matching copper corner index marks.
    """
    W, H = 360, 390
    pw, ph = 324, 370
    ox, oy = (W - pw) // 2, H - ph

    lum = load_gray_cropped(INPUTS / "source-photo.png", pw, ph, crop_pct=88)
    alpha = load_alpha_cropped(INPUTS / "source-photo.png", pw, ph, crop_pct=88)
    depth = load_gray_cropped(INPUTS / "hero-depth.png", pw, ph, crop_pct=88)
    edges = load_gray_cropped(INPUTS / "hero-edges.png", pw, ph, crop_pct=88)

    blurred = box_blur(lum, passes=2)
    lum_c = np.clip((lum + (lum - blurred) * 0.90 - 0.025) * 1.28, 0.0, 1.0) * alpha
    edges_c = np.clip(edges * 1.38, 0.0, 1.0) * alpha
    bayer = np.tile(BAYER4, (ph // 4 + 1, pw // 4 + 1))[:ph, :pw]

    yy = np.arange(ph, dtype=np.float32)[:, None]
    xx = np.arange(pw, dtype=np.float32)[None, :]
    hatch1 = (np.sin((yy * 1.15 + xx * 0.65) * 1.35) > -0.15).astype(np.float32)
    hatch2 = (np.sin((yy * 1.15 - xx * 0.65) * 1.35) > 0.25).astype(np.float32)

    yn = yy / float(ph - 1)
    bust = np.where(yn < 0.80, 1.0, np.clip(1.0 - (np.maximum(0.0, yn - 0.80) / 0.20) ** 1.35, 0.0, 1.0))

    plate_bg = np.array([15, 21, 30], dtype=np.float32)
    slate = np.array([44, 58, 75], dtype=np.float32)
    ivory = np.array([242, 236, 225], dtype=np.float32)
    copper = np.array([224, 122, 71], dtype=np.float32)
    copper_hot = np.array([248, 174, 120], dtype=np.float32)

    tone = (lum_c * 0.87 + (lum_c > bayer * 0.72).astype(np.float32) * 0.13) * bust
    sil_hatch = ((alpha > 0.35) & (lum_c < 0.14)).astype(np.float32) * (hatch1 * 0.66 + hatch2 * 0.34) * bust

    base_sub = (
        plate_bg[None, None, :] * (1.0 - np.clip(tone + sil_hatch * 0.56, 0, 1)[:, :, None]) +
        slate[None, None, :] * (sil_hatch[:, :, None] * 0.66) +
        ivory[None, None, :] * (tone[:, :, None] * (0.77 + 0.23 * hatch1[:, :, None])) +
        copper[None, None, :] * (edges_c[:, :, None] * depth[:, :, None] * 0.56 * bust[:, :, None])
    )

    frame_tpl = np.broadcast_to(plate_bg, (H, W, 3)).copy()
    frame_tpl[0, :] = [31, 43, 58]; frame_tpl[-1, :] = [31, 43, 58]
    frame_tpl[:, 0] = [31, 43, 58]; frame_tpl[:, -1] = [31, 43, 58]
    # Matching bottom-right copper corner index mark (completing diptych with left plate's top-left mark)
    frame_tpl[-1, -18:] = copper; frame_tpl[-18:, -1] = copper
    frame_tpl[-2, -18:] = copper; frame_tpl[-18:, -2] = copper

    total_frames = 54  # 3.375s at 16fps: calm resting hold + smooth cosine copper relief sweep
    frames = []
    for i in range(total_frames):
        u = i / float(total_frames)
        canvas = frame_tpl.copy()

        if 0.24 <= u <= 0.78:
            t = (u - 0.24) / 0.54
            env = 0.5 - 0.5 * math.cos(2.0 * math.pi * t)
            d_wave = 0.14 + env * 0.80
            ring = np.exp(-((depth - d_wave) / 0.085) ** 2) * alpha * bust
            # Gentle fade-in/out of wave amplitude at boundaries for zero jump
            amp = math.sin(math.pi * t)
            ill = ring[:, :, None] * amp * (0.32 + 0.88 * edges_c[:, :, None] + 0.24 * hatch1[:, :, None])
            sub = base_sub * (1.0 - ring[:, :, None] * amp * 0.20) + copper_hot[None, None, :] * (ill * 0.60)
        else:
            sub = base_sub

        canvas[oy:oy + ph, ox:ox + pw] = np.clip(sub, 0, 255)
        frames.append(canvas.astype(np.uint8))

    # Save static resting-frame inspection PNG to rice-lab/previews/
    subprocess.run([
        "magick", "-size", f"{W}x{H}", "-depth", "8", "rgb:-", "-strip",
        str(PREVIEWS / "final-portrait-resting.png")
    ], input=frames[0].tobytes(), check=True)

    with tempfile.TemporaryDirectory() as td:
        raw_p = Path(td) / "f.raw"
        pal_p = Path(td) / "p.png"
        with open(raw_p, "wb") as f:
            for fr in frames:
                f.write(fr.tobytes())
        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "16", "-i", str(raw_p),
            "-vf", "palettegen=max_colors=96:stats_mode=diff", str(pal_p)
        ], check=True)
        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "16", "-i", str(raw_p),
            "-i", str(pal_p),
            "-lavfi", "paletteuse=dither=bayer:bayer_scale=2:diff_mode=rectangle",
            str(ASSETS / "copperplate-portrait.gif")
        ], check=True)

    print("Built assets/copperplate-portrait.gif")


def build_social_banners():
    """Polished 174x50 custom obsidian social banners (4x1 desktop, 2x2 mobile)."""
    icons = {
        "portfolio": '''<circle cx="24" cy="25" r="7.5" fill="none" stroke="currentColor" stroke-width="1.35"/>
    <ellipse cx="24" cy="25" rx="3.4" ry="7.5" fill="none" stroke="currentColor" stroke-width="1.15"/>
    <line x1="16.5" y1="25" x2="31.5" y2="25" stroke="currentColor" stroke-width="1.15"/>''',
        "linkedin": '''<rect x="17" y="18" width="14" height="14" rx="1.5" fill="none" stroke="currentColor" stroke-width="1.35"/>
    <circle cx="20.7" cy="21.5" r="0.95" fill="currentColor"/>
    <line x1="20.7" y1="24" x2="20.7" y2="29" stroke="currentColor" stroke-width="1.35"/>
    <path d="M23.8 29 V24 M23.8 25.7 C23.8 24.1 27.6 24.1 27.6 25.9 V29" fill="none" stroke="currentColor" stroke-width="1.35" stroke-linecap="round"/>''',
        "instagram": '''<rect x="17" y="18" width="14" height="14" rx="3.2" fill="none" stroke="currentColor" stroke-width="1.35"/>
    <circle cx="24" cy="25" r="3.2" fill="none" stroke="currentColor" stroke-width="1.35"/>
    <circle cx="27.8" cy="21.2" r="0.9" fill="currentColor"/>''',
        "email": '''<rect x="16.5" y="19.5" width="15" height="11" rx="1" fill="none" stroke="currentColor" stroke-width="1.35"/>
    <path d="M17 20 L24 25.8 L31 20" fill="none" stroke="currentColor" stroke-width="1.35" stroke-linejoin="round"/>''',
    }

    for slug, label in [("portfolio", "Portfolio"), ("linkedin", "LinkedIn"), ("instagram", "Instagram"), ("email", "Email")]:
        svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="174" height="50" viewBox="0 0 174 50" role="img" aria-label="{label}">
  <style>
    .plate {{ fill: #10161F; }}
    .rule {{ stroke: #223040; stroke-width: 1; }}
    .ink {{ fill: #F2ECE1; }}
    .cop {{ fill: #E07A47; }}
    .icon {{ color: #E07A47; }}
    .label {{ font-family: Georgia, "Times New Roman", "C059", serif; font-size: 14.5px; letter-spacing: 0.015em; }}
  </style>
  <rect class="plate" width="174" height="50"/>
  <rect x="0.5" y="0.5" width="173" height="49" fill="none" class="rule"/>
  <rect class="cop" x="0" y="0" width="22" height="2"/>
  <g class="icon">
    {icons[slug]}
  </g>
  <text x="44" y="29.5" class="label ink">{label}</text>
  <path d="M153 22 L157.5 25 L153 28" fill="none" stroke="#4D6075" stroke-width="1.35" stroke-linecap="round" stroke-linejoin="round"/>
</svg>'''
        (ASSETS / f"banner-{slug}.svg").write_text(svg, encoding="utf-8")

    print("Built 4 production social banners in assets/")


if __name__ == "__main__":
    build_signal_svg()
    build_portrait_gif()
    build_social_banners()
