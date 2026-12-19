#!/usr/bin/env python3
"""
Render Vansh Kalawatia's profile README cards as animated Retro RPG SVGs into cards/.
Style: Cozy 16-bit SNES / GBA Retro RPG — simple, crisp, spacious, with dev memes.

Cards generated:
- hero.svg                          (Character Title Card + pixel-art cat portrait + HP/MP/XP)
- about.svg                         (Character Sheet + Active Buffs & Debuffs memes)
- roadmap.svg                       (Quest Log — live-driven from data/roadmap.json)
- heatmap.svg                       (Grind Log — live GitHub contributions from data/contributions.json)
- title-coding-dark.svg / light.svg (Equipped Items section header)
- repo-Phase-1-First-Real-Tools.svg (Inventory Slot 01)
- repo-Back-end-Roadmap.svg         (Inventory Slot 02)
- repo-DSA-Leetcode-Python.svg      (Inventory Slot 03)
"""

import base64
import datetime
import json
import os
from html import escape
from PIL import Image, ImageEnhance

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
DATA = os.path.join(ROOT, "data", "contributions.json")
ROADMAP_FILE = os.path.join(ROOT, "data", "roadmap.json")
OUT = os.path.join(ROOT, "cards")
FONTS = os.path.join(ROOT, "fonts")
AVATAR_CLEAN = os.path.join(ROOT, "assets", "avatar_clean.png")

# ---- Cozy 16-bit Retro RPG Palette --------------------------------------------
INK = "#07080d"          # Crisp outer shadow / pixel outline
BG = "#121420"           # Deep midnight RPG dialog window
PANEL = "#1b1f33"        # Inset panel / box fill
PANEL_DARK = "#0e101a"   # Darker slot / bar track
FRAME = "#f4efe6"        # Warm cream pixel border (classic SNES/Undertale)
FRAME_DIM = "#5c668a"    # Inner bevel border
FRAME_SOFT = "#2f3654"   # Subtle inner grid / divider

TEXT = "#f4efe6"         # Primary warm cream text
MUTED = "#9aa5ce"        # Soft periwinkle label text
DIM = "#646e91"          # Subtle secondary / completed text

GOLD = "#ffd166"         # XP, titles, stars, cursor
GREEN = "#4ade80"        # HP, done, high grind
GREEN_DARK = "#1f6f43"   # Checked box fill
CYAN = "#5eead4"         # MP, stack, info
PINK = "#ff6b81"         # Hearts, debuffs, crit alerts
ORANGE = "#ff9f43"       # Coffee, unlocks, tips
BLUE = "#7aa2f7"         # Quest accents

W = 880
BOTTOM = 14

FONT_TITLE = "'Press Start 2P', monospace"
FONT_UI = "'Silkscreen', monospace"
FONT_BODY = "'VT323', monospace"

FONT_FILES = {
    "title": ("Press Start 2P", "normal", 400, "press-start-2p.woff"),
    "ui": ("Silkscreen", "normal", 400, "silkscreen-400.woff"),
    "ui-b": ("Silkscreen", "normal", 700, "silkscreen-700.woff"),
    "body": ("VT323", "normal", 400, "vt323-400.woff"),
}

BASE_CSS = """
@keyframes rise{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
@keyframes fade{from{opacity:0}to{opacity:1}}
@keyframes pop{0%{opacity:0;transform:scale(.4)}75%{opacity:1;transform:scale(1.1)}100%{opacity:1;transform:none}}
@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:.15}}
@keyframes steam{0%{opacity:0;transform:translateY(0)}25%{opacity:.85}80%{opacity:.4}100%{opacity:0;transform:translateY(-14px)}}
@keyframes floaty{0%,100%{transform:translateY(0)}50%{transform:translateY(-3px)}}
@keyframes nudge{0%,100%{transform:translateX(0)}50%{transform:translateX(4px)}}
.r{opacity:0;animation:rise .55s steps(6,end) both;transform-box:fill-box}
.f{opacity:0;animation:fade .6s steps(4,end) both}
.p{opacity:0;transform-box:fill-box;transform-origin:center;animation:pop .32s steps(4,end) both}
.blink{animation:blink 1.2s steps(1,end) infinite}
.steam1{animation:steam 2.4s steps(6,end) infinite}
.steam2{animation:steam 2.4s steps(6,end) .8s infinite}
.steam3{animation:steam 2.4s steps(6,end) 1.6s infinite}
.floaty{animation:floaty 2.8s steps(2,end) infinite}
.nudge{animation:nudge 1.2s steps(2,end) infinite}
text{shape-rendering:crispEdges}
@media (prefers-reduced-motion: reduce){
  .r,.f,.p,.blink,.steam1,.steam2,.steam3,.floaty,.nudge{animation:none!important;opacity:1!important;transform:none!important}
}
"""


def font_face(keys):
    out = []
    for k in keys:
        fam, style, weight, fn = FONT_FILES[k]
        fpath = os.path.join(FONTS, fn)
        if os.path.exists(fpath):
            b64 = base64.b64encode(open(fpath, "rb").read()).decode("ascii")
            out.append(
                f"@font-face{{font-family:'{fam}';font-style:{style};font-weight:{weight};"
                f"src:url(data:font/woff;base64,{b64}) format('woff');font-display:swap;}}"
            )
    return "".join(out)


