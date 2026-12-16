#!/usr/bin/env python3
"""
Generate self-contained GitHub-compatible Dark & Light SVG plates for
Directions A, C, D, and E (Direction B uses study3-topo-kinetic-{dark,light}.svg).
All SVGs use zero JavaScript, zero external fonts/images, inline base64 where needed,
and respect prefers-reduced-motion.
"""

import base64
import html
from pathlib import Path

ROOT = Path("/home/adibayu/Projects/Adibayuluthfiansyah/rice-lab")
ASSETS = ROOT / "assets"


def b64_png(path: Path) -> str:
    return "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def build_direction_a_recon():
    """Direction A — RECON Identity: Obsidian & Phosphor Amber architectural telemetry plate."""
    for theme in ("dark", "light"):
        if theme == "dark":
            bg, panel, border = "#07080A", "#0E1114", "#1F2428"
            ink, body, muted = "#ECEAE4", "#BDC3BF", "#858C8A"
            amber, crimson = "#E8A838", "#E04562"
        else:
            bg, panel, border = "#F6F5F0", "#EAE8E0", "#D0CEC5"
            ink, body, muted = "#141618", "#353A39", "#606664"
            amber, crimson = "#B57612", "#C92A48"

        svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="520" height="360" viewBox="0 0 520 360" role="img" aria-label="Morn1ngst4r — Adibayu Luthfiansyah Setyawan RECON telemetry plate">
  <style>
    .bg {{ fill: {bg}; }}
    .panel {{ fill: {panel}; }}
    .rule {{ stroke: {border}; stroke-width: 1; }}
    .ink {{ fill: {ink}; }}
    .body {{ fill: {body}; }}
    .muted {{ fill: {muted}; }}
    .amber {{ fill: {amber}; }}
    .crimson {{ fill: {crimson}; }}
    .disp {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; font-weight: 700; letter-spacing: -0.03em; }}
    .mono {{ font-family: "Fira Code", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }}
    .scan {{
      transform-box: fill-box;
      animation: barScan 3.6s cubic-bezier(0.23, 1, 0.32, 1) infinite;
    }}
    .sig {{ animation: sigPulse 3.2s ease-in-out infinite; }}
    .stagger {{ opacity: 0; animation: fadeIn 0.55s cubic-bezier(0.23, 1, 0.32, 1) var(--d) forwards; }}
    @keyframes barScan {{
      0%, 100% {{ transform: scaleX(0.18); opacity: 0.55; }}
      50% {{ transform: scaleX(1); opacity: 1; }}
    }}
    @keyframes sigPulse {{
      0%, 100% {{ opacity: 1; }}
      50% {{ opacity: 0.3; }}
    }}
    @keyframes fadeIn {{ to {{ opacity: 1; }} }}
    @media (prefers-reduced-motion: reduce) {{
      .scan, .sig, .stagger {{ animation: none; opacity: 1; transform: none; }}
    }}
  </style>

  <rect class="bg" width="520" height="360"/>
  <rect x="0.5" y="0.5" width="519" height="359" fill="none" class="rule"/>

  <!-- Top telemetry bar -->
  <rect class="panel" x="1" y="1" width="518" height="34"/>
  <line x1="0" y1="35.5" x2="520" y2="35.5" class="rule"/>
  <circle class="crimson sig" cx="22" cy="18" r="3.5"/>
  <text x="34" y="22" class="mono muted" font-size="11">RECON // MORN1NGST4R</text>
  <text x="498" y="22" class="mono amber" font-size="10.5" text-anchor="end">PONTIANAK · ID</text>

  <!-- Primary Identity -->
  <g class="stagger" style="--d:0.08s">
    <text x="24" y="92" class="disp ink" font-size="38">ADIBAYU</text>
    <text x="24" y="122" class="disp muted" font-size="22">LUTHFIANSYAH SETYAWAN</text>
    <rect class="amber scan" x="24" y="136" width="128" height="2"/>
  </g>

  <!-- Concise bio -->
  <g class="stagger" style="--d:0.20s">
    <text x="24" y="170" class="mono body" font-size="12.5">Full-stack &amp; systems developer.</text>
    <text x="24" y="191" class="mono muted" font-size="12">Rust &amp; Go tooling · TypeScript web apps · Web security.</text>
  </g>

  <line x1="24" y1="214" x2="496" y2="214" class="rule"/>

  <!-- Structured Specs -->
  <g class="stagger" style="--d:0.32s">
    <text x="24" y="240" class="mono amber" font-size="11">SYSTEMS</text>
    <text x="116" y="240" class="mono ink" font-size="12">Rust, Go, C, Linux, Neovim, tmux</text>

    <text x="24" y="264" class="mono amber" font-size="11">WEB</text>
    <text x="116" y="264" class="mono ink" font-size="12">TypeScript, Next.js, React, PostgreSQL</text>

    <text x="24" y="288" class="mono amber" font-size="11">SECURITY</text>
    <text x="116" y="288" class="mono ink" font-size="12">Web app auditing · BMKG CSIRT recognized</text>

    <text x="24" y="312" class="mono amber" font-size="11">STATUS</text>
    <text x="116" y="312" class="mono body" font-size="12">Open to remote full-stack / backend roles</text>
  </g>

  <!-- Bottom coordinate footer -->
  <line x1="0" y1="334.5" x2="520" y2="334.5" class="rule"/>
  <text x="24" y="351" class="mono muted" font-size="10">adibayuluthfiansyah.dev</text>
  <text x="496" y="351" class="mono muted" font-size="10" text-anchor="end">0.517 · 0.417 · UTF-8</text>
