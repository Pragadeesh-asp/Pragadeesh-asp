"""Animated noir illustrations for the LEVI module cards and the experiment cards.

Every function takes `animate` and returns (svg_fragment, css). With animate=False the fragment
draws the same final frame with no classes, so static twins and reduced-motion views stay complete.
"""
import math

BG, PANEL, LINE = "#050607", "#0A0D0F", "#1D2A27"
INK, MUTED, DIM = "#E8E6E1", "#8A938F", "#4A5450"
TEAL, RED, VIOLET, AMBER, MINT = "#2EE6A8", "#FF4D5E", "#8B7CF6", "#FFB86B", "#7CF5D0"
SANS = "Inter, system-ui, -apple-system, 'Segoe UI', 'Helvetica Neue', Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'Cascadia Code', Menlo, Consolas, 'DejaVu Sans Mono', monospace"


class A:
    """Collects class/delay attributes only when animating."""

    def __init__(self, on):
        self.on = on

    def __call__(self, cls, delay=None, extra=""):
        if not self.on:
            return ""
        st = f"animation-delay:{delay:.2f}s;" if delay is not None else ""
        st += extra
        return f' class="{cls}"' + (f' style="{st}"' if st else "")


def rng(seed):
    s = seed
    while True:
        s = (s * 1103515245 + 12345) % 2 ** 31
        yield s / 2 ** 31


def win(x, y, w, h, acc, title=""):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="#0B0F11" stroke="{LINE}" stroke-width="2"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="26" rx="10" fill="#10161A"/><rect x="{x}" y="{y + 16}" width="{w}" height="10" fill="#10161A"/>'
            f'<circle cx="{x + 16}" cy="{y + 13}" r="4" fill="{RED}" opacity=".8"/><circle cx="{x + 30}" cy="{y + 13}" r="4" fill="{AMBER}" opacity=".8"/>'
            f'<circle cx="{x + 44}" cy="{y + 13}" r="4" fill="{TEAL}" opacity=".8"/>'
            + (f'<text x="{x + 62}" y="{y + 17}" fill="{DIM}" font-family="{MONO}" font-size="11">{title}</text>' if title else "")
            + f'<rect x="{x + w - 70}" y="{y + 10}" width="54" height="6" rx="3" fill="{acc}" opacity=".7"/>')


def label(x, y, t, c=DIM, size=11, anchor="start"):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" fill="{c}" font-family="{MONO}" font-size="{size}" letter-spacing="1">{t}</text>'


DRAW = "@keyframes drawloop{0%{stroke-dashoffset:1}35%,85%{stroke-dashoffset:0}100%{stroke-dashoffset:0;opacity:0}}"
GROWY = ".gy{transform-box:fill-box;transform-origin:50% 100%;animation:gy 5s ease-in-out infinite both}@keyframes gy{0%{transform:scaleY(.08)}35%,85%{transform:scaleY(1)}100%{transform:scaleY(.08)}}"
GROWX = ".gx{transform-box:fill-box;transform-origin:0 50%;animation:gx 5s ease-in-out infinite both}@keyframes gx{0%{transform:scaleX(.05)}40%,85%{transform:scaleX(1)}100%{transform:scaleX(.05)}}"
BLINK = ".bl{animation:bl 1.6s steps(1) infinite}@keyframes bl{0%,60%{opacity:1}61%,100%{opacity:.2}}"