def svg(w, h, body, fonts, label, left=0, right=0, bottom=BOTTOM):
    if left:
        body = f'<g transform="translate({left:.3f} 0)">{body}</g>'
    w_out = w + left + right
    h_out = h + bottom
    css = font_face(fonts) + BASE_CSS
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w_out:.3f}" height="{h_out}" '
        f'viewBox="0 0 {w_out:.3f} {h_out}" role="img" aria-label="{escape(label)}">'
        f'<title>{escape(label)}</title>'
        f'<style>{css}</style>{body}</svg>'
    )


def write(name, content):
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, name)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"wrote cards/{name} ({len(content) // 1024} KB)")


def d(s):
    return f'style="animation-delay:{s:.2f}s"'


def wrap(text, max_chars):
    lines, cur = [], ""
    for word in text.split():
        if cur and len(cur) + 1 + len(word) > max_chars:
            lines.append(cur)
            cur = word
        else:
            cur = f"{cur} {word}".strip()
    if cur:
        lines.append(cur)
    return lines


# ---- Retro Pixel Primitives ---------------------------------------------------
def rpg_window(x, y, w, h, fill=BG, border=FRAME, bevel=FRAME_DIM, shadow=True, corner_dots=False):
    """Draw a classic stepped-corner 16-bit RPG dialog box."""
    parts = []
    # Offset drop shadow (pixel-stepped)
    if shadow:
        sx, sy = x + 4, y + 4
        parts.append(f'<rect x="{sx + 4}" y="{sy}" width="{w - 8}" height="{h}" fill="{INK}" opacity="0.65"/>')
        parts.append(f'<rect x="{sx}" y="{sy + 4}" width="{w}" height="{h - 8}" fill="{INK}" opacity="0.65"/>')

    # Dark outer silhouette
    parts.append(f'<rect x="{x + 4}" y="{y}" width="{w - 8}" height="{h}" fill="{INK}"/>')
    parts.append(f'<rect x="{x}" y="{y + 4}" width="{w}" height="{h - 8}" fill="{INK}"/>')

    # Main bright pixel border (stepped corners)
    parts.append(f'<rect x="{x + 6}" y="{y + 2}" width="{w - 12}" height="{h - 4}" fill="{border}"/>')
    parts.append(f'<rect x="{x + 2}" y="{y + 6}" width="{w - 4}" height="{h - 12}" fill="{border}"/>')
    parts.append(f'<rect x="{x + 4}" y="{y + 4}" width="{w - 8}" height="{h - 8}" fill="{border}"/>')

    # Bevel ring
    parts.append(f'<rect x="{x + 6}" y="{y + 6}" width="{w - 12}" height="{h - 12}" fill="{bevel}"/>')

    # Inner window fill
    parts.append(f'<rect x="{x + 9}" y="{y + 9}" width="{w - 18}" height="{h - 18}" fill="{fill}"/>')

    # Optional tiny corner rivets for hero/title windows
    if corner_dots:
        for cx, cy in [
            (x + 13, y + 13),
            (x + w - 16, y + 13),
            (x + 13, y + h - 16),
            (x + w - 16, y + h - 16),
        ]:
            parts.append(f'<rect x="{cx}" y="{cy}" width="3" height="3" fill="{bevel}"/>')
    return "".join(parts)


def pixel_box(x, y, w, h, fill=PANEL, border=FRAME_DIM):
    """Draw a crisp inset pixel container (no stepped corners, clean UI box)."""
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{border}"/>'
        f'<rect x="{x + 2}" y="{y + 2}" width="{w - 4}" height="{h - 4}" fill="{fill}"/>'
    )


def pixel_bar(x, y, w, h, pct, color, bg=PANEL_DARK, segments=10):
    """Draw a chunky segmented retro RPG stat bar."""
    pct = max(0, min(100, pct))
    parts = [pixel_box(x, y, w, h, fill=bg, border=FRAME_DIM)]
    inner_x = x + 4
    inner_y = y + 4
    inner_w = w - 8
    inner_h = h - 8
    gap = 2
    seg_w = (inner_w - gap * (segments - 1)) / segments
    filled = round((pct / 100.0) * segments)
    if pct > 0 and filled == 0:
        filled = 1
    for i in range(segments):
        sx = inner_x + i * (seg_w + gap)
        if i < filled:
            parts.append(f'<rect x="{sx:.1f}" y="{inner_y}" width="{seg_w:.1f}" height="{inner_h}" fill="{color}"/>')
            # Top crisp shine stripe for 16-bit gloss
            parts.append(f'<rect x="{sx:.1f}" y="{inner_y}" width="{seg_w:.1f}" height="2" fill="#ffffff" opacity="0.3"/>')
        else:
            parts.append(f'<rect x="{sx:.1f}" y="{inner_y}" width="{seg_w:.1f}" height="{inner_h}" fill="#22263b"/>')
    return "".join(parts)


def draw_sprite(grid, palette, x, y, px=3, cls=""):
    """Render a pixel-art bitmap defined by ASCII grid + color dict."""
    rects = []
    for r, row in enumerate(grid):
        c = 0
        while c < len(row):
            ch = row[c]
            if ch in palette:
                end = c + 1
                while end < len(row) and row[end] == ch:
                    end += 1
                rects.append(
                    f'<rect x="{x + c * px}" y="{y + r * px}" '
                    f'width="{(end - c) * px}" height="{px}" fill="{palette[ch]}"/>'
                )
                c = end
            else:
                c += 1
    if cls:
        return f'<g class="{cls}">{"".join(rects)}</g>'
    return "".join(rects)


