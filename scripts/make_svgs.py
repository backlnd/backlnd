#!/usr/bin/env python3
"""Generate the animated SVGs used by the profile README.

Edit the CONFIG block, then run:  python3 scripts/make_svgs.py
Everything is plain SVG + CSS/SMIL animation, so it renders inside GitHub's
<img> sandbox (no scripts, no external fonts).
"""
import random
from pathlib import Path
from xml.sax.saxutils import escape

# ─── CONFIG ────────────────────────────────────────────────────────────────
NAME = "Elin"
GREETING = "Hej, I'm"
TYPED_LINES = [
    "engineer, building @ Gilion",
    "ex Motherbrain / EQT · Netlight",
    "turning messy data into nice things",
    "based in Stockholm, Sweden",
]
MONOGRAM = "EB"
TERMINAL = [  # (kind, text): kind is "cmd" or "out"
    ("cmd", "whoami"),
    ("out", "Elin Bäcklund · engineer"),
    ("cmd", "cat now.txt"),
    ("out", "» building @ Gilion"),
    ("cmd", "cat history.log"),
    ("out", "» Motherbrain @ EQT"),
    ("out", "» Netlight"),
    ("cmd", "ls ~/side-quests"),
    ("dir", "it-girls-tech/   warp-language/   slack-bot/"),
    ("cmd", "echo $LOCATION"),
    ("out", "Stockholm, Sweden"),
]
FOOTER_TEXT = "thanks for stopping by ✦"
# ───────────────────────────────────────────────────────────────────────────

OUT = Path(__file__).resolve().parent.parent / "assets"
MONO = "ui-monospace, SFMono-Regular, Menlo, Monaco, 'Cascadia Mono', 'DejaVu Sans Mono', monospace"
SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Helvetica Neue', Helvetica, Arial, sans-serif"

THEMES = {
    "dark": dict(
        bg1="#0d1117", bg2="#161b2e", text="#e6edf3", muted="#8b949e",
        g1="#a78bfa", g2="#f472b6", g3="#22d3ee",
        blob1="#7c3aed", blob2="#db2777", blob3="#0891b2", blob_op="0.55",
        star="#ffffff", border="#30363d", term_bg="#0b0f17", term_bar="#161b22",
    ),
    "light": dict(
        bg1="#ffffff", bg2="#f5f3ff", text="#1f2328", muted="#57606a",
        g1="#7c3aed", g2="#db2777", g3="#0891b2",
        blob1="#c4b5fd", blob2="#f9a8d4", blob3="#a5f3fc", blob_op="0.7",
        star="#7c3aed", border="#d0d7de", term_bg="#ffffff", term_bar="#f6f8fa",
    ),
}


def typing_animation(lines, x, y, size, t):
    """Typewriter effect: each line is revealed by a clip rect whose width
    steps one character at a time (SMIL, discrete). textLength pins each
    glyph to exactly `cw` px so the clip and cursor line up in any font."""
    cw = size * 0.6
    type_s, hold_s, del_s, gap_s = 0.075, 1.8, 0.03, 0.35
    # Build a timeline of (time, line_index, visible_chars)
    events, now = [], 0.0
    for i, line in enumerate(lines):
        n = len(line)
        for c in range(n + 1):
            events.append((now, i, c)); now += type_s
        now += hold_s
        for c in range(n, -1, -1):
            events.append((now, i, c)); now += del_s
        now += gap_s
    total = now

    def anim(attr, vals, times):
        kt = ";".join(f"{v / total:.5f}" for v in times)
        return (f'<animate attributeName="{attr}" dur="{total:.2f}s" repeatCount="indefinite" '
                f'calcMode="discrete" keyTimes="{kt}" values="{";".join(vals)}"/>')

    parts = []
    for i, line in enumerate(lines):
        times, widths = [0.0], ["0"]
        for (tm, li, c) in events:
            if li == i:
                times.append(tm); widths.append(f"{c * cw:.1f}")
        # make sure the line is hidden for the rest of the cycle
        times.append(times[-1] + 0.001); widths.append("0")
        parts.append(
            f'<clipPath id="type{i}"><rect x="{x}" y="{y - size}" height="{size * 1.4}" width="0">'
            f'{anim("width", widths, times)}</rect></clipPath>'
            f'<text x="{x}" y="{y}" clip-path="url(#type{i})" font-family="{MONO}" font-size="{size}" '
            f'fill="{t["text"]}" textLength="{len(line) * cw:.1f}" lengthAdjust="spacingAndGlyphs">'
            f'{escape(line)}</text>'
        )
    cursor_times = [0.0] + [e[0] for e in events]
    cursor_x = [f"{x:.1f}"] + [f"{x + e[2] * cw + 2:.1f}" for e in events]
    parts.append(
        f'<rect class="cursor" y="{y - size * 0.82}" width="{cw * 0.55:.1f}" height="{size * 0.98:.1f}" '
        f'rx="1.5" fill="{t["g2"]}" x="{x}">{anim("x", cursor_x, cursor_times)}</rect>'
    )
    return "\n".join(parts)