# ======================================================================= LEVI modules (700 x 430 canvas)
def levi_os(animate):
    a = A(animate)
    s = [win(50, 40, 540, 350, TEAL, "levi-os · dashboard"), f'<rect x="50" y="66" width="96" height="324" fill="#090C0E"/>']
    for i in range(7):
        s.append(f'<rect x="66" y="{92 + i * 36}" width="{60 - (i % 3) * 12}" height="7" rx="3" fill="{TEAL if i == 1 else "#26322E"}"/>')
    # progress ring
    cx, cy, r = 248, 168, 56
    s.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{LINE}" stroke-width="13"/>')
    s.append(f'<circle{a("ring")} cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{TEAL}" stroke-width="13" stroke-linecap="round" pathLength="1" '
             f'stroke-dasharray=".72 1" transform="rotate(-90 {cx} {cy})"/>')
    s.append(f'<text x="{cx}" y="{cy + 9}" text-anchor="middle" fill="{INK}" font-family="{SANS}" font-size="26" font-weight="800">72%</text>'
             + label(cx, cy + 86, "WEEKLY GOALS", DIM, 11, "middle"))
    # habit grid
    s.append(label(352, 100, "HABITS"))
    for r_ in range(4):
        for c in range(7):
            i = r_ * 7 + c
            on = (i * 7) % 5 != 3
            col = VIOLET if on and (r_ + c) % 3 == 0 else (TEAL if on else "#18201E")
            s.append(f'<rect{a("hab", .14 * i) if on else ""} x="{352 + c * 30}" y="{112 + r_ * 30}" width="22" height="22" rx="4" fill="{col}" opacity="{.9 if on else 1}"/>')
    # bars
    s.append(label(176, 290, "FOCUS · 7D"))
    for i, h in enumerate([28, 44, 38, 60, 54, 76, 92]):
        s.append(f'<rect{a("gy", .12 * i)} x="{176 + i * 54}" y="{376 - h}" width="34" height="{h}" rx="4" fill="{AMBER if i == 6 else TEAL}" opacity="{.95 if i == 6 else .55}"/>')
    # sprout + sparkles
    s.append(f'<path d="M610 392 l-12 -56 h64 l-12 56z" fill="#1A2220" stroke="{LINE}"/>'
             f'<g{a("sway")}><path d="M630 336 C630 298 638 270 650 252" stroke="{TEAL}" stroke-width="5" fill="none" stroke-linecap="round"/>'
             f'<path d="M638 294 C608 288 598 264 604 252 C626 254 640 270 638 294z M648 262 C658 236 684 228 698 236 C690 256 670 266 648 262z" fill="{TEAL}"/></g>')
    for i, (x, y, sc) in enumerate([(630, 110, 1), (672, 176, .6), (606, 200, .5)]):
        s.append(f'<g transform="translate({x} {y}) scale({sc})"><path{a("tw", .7 * i)} d="M0 -14 l4 10 l10 4 l-10 4 l-4 10 l-4 -10 l-10 -4 l10 -4z" fill="{AMBER}"/></g>')
    css = (".ring{animation:ring 6s ease-in-out infinite both}@keyframes ring{0%{stroke-dasharray:0 1}40%,88%{stroke-dasharray:.72 1}100%{stroke-dasharray:0 1}}"
           ".hab{animation:hab 5.6s ease-in-out infinite both}@keyframes hab{0%,10%{opacity:.15}18%,88%{opacity:.9}100%{opacity:.15}}"
           + GROWY +
           ".sway{transform-box:fill-box;transform-origin:0% 100%;animation:sway 4s ease-in-out infinite alternate}@keyframes sway{from{transform:rotate(-4deg)}to{transform:rotate(5deg)}}"
           ".tw{transform-box:fill-box;transform-origin:50% 50%;animation:tw 2.2s ease-in-out infinite}@keyframes tw{0%,100%{opacity:.2;transform:scale(.6)}50%{opacity:1;transform:scale(1)}}")
    return "".join(s), css if animate else ""


def levi_browser(animate):
    a = A(animate)
    s = []
    cols = [(TEAL, "A"), (VIOLET, "B"), (AMBER, "C")]
    for i, (c, L) in enumerate(cols):
        x, y = 40 + i * 118, 56 + i * 64
        s.append(f'<g{a("bob", .6 * i)}>')
        s.append(f'<rect x="{x - 8}" y="{y - 8}" width="376" height="246" rx="14" fill="none" stroke="{c}" stroke-opacity=".5" stroke-dasharray="6 7"/>')
        s.append(win(x, y, 360, 230, c, f"space-{L.lower()}"))
        s.append(f'<rect x="{x + 14}" y="{y + 38}" width="332" height="22" rx="11" fill="#070A0B" stroke="{LINE}"/><circle cx="{x + 28}" cy="{y + 49}" r="5" fill="{c}"/>'
                 f'<rect{a("gx", .5 + .4 * i)} x="{x + 42}" y="{y + 46}" width="170" height="7" rx="3" fill="#2A3633"/>')
        s.append(f'<circle cx="{x + 336}" cy="{y + 13}" r="0" fill="{c}"/>'
                 f'<rect x="{x + 302}" y="{y + 72}" width="40" height="20" rx="4" fill="{c}" opacity=".9"/>'
                 f'<text x="{x + 322}" y="{y + 87}" text-anchor="middle" fill="{BG}" font-family="{MONO}" font-size="13" font-weight="700">{L}</text>')
        for r_ in range(4):
            s.append(f'<rect x="{x + 14}" y="{y + 80 + r_ * 26}" width="{[260, 200, 240, 150][r_]}" height="9" rx="4" fill="#1A2321"/>')
        s.append('</g>')
    # tracker blocked between profiles
    s.append(f'<rect{a("wall")} x="198" y="148" width="4" height="60" fill="{RED}" opacity=".25"/>')
    s.append(f'<circle{a("trk")} cx="150" cy="178" r="7" fill="{RED}" opacity="0"/>')
    s.append(label(206, 228, "BLOCKED", RED, 11) if animate else "")
    # shield
    s.append(f'<g{a("pulse")}><path d="M610 84 l42 15 v36 c0 27 -19 46 -42 55 c-23 -9 -42 -28 -42 -55 v-36z" fill="#0B0F11" stroke="{TEAL}" stroke-width="3"/></g>'
             f'<path{a("chk")} d="M592 134 l13 13 l23 -26" stroke="{TEAL}" stroke-width="4" fill="none" stroke-linecap="round" stroke-linejoin="round" pathLength="1" stroke-dasharray="1"/>'
             + label(610, 218, "SPACES", TEAL, 12, "middle"))
    css = (".bob{animation:bob 4.5s ease-in-out infinite alternate}@keyframes bob{from{transform:translateY(-4px)}to{transform:translateY(4px)}}"
           + GROWX +
           ".trk{animation:trk 3.2s ease-in infinite}@keyframes trk{0%{opacity:0;transform:translateX(-40px)}15%{opacity:1}55%{opacity:1;transform:translateX(42px)}62%,100%{opacity:0;transform:translateX(42px)}}"
           ".wall{animation:wall 3.2s infinite}@keyframes wall{0%,52%{opacity:.25}56%{opacity:1}70%,100%{opacity:.25}}"
           "text.blk{}"
           ".chk{animation:drawloop 4s ease-out infinite both}" + DRAW +
           ".pulse{transform-box:fill-box;transform-origin:50% 50%;animation:pls 2s ease-in-out infinite}@keyframes pls{0%,100%{transform:scale(1)}50%{transform:scale(1.05)}}")
    return "".join(s), css if animate else ""