# Tiny handcrafted 16-bit pixel icons
ICON_HEART = [
    ".RR.RR.",
    "RRRRRRR",
    "RWRRRRR",
    ".RRRRR.",
    "..RRR..",
    "...R...",
]
ICON_STAR = [
    "...G...",
    "..GGG..",
    "GGGGGGG",
    ".GGWGG.",
    ".GG.GG.",
    "G.....G",
]
ICON_CURSOR = [
    "G...",
    "GG..",
    "GGG.",
    "GGGG",
    "GGG.",
    "GG..",
    "G...",
]
ICON_DOWN = [
    "GGGGGGG",
    ".GGGGG.",
    "..GGG..",
    "...G...",
]
ICON_CHECK = [
    "......W",
    ".....WW",
    "W...WW.",
    "WW.WW..",
    ".WWW...",
    "..W....",
]
ICON_COFFEE = [
    ".S...S.",
    "..S.S..",
    "BBBBBB.",
    "BWWWWBB",
    "BCCCCBB",
    "BWWWWB.",
    ".BBBB..",
]
ICON_WRENCH = [
    "...CC.CC",
    "..CCCCCC",
    "...CCCC.",
    "..CC.CC.",
    ".CC.....",
    "CC......",
    "C.......",
]
ICON_SCROLL = [
    ".YYYYYY.",
    "YWWWWWWY",
    "YWWGGWWY",
    "YWWWWWWY",
    "YWWCCWWY",
    "YWWWWWWY",
    ".YYYYYY.",
]
ICON_SWORD = [
    "......WW",
    ".....WCW",
    "....WCW.",
    ".G.WCW..",
    "..GGG...",
    ".GG.G...",
    "G.......",
]
ICON_SKULL_NOTE = [
    "..YYY..",
    ".YKKKY.",
    ".YKKKY.",
    "..YYY..",
    "...K...",
    "..YYY..",
]


# ---- Pixel-Art Cat Portrait from assets/avatar_clean.png ----------------------
def cat_pixel_sprite(base_x, base_y, target_w=38, target_h=34, px=5):
    """Convert Vansh's cool sunglasses-coffee cat into a crisp merged-run pixel-art sprite."""
    if not os.path.exists(AVATAR_CLEAN):
        return ""
    im = Image.open(AVATAR_CLEAN).convert("RGBA")
    im = ImageEnhance.Color(im).enhance(1.18)
    im = ImageEnhance.Contrast(im).enhance(1.12)
    # Use NEAREST/BOX-like crisp sampling after mild LANCZOS shrink
    small = im.resize((target_w, target_h), Image.Resampling.LANCZOS)

    # Quantize slightly to keep authentic pixel-art palette and tiny SVG size
    def quant(v, step=16):
        return min(255, round(v / step) * step)

    rects = []
    p = small.load()
    for y in range(target_h):
        x = 0
        while x < target_w:
            r, g, b, a = p[x, y]
            if a < 90:
                x += 1
                continue
            # Snap very dark pixels to crisp RPG ink
            if r < 45 and g < 45 and b < 45:
                col = "#090a10"
            elif r > 230 and g > 230 and b > 230:
                col = "#f4efe6"  # Warm cream fur matches RPG border!
            else:
                col = f"#{quant(r):02x}{quant(g):02x}{quant(b):02x}"

            # Merge horizontal run of same color
            end = x + 1
            while end < target_w:
                r2, g2, b2, a2 = p[end, y]
                if a2 < 90:
                    break
                if r2 < 45 and g2 < 45 and b2 < 45:
                    col2 = "#090a10"
                elif r2 > 230 and g2 > 230 and b2 > 230:
                    col2 = "#f4efe6"
                else:
                    col2 = f"#{quant(r2):02x}{quant(g2):02x}{quant(b2):02x}"
                if col2 != col:
                    break
                end += 1
            rects.append(
                f'<rect x="{base_x + x * px}" y="{base_y + y * px}" '
                f'width="{(end - x) * px}" height="{px}" fill="{col}"/>'
            )
            x = end
    return "".join(rects)