def hero(theme):
    t = THEMES[theme]
    W, H = 1000, 300
    rnd = random.Random(7)
    stars = "".join(
        f'<circle cx="{rnd.uniform(10, W - 10):.0f}" cy="{rnd.uniform(10, H - 10):.0f}" '
        f'r="{rnd.choice([0.8, 1, 1.3, 1.7])}" fill="{t["star"]}" class="star" '
        f'style="animation-delay:{rnd.uniform(0, 4):.2f}s;animation-duration:{rnd.uniform(2.5, 5):.2f}s"/>'
        for _ in range(55)
    )
    cx, cy = 845, 150
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{GREETING} {NAME}">
<style>
  .blob {{ mix-blend-mode: normal; transform-box: fill-box; transform-origin: center; }}
  .b1 {{ animation: drift1 14s ease-in-out infinite alternate; }}
  .b2 {{ animation: drift2 17s ease-in-out infinite alternate; }}
  .b3 {{ animation: drift3 12s ease-in-out infinite alternate; }}
  @keyframes drift1 {{ to {{ transform: translate(220px, 40px) scale(1.25); }} }}
  @keyframes drift2 {{ to {{ transform: translate(-260px, -30px) scale(0.85); }} }}
  @keyframes drift3 {{ to {{ transform: translate(120px, -60px) scale(1.3); }} }}
  .star {{ animation: twinkle 3s ease-in-out infinite; opacity: .15; }}
  @keyframes twinkle {{ 50% {{ opacity: .9; }} }}
  .wave {{ transform-box: fill-box; transform-origin: 70% 80%; animation: wave 2.6s ease-in-out infinite; }}
  @keyframes wave {{ 0%,60%,100% {{ transform: rotate(0) }} 10%,30% {{ transform: rotate(14deg) }} 20% {{ transform: rotate(-8deg) }} 40% {{ transform: rotate(-4deg) }} 50% {{ transform: rotate(10deg) }} }}
  .rise {{ animation: rise .9s cubic-bezier(.2,.8,.2,1) both; }}
  .d1 {{ animation-delay: .15s }} .d2 {{ animation-delay: .35s }}
  @keyframes rise {{ from {{ opacity: 0; transform: translateY(14px); }} to {{ opacity: 1; transform: none; }} }}
  .cursor {{ animation: blink 1s steps(1) infinite; }}
  @keyframes blink {{ 50% {{ opacity: 0; }} }}
  .spin {{ transform-origin: {cx}px {cy}px; animation: spin 18s linear infinite; }}
  .spin.rev {{ animation-duration: 26s; animation-direction: reverse; }}
  .spin.fast {{ animation-duration: 9s; }}
  @keyframes spin {{ to {{ transform: rotate(360deg); }} }}
  .pulse {{ transform-origin: {cx}px {cy}px; animation: pulse 3.2s ease-in-out infinite; }}
  @keyframes pulse {{ 50% {{ transform: scale(1.08); opacity: .75; }} }}
</style>
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="{t["bg1"]}"/><stop offset="1" stop-color="{t["bg2"]}"/>
  </linearGradient>
  <linearGradient id="shine" x1="0" y1="0" x2="1" y2="0" gradientUnits="objectBoundingBox" spreadMethod="reflect">
    <stop offset="0" stop-color="{t["g1"]}"/><stop offset="0.5" stop-color="{t["g2"]}"/><stop offset="1" stop-color="{t["g3"]}"/>
    <animateTransform attributeName="gradientTransform" type="translate" from="0 0" to="2 0" dur="6s" repeatCount="indefinite"/>
  </linearGradient>
  <linearGradient id="ring" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="{t["g1"]}"/><stop offset="1" stop-color="{t["g3"]}"/>
  </linearGradient>
  <filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="55"/></filter>
  <filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="6" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <clipPath id="card"><rect width="{W}" height="{H}" rx="22"/></clipPath>
