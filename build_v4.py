#!/usr/bin/env python3
"""V4 "Terminal Noir" profile assets. Original design; the portrait is generated from source/portrait-cutout.webp.

Usage: python3 build_v4.py <out_dir>
"""
import importlib.util, os, sys
from xml.sax.saxutils import escape as esc

from dither_portrait import dithered
import art_v4

OUT = sys.argv[1] if len(sys.argv) > 1 else "assets"
os.makedirs(OUT, exist_ok=True)

# reuse the V3 project illustrations (recoloured below)
_spec = importlib.util.spec_from_file_location("v3", os.path.join(os.path.dirname(__file__), "..", "profile-v3", "build_v3.py"))
v3 = importlib.util.module_from_spec(_spec)
_argv, sys.argv = sys.argv, ["build_v3.py", os.path.join(os.environ.get("TMPDIR", "/tmp"), "v3-unused")]
_spec.loader.exec_module(v3)
sys.argv = _argv

BG, PANEL, LINE = "#050607", "#0A0D0F", "#1D2A27"
INK, MUTED, DIM = "#E8E6E1", "#8A938F", "#4A5450"
TEAL, RED, VIOLET, AMBER = "#2EE6A8", "#FF4D5E", "#8B7CF6", "#FFB86B"
SANS = "Inter, system-ui, -apple-system, 'Segoe UI', 'Helvetica Neue', Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'Cascadia Code', Menlo, Consolas, 'DejaVu Sans Mono', monospace"
REDUCED = "@media (prefers-reduced-motion: reduce){*{animation:none!important}}"


def svg(w, h, title, desc, body, style="", defs=""):
    st = f"<style>{style}{REDUCED}</style>" if style else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" '
            f'aria-labelledby="t d"><title id="t">{esc(title)}</title><desc id="d">{esc(desc)}</desc>{st}<defs>{defs}</defs>{body}</svg>\n')


def write(name, s):
    with open(os.path.join(OUT, name), "w") as fh:
        fh.write(s)


def brackets(x, y, w, h, c=TEAL, L=22, sw=2):
    return (f'<path d="M{x} {y + L}V{y}H{x + L} M{x + w - L} {y}H{x + w}V{y + L} M{x + w} {y + h - L}V{y + h}H{x + w - L} '
            f'M{x + L} {y + h}H{x}V{y + h - L}" stroke="{c}" stroke-width="{sw}" fill="none"/>')


SCAN_DEFS = (f'<pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#fff" opacity=".035"/></pattern>'
             f'<pattern id="dots" width="24" height="24" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="1" fill="{TEAL}" opacity=".10"/></pattern>')


def titlebar(W, label, right):
    return (f'<rect x="1" y="1" width="{W - 2}" height="44" rx="14" fill="#0C1012"/><rect x="1" y="30" width="{W - 2}" height="15" fill="#0C1012"/>'
            f'<rect x="1" y="44" width="{W - 2}" height="1" fill="{LINE}"/>'
            f'<circle cx="26" cy="23" r="6" fill="{RED}" opacity=".85"/><circle cx="46" cy="23" r="6" fill="{AMBER}" opacity=".85"/><circle cx="66" cy="23" r="6" fill="{TEAL}" opacity=".85"/>'
            f'<text x="{W / 2}" y="28" text-anchor="middle" fill="{MUTED}" font-family="{MONO}" font-size="15">{esc(label)}</text>'
            f'<text x="{W - 24}" y="28" text-anchor="end" fill="{TEAL}" font-family="{MONO}" font-size="14" letter-spacing="2">{esc(right)}</text>')