# ---- 1 · HERO CARD (hero.svg) -------------------------------------------------
def hero(contrib_data, roadmap_data):
    h = 334
    total_commits = contrib_data.get("total_contributions", 0)
    rm_items = roadmap_data.get("items", [])
    rm_done = sum(1 for it in rm_items if it.get("done", False))
    rm_total = len(rm_items) or 1
    rm_pct = int((rm_done / rm_total) * 100)
    lvl = roadmap_data.get("level", 0)

    # Portrait box on right side (flush bottom framing so cat peeks out like an SNES portrait)
    px_size = 5
    sw, sh = 38, 34
    sprite_w, sprite_h = sw * px_size, sh * px_size  # 190 x 170
    port_x, port_y, port_w, port_h = 626, 68, 212, 206
    sprite_x = port_x + (port_w - sprite_w) // 2
    sprite_y = port_y + port_h - sprite_h - 2  # sits flush on bottom inner border

    cat_svg = cat_pixel_sprite(sprite_x, sprite_y, sw, sh, px=px_size)

    # Animated coffee steam above the mug rim (~x: 0.56-0.70 of sprite, y: ~0.64)
    steam_x = sprite_x + int(sprite_w * 0.62)
    steam_y = sprite_y + int(sprite_h * 0.63)

    body = f"""
<defs>
  <pattern id="scanlines" width="4" height="4" patternUnits="userSpaceOnUse">
    <rect width="4" height="1" fill="#ffffff" opacity="0.025"/>
  </pattern>
</defs>

{rpg_window(0, 0, W - 4, h, fill=BG, border=FRAME, bevel=FRAME_DIM, shadow=True, corner_dots=True)}
<rect x="9" y="9" width="{W - 22}" height="{h - 18}" fill="url(#scanlines)"/>

<!-- Top HUD Strip -->
<g class="f" {d(0.05)}>
  {draw_sprite(ICON_HEART, {"R": PINK, "W": "#ffffff"}, 34, 29, px=2)}
  <text x="54" y="40" font-family="{FONT_UI}" font-size="11" fill="{MUTED}">PLAYER 1  //  SAVE SLOT #01</text>
  <text x="838" y="40" text-anchor="end" font-family="{FONT_UI}" font-size="11" fill="{GOLD}" class="blink">PRESS START &#9660;</text>
  <line x1="32" y1="52" x2="842" y2="52" stroke="{FRAME_SOFT}" stroke-width="2" stroke-dasharray="6 4"/>
</g>

<!-- Left Column: Name + Class + Compact RPG Bars -->
<g class="r" {d(0.15)}>
  <!-- Pixel shadow title -->
  <text x="38" y="109" font-family="{FONT_TITLE}" font-size="36" fill="{INK}">VANSH</text>
  <text x="34" y="105" font-family="{FONT_TITLE}" font-size="36" fill="{TEXT}">VANSH</text>

  <text x="38" y="152" font-family="{FONT_TITLE}" font-size="32" fill="{INK}">KALAWATIA</text>
  <text x="34" y="148" font-family="{FONT_TITLE}" font-size="32" fill="{GOLD}">KALAWATIA</text>

  <text x="34" y="177" font-family="{FONT_UI}" font-size="12" fill="{CYAN}">&gt; CLASS: PYTHON BACKEND MAGE  [LV.{lvl}]</text>
</g>

<!-- RPG Stat Bars (Clean & Funny) -->
<g class="r" {d(0.30)}>
  <text x="34" y="209" font-family="{FONT_UI}" font-size="11" fill="{GREEN}">HP</text>
  {pixel_bar(70, 197, 220, 15, 99, GREEN, segments=10)}
  <text x="302" y="209" font-family="{FONT_BODY}" font-size="18" fill="{TEXT}">99/100 (CAFFEINATED)</text>

  <text x="34" y="233" font-family="{FONT_UI}" font-size="11" fill="{CYAN}">MP</text>
  {pixel_bar(70, 221, 220, 15, 42, CYAN, segments=10)}
  <text x="302" y="233" font-family="{FONT_BODY}" font-size="18" fill="{TEXT}">42/100 (37 TABS OPEN)</text>

  <text x="34" y="257" font-family="{FONT_UI}" font-size="11" fill="{GOLD}">XP</text>
  {pixel_bar(70, 245, 220, 15, max(rm_pct, 12 if total_commits > 0 else 0), GOLD, segments=10)}
  <text x="302" y="257" font-family="{FONT_BODY}" font-size="18" fill="{TEXT}">{total_commits} COMMITS · QST {rm_done}/{rm_total}</text>
</g>

<!-- Meme Dialogue Box at Bottom Left -->
<g class="r" {d(0.45)}>
  {pixel_box(34, 276, 560, 38, fill=PANEL, border=FRAME_DIM)}
  {draw_sprite(ICON_CURSOR, {"G": GOLD}, 48, 288, px=2)}
  <text x="66" y="301" font-family="{FONT_BODY}" font-size="20" fill="{TEXT}">"It works on my machine." — famous last words</text>
  {draw_sprite(ICON_DOWN, {"G": GOLD}, 568, 291, px=2, cls="blink")}
</g>

<!-- Right Column: Retro Portrait Frame with Cool Sunglasses Coffee Cat -->
<g class="f" {d(0.25)}>
  {pixel_box(port_x, port_y, port_w, port_h, fill="#1c2238", border=FRAME)}
  <!-- Subtle sunset gradient stripes behind the cat for classic arcade vibe -->
  <rect x="{port_x + 2}" y="{port_y + 2}" width="{port_w - 4}" height="68" fill="#232946"/>
  <rect x="{port_x + 2}" y="{port_y + 70}" width="{port_w - 4}" height="52" fill="#2b2d42"/>
  <rect x="{port_x + 2}" y="{port_y + 122}" width="{port_w - 4}" height="82" fill="#1b1e30"/>
  <!-- Tiny floating pixel stars in portrait background -->
  <rect x="{port_x + 20}" y="{port_y + 22}" width="4" height="4" fill="{GOLD}" class="blink"/>
  <rect x="{port_x + 178}" y="{port_y + 34}" width="4" height="4" fill="{CYAN}"/>
  <rect x="{port_x + 166}" y="{port_y + 16}" width="3" height="3" fill="{TEXT}"/>
  <rect x="{port_x + 32}" y="{port_y + 62}" width="3" height="3" fill="{PINK}"/>

  <g class="floaty">
    {cat_svg}
  </g>

  <!-- Animated Pixel Steam above coffee mug -->
  <rect x="{steam_x}" y="{steam_y}" width="4" height="4" fill="{TEXT}" class="steam1"/>
  <rect x="{steam_x + 10}" y="{steam_y - 4}" width="4" height="4" fill="{TEXT}" class="steam2"/>
  <rect x="{steam_x - 6}" y="{steam_y - 2}" width="4" height="4" fill="{MUTED}" class="steam3"/>

  <!-- Portrait Footer Badge -->
  {pixel_box(port_x, port_y + port_h + 8, port_w, 28, fill=PANEL, border=FRAME_DIM)}
  <text x="{port_x + port_w // 2}" y="{port_y + port_h + 26}" text-anchor="middle" font-family="{FONT_UI}" font-size="11" fill="{GOLD}">@DESPAIR0X00</text>
</g>
"""
    write("hero.svg", svg(W, h, body, ["title", "ui", "body"],
                          "Vansh Kalawatia - Retro RPG Profile. Python Backend Mage."))