</defs>
<g clip-path="url(#card)">
  <rect width="{W}" height="{H}" fill="url(#bg)"/>
  <g filter="url(#blur)" opacity="{t["blob_op"]}">
    <circle class="blob b1" cx="180" cy="80" r="140" fill="{t["blob1"]}"/>
    <circle class="blob b2" cx="760" cy="230" r="150" fill="{t["blob2"]}"/>
    <circle class="blob b3" cx="480" cy="300" r="120" fill="{t["blob3"]}"/>
  </g>
  {stars}

  <!-- orbit -->
  <g class="pulse"><circle cx="{cx}" cy="{cy}" r="46" fill="none" stroke="url(#ring)" stroke-width="2" opacity=".9"/></g>
  <text x="{cx}" y="{cy + 11}" text-anchor="middle" font-family="{MONO}" font-size="30" font-weight="700" fill="url(#shine)" filter="url(#glow)">{MONOGRAM}</text>
  <g class="spin"><circle cx="{cx}" cy="{cy}" r="78" fill="none" stroke="{t["muted"]}" stroke-opacity=".35" stroke-dasharray="2 7"/><circle cx="{cx + 78}" cy="{cy}" r="6" fill="{t["g2"]}" filter="url(#glow)"/></g>
  <g class="spin rev"><circle cx="{cx}" cy="{cy}" r="110" fill="none" stroke="{t["muted"]}" stroke-opacity=".22"/><circle cx="{cx}" cy="{cy - 110}" r="5" fill="{t["g3"]}" filter="url(#glow)"/><circle cx="{cx - 95}" cy="{cy + 55}" r="3.5" fill="{t["g1"]}"/></g>
  <g class="spin fast"><circle cx="{cx - 60}" cy="{cy - 10}" r="3" fill="{t["g1"]}" filter="url(#glow)"/></g>

  <!-- text -->
  <g class="rise"><text x="70" y="80" font-family="{MONO}" font-size="17" fill="{t["muted"]}" letter-spacing="3">~/stockholm</text></g>
  <g class="rise d1">
    <text x="64" y="160" font-size="58" class="wave" font-family="'Apple Color Emoji','Segoe UI Emoji','Noto Color Emoji',sans-serif">👋</text>
    <text x="140" y="160" font-family="{SANS}" font-size="58" font-weight="800" fill="{t["text"]}">{escape(GREETING)} <tspan fill="url(#shine)">{escape(NAME)}</tspan></text>
  </g>
  <g class="rise d2">
    <text x="70" y="222" font-family="{MONO}" font-size="24" fill="{t["g2"]}">&gt;</text>
    {typing_animation(TYPED_LINES, 98, 222, 24, t)}
  </g>
</g>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="22" fill="none" stroke="{t["border"]}"/>
</svg>'''


def terminal(theme):
    t = THEMES[theme]
    W, lh, top = 820, 30, 78
    H = top + lh * (len(TERMINAL) + 1) + 18
    rows, y = [], top
    for i, (kind, text) in enumerate(TERMINAL):
        delay = 0.25 + i * 0.32
        if kind == "cmd":
            body = (f'<tspan fill="{t["g2"]}">elin</tspan><tspan fill="{t["muted"]}">@</tspan>'
                    f'<tspan fill="{t["g1"]}">stockholm</tspan><tspan fill="{t["muted"]}"> ~ $ </tspan>'
                    f'<tspan fill="{t["text"]}">{escape(text)}</tspan>')
            x = 28
        else:
            color = t["g3"] if kind == "dir" else t["text"]
            op = "1" if kind == "dir" else ".82"
            body = f'<tspan fill="{color}" fill-opacity="{op}">{escape(text)}</tspan>'
            x = 48
        rows.append(f'<text xml:space="preserve" class="ln" style="animation-delay:{delay:.2f}s" x="{x}" y="{y}" '
                    f'font-family="{MONO}" font-size="17">{body}</text>')
        y += lh
    end = 0.25 + len(TERMINAL) * 0.32
    rows.append(f'<g class="ln" style="animation-delay:{end:.2f}s"><text x="28" y="{y}" font-family="{MONO}" font-size="17">'
                f'<tspan fill="{t["g2"]}">elin</tspan><tspan fill="{t["muted"]}">@</tspan><tspan fill="{t["g1"]}">stockholm</tspan>'
                f'<tspan fill="{t["muted"]}"> ~ $ </tspan></text>'
                f'<rect class="cursor" x="{28 + 19 * 17 * 0.6:.0f}" y="{y - 14}" width="10" height="18" rx="1.5" fill="{t["g2"]}"/></g>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="About Elin">
<style>
  .ln {{ white-space: pre; opacity: 0; animation: in .45s ease-out forwards; }}
  @keyframes in {{ from {{ opacity: 0; transform: translateX(-6px); }} to {{ opacity: 1; transform: none; }} }}
  .cursor {{ animation: blink 1s steps(1) infinite; }}
  @keyframes blink {{ 50% {{ opacity: 0; }} }}
</style>
<defs><linearGradient id="edge" x1="0" x2="1"><stop offset="0" stop-color="{t["g1"]}"/><stop offset=".5" stop-color="{t["g2"]}"/><stop offset="1" stop-color="{t["g3"]}"/></linearGradient>
<clipPath id="c"><rect width="{W}" height="{H}" rx="14"/></clipPath></defs>
<g clip-path="url(#c)">
  <rect width="{W}" height="{H}" fill="{t["term_bg"]}"/>
  <rect width="{W}" height="42" fill="{t["term_bar"]}"/>
  <rect width="{W}" height="2" y="42" fill="url(#edge)" opacity=".8"/>
  <circle cx="24" cy="21" r="6.5" fill="#ff5f57"/><circle cx="46" cy="21" r="6.5" fill="#febc2e"/><circle cx="68" cy="21" r="6.5" fill="#28c840"/>
  <text x="{W / 2}" y="26" text-anchor="middle" font-family="{MONO}" font-size="13" fill="{t["muted"]}">elin@stockholm: ~ — zsh</text>
  {"".join(rows)}
</g>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="14" fill="none" stroke="{t["border"]}"/>
</svg>'''