</svg>'''
        (ASSETS / f"dir-a-recon-{theme}.svg").write_text(svg, encoding="utf-8")
    print("Generated dir-a-recon-{dark,light}.svg")


def build_direction_c_obsidian_blade():
    """Direction C — Obsidian Blade: Authentic Neovim + tmux workspace with Unicode Braille portrait."""
    braille_lines = (ASSETS / "portrait-braille.txt").read_text(encoding="utf-8").splitlines()

    for theme in ("dark", "light"):
        if theme == "dark":
            bg, pane, bar, border = "#16161B", "#1E1E24", "#111115", "#2E2E38"
            ink, body, comment = "#F4F3EE", "#C9C8C3", "#747582"
            gold, coral, mint, ice = "#FFD866", "#FF6188", "#A9DC76", "#78DCE8"
            mode_bg, mode_fg = "#FFD866", "#16161B"
        else:
            bg, pane, bar, border = "#F8F7F2", "#EFECE4", "#E5E2D8", "#D2CFC4"
            ink, body, comment = "#1F2026", "#3E404A", "#7A7C88"
            gold, coral, mint, ice = "#A66A00", "#C82353", "#2E7D32", "#006D82"
            mode_bg, mode_fg = "#1F2026", "#F8F7F2"

        # Render 28 lines of real Braille portrait with vim line numbers
        portrait_svg_lines = []
        for idx, line in enumerate(braille_lines[:28]):
            y = 54 + idx * 10.6
            esc = html.escape(line)
            portrait_svg_lines.append(
                f'  <text x="16" y="{y:.1f}" class="mono comment" font-size="8.5" text-anchor="end">{idx+1:02d}</text>'
                f'<text x="26" y="{y:.1f}" class="mono ink" font-size="9.2" xml:space="preserve">{esc}</text>'
            )
        portrait_block = "\n".join(portrait_svg_lines)

        svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="880" height="388" viewBox="0 0 880 388" role="img" aria-label="Obsidian Blade — Neovim and tmux workspace for Morn1ngst4r">
  <style>
    .bg {{ fill: {bg}; }}
    .pane {{ fill: {pane}; }}
    .bar {{ fill: {bar}; }}
    .rule {{ stroke: {border}; stroke-width: 1; }}
    .ink {{ fill: {ink}; }}
    .body {{ fill: {body}; }}
    .comment {{ fill: {comment}; }}
    .gold {{ fill: {gold}; }}
    .coral {{ fill: {coral}; }}
    .mint {{ fill: {mint}; }}
    .ice {{ fill: {ice}; }}
    .mode-bg {{ fill: {mode_bg}; }}
    .mode-fg {{ fill: {mode_fg}; }}
    .mono {{ font-family: "Fira Code", "CaskaydiaMono Nerd Font", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }}
    .cursor {{ animation: blink 1.1s steps(1, end) infinite; }}
    .reveal {{ opacity: 0; animation: appear 0.45s cubic-bezier(0.23, 1, 0.32, 1) var(--d) forwards; }}
    @keyframes blink {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
    @keyframes appear {{ to {{ opacity: 1; }} }}
    @media (prefers-reduced-motion: reduce) {{
      .cursor, .reveal {{ animation: none; opacity: 1; }}
    }}
  </style>

  <!-- Outer Neovim frame (square corners, zero macOS dots) -->
  <rect class="bg" width="880" height="388"/>
  <rect x="0.5" y="0.5" width="879" height="387" fill="none" class="rule"/>

  <!-- Top Bufferline -->
  <rect class="bar" x="1" y="1" width="878" height="30"/>
  <rect class="bg" x="1" y="1" width="178" height="30"/>
  <rect class="gold" x="1" y="1" width="178" height="2"/>
  <text x="16" y="20" class="mono ink" font-size="11.5" font-weight="600">1: identity.lua</text>
  <text x="158" y="20" class="mono gold" font-size="11">●</text>
  <line x1="179.5" y1="1" x2="179.5" y2="31" class="rule"/>
  <text x="196" y="20" class="mono comment" font-size="11.5">2: works/</text>
  <line x1="280.5" y1="1" x2="280.5" y2="31" class="rule"/>
  <text x="296" y="20" class="mono comment" font-size="11.5">3: security.log</text>
  <text x="864" y="20" class="mono ice" font-size="11" text-anchor="end">tmux[0:morn1ngst4r]  git:main</text>
  <line x1="0" y1="31.5" x2="880" y2="31.5" class="rule"/>

  <!-- Vertical Split Pane Divider -->
  <line x1="336.5" y1="32" x2="336.5" y2="358" class="rule"/>

  <!-- Left Pane: Real Unicode Braille Portrait -->
  <g class="reveal" style="--d:0.08s">
{portrait_block}
  </g>

  <!-- Right Pane: Authentic Lua / Unix Identity Buffer -->
  <g class="reveal" style="--d:0.16s">
    <text x="358" y="60" class="mono comment" font-size="11.5">-- ~/morn1ngst4r/identity.lua</text>
    <text x="358" y="84" class="mono" font-size="12.5"><tspan class="coral">return</tspan><tspan class="ink"> {{</tspan></text>

    <text x="374" y="108" class="mono" font-size="12.5"><tspan class="ice">name</tspan><tspan class="comment">     = </tspan><tspan class="gold">"Adibayu Luthfiansyah Setyawan"</tspan><tspan class="comment">,</tspan></text>
    <text x="374" y="130" class="mono" font-size="12.5"><tspan class="ice">alias</tspan><tspan class="comment">    = </tspan><tspan class="gold">"Morn1ngst4r"</tspan><tspan class="comment">,</tspan></text>
    <text x="374" y="152" class="mono" font-size="12.5"><tspan class="ice">role</tspan><tspan class="comment">     = </tspan><tspan class="mint">"Full-Stack &amp; Systems Developer"</tspan><tspan class="comment">,</tspan></text>
    <text x="374" y="174" class="mono" font-size="12.5"><tspan class="ice">location</tspan><tspan class="comment"> = </tspan><tspan class="body">"Pontianak, Indonesia"</tspan><tspan class="comment">,</tspan></text>

    <text x="374" y="204" class="mono" font-size="12.5"><tspan class="ice">stack</tspan><tspan class="comment">    = </tspan><tspan class="ink">{{ </tspan><tspan class="gold">"Rust"</tspan><tspan class="comment">, </tspan><tspan class="gold">"Go"</tspan><tspan class="comment">, </tspan><tspan class="gold">"TypeScript"</tspan><tspan class="comment">, </tspan><tspan class="gold">"Next.js"</tspan><tspan class="comment">, </tspan><tspan class="gold">"PostgreSQL"</tspan><tspan class="ink"> }},</tspan></text>
    <text x="374" y="226" class="mono" font-size="12.5"><tspan class="ice">craft</tspan><tspan class="comment">    = </tspan><tspan class="ink">{{ </tspan><tspan class="mint">"Web Security"</tspan><tspan class="comment">, </tspan><tspan class="mint">"CLI Tooling"</tspan><tspan class="comment">, </tspan><tspan class="mint">"Audio DSP"</tspan><tspan class="ink"> }},</tspan></text>
    <text x="374" y="248" class="mono" font-size="12.5"><tspan class="ice">proof</tspan><tspan class="comment">    = </tspan><tspan class="body">"BMKG CSIRT Certificate of Appreciation"</tspan><tspan class="comment">,</tspan></text>
    <text x="374" y="270" class="mono" font-size="12.5"><tspan class="ice">shell</tspan><tspan class="comment">    = </tspan><tspan class="body">"Linux · Neovim · tmux · Hyprland"</tspan><tspan class="comment">,</tspan></text>
    <text x="358" y="294" class="mono ink" font-size="12.5">}}</text>

    <!-- Terminal prompt line -->
    <line x1="358" y1="316" x2="858" y2="316" class="rule"/>
    <text x="358" y="340" class="mono" font-size="12"><tspan class="mint">morn1ngst4r</tspan><tspan class="comment">:</tspan><tspan class="ice">~/projects</tspan><tspan class="comment">$ </tspan><tspan class="ink">ls -1 CREED RiffKernel telemetry-hub host-fp</tspan></text>
    <rect class="gold cursor" x="803" y="328" width="7.5" height="14"/>
  </g>

  <!-- Bottom Lualine Statusline -->
  <rect class="bar" x="1" y="358" width="878" height="29"/>
  <line x1="0" y1="358.5" x2="880" y2="358.5" class="rule"/>
  <rect class="mode-bg" x="1" y="359" width="86" height="28"/>
  <text x="44" y="377" class="mono mode-fg" font-size="11.5" font-weight="700" text-anchor="middle">NORMAL</text>
  <rect class="pane" x="87" y="359" width="88" height="28"/>
  <text x="131" y="377" class="mono coral" font-size="11" text-anchor="middle">main</text>
  <text x="194" y="377" class="mono body" font-size="11">identity.lua [utf-8]</text>
  <text x="864" y="377" class="mono comment" font-size="11" text-anchor="end">rust · go · ts   |   Ln 12, Col 01   |   100%</text>
</svg>'''
        (ASSETS / f"dir-c-obsidian-{theme}.svg").write_text(svg, encoding="utf-8")
    print("Generated dir-c-obsidian-{dark,light}.svg")