# ---- 2 · CHARACTER SHEET + MEME BUFFS (about.svg) -----------------------------
def about_me():
    h = 286
    stats = [
        ("0.20", 122, "GUILD", "3rd-Year B.Tech CSE (India)"),
        ("0.28", 154, "QUEST", "Summer 2027 Backend Internship"),
        ("0.36", 186, "SPECS", "Python · FastAPI · Postgres · Redis"),
        ("0.44", 218, "GEAR ", "Docker · Linux · Git · LeetCode"),
    ]
    stat_rows = []
    for delay, y, label, val in stats:
        stat_rows.append(
            f'<g class="r" {d(float(delay))}>'
            f'{draw_sprite(ICON_CURSOR, {"G": GOLD}, 36, y - 13, px=2)}'
            f'<text x="52" y="{y}" font-family="{FONT_UI}" font-size="11.5" fill="{GOLD}">{escape(label)}</text>'
            f'<text x="122" y="{y}" font-family="{FONT_BODY}" font-size="21" fill="{TEXT}">{escape(val)}</text>'
            f'</g>'
        )

    buffs = [
        ("0.28", 122, "+", GREEN, "Coffee", "+20 Focus, -5 Sleep"),
        ("0.36", 154, "+", CYAN, "Works 1st try", "Suspicious (panic)"),
        ("0.44", 186, "-", PINK, "\"5-min fix\"", "+3 hrs vanished"),
        ("0.52", 218, "-", ORANGE, "Friday deploy", "HP -99% instant"),
    ]
    buff_rows = []
    for delay, y, sign, col, name, effect in buffs:
        buff_rows.append(
            f'<g class="r" {d(float(delay))}>'
            f'<rect x="466" y="{y - 13}" width="16" height="16" fill="{col}"/>'
            f'<text x="474" y="{y}" text-anchor="middle" font-family="{FONT_UI}" font-size="12" fill="{INK}">{sign}</text>'
            f'<text x="492" y="{y}" font-family="{FONT_UI}" font-size="11" fill="{TEXT}">{escape(name)}</text>'
            f'<text x="824" y="{y}" text-anchor="end" font-family="{FONT_BODY}" font-size="19" fill="{MUTED}">{escape(effect)}</text>'
            f'</g>'
        )

    body = f"""
{rpg_window(0, 0, W - 4, h, fill=BG, border=FRAME, bevel=FRAME_DIM, shadow=True)}

<!-- Header -->
<g class="f" {d(0.1)}>
  {draw_sprite(ICON_STAR, {"G": GOLD, "W": "#ffffff"}, 34, 29, px=2)}
  <text x="56" y="42" font-family="{FONT_TITLE}" font-size="15" fill="{GOLD}">CHARACTER SHEET</text>
  <text x="840" y="40" text-anchor="end" font-family="{FONT_UI}" font-size="11" fill="{MUTED}">ALTS: @VANSHKALAWATIA / @DESPAIR0X00</text>
  <line x1="32" y1="56" x2="842" y2="56" stroke="{FRAME_SOFT}" stroke-width="2" stroke-dasharray="6 4"/>
</g>

<!-- Left Column: Bio / Loadout -->
<g class="f" {d(0.15)}>
  <text x="36" y="88" font-family="{FONT_UI}" font-size="11" fill="{MUTED}">// PARTY INFO</text>
</g>
{''.join(stat_rows)}

<!-- Vertical Divider -->
<line x1="436" y1="74" x2="436" y2="232" stroke="{FRAME_SOFT}" stroke-width="2" stroke-dasharray="4 4"/>

<!-- Right Column: Active Buffs & Debuffs (Memes!) -->
<g class="f" {d(0.2)}>
  <text x="466" y="88" font-family="{FONT_UI}" font-size="11" fill="{MUTED}">// ACTIVE BUFFS &amp; DEBUFFS</text>
</g>
{''.join(buff_rows)}

<!-- Bottom Meme Footer Bar -->
<g class="r" {d(0.55)}>
  {pixel_box(34, 238, 808, 30, fill=PANEL, border=FRAME_SOFT)}
  <text x="48" y="259" font-family="{FONT_BODY}" font-size="19" fill="{ORANGE}">LOADING TIP:</text>
  <text x="150" y="259" font-family="{FONT_BODY}" font-size="19" fill="{TEXT}">If it breaks, blame DNS. If it's still broken, restart Docker.</text>
  <text x="826" y="258" text-anchor="end" font-family="{FONT_UI}" font-size="10" fill="{MUTED}">[OK]</text>
</g>
"""
    write("about.svg", svg(W, h, body, ["title", "ui", "body"],
                           "Character Sheet - Vansh Kalawatia stats, stack, buffs and debuffs."))