def divider(theme):
    t = THEMES[theme]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 24" width="1000" height="24">
<defs><linearGradient id="g" x1="0" x2="1" spreadMethod="reflect">
  <stop offset="0" stop-color="{t["g1"]}" stop-opacity="0"/><stop offset=".3" stop-color="{t["g1"]}"/>
  <stop offset=".5" stop-color="{t["g2"]}"/><stop offset=".7" stop-color="{t["g3"]}"/><stop offset="1" stop-color="{t["g3"]}" stop-opacity="0"/>
</linearGradient></defs>
<style>.dot {{ animation: slide 5s ease-in-out infinite alternate; }} @keyframes slide {{ from {{ transform: translateX(120px) }} to {{ transform: translateX(880px) }} }}</style>
<rect x="0" y="11" width="1000" height="2" rx="1" fill="url(#g)"/>
<circle class="dot" cx="0" cy="12" r="4" fill="{t["g2"]}"><animate attributeName="r" values="3;5;3" dur="1.6s" repeatCount="indefinite"/></circle>
</svg>'''


def footer(theme):
    t = THEMES[theme]
    W, H = 1000, 170

    def wave(amp, base, period, grad, op, dur, cls):
        # 2000px wide (a whole number of periods) so translating -1000px loops seamlessly
        d = f"M0 {base}"
        for k in range(2000 // period):
            x0 = k * period
            d += f" C{x0 + period / 4} {base - amp} {x0 + period * 3 / 4} {base + amp} {x0 + period} {base}"
        d += f" V{H} H0 Z"
        return f'<path class="{cls}" style="animation-duration:{dur}s" d="{d}" fill="url(#{grad})" fill-opacity="{op}"/>'

    def grad(gid, a, b, c):
        return (f'<linearGradient id="{gid}" x1="0" x2="1"><stop offset="0" stop-color="{a}"/>'
                f'<stop offset=".5" stop-color="{b}"/><stop offset="1" stop-color="{c}"/></linearGradient>')

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{escape(FOOTER_TEXT)}">
<style>
  .w {{ animation: flow linear infinite; }} .w.r {{ animation-direction: reverse; }}
  @keyframes flow {{ to {{ transform: translateX(-1000px); }} }}
  .t {{ animation: float 4s ease-in-out infinite; }}
  @keyframes float {{ 50% {{ transform: translateY(-5px); }} }}
</style>
<defs>
  {grad("fg", t["g1"], t["g2"], t["g3"])}
  {grad("wa", t["g3"], t["g1"], t["g2"])}
  {grad("wb", t["g2"], t["g3"], t["g1"])}
  <linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset=".45" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity=".35"/></linearGradient>
  <mask id="m"><rect width="{W}" height="{H}" fill="url(#fade)"/></mask>
</defs>
<g class="t"><text x="{W / 2}" y="46" text-anchor="middle" font-family="{MONO}" font-size="18" letter-spacing="2" fill="url(#fg)">{escape(FOOTER_TEXT)}</text></g>
<g mask="url(#m)">
{wave(12, 100, 400, "wa", ".28", 18, "w r")}
{wave(15, 114, 500, "fg", ".38", 12, "w")}
{wave(10, 130, 250, "wb", ".55", 9, "w")}
</g>
</svg>'''


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for theme in THEMES:
        for name, fn in [("hero", hero), ("terminal", terminal), ("divider", divider), ("footer", footer)]:
            (OUT / f"{name}-{theme}.svg").write_text(fn(theme), encoding="utf-8")
    print("wrote", sorted(p.name for p in OUT.glob("*.svg")))