def levi_command(animate):
    a = A(animate)
    s = [win(30, 30, 640, 372, VIOLET, "levi-command-center")]
    # panes
    for x, w, t in ((44, 186, "AI ACCOUNTS"), (242, 200, "USAGE"), (454, 202, "PROJECTS")):
        s.append(f'<rect x="{x}" y="70" width="{w}" height="246" rx="6" fill="#090C0E" stroke="{LINE}"/>' + label(x + 12, 90, t))
    for i, c in enumerate([TEAL, VIOLET, AMBER, TEAL, MINT]):
        y = 112 + i * 40
        s.append(f'<circle{a("bl", .3 * i)} cx="62" cy="{y + 4}" r="6" fill="{c}"/><rect x="76" y="{y - 4}" width="70" height="6" rx="3" fill="#26322E"/>'
                 f'<rect x="76" y="{y + 8}" width="136" height="5" rx="2" fill="{LINE}"/>'
                 f'<rect{a("gx", .25 * i)} x="76" y="{y + 8}" width="{[110, 74, 120, 52, 92][i]}" height="5" rx="2" fill="{c}"/>')
    # gauge
    gx, gy, r = 342, 196, 66
    s.append(f'<path d="M{gx - r} {gy} A{r} {r} 0 0 1 {gx + r} {gy}" fill="none" stroke="{LINE}" stroke-width="12" stroke-linecap="round"/>'
             f'<path{a("gauge")} d="M{gx - r} {gy} A{r} {r} 0 0 1 {gx + r} {gy}" fill="none" stroke="{TEAL}" stroke-width="12" stroke-linecap="round" pathLength="1" stroke-dasharray=".68 1"/>'
             f'<g{a("needle")} style="transform-origin:{gx}px {gy}px"><g transform="rotate({-90 + .68 * 180} {gx} {gy})" ><path d="M{gx - 3} {gy} L{gx} {gy - r + 16} L{gx + 3} {gy}z" fill="{INK}"/></g></g>'
             f'<circle cx="{gx}" cy="{gy}" r="7" fill="{INK}"/><text x="{gx}" y="{gy + 34}" text-anchor="middle" fill="{INK}" font-family="{SANS}" font-size="24" font-weight="800">68%</text>')
    pts = [(256, 296), (282, 284), (306, 290), (330, 266), (356, 272), (380, 250), (404, 256), (428, 236)]
    s.append(f'<path{a("ln")} d="M{" L".join(f"{x} {y}" for x, y in pts)}" fill="none" stroke="{VIOLET}" stroke-width="3" pathLength="1" stroke-dasharray="1" stroke-linejoin="round"/>')
    # project tiles
    for i in range(6):
        x, y = 468 + (i % 2) * 92, 106 + (i // 2) * 66
        c = [TEAL, VIOLET, AMBER, TEAL, RED, MINT][i]
        s.append(f'<rect x="{x}" y="{y}" width="80" height="54" rx="6" fill="#0E1416" stroke="{LINE}"/><rect x="{x + 10}" y="{y + 12}" width="44" height="5" rx="2" fill="{c}" opacity=".8"/>'
                 f'<rect x="{x + 10}" y="{y + 26}" width="56" height="4" rx="2" fill="#26322E"/><rect x="{x + 10}" y="{y + 36}" width="36" height="4" rx="2" fill="#26322E"/>'
                 f'<circle{a("bl", .4 * i)} cx="{x + 68}" cy="{y + 14}" r="4" fill="{c}"/>')
    # terminal strip with typing
    s.append(f'<rect x="44" y="328" width="612" height="58" rx="6" fill="#070A0B" stroke="{LINE}"/>')
    s.append(f'<clipPath id="typeclip"><rect{a("type")} x="58" y="338" width="560" height="40"/></clipPath>'
             f'<text clip-path="url(#typeclip)" x="60" y="363" font-family="{MONO}" font-size="15"><tspan fill="{TEAL}">❯ </tspan>'
             f'<tspan fill="{INK}">sync --accounts --usage</tspan><tspan fill="{DIM}">   ··· </tspan><tspan fill="{TEAL}">ok</tspan></text>')
    css = (BLINK + GROWX +
           ".gauge{animation:gauge 5s ease-in-out infinite both}@keyframes gauge{0%{stroke-dasharray:0 1}40%,85%{stroke-dasharray:.68 1}100%{stroke-dasharray:0 1}}"
           f".needle{{animation:needle 5s ease-in-out infinite both}}@keyframes needle{{0%{{transform:rotate(-{.68 * 180 - 0:.0f}deg)}}40%,85%{{transform:rotate(0)}}100%{{transform:rotate(-{.68 * 180:.0f}deg)}}}}"
           ".ln{animation:drawloop 5s ease-out infinite both}" + DRAW +
           ".type{transform-box:fill-box;transform-origin:0 50%;animation:type 5s steps(28) infinite both}@keyframes type{0%{transform:scaleX(0)}55%,92%{transform:scaleX(1)}100%{transform:scaleX(1)}}")
    return "".join(s), css if animate else ""


def levi_dock(animate):
    """A laptop streams live stats to a spare Android phone used as a landscape desk display."""
    a = A(animate)
    s = []
    # laptop
    s.append(f'<rect x="30" y="96" width="250" height="160" rx="8" fill="#0B0F11" stroke="{LINE}" stroke-width="3"/>'
             f'<rect x="10" y="258" width="290" height="12" rx="6" fill="#1A2321"/>' + label(46, 124, "LEVI-HOST", TEAL, 11))
    for i in range(5):
        s.append(f'<rect x="46" y="{140 + i * 20}" width="{[150, 110, 170, 90, 130][i]}" height="7" rx="3" fill="#26322E"/>')
    s.append(f'<rect{a("bl")} x="46" y="242" width="9" height="4" fill="{TEAL}"/>')
    # link
    s.append(f'<path d="M280 190 C330 190 340 220 390 220" fill="none" stroke="{TEAL}" stroke-opacity=".55" stroke-width="2" stroke-dasharray="4 8"{a("flow")}/>')
    if animate:
        for i in range(3):
            s.append(f'<circle class="pk" style="animation-delay:{.6 * i:.1f}s" cx="280" cy="190" r="4.5" fill="{MINT}"/>')
    s.append(label(335, 180, "1 Hz", DIM, 10, "middle"))
    # phone in landscape, dashboard
    px, py, pw, ph = 390, 130, 290, 168
    s.append(f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="16" fill="#0B0F11" stroke="{VIOLET}" stroke-width="3"/>'
             f'<rect x="{px + 14}" y="{py + 12}" width="{pw - 28}" height="{ph - 24}" rx="6" fill="#070A0B"/>'
             f'<rect x="{px + 14}" y="{py + 12}" width="26" height="{ph - 24}" fill="#0E1416"/>')
    for i in range(5):
        s.append(f'<rect x="{px + 22}" y="{py + 24 + i * 26}" width="10" height="10" rx="2" fill="{TEAL if i == 0 else "#26322E"}"/>')
    s.append(label(px + 52, py + 32, "CPU", DIM, 10) + label(px + 170, py + 32, "MEM", DIM, 10))
    spark = [(0, 30), (14, 22), (28, 26), (42, 12), (56, 18), (70, 8), (84, 16), (98, 6)]
    s.append(f'<path{a("ln")} d="M{" L".join(f"{px + 52 + x} {py + 44 + y}" for x, y in spark)}" fill="none" stroke="{TEAL}" stroke-width="2.5" pathLength="1" stroke-dasharray="1"/>')
    s.append(f'<rect x="{px + 170}" y="{py + 48}" width="90" height="8" rx="3" fill="{LINE}"/><rect{a("gx")} x="{px + 170}" y="{py + 48}" width="70" height="8" rx="3" fill="{VIOLET}"/>')
    s.append(label(px + 52, py + 104, "NOW PLAYING", DIM, 10) +
             f'<rect x="{px + 52}" y="{py + 114}" width="28" height="28" rx="3" fill="{AMBER}" opacity=".8"/>'
             f'<rect x="{px + 88}" y="{py + 118}" width="90" height="6" rx="3" fill="#26322E"/><rect x="{px + 88}" y="{py + 132}" width="140" height="3" fill="{LINE}"/>'
             f'<rect{a("gx", .4)} x="{px + 88}" y="{py + 132}" width="84" height="3" fill="{AMBER}"/>')
    s.append(f'<circle{a("bl", .3)} cx="{px + pw - 30}" cy="{py + 30}" r="4" fill="{TEAL}"/>')
    # stand
    s.append(f'<path d="M{px + 110} {py + ph} l-16 40 h132 l-16 -40z" fill="#121918" stroke="{LINE}"/>')
    s.append(label(px + pw / 2, 390, "LINK ACTIVE · DESK DISPLAY", TEAL, 11, "middle"))
    css = (".flow{animation:flow 1.2s linear infinite}@keyframes flow{to{stroke-dashoffset:-24}}"
           ".pk{offset-path:path('M280 190 C330 190 340 220 390 220');animation:pk 1.8s linear infinite both}"
           "@keyframes pk{0%{offset-distance:0%;opacity:0}10%,90%{opacity:1}100%{offset-distance:100%;opacity:0}}"
           ".pk{cx:0;cy:0}"
           ".ln{animation:drawloop 4s ease-out infinite both}" + DRAW + GROWX + BLINK)
    return "".join(s), css if animate else ""


def levi_vault(animate):
    """Saved links (video, social, web) flow into the vault; AI extracts source-checked cards."""
    a = A(animate)
    s = []
    cx, cy = 340, 190
    src = [(70, 90, RED, "youtube"), (70, 190, VIOLET, "instagram"), (70, 290, TEAL, "web")]
    paths = []
    for i, (x, y, c, name) in enumerate(src):
        d = f"M{x + 74} {y} C{x + 160} {y} {cx - 120} {cy} {cx - 64} {cy}"
        paths.append(d)
        s.append(f'<path d="{d}" fill="none" stroke="{c}" stroke-opacity=".45" stroke-width="2" stroke-dasharray="4 7"{a("flow")}/>')
        if animate:
            s.append(f'<circle class="lk" style="offset-path:path(\'{d}\');animation-delay:{.7 * i:.1f}s" r="5" fill="{c}"/>')
        s.append(f'<rect x="{x - 50}" y="{y - 26}" width="124" height="52" rx="10" fill="#0B0F11" stroke="{c}" stroke-opacity=".8" stroke-width="2"/>')
        if name == "youtube":
            s.append(f'<rect x="{x - 36}" y="{y - 13}" width="34" height="24" rx="6" fill="{c}"/><path d="M{x - 23} {y - 6} l10 5 l-10 5z" fill="{BG}"/>')
        elif name == "instagram":
            s.append(f'<rect x="{x - 35}" y="{y - 14}" width="28" height="28" rx="8" fill="none" stroke="{c}" stroke-width="3"/>'
                     f'<circle cx="{x - 21}" cy="{y}" r="6" fill="none" stroke="{c}" stroke-width="3"/><circle cx="{x - 12}" cy="{y - 7}" r="2" fill="{c}"/>')
        else:
            s.append(f'<circle cx="{x - 21}" cy="{y}" r="14" fill="none" stroke="{c}" stroke-width="2.5"/><ellipse cx="{x - 21}" cy="{y}" rx="6" ry="14" fill="none" stroke="{c}" stroke-width="2"/>'
                     f'<path d="M{x - 35} {y} H{x - 7}" stroke="{c}" stroke-width="2"/>')
        s.append(label(x + 2, y + 5, name, MUTED, 11))
    # core
    s.append(f'<circle cx="{cx}" cy="{cy}" r="78" fill="{AMBER}" opacity=".05"/>')
    s.append(f'<g{a("spin")} style="transform-origin:{cx}px {cy}px"><circle cx="{cx}" cy="{cy}" r="74" fill="none" stroke="{AMBER}" stroke-opacity=".5" stroke-width="2" stroke-dasharray="3 9"/></g>')
    s.append(f'<circle cx="{cx}" cy="{cy}" r="58" fill="#0B0F11" stroke="{AMBER}" stroke-width="3"/>'
             f'<text x="{cx}" y="{cy + 4}" text-anchor="middle" fill="{INK}" font-family="{SANS}" font-size="30" font-weight="800">L</text>'
             + label(cx, cy + 28, "AI EXTRACT", AMBER, 10, "middle"))
    # output cards
    outs = [(TEAL, "RECIPE"), (VIOLET, "PLACE"), (AMBER, "TUTORIAL")]
    for i, (c, t) in enumerate(outs):
        x, y = 466, 52 + i * 108
        s.append(f'<path d="M{cx + 58} {cy} C{cx + 90} {cy} {x - 40} {y + 44} {x} {y + 44}" fill="none" stroke="{c}" stroke-opacity=".3" stroke-width="1.5"/>')
        s.append(f'<g{a("card", 1.2 + .5 * i)}><rect x="{x}" y="{y}" width="210" height="92" rx="8" fill="#0B0F11" stroke="{c}" stroke-opacity=".7"/>'
                 f'<rect x="{x}" y="{y}" width="4" height="92" fill="{c}"/>' + label(x + 16, y + 22, t, c, 12)
                 + f'<rect x="{x + 16}" y="{y + 34}" width="120" height="6" rx="3" fill="#26322E"/><rect x="{x + 16}" y="{y + 48}" width="150" height="6" rx="3" fill="#26322E"/>'
                 f'<text x="{x + 16}" y="{y + 78}" fill="{DIM}" font-family="{SANS}" font-size="20" font-weight="800">“</text><rect x="{x + 32}" y="{y + 66}" width="110" height="5" rx="2" fill="{c}" opacity=".45"/>'
                 f'<path{a("chk", 1.6 + .5 * i)} d="M{x + 168} {y + 70} l6 6 l12 -12" stroke="{c}" stroke-width="3" fill="none" stroke-linecap="round" stroke-linejoin="round" pathLength="1" stroke-dasharray="1"/></g>')
    # pipeline strip
    stages = ["DETECT", "ACQUIRE", "EXTRACT", "VALIDATE", "SAVE"]
    x = 40
    for i, st in enumerate(stages):
        w = len(st) * 9 + 22
        s.append(f'<g{a("stg", .5 * i)}><rect x="{x}" y="376" width="{w}" height="26" rx="4" fill="#0B0F11" stroke="{AMBER}" stroke-opacity=".6"/>'
                 + label(x + w / 2, 393, st, AMBER, 11, "middle") + '</g>')
        if i < 4:
            s.append(label(x + w + 9, 393, "▸", DIM, 11, "middle"))
        x += w + 18
    css = (".flow{animation:flow 1.4s linear infinite}@keyframes flow{to{stroke-dashoffset:-22}}"
           ".lk{animation:lk 2.1s ease-in infinite both}@keyframes lk{0%{offset-distance:0%;opacity:0}10%,85%{opacity:1}100%{offset-distance:100%;opacity:0}}"
           ".spin{animation:spin 12s linear infinite}@keyframes spin{to{transform:rotate(360deg)}}"
           ".card{animation:card 6s ease-out infinite both}@keyframes card{0%{opacity:0;transform:translateX(-24px)}8%,88%{opacity:1;transform:none}100%{opacity:0}}"
           ".chk{animation:chk 6s ease-out infinite both}@keyframes chk{0%,6%{stroke-dashoffset:1}14%,100%{stroke-dashoffset:0}}"
           ".stg{animation:stg 2.5s steps(1) infinite}@keyframes stg{0%,19%{opacity:1}20%,100%{opacity:.35}}")
    return "".join(s), css if animate else ""


LEVI_ART = {"levi-os": levi_os, "levi-browser": levi_browser, "levi-command-center": levi_command, "levi-dock": levi_dock, "levi-vault": levi_vault}


# ======================================================================= experiments (600 x 220 canvas)
def exp_topics(animate):
    a = A(animate)
    s = []
    for i in range(3):
        x, y = 30, 22 + i * 64
        s.append(f'<rect x="{x}" y="{y}" width="130" height="52" rx="5" fill="#0B0F11" stroke="{LINE}"/>' + label(x + 10, y + 16, f"article_{i + 1}.txt", DIM, 10))
        for r_ in range(2):
            s.append(f'<rect x="{x + 10}" y="{y + 25 + r_ * 11}" width="{[100, 80, 92][i] - r_ * 22}" height="5" rx="2" fill="#26322E"/>')
    cols = [TEAL, VIOLET, AMBER]
    for i in range(3):
        for j in range(3):
            s.append(f'<path d="M160 {48 + j * 64} C250 {48 + j * 64} 300 {52 + i * 62} 380 {52 + i * 62}" fill="none" stroke="{cols[i]}" stroke-opacity=".35" stroke-width="1.5" stroke-dasharray="3 6"{a("flow")}/>')
    s.append(label(392, 22, "LDA · TOPICS", TEAL, 11))
    for i, c in enumerate(cols):
        y = 52 + i * 62
        s.append(f'<rect x="384" y="{y - 16}" width="190" height="34" rx="5" fill="#0B0F11" stroke="{c}" stroke-opacity=".5"/>'
                 + label(396, y + 5, f"topic_{i}", c, 12))
        for k, w in enumerate([46, 32, 22]):
            s.append(f'<rect{a("gx", .3 * i + .1 * k)} x="{466 + sum([46, 32, 22][:k]) + 4 * k}" y="{y - 4}" width="{w}" height="10" rx="2" fill="{c}" opacity="{1 - .25 * k}"/>')
    css = ".flow{animation:flow 1.6s linear infinite}@keyframes flow{to{stroke-dashoffset:-18}}" + GROWX
    return "".join(s), css if animate else ""


def exp_regression(animate):
    a = A(animate)
    s = [f'<path d="M50 196 H570 M50 196 V20" stroke="{DIM}" stroke-width="1.5"/>', label(570, 212, "living area →", DIM, 10, "end"), label(56, 18, "price", DIM, 10)]
    r = rng(7)
    pts = []
    for i in range(34):
        x = 70 + 490 * next(r)
        y = 186 - (x - 60) * .30 + (next(r) - .5) * 60
        pts.append((x, max(30, min(190, y))))
    for i, (x, y) in enumerate(pts):
        ly = 186 - (x - 60) * .30
        s.append(f'<line{a("res", 1.6 + .03 * i)} x1="{x:.0f}" y1="{y:.0f}" x2="{x:.0f}" y2="{ly:.0f}" stroke="{RED}" stroke-opacity=".5" stroke-width="1"/>')
        s.append(f'<circle{a("pop", .04 * i)} cx="{x:.0f}" cy="{y:.0f}" r="4.5" fill="{MINT}" opacity=".85"/>')
    s.append(f'<path{a("fit")} d="M60 186 L570 33" stroke="{AMBER}" stroke-width="3" pathLength="1" stroke-dasharray="1"/>')
    s.append(label(560, 52, "ŷ = w·x + b", AMBER, 12, "end"))
    css = (".pop{transform-box:fill-box;transform-origin:50% 50%;animation:pop 6s ease-out infinite both}@keyframes pop{0%{transform:scale(0)}8%,90%{transform:scale(1)}100%{transform:scale(0)}}"
           ".fit{animation:fit 6s ease-out infinite both}@keyframes fit{0%,20%{stroke-dashoffset:1}45%,90%{stroke-dashoffset:0}100%{stroke-dashoffset:0;opacity:0}}"
           ".res{animation:res 6s ease-out infinite both}@keyframes res{0%,45%{opacity:0}55%,88%{opacity:1}100%{opacity:0}}")
    return "".join(s), css if animate else ""


def exp_clusters(animate):
    a = A(animate)
    centers = [(150, 80, TEAL), (330, 160, VIOLET), (480, 70, AMBER)]
    starts = [(300, 40), (120, 180), (420, 170)]
    r = rng(3)
    s = [label(30, 20, "k = 3", DIM, 11)]
    for ci, (cx, cy, c) in enumerate(centers):
        s.append(f'<circle{a("halo", .5 * ci)} cx="{cx}" cy="{cy}" r="58" fill="{c}" opacity=".07"/>')
        for k in range(16):
            ang, rad = next(r) * 6.283, 8 + 42 * next(r)
            x, y = cx + rad * math.cos(ang), cy + rad * math.sin(ang) * .8
            s.append(f'<circle{a("pt" + str(ci))} cx="{x:.0f}" cy="{y:.0f}" r="4.5" fill="{c}"/>')
    for ci, ((cx, cy, c), (sx, sy)) in enumerate(zip(centers, starts)):
        s.append(f'<g{a("cen", None, f"--dx:{sx - cx}px;--dy:{sy - cy}px")}><path d="M{cx - 9} {cy} H{cx + 9} M{cx} {cy - 9} V{cy + 9}" stroke="{INK}" stroke-width="3"/>'
                 f'<circle cx="{cx}" cy="{cy}" r="12" fill="none" stroke="{INK}" stroke-width="1.5"/></g>')
    css = (".cen{animation:cen 6s cubic-bezier(.4,0,.2,1) infinite both}@keyframes cen{0%,10%{transform:translate(var(--dx),var(--dy))}50%,90%{transform:none}100%{transform:translate(var(--dx),var(--dy))}}"
           ".pt0,.pt1,.pt2{animation:ptc 6s infinite both}@keyframes ptc{0%,30%{fill:#5E6A66}50%,90%{fill:currentColor}100%{fill:#5E6A66}}"
           f".pt0{{color:{TEAL}}}.pt1{{color:{VIOLET}}}.pt2{{color:{AMBER}}}"
           ".halo{transform-box:fill-box;transform-origin:50% 50%;animation:halo 3s ease-in-out infinite}@keyframes halo{0%,100%{transform:scale(.9)}50%{transform:scale(1.1)}}")
    return "".join(s), css if animate else ""


SEVEN = ["................", "................", "...##########...", "...##########...", "...........###..", "..........###...",
         ".........###....", "........###.....", ".......###......", "......###.......", "......###.......", ".....###........",
         ".....###........", ".....###........", "................", "................"]


def exp_cnn(animate):
    a = A(animate)
    s = []
    px = 11
    x0, y0 = 24, 22
    for r_, row in enumerate(SEVEN):
        for c, ch in enumerate(row):
            s.append(f'<rect x="{x0 + c * px}" y="{y0 + r_ * px}" width="{px - 1}" height="{px - 1}" fill="{INK if ch == "#" else "#111719"}"/>')
    s.append(f'<rect{a("kern")} x="{x0}" y="{y0}" width="{3 * px}" height="{3 * px}" fill="{TEAL}" fill-opacity=".18" stroke="{TEAL}" stroke-width="2"/>')
    # feature maps
    for i in range(4):
        x, y = 240 + i * 12, 44 + i * 12
        s.append(f'<rect{a("bl", .3 * i)} x="{x}" y="{y}" width="92" height="92" rx="4" fill="#0B0F11" stroke="{[TEAL, VIOLET, AMBER, MINT][i]}" stroke-opacity=".7"/>')
    s.append(label(244, 30, "CONV · POOL · DENSE", DIM, 10))
    s.append(f'<path d="M206 110 H232 M350 110 H392" stroke="{DIM}" stroke-width="2" stroke-dasharray="3 4"{a("flow")}/>')
    # softmax
    vals = [.03, .05, .04, .06, .02, .03, .02, .92, .04, .05]
    for d, v in enumerate(vals):
        y = 26 + d * 18
        c = TEAL if d == 7 else "#26322E"
        s.append(label(404, y + 10, str(d), INK if d == 7 else DIM, 12) +
                 f'<rect{a("gx", .08 * d)} x="420" y="{y + 1}" width="{max(6, 160 * v):.0f}" height="11" rx="2" fill="{c}"/>')
    s.append(label(588, 162, "7 · 0.92", TEAL, 12, "end"))
    xs = [x0 + px * k for k in range(0, 14, 2)]
    kf = "".join(f"{p:.1f}%{{transform:translate({(k % 7) * 2 * px}px,{(k // 7) * 6 * px}px)}}" for k, p in enumerate([i * 100 / 13 for i in range(14)]))
    css = (f".kern{{animation:kern 5s steps(1) infinite}}@keyframes kern{{{kf}}}"
           ".flow{animation:flow 1.2s linear infinite}@keyframes flow{to{stroke-dashoffset:-14}}" + BLINK + GROWX)
    return "".join(s), css if animate else ""


EXPERIMENTS = [
    ("NM_Project", "exp-topics", "01", "NLP", "News Topic Modelling", ["Finds the main topics in news articles", "with LDA, in a Streamlit app."],
     ["Python", "spaCy", "scikit-learn", "Streamlit"], "TEAM PROJECT", exp_topics),
    ("PRODIGY_ML_01", "exp-regression", "02", "REGRESSION", "House Price Prediction", ["Linear regression on living area,", "bedrooms and bathrooms."],
     ["Python", "pandas", "scikit-learn"], "PUBLIC REPO", exp_regression),
    ("PRODIGY_ML_02", "exp-clusters", "03", "CLUSTERING", "Customer Segmentation", ["K-means clustering of supermarket", "sales by total, price and quantity."],
     ["Python", "scikit-learn", "Matplotlib"], "PUBLIC REPO", exp_clusters),
    ("PRODIGY_ML_04", "exp-cnn", "04", "VISION", "Digit Recognition", ["Convolutional neural network", "trained on MNIST handwritten digits."],
     ["Python", "TensorFlow", "Keras"], "PUBLIC REPO", exp_cnn),
]