# ---- 3 · QUEST LOG / ROADMAP CARD (roadmap.svg) -------------------------------
def roadmap(rm_data):
    level = rm_data.get("level", 0)
    title = rm_data.get("title", "Foundation")
    unlocks = rm_data.get("unlocks", "You can start building. Not employable yet.")
    items = rm_data.get("items", [])

    total_items = len(items)
    done_items = sum(1 for it in items if it.get("done", False))
    pct = int((done_items / total_items) * 100) if total_items > 0 else 0

    # Render checklist items with clean wrapping so long quests never clip!
    item_svgs = []
    cur_y = 128
    for i, it in enumerate(items):
        delay = 0.25 + i * 0.06
        text = it.get("text", "")
        is_done = it.get("done", False)
        lines = wrap(text, 76)

        if is_done:
            box = (
                f'<rect x="38" y="{cur_y - 14}" width="18" height="18" fill="{GREEN_DARK}" stroke="{GREEN}" stroke-width="2"/>'
                f'{draw_sprite(ICON_CHECK, {"W": "#ffffff"}, 40, cur_y - 11, px=2)}'
            )
            txt_col = DIM
            decor = ' text-decoration="line-through"'
        else:
            box = (
                f'<rect x="38" y="{cur_y - 14}" width="18" height="18" fill="{PANEL_DARK}" stroke="{FRAME_DIM}" stroke-width="2"/>'
            )
            txt_col = TEXT
            decor = ""

        t_lines = "".join(
            f'<text x="68" y="{cur_y + li * 20}" font-family="{FONT_BODY}" font-size="21" fill="{txt_col}"{decor}>{escape(ln)}</text>'
            for li, ln in enumerate(lines)
        )
        item_svgs.append(f'<g class="r" {d(delay)}>{box}{t_lines}</g>')
        cur_y += 28 + (len(lines) - 1) * 20

    # Dynamic height based on wrapped items!
    unlock_y = cur_y + 14
    h = unlock_y + 56

    body = f"""
{rpg_window(0, 0, W - 4, h, fill=BG, border=FRAME, bevel=FRAME_DIM, shadow=True)}

<!-- Top Header -->
<g class="f" {d(0.1)}>
  {draw_sprite(ICON_SCROLL, {"Y": GOLD, "W": TEXT, "G": GREEN, "C": CYAN}, 34, 28, px=2)}
  <text x="58" y="42" font-family="{FONT_TITLE}" font-size="15" fill="{GOLD}">QUEST LOG</text>
  <text x="840" y="40" text-anchor="end" font-family="{FONT_UI}" font-size="11" fill="{GREEN if pct == 100 else MUTED}">{done_items}/{total_items} CLEAR · {pct}%</text>
  <line x1="32" y1="56" x2="842" y2="56" stroke="{FRAME_SOFT}" stroke-width="2" stroke-dasharray="6 4"/>
</g>

<!-- Active Quest Title + Segmented XP Bar -->
<g class="r" {d(0.18)}>
  <text x="36" y="90" font-family="{FONT_UI}" font-size="19" fill="{TEXT}">LVL {level}: <tspan fill="{CYAN}">{escape(title.upper())}</tspan></text>
  <text x="630" y="88" text-anchor="end" font-family="{FONT_UI}" font-size="10" fill="{GOLD}">PROGRESS</text>
  {pixel_bar(640, 74, 200, 18, pct, GREEN if pct == 100 else GOLD, segments=10)}
</g>

<line x1="34" y1="104" x2="840" y2="104" stroke="{FRAME_SOFT}" stroke-width="2"/>

<!-- Checklist Quests -->
{''.join(item_svgs)}

<!-- Reward / Unlocks Box -->
<g class="r" {d(0.65)}>
  {pixel_box(34, unlock_y, 808, 38, fill=PANEL, border=ORANGE)}
  <text x="48" y="{unlock_y + 25}" font-family="{FONT_UI}" font-size="11" fill="{ORANGE}">UNLOCKS:</text>
  <text x="148" y="{unlock_y + 26}" font-family="{FONT_BODY}" font-size="21" fill="{TEXT}">{escape(unlocks)}</text>
  <text x="826" y="{unlock_y + 24}" text-anchor="end" font-family="{FONT_UI}" font-size="10" fill="{MUTED}">SIDE-QUEST: NO SKIPPING</text>
</g>
"""
    write("roadmap.svg", svg(W, h, body, ["title", "ui", "body"],
                             f"Quest Log - Level {level}: {title} ({done_items}/{total_items} complete)"))


# ---- 4 · GRIND LOG / CONTRIBUTION HEATMAP (heatmap.svg) -----------------------
# Nostalgic RPG Emerald + rare Gold crit day!
RPG_LEVELS = ["#1c2033", "#1b4332", "#2d6a4f", "#40916c", "#4ade80", "#ffd166"]