def build_direction_d_sculpture_header():
    """Direction D — Phosphor Sculpture: Minimal instrument header framing study1-depth-decomposition.gif."""
    for theme in ("dark", "light"):
        if theme == "dark":
            bg, border = "#07090C", "#1E2530"
            ink, muted, cyan, amber = "#EAECEF", "#7F8896", "#7EE8FA", "#E8A838"
        else:
            bg, border = "#F4F6F8", "#D0D7E0"
            ink, muted, cyan, amber = "#12151C", "#566070", "#1B6AC9", "#B57612"

        svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="880" height="124" viewBox="0 0 880 124" role="img" aria-label="Morn1ngst4r — Spatial Relief Sculpture Header">
  <style>
    .bg {{ fill: {bg}; }}
    .rule {{ stroke: {border}; stroke-width: 1; }}
    .ink {{ fill: {ink}; }}
    .muted {{ fill: {muted}; }}
    .cyan {{ fill: {cyan}; }}
    .amber {{ fill: {amber}; }}
    .disp {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; font-weight: 700; letter-spacing: 0.08em; }}
    .mono {{ font-family: "Fira Code", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }}
  </style>
  <rect class="bg" width="880" height="124"/>
  <rect x="0.5" y="0.5" width="879" height="123" fill="none" class="rule"/>
  <text x="28" y="32" class="mono cyan" font-size="10.5">AXIS Z // 5-STRATA DEPTH RELIEF</text>
  <text x="852" y="32" class="mono muted" font-size="10.5" text-anchor="end">PONTIANAK · ID · 0.0263°S 109.3425°E</text>
  <text x="440" y="78" class="disp ink" font-size="36" text-anchor="middle">MORN1NGST4R</text>
  <text x="440" y="104" class="mono muted" font-size="12" text-anchor="middle">Adibayu Luthfiansyah Setyawan  —  Systems, Full-Stack &amp; Web Security</text>
  <rect class="amber" x="28" y="116" width="44" height="2"/>
  <rect class="cyan" x="808" y="116" width="44" height="2"/>