# ================================================================ HERO
def ascii_layers(x0, y0, w, h, cls=""):
    g = grid()
    rows, cols = len(g), len(g[0])
    lh = h / rows
    fs = lh * 1.02
    shades = [(0.0, 0.25, "#3B4642"), (0.25, 0.45, "#6E7A75"), (0.45, 0.65, "#A9B2AD"), (0.65, 0.85, "#DAD9D3"), (0.85, 1.01, "#F4FFF9")]
    out = []
    for lo, hi, col in shades:
        lines = []
        for r, row in enumerate(g):
            txt = "".join(c if (c != " " and lo <= v < hi) else " " for c, v in row)
            if txt.strip():
                lines.append(f'<text x="{x0}" y="{y0 + (r + 1) * lh:.1f}" textLength="{w}" lengthAdjust="spacingAndGlyphs" xml:space="preserve">{esc(txt)}</text>')
        out.append(f'<g fill="{col}">{"".join(lines)}</g>')
    return f'<g class="{cls}" font-family="{MONO}" font-size="{fs:.2f}">{"".join(out)}</g>', rows, cols


def hero(animate):
    W, H = 1280, 720
    defs = (SCAN_DEFS + f'<linearGradient id="band" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{TEAL}" stop-opacity="0"/>'
            f'<stop offset=".5" stop-color="{TEAL}" stop-opacity=".16"/><stop offset="1" stop-color="{TEAL}" stop-opacity="0"/></linearGradient>'
            f'<radialGradient id="halo" cx=".5" cy=".42" r=".55"><stop offset="0" stop-color="{TEAL}" stop-opacity=".10"/><stop offset="1" stop-color="{TEAL}" stop-opacity="0"/></radialGradient>'
            f'<clipPath id="pclip"><rect x="700" y="76" width="540" height="600"/></clipPath>'
            f'<clipPath id="slice1"><rect x="700" y="250" width="540" height="34"/></clipPath>'
            f'<clipPath id="slice2"><rect x="700" y="420" width="540" height="22"/></clipPath>'
            f'<filter id="tR"><feColorMatrix values="0 0 0 0 1  0 0 0 0 .30  0 0 0 0 .37  0 0 0 1 0"/></filter>'
            f'<filter id="tT"><feColorMatrix values="0 0 0 0 .18  0 0 0 0 .90  0 0 0 0 .66  0 0 0 1 0"/></filter>')
    b = [f'<rect width="{W}" height="{H}" rx="16" fill="{BG}"/>', f'<rect width="{W}" height="{H}" rx="16" fill="url(#dots)"/>',
         titlebar(W, "pragadeesh@levi: ~/profile", "SEC.00 // BOOT")]
    # portrait: 1-bit dithered PNG embedded as a data URI (2x nearest-neighbour)
    b64, (dw, dh) = dithered()
    img = lambda extra="": (f'<image x="700" y="{676 - dh * 2}" width="{dw * 2}" height="{dh * 2}" preserveAspectRatio="none" '
                            f'style="image-rendering:pixelated" href="data:image/png;base64,{b64}"{extra}/>')
    b.append(f'<rect x="700" y="76" width="540" height="600" fill="url(#halo)"/>')
    b.append(f'<g clip-path="url(#pclip)">{img()}')
    if animate:
        b.append(f'<g class="gs1" clip-path="url(#slice1)" filter="url(#tR)" opacity="0">{img()}</g>'
                 f'<g class="gs2" clip-path="url(#slice2)" filter="url(#tT)" opacity="0">{img()}</g>'
                 f'<rect class="band" x="700" y="-60" width="540" height="90" fill="url(#band)"/>')
    b.append('</g>')
    b.append(f'<g{" class=\"lock\"" if animate else ""}>{brackets(700, 76, 540, 600)}</g>')
    for i, (lx, ly, t) in enumerate([(1226, 104, "FOCUS 98"), (1226, 122, "SIG ▮▮▮▮▯"), (1226, 140, "ISO 1-BIT")]):
        b.append(f'<text{" class=\"hud\" style=\"animation-delay:%.1fs\"" % (.4 * i) if animate else ""} x="{lx}" y="{ly}" text-anchor="end" fill="{TEAL}" '
                 f'font-family="{MONO}" font-size="11" letter-spacing="1" opacity=".75">{t}</text>')
    b.append(f'<text x="712" y="700" fill="{DIM}" font-family="{MONO}" font-size="13">[ IMG // pragadeesh.dither · {dw}×{dh} · 1-bit ]</text>')
    b.append(f'<text x="1228" y="700" text-anchor="end" fill="{TEAL}" font-family="{MONO}" font-size="13"><tspan{' class="rec"' if animate else ""} fill="{RED}">●</tspan> REC</text>')
    # left column
    b.append(f'<text x="80" y="150" fill="{TEAL}" font-family="{MONO}" font-size="16" letter-spacing="3">SEC.00 // IDENTITY</text>')
    name = f'font-family="{SANS}" font-size="78" font-weight="800" letter-spacing="3"'
    if animate:
        b.append(f'<text class="gl1" x="80" y="236" fill="{RED}" {name} opacity="0">PRAGADEESH</text>'
                 f'<text class="gl2" x="80" y="236" fill="{TEAL}" {name} opacity="0">PRAGADEESH</text>')
    b.append(f'<text x="80" y="236" fill="{INK}" {name}>PRAGADEESH</text>')
    b.append(f'<rect x="82" y="256" width="72" height="4" fill="{TEAL}"/><rect x="160" y="256" width="18" height="4" fill="{RED}"/>')
    sub = f'<text x="80" y="302" fill="{MUTED}" font-family="{MONO}" font-size="19">&gt; software developer · applied ai · builder</text>'
    if animate:
        b.append(f'<clipPath id="subclip"><rect class="typing" x="78" y="282" width="560" height="30"/></clipPath><g clip-path="url(#subclip)">{sub}</g>')
    else:
        b.append(sub)
    log = [("  OK  ", TEAL, "AI & Data Science graduate"),
           ("  OK  ", TEAL, "mounting web · desktop · mobile · ai"),
           ("  OK  ", TEAL, "LEVI ecosystem: 5 modules"),
           (" SHIP ", AMBER, "browser + command center v0.3.0")]
    for i, (tag, col, msg) in enumerate(log):
        y = 372 + i * 38
        cls = f' class="boot" style="animation-delay:{0.35 * i:.2f}s"' if animate else ""
        b.append(f'<g{cls}><text x="80" y="{y}" font-family="{MONO}" font-size="18"><tspan fill="{DIM}">[</tspan><tspan fill="{col}">{tag}</tspan>'
                 f'<tspan fill="{DIM}">]</tspan><tspan fill="{INK}"> {esc(msg)}</tspan></text></g>')
    b.append(f'<rect class="cursor" x="80" y="{372 + 4 * 38 - 16}" width="11" height="20" fill="{TEAL}"/>')
    # status strip
    b.append(f'<rect x="80" y="612" width="560" height="56" fill="{PANEL}" stroke="{LINE}"/>')
    b.append(f'<circle class="pulse" cx="104" cy="640" r="6" fill="{TEAL}"/>'
             f'<text x="120" y="646" fill="{INK}" font-family="{MONO}" font-size="16">ONLINE</text>'
             f'<text x="214" y="646" fill="{DIM}" font-family="{MONO}" font-size="16">│</text>'
             f'<text x="236" y="646" fill="{MUTED}" font-family="{MONO}" font-size="16">github.com/Pragadeesh-asp</text>')
    b.append(brackets(14, 58, W - 28, H - 72, LINE, 30, 2))
    b.append(f'<rect{" class=\"flk\"" if animate else ""} width="{W}" height="{H}" rx="16" fill="url(#scan)"/>')
    b.append(f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="16" fill="none" stroke="{LINE}" stroke-width="2"/>')
    style = ""
    if animate:
        style = (".band{animation:band 6s linear infinite}@keyframes band{from{transform:translateY(0)}to{transform:translateY(760px)}}"
                 ".cursor{animation:cur 1.05s steps(1) infinite}@keyframes cur{0%{opacity:1}50%,100%{opacity:0}}"
                 ".pulse{animation:pulse 2.4s ease-in-out infinite}@keyframes pulse{0%,100%{opacity:1}50%{opacity:.25}}"
                 ".gl1{animation:gl1 7s steps(1) infinite}@keyframes gl1{0%,91%,95%,100%{opacity:0;transform:none}92%{opacity:.85;transform:translate(-4px,1px)}94%{opacity:.7;transform:translate(3px,-1px)}}"
                 ".gl2{animation:gl2 7s steps(1) infinite}@keyframes gl2{0%,91%,95%,100%{opacity:0;transform:none}92%{opacity:.8;transform:translate(4px,-1px)}93%{opacity:.6;transform:translate(-3px,1px)}}"
                 ".gs1{animation:gs1 5s steps(1) infinite}@keyframes gs1{0%,85%,89%,100%{opacity:0;transform:none}86%{opacity:.9;transform:translateX(-14px)}88%{opacity:.7;transform:translateX(9px)}}"
                 ".gs2{animation:gs2 5s steps(1) infinite}@keyframes gs2{0%,86%,90%,100%{opacity:0;transform:none}87%{opacity:.85;transform:translateX(12px)}89%{opacity:.6;transform:translateX(-6px)}}"
                 ".typing{transform-box:fill-box;transform-origin:0 50%;animation:typing 2.4s steps(44) .3s both}@keyframes typing{from{transform:scaleX(0)}to{transform:scaleX(1)}}"
                 ".lock{transform-box:fill-box;transform-origin:50% 50%;animation:lock 1.1s cubic-bezier(.2,.8,.2,1) both,breathe 4s ease-in-out 1.1s infinite}"
                 "@keyframes lock{from{transform:scale(1.08);opacity:0}to{transform:scale(1);opacity:1}}@keyframes breathe{0%,100%{opacity:1}50%{opacity:.55}}"
                 ".hud{animation:hud 3s steps(1) infinite}@keyframes hud{0%,70%{opacity:.75}72%{opacity:0}76%{opacity:.75}80%{opacity:.2}82%,100%{opacity:.75}}"
                 ".rec{animation:cur 1.4s steps(1) infinite}"
                 ".flk{animation:flk 4s steps(1) infinite}@keyframes flk{0%,94%,100%{opacity:1}95%{opacity:.4}97%{opacity:1.6}}"
                 ".boot{animation:boot .5s ease-out both}@keyframes boot{from{opacity:0;transform:translateX(-8px)}to{opacity:1;transform:none}}")
    desc = ("Terminal-style hero. Left: PRAGADEESH, software developer, applied AI, builder. Boot log: AI and Data Science graduate; "
            "web, desktop, mobile and AI; LEVI ecosystem of 5 modules; LEVI Browser and LEVI Command Center shipped v0.3.0. Status online, "
            "github.com/Pragadeesh-asp. Right: a 1-bit dithered portrait of Pragadeesh, with glasses, a moustache and shoulder-length hair.")
    return svg(W, H, "Pragadeesh", desc, "".join(b), style, defs)


# ================================================================ SECTION BANNERS
def banner(num, kicker, title, theme):
    W, H = 900, 96
    ink, line, acc, dim = (INK, LINE, TEAL, DIM) if theme == "dark" else ("#111416", "#D0D7DE", "#0E8A68", "#8C959F")
    body = (f'<text x="2" y="30" fill="{acc}" font-family="{MONO}" font-size="16" letter-spacing="3">SEC.{num} // {esc(kicker)}</text>'
            f'<text x="2" y="76" fill="{ink}" font-family="{SANS}" font-size="40" font-weight="800" letter-spacing="1">{esc(title)}</text>'
            f'<rect x="2" y="90" width="896" height="1" fill="{line}"/><rect x="2" y="89" width="48" height="3" fill="{acc}"/><rect x="54" y="89" width="12" height="3" fill="{RED}"/>'
            f'<text x="898" y="30" text-anchor="end" fill="{dim}" font-family="{MONO}" font-size="14">0x{int(num):02X}</text>')
    body += f'<rect class="sw" x="2" y="89" width="90" height="3" fill="{acc}" opacity="0"/>'
    style = (".sw{animation:sw 5s ease-in-out infinite}@keyframes sw{0%{opacity:0;transform:translateX(0)}10%{opacity:.9}60%{opacity:.9;transform:translateX(806px)}70%,100%{opacity:0;transform:translateX(806px)}}")
    return svg(W, H, f"{num}. {title}", f"Section: {title}", body, style)


# ================================================================ WHOAMI + STACK terminals
def terminal(title, right, blocks, desc):
    W = 1280
    lines = []
    for cmd, outs in blocks:
        lines.append(("cmd", cmd))
        lines.extend(("out", o) for o in outs)
        lines.append(("gap", ""))
    H = 70 + sum(16 if k == "gap" else 34 for k, _ in lines) + 20
    b = [f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="14" fill="{BG}" stroke="{LINE}" stroke-width="2"/>', titlebar(W, title, right)]
    y = 92
    for k, t in lines:
        if k == "cmd":
            b.append(f'<text x="36" y="{y}" font-family="{MONO}" font-size="22"><tspan fill="{TEAL}">❯ </tspan><tspan fill="{INK}">{esc(t)}</tspan></text>')
            y += 34
        elif k == "out":
            if isinstance(t, list):  # tag row
                x = 64
                for tag, col in t:
                    w = int(len(tag) * 13.3 + 34)
                    b.append(f'<rect x="{x}" y="{y - 24}" width="{w}" height="32" fill="{PANEL}" stroke="{col}" stroke-opacity=".55"/>'
                             f'<text x="{x + w / 2}" y="{y - 2}" text-anchor="middle" fill="{INK}" font-family="{MONO}" font-size="19">{esc(tag)}</text>')
                    x += w + 10
            else:
                b.append(f'<text x="64" y="{y}" fill="{MUTED}" font-family="{MONO}" font-size="21" xml:space="preserve">{esc(t)}</text>')
            y += 34
        else:
            y += 16
    b.append(f'<rect class="cursor" x="36" y="{y - 40}" width="12" height="22" fill="{TEAL}"/>')
    b.append(f'<rect width="{W}" height="{H}" rx="14" fill="url(#scan)"/>')
    style = ".cursor{animation:cur 1.05s steps(1) infinite}@keyframes cur{0%{opacity:1}50%,100%{opacity:0}}"
    return svg(W, H, title, desc, "".join(b), style, SCAN_DEFS)


def whoami():
    blocks = [("whoami", ["pragadeesh  ·  software developer  ·  independent builder"]),
              ("cat education.txt", ["AI & Data Science graduate"]),
              ("ls ~/interests", ["web/   desktop/   mobile/   artificial-intelligence/", "machine-learning/   ecosystems/"]),
              ("cat now.txt", ["building LEVI: five apps that work as one ecosystem"])]
    desc = ("whoami: Pragadeesh, software developer and independent builder. Education: AI and Data Science graduate. "
            "Interests: web, desktop, mobile, artificial intelligence, machine learning, ecosystems. Now: building LEVI, five apps that work as one ecosystem.")
    return terminal("pragadeesh@levi: ~/whoami", "SEC.01", blocks, desc)


def stack():
    cols = [AMBER, TEAL, "#7CF5D0", VIOLET, MUTED]
    blocks = []
    for (name, _, items), col in zip(v3.TOOLKIT, cols):
        rows, cur, x = [], [], 64
        for it in items:
            w = int(len(it) * 13.3 + 34)
            if x + w > 1240 and cur:
                rows.append(cur); cur, x = [], 64
            cur.append((it, col)); x += w + 10
        rows.append(cur)
        blocks.append((f"stack --{name.lower().replace(' & ', '-').replace(' ', '-')}", rows))
    desc = "Stack. " + " ".join(f"{n}: {', '.join(i)}." for n, _, i in v3.TOOLKIT)
    return terminal("pragadeesh@levi: ~/stack", "SEC.02", blocks, desc)


# ================================================================ PROJECT MODULES
RECOLOR = {"#101B32": "#0C1012", "#1B1840": "#0E1412", "#58A6FF": TEAL, "#42D9FF": "#7CF5D0", "#9B87F5": VIOLET,
           "#0E1730": "#0A0E10", "#14213F": "#11171A", "#0B1328": "#080B0D", "#1F2E52": "#1C2A26", "#2A3A63": "#2A3833",
           "#22304F": "#1F2A27", "#1A2747": "#18221F", "#FF6B7A": RED, "#9FB0CF": MUTED, "#080D18": BG, "#4A5F8F": "#3A4A45",
           "#16264A": "#141C19", "#4FAF8C": TEAL, "#2B2F45": "#1E2624", "#1C2847": LINE, "#3A4B73": "#33403C"}


def recolor(s):
    for a, c in RECOLOR.items():
        s = s.replace(a, c).replace(a.lower(), c)
    return s


# Verified from each repository's README / docs (15 Dec 2026). LEVI Vault: docs/ARCHITECTURE.md + spike/ (private repo).
PROJECTS = [
    ("levi-os", "LEVI Leveling", "formerly LEVI OS", "01",
     ["Evidence-based personal operating", "system: missions, habits, quests", "and focus, with XP earned only", "from real records."],
     ["Next.js", "TypeScript", "Supabase"], "PUBLIC · IN DEVELOPMENT", TEAL),
    ("levi-browser", "LEVI Browser", "", "02",
     ["Browser for Windows, Linux and", "Android, with separate Spaces,", "tracker blocking and a local", "privacy center."],
     ["Electron", "Chromium", "GeckoView", "TypeScript"], "PUBLIC · RELEASE v0.3.0", TEAL),
    ("levi-command-center", "LEVI Command Center", "", "03",
     ["Windows desktop app that keeps", "AI work in one place: projects,", "tasks, reminders, Claude", "accounts and prompts."],
     ["Tauri", "Rust", "React", "TypeScript"], "PUBLIC · RELEASE v0.3.0", TEAL),
    ("levi-dock", "LEVI Dock", "", "04",
     ["Turns a spare Android phone into", "a desk display for the laptop:", "live system stats, media and", "project status."],
     ["Kotlin", "Rust"], "PUBLIC · IN DEVELOPMENT", TEAL),
    ("levi-vault", "LEVI Vault", "save anything, find it again", "05",
     ["Turns saved links from YouTube,", "Instagram and the web into a", "searchable library: AI extracts", "recipes, places and tutorials,", "each fact checked against its source."],
     ["Python", "yt-dlp", "Ollama", "LLM APIs"], "PRIVATE · PROTOTYPE", AMBER),
]
N_MOD = len(PROJECTS)


def module_card(slug, name, sub, num, lines, stack_, status, scol, animate):
    W, H = 1280, 500
    IW, IH = 700, 460
    art_svg, art_css = art_v4.LEVI_ART[slug](animate)
    b = [f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="14" fill="{BG}" stroke="{LINE}" stroke-width="2"/>',
         f'<g clip-path="url(#mc)"><rect x="20" y="20" width="{IW}" height="{IH}" fill="#090C0D"/><rect x="20" y="20" width="{IW}" height="{IH}" fill="url(#dots)"/>'
         f'<g transform="translate(20 35)">{art_svg}</g><rect x="20" y="20" width="{IW}" height="{IH}" fill="url(#scan)"/></g>',
         brackets(20, 20, IW, IH), f'<text x="34" y="{20 + IH - 12}" fill="{DIM}" font-family="{MONO}" font-size="13">[ render // {slug}.module ]</text>']
    tx = IW + 64
    col_w = W - tx - 40
    b.append(f'<text x="{tx}" y="70" fill="{TEAL}" font-family="{MONO}" font-size="17" letter-spacing="3">MODULE {num} // LEVI</text>')
    ts = min(50, int(col_w / (0.62 * len(name))))
    b.append(f'<text x="{tx}" y="{80 + ts}" fill="{INK}" font-family="{SANS}" font-size="{ts}" font-weight="800">{esc(name)}</text>')
    y = 80 + ts
    if sub:
        b.append(f'<text x="{tx}" y="{y + 28}" fill="{DIM}" font-family="{MONO}" font-size="16">// {esc(sub)}</text>')
        y += 22
    y += 44
    for i, l in enumerate(lines):
        b.append(f'<text x="{tx}" y="{y + i * 31}" fill="{MUTED}" font-family="{SANS}" font-size="23">{esc(l)}</text>')
    y += (len(lines) - 1) * 31 + 26
    x = tx
    for st in stack_:
        w = int(len(st) * 11.2 + 26)
        if x + w > W - 40:
            x, y = tx, y + 40
        b.append(f'<rect x="{x}" y="{y}" width="{w}" height="32" fill="{PANEL}" stroke="{TEAL}" stroke-opacity=".45"/>'
                 f'<text x="{x + w / 2}" y="{y + 22}" text-anchor="middle" fill="{INK}" font-family="{MONO}" font-size="16">{esc(st)}</text>')
        x += w + 8
    sy = H - 80
    sw = int(len(status) * 11.6 + 40)
    stamp_cls = ' class="stamp"' if animate else ""
    b.append(f'<g transform="rotate(-2 {tx + sw / 2} {sy + 23})"><g{stamp_cls}><rect x="{tx}" y="{sy}" width="{sw}" height="46" fill="none" stroke="{scol}" stroke-width="2"/>'
             f'<text x="{tx + sw / 2}" y="{sy + 30}" text-anchor="middle" fill="{scol}" font-family="{MONO}" font-size="17" font-weight="700" letter-spacing="2">{esc(status)}</text></g></g>')
    b.append(f'<text x="{W - 40}" y="70" text-anchor="end" fill="{DIM}" font-family="{MONO}" font-size="14">{num}/{N_MOD:02d}</text>')
    defs = SCAN_DEFS + f'<clipPath id="mc"><rect x="20" y="20" width="{IW}" height="{IH}"/></clipPath>'
    style = art_css + (STAMP if animate else "")
    desc = (f"{name}{' (' + sub + ')' if sub else ''}: {' '.join(lines)}" + (f" Stack: {', '.join(stack_)}." if stack_ else "")
            + f" Status: {status.title()}.")
    return svg(W, H, name, desc, "".join(b), style, defs)


STAMP = (".stamp{transform-box:fill-box;transform-origin:50% 50%;animation:stamp 7s ease-out infinite both}"
         "@keyframes stamp{0%{opacity:0;transform:scale(1.6)}6%{opacity:1;transform:scale(.96)}9%,92%{opacity:1;transform:scale(1)}100%{opacity:1}}")


# ================================================================ EXPERIMENTS
def exp_card(repo, slug, num, kicker, name, lines, tags, badge, fn, animate):
    W, H = 640, 446
    art, css = fn(animate)
    b = [f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="14" fill="{BG}" stroke="{LINE}" stroke-width="2"/>',
         f'<g clip-path="url(#ec)"><rect x="16" y="16" width="608" height="232" fill="#090C0D"/><rect x="16" y="16" width="608" height="232" fill="url(#dots)"/>'
         f'<g transform="translate(20 22)">{art}</g><rect x="16" y="16" width="608" height="232" fill="url(#scan)"/></g>', brackets(16, 16, 608, 232, TEAL, 16, 2),
         f'<text x="28" y="286" fill="{TEAL}" font-family="{MONO}" font-size="14" letter-spacing="3">EXP.{num} // {esc(kicker)}</text>',
         f'<text x="612" y="286" text-anchor="end" fill="{AMBER if badge == "TEAM PROJECT" else DIM}" font-family="{MONO}" font-size="12" letter-spacing="2">{esc(badge)}</text>',
         f'<text x="28" y="324" fill="{INK}" font-family="{SANS}" font-size="30" font-weight="800">{esc(name)}</text>']
    for i, l in enumerate(lines):
        b.append(f'<text x="28" y="{356 + i * 25}" fill="{MUTED}" font-family="{SANS}" font-size="19">{esc(l)}</text>')
    x = 28
    for t in tags:
        w = int(len(t) * 9.4 + 22)
        b.append(f'<rect x="{x}" y="{400}" width="{w}" height="28" fill="{PANEL}" stroke="{TEAL}" stroke-opacity=".4"/>'
                 f'<text x="{x + w / 2}" y="{419}" text-anchor="middle" fill="{INK}" font-family="{MONO}" font-size="14">{esc(t)}</text>')
        x += w + 8
    b.append(f'<text x="612" y="419" text-anchor="end" fill="{MUTED}" font-family="{MONO}" font-size="14">↗ {esc(repo)}</text>')
    defs = SCAN_DEFS + '<clipPath id="ec"><rect x="16" y="16" width="608" height="232"/></clipPath>'
    desc = f"Experiment {num}, {name}: {' '.join(lines)} Built with {', '.join(tags)}. Public repository {repo}."
    return svg(W, H, name, desc, "".join(b), css, defs)

# ================================================================ FOOTER
def footer(animate):
    W, H = 1280, 290
    items = ["LEVI LEVELING", "LEVI BROWSER v0.3.0", "LEVI COMMAND CENTER v0.3.0", "LEVI DOCK", "LEVI VAULT · PROTOTYPE", "BUILT IN PUBLIC"]
    unit = "".join(f"{t}  ▸  " for t in items)
    uw = len(unit) * 9.03
    tick = "".join(f'<text x="{40 + k * uw:.1f}" y="262" fill="{DIM}" font-family="{MONO}" font-size="15" xml:space="preserve">{esc(unit)}</text>' for k in range(4))
    b = [f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="14" fill="{BG}" stroke="{LINE}" stroke-width="2"/>',
         f'<rect width="{W}" height="{H}" rx="14" fill="url(#dots)"/>', brackets(24, 24, W - 48, 186),
         f'<text x="640" y="84" text-anchor="middle" fill="{TEAL}" font-family="{MONO}" font-size="16" letter-spacing="4">// END OF TRANSMISSION</text>',
         f'<text x="640" y="136" text-anchor="middle" fill="{INK}" font-family="{SANS}" font-size="28" font-weight="800" letter-spacing="5">BUILT WITH CURIOSITY · CREATED BY PRAGADEESH</text>',
         f'<text x="640" y="182" text-anchor="middle" fill="{DIM}" font-family="{MONO}" font-size="15">❯ exit 0</text>',
         f'<rect class="cursor" x="680" y="168" width="10" height="18" fill="{TEAL}"/>',
         f'<rect x="2" y="232" width="{W - 4}" height="1" fill="{LINE}"/>',
         f'<g clip-path="url(#tk)"><g{" class=\"tick\"" if animate else ""}>{tick}</g></g>',
         f'<rect width="{W}" height="{H}" rx="14" fill="url(#scan)"/>']
    style = (".cursor{animation:cur 1.05s steps(1) infinite}@keyframes cur{0%{opacity:1}50%,100%{opacity:0}}"
             f".tick{{animation:tick 26s linear infinite}}@keyframes tick{{to{{transform:translateX(-{uw:.1f}px)}}}}") if animate else ""
    defs = SCAN_DEFS + f'<clipPath id="tk"><rect x="2" y="234" width="{W - 4}" height="54"/></clipPath>'
    return svg(W, H, "Built with curiosity · Created by Pragadeesh", "End of transmission. Built with curiosity, created by Pragadeesh. "
               "Ticker: LEVI Leveling, LEVI Browser v0.3.0, LEVI Command Center v0.3.0, LEVI Dock, LEVI Vault prototype, built in public.", "".join(b), style, defs)


if __name__ == "__main__":
    write("hero.svg", hero(True))
    write("hero-static.svg", hero(False))
    write("whoami.svg", whoami())
    write("stack.svg", stack())
    for num, kicker, title, key in [("01", "WHOAMI", "THE PERSON AT THE KEYBOARD", "whoami"), ("02", "STACK.LOG", "TOOLS OF THE TRADE", "stack"),
                                    ("03", "LEVI", "PROJECT ARCHIVE", "archive"), ("04", "LAB", "BEYOND THE TERMINAL", "lab"),
                                    ("05", "TELEMETRY", "ACTIVITY MONITOR", "activity"), ("06", "UPLINK", "OPEN CHANNEL", "contact")]:
        for th in ("dark", "light"):
            write(f"sec-{key}-{th}.svg", banner(num, kicker, title, th))
    for pr in PROJECTS:
        write(f"{pr[0]}.svg", module_card(*pr, True))
        write(f"{pr[0]}-static.svg", module_card(*pr, False))
    for e in art_v4.EXPERIMENTS:
        write(f"{e[1]}.svg", exp_card(*e, True))
        write(f"{e[1]}-static.svg", exp_card(*e, False))
    write("footer.svg", footer(True))
    write("footer-static.svg", footer(False))