def level_for(c):
    return 0 if c == 0 else 1 if c <= 3 else 2 if c <= 6 else 3 if c <= 10 else 4 if c <= 15 else 5


def heatmap(data):
    days = data["days"]
    first = datetime.date.fromisoformat(days[0]["date"])
    lead = (first.weekday() + 1) % 7
    cell, step, gx, gy = 12, 15, 42, 86
    cells, months, seen = [], [], set()
    for i, day in enumerate(days):
        k = i + lead
        col, row = divmod(k, 7)
        date = datetime.date.fromisoformat(day["date"])
        if date.day <= 7 and (date.year, date.month) not in seen and row == 0:
            seen.add((date.year, date.month))
            months.append((col, date.strftime("%b").upper()))
        c = day["count"]
        lv = level_for(c)
        delay = 0.35 + col * 0.015 + row * 0.01
        cx, cy = gx + col * step, gy + row * step
        cells.append(
            f'<rect class="p" style="animation-delay:{delay:.2f}s" x="{cx}" y="{cy}" '
            f'width="{cell}" height="{cell}" fill="{RPG_LEVELS[lv]}">'
            f'<title>{day["date"]}: {c} commit{"s" if c != 1 else ""}</title></rect>'
        )
        # Tiny 16-bit top-left specular dot on active tiles
        if lv >= 4:
            cells.append(
                f'<rect class="p" style="animation-delay:{delay:.2f}s" x="{cx + 2}" y="{cy + 2}" '
                f'width="3" height="3" fill="#ffffff" opacity="0.45"/>'
            )

    ncols = (len(days) + lead + 6) // 7
    right = gx + ncols * step - 3
    labels = "".join(
        f'<text x="{gx + col * step}" y="{gy + 7 * step + 16}" font-family="{FONT_UI}" font-size="9.5" fill="{MUTED}">{m}</text>'
        for col, m in months if col < ncols - 12
    )

    legend_x = right - len(RPG_LEVELS) * 15
    legend = "".join(
        f'<rect x="{legend_x + i * 15}" y="{gy + 7 * step + 6}" width="11" height="11" fill="{c}"/>'
        for i, c in enumerate(RPG_LEVELS)
    )

    total = data.get("total_contributions", 0)
    longest = data.get("longest_streak", {}).get("length", 0)
    best = data.get("best_day", {})
    best_cnt = best.get("count", 0)
    best_date = best.get("date", "")

    h = gy + 7 * step + 70
    body = f"""
{rpg_window(0, 0, W - 4, h, fill=BG, border=FRAME, bevel=FRAME_DIM, shadow=True)}

<!-- Header -->
<g class="f" {d(0.1)}>
  <rect x="34" y="29" width="12" height="12" fill="{GREEN}"/>
  <rect x="36" y="31" width="4" height="4" fill="#ffffff" opacity="0.5"/>
  <text x="56" y="42" font-family="{FONT_TITLE}" font-size="15" fill="{GOLD}">GRIND LOG</text>
  <text x="{right}" y="40" text-anchor="end" font-family="{FONT_UI}" font-size="11" fill="{MUTED}">{total:,} XP  ·  MAX STREAK: {longest}D  ·  LIVE</text>
  <line x1="32" y1="56" x2="842" y2="56" stroke="{FRAME_SOFT}" stroke-width="2" stroke-dasharray="6 4"/>
</g>

<!-- Pixel Grid -->
{''.join(cells)}

<!-- Month Labels + Legend -->
<g class="f" {d(0.9)}>
  {labels}
  <text x="{legend_x - 8}" y="{gy + 7 * step + 15}" text-anchor="end" font-family="{FONT_UI}" font-size="9" fill="{MUTED}">NOOB</text>
  {legend}
  <text x="{legend_x + len(RPG_LEVELS) * 15 + 4}" y="{gy + 7 * step + 15}" font-family="{FONT_UI}" font-size="9" fill="{GOLD}">CRIT</text>
</g>

<!-- Tiny Meme Record Strip -->
<g class="r" {d(1.0)}>
  <line x1="32" y1="{h - 40}" x2="842" y2="{h - 40}" stroke="{FRAME_SOFT}" stroke-width="2" stroke-dasharray="4 4"/>
  <text x="42" y="{h - 19}" font-family="{FONT_BODY}" font-size="19" fill="{GOLD}">HIGH SCORE:</text>
  <text x="142" y="{h - 19}" font-family="{FONT_BODY}" font-size="19" fill="{TEXT}">{best_cnt} commits on {best_date} (definitely slept 8 hours)</text>
  <text x="{right}" y="{h - 20}" text-anchor="end" font-family="{FONT_UI}" font-size="9" fill="{MUTED}">DAILY SYNC</text>
</g>
"""
    write("heatmap.svg", svg(W, h, body, ["title", "ui", "body"],
                             f"Grind Log: {total:,} GitHub contributions in the last year"))