</svg>'''
        (ASSETS / f"dir-d-sculpture-header-{theme}.svg").write_text(svg, encoding="utf-8")
    print("Generated dir-d-sculpture-header-{dark,light}.svg")


def build_direction_e_copperplate():
    """
    Direction E — Independent Creative Direction: "Copperplate Circuit"
    Archival Cotton + Prussian Ink + Copper Oxide (Light-first, with Prussian Night dark pair).
    Embeds real duotone stipple/engraving portrait + animated DSP/audit waveform.
    """
    for theme in ("light", "dark"):
        if theme == "light":
            bg, plate, border = "#F3EFE6", "#EAE4D7", "#CFC7B6"
            ink, body, muted, copper = "#16212E", "#2D3B4A", "#5B6876", "#B85A2B"
            img_uri = b64_png(ASSETS / "portrait-copperplate-light.png")
        else:
            bg, plate, border = "#0C1219", "#131C26", "#253445"
            ink, body, muted, copper = "#EDE8DC", "#C8C4B9", "#8392A3", "#DF7A47"
            img_uri = b64_png(ASSETS / "portrait-copperplate-dark.png")

        svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="880" height="360" viewBox="0 0 880 360" role="img" aria-label="Adibayu Luthfiansyah Setyawan — Archival Technical Plate">
  <style>
    .bg {{ fill: {bg}; }}
    .plate {{ fill: {plate}; }}
    .rule {{ stroke: {border}; stroke-width: 1; }}
    .ink {{ fill: {ink}; }}
    .body {{ fill: {body}; }}
    .muted {{ fill: {muted}; }}
    .copper {{ fill: {copper}; }}
    .copper-stroke {{ stroke: {copper}; fill: none; }}
    .ink-stroke {{ stroke: {ink}; fill: none; }}
    .serif {{ font-family: Georgia, "Times New Roman", "C059", serif; }}
    .mono {{ font-family: "Fira Code", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }}
    .wave {{
      stroke-dasharray: 520;
      stroke-dashoffset: 520;
      animation: traceWave 2.4s cubic-bezier(0.23, 1, 0.32, 1) 0.2s forwards;
    }}
    .scan-dot {{
      animation: dotSlide 4.2s cubic-bezier(0.77, 0, 0.175, 1) infinite;
    }}
    @keyframes traceWave {{ to {{ stroke-dashoffset: 0; }} }}
    @keyframes dotSlide {{
      0%, 100% {{ transform: translateX(0px); }}
      50% {{ transform: translateX(460px); }}
    }}
    @media (prefers-reduced-motion: reduce) {{
      .wave {{ stroke-dashoffset: 0; animation: none; }}
      .scan-dot {{ animation: none; }}
    }}
  </style>

  <!-- Archival Paper & Double Hairline Frame -->
  <rect class="bg" width="880" height="360"/>
  <rect x="0.5" y="0.5" width="879" height="359" fill="none" class="rule"/>
  <rect x="10.5" y="10.5" width="859" height="339" fill="none" class="rule"/>

  <!-- Left Engraved Lithograph Portrait Plate -->
  <rect class="plate" x="24" y="24" width="236" height="290"/>
  <image href="{img_uri}" x="24" y="24" width="236" height="290" preserveAspectRatio="xMidYMid slice"/>
  <rect x="24.5" y="24.5" width="235" height="289" fill="none" class="rule"/>

  <!-- Registration crosshairs -->
  <line x1="18" y1="24" x2="30" y2="24" class="copper-stroke" stroke-width="1"/>
  <line x1="24" y1="18" x2="24" y2="30" class="copper-stroke" stroke-width="1"/>
  <line x1="254" y1="314" x2="266" y2="314" class="copper-stroke" stroke-width="1"/>
  <line x1="260" y1="308" x2="260" y2="320" class="copper-stroke" stroke-width="1"/>
  <text x="24" y="334" class="mono muted" font-size="9.5">PLATE I · COPPERPLATE STIPPLE · 1:1</text>

  <!-- Right Technical Specification Sheet -->
  <text x="292" y="44" class="mono copper" font-size="11">SPECIFICATION SHEET  //  MORN1NGST4R</text>
  <text x="852" y="44" class="mono muted" font-size="10.5" text-anchor="end">REV. 2026</text>
  <line x1="292" y1="56" x2="852" y2="56" class="rule"/>

  <text x="292" y="104" class="serif ink" font-size="40">Adibayu Luthfiansyah</text>
  <text x="292" y="136" class="serif muted" font-size="24" font-style="italic">Setyawan — Systems, Web &amp; Security</text>

  <text x="292" y="174" class="mono body" font-size="12.5">I build web applications, Rust/Go command-line tools, and browser</text>
  <text x="292" y="194" class="mono body" font-size="12.5">audio software from Pontianak. Web security research acknowledged</text>
  <text x="292" y="214" class="mono body" font-size="12.5">by BMKG's incident response team (CSIRT).</text>

  <!-- Animated Signal / DSP Waveform (RiffKernel + Security telemetry reference) -->
  <line x1="292" y1="242" x2="852" y2="242" class="rule"/>
  <path class="copper-stroke wave" stroke-width="1.6"
        d="M292,268 L338,268 L352,268 L362,252 L372,284 L382,248 L392,288 L404,262 L416,274 L428,268 L510,268 L522,256 L534,280 L546,246 L558,290 L570,260 L582,272 L596,268 L712,268 L724,258 L736,278 L748,264 L760,268 L852,268"/>
  <circle class="copper scan-dot" cx="340" cy="268" r="3"/>
  <line x1="292" y1="296" x2="852" y2="296" class="rule"/>

  <!-- Specification Metadata Grid -->
  <text x="292" y="318" class="mono muted" font-size="10">LANGUAGES</text>
  <text x="292" y="334" class="mono ink" font-size="11.5">Rust · Go · TypeScript · C</text>

  <text x="530" y="318" class="mono muted" font-size="10">DISCIPLINES</text>
  <text x="530" y="334" class="mono ink" font-size="11.5">Full-Stack · CLI · Web Security</text>

  <text x="772" y="318" class="mono muted" font-size="10">ENVIRONMENT</text>
  <text x="772" y="334" class="mono copper" font-size="11.5">Linux · Neovim</text>
</svg>'''
        (ASSETS / f"dir-e-copperplate-{theme}.svg").write_text(svg, encoding="utf-8")
    print("Generated dir-e-copperplate-{light,dark}.svg")


if __name__ == "__main__":
    build_direction_a_recon()
    build_direction_c_obsidian_blade()
    build_direction_d_sculpture_header()
    build_direction_e_copperplate()