# ---- 5 · SECTION TITLE (title-coding-dark.svg / light.svg) --------------------
def section_title(theme):
    fg = GOLD if theme == "dark" else "#1e2235"
    sub = MUTED if theme == "dark" else "#4f5670"
    line_col = FRAME_SOFT if theme == "dark" else "#c7cde0"
    body = (
        f'<g class="r" {d(0.2)}>'
        f'{draw_sprite(ICON_SWORD, {"W": "#f4efe6" if theme == "dark" else "#1e2235", "C": CYAN, "G": GOLD}, 4, 21, px=3)}'
        f'<text x="38" y="38" font-family="{FONT_TITLE}" font-size="16" fill="{fg}">EQUIPPED ITEMS</text>'
        f'<line x1="286" y1="31" x2="740" y2="31" stroke="{line_col}" stroke-width="3" stroke-dasharray="8 6"/>'
        f'<text x="874" y="36" text-anchor="end" font-family="{FONT_UI}" font-size="11" fill="{sub}">3 SLOTS USED</text>'
        f'</g>'
    )
    write(f"title-coding-{theme}.svg", svg(W, 52, body, ["title", "ui"], "Equipped Items - Featured Repositories", bottom=4))


# ---- 6 · INVENTORY / REPO CARDS (repo-*.svg) ----------------------------------
REPO_W, REPO_H = 285.333, 206

REAL_REPOS = [
    (
        "Phase-1-First-Real-Tools",
        "CLI tools with JSON & file I/O. Works (mostly).",
        "PYTHON",
        "COMMON",
        GREEN,
        ICON_WRENCH,
        {"C": CYAN},
    ),
    (
        "Back-end-Roadmap",
        "APIs, Postgres, Redis & Docker. Grind to Senior.",
        "ROADMAP",
        "RARE",
        GOLD,
        ICON_SCROLL,
        {"Y": GOLD, "W": TEXT, "G": GREEN, "C": CYAN},
    ),
    (
        "DSA-Leetcode-Python",
        "Daily LeetCode pain. Big-O haunts my dreams.",
        "PYTHON",
        "DAILY",
        PINK,
        ICON_SWORD,
        {"W": TEXT, "C": CYAN, "G": GOLD},
    ),
]


def repo_card(i, name, desc, lang, rarity, tag_col, icon_grid, icon_pal):
    delay = 0.4 + i * 0.12
    w_box = REPO_W - 4
    display_name = name.replace("-", " ")
    name_lines = wrap(display_name, 16)
    if len(name_lines) > 2:
        name_lines = name_lines[:2]
    desc_lines = wrap(desc, 27)

    name_y = 70
    name_svg = "".join(
        f'<text x="22" y="{name_y + idx * 18}" font-family="{FONT_UI}" font-size="12" fill="{TEXT}">{escape(ln)}</text>'
        for idx, ln in enumerate(name_lines)
    )
    desc_y = 114
    desc_svg = "".join(
        f'<text x="22" y="{desc_y + idx * 20}" font-family="{FONT_BODY}" font-size="19" fill="{MUTED}">{escape(ln)}</text>'
        for idx, ln in enumerate(desc_lines)
    )

    body = f"""
{rpg_window(0, 0, w_box, REPO_H, fill=BG, border=FRAME, bevel=FRAME_DIM, shadow=True)}

<g class="r" {d(delay)}>
  <!-- Top Slot Tag + Rarity -->
  <text x="22" y="34" font-family="{FONT_UI}" font-size="10" fill="{MUTED}">SLOT 0{i + 1}</text>
  <rect x="{w_box - 86}" y="20" width="66" height="19" fill="{tag_col}"/>
  <text x="{w_box - 53}" y="34" text-anchor="middle" font-family="{FONT_UI}" font-size="9.5" fill="{INK}">{rarity}</text>

  <!-- Tiny Pixel Item Icon -->
  <rect x="{w_box - 52}" y="54" width="32" height="32" fill="{PANEL}" stroke="{FRAME_SOFT}" stroke-width="2"/>
  {draw_sprite(icon_grid, icon_pal, w_box - 48, 59, px=3)}

  <!-- Repo Name & Meme Blurb -->
  {name_svg}
  {desc_svg}

  <!-- Bottom Action Bar -->
  <line x1="20" y1="{REPO_H - 42}" x2="{w_box - 20}" y2="{REPO_H - 42}" stroke="{FRAME_SOFT}" stroke-width="2"/>
  <text x="22" y="{REPO_H - 20}" font-family="{FONT_UI}" font-size="10" fill="{tag_col}">{lang}</text>
  <text x="{w_box - 34}" y="{REPO_H - 20}" text-anchor="end" font-family="{FONT_UI}" font-size="10" fill="{TEXT}">OPEN</text>
  {draw_sprite(ICON_CURSOR, {"G": GOLD}, w_box - 28, REPO_H - 30, px=2, cls="nudge")}
</g>
"""
    write(f"repo-{name}.svg", svg(REPO_W, REPO_H, body, ["ui", "body"], f"{name}: {desc}",
                                  left=4 * i, right=8 - 4 * i))


if __name__ == "__main__":
    contrib_data = json.load(open(DATA, "r", encoding="utf-8"))
    if os.path.exists(ROADMAP_FILE):
        rm_data = json.load(open(ROADMAP_FILE, "r", encoding="utf-8"))
    else:
        rm_data = {"level": 0, "title": "Foundation", "unlocks": "You can start building.", "items": []}

    hero(contrib_data, rm_data)
    about_me()
    roadmap(rm_data)
    heatmap(contrib_data)
    for i, item in enumerate(REAL_REPOS):
        repo_card(i, *item)
    section_title("dark")
    section_title("light")
    print("Done rendering Retro RPG profile cards!")
