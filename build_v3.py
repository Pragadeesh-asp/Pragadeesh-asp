#!/usr/bin/env python3
"""Generates every V3 profile asset as hand-built SVG. Original artwork; no external images.

Usage: python3 build_v3.py <out_dir>
"""
import math, os, random, sys
from xml.sax.saxutils import escape as esc

OUT = sys.argv[1] if len(sys.argv) > 1 else "assets"
os.makedirs(OUT, exist_ok=True)

# ---------------------------------------------------------------- palette
NAVY, DEEP, BLUE, CYAN, VIOLET, AMBER = "#080D18", "#101B32", "#58A6FF", "#42D9FF", "#9B87F5", "#FFB86B"
INK, MUTED = "#E6EDF3", "#9FB0CF"
SANS = "Inter, system-ui, -apple-system, 'Segoe UI', 'Helvetica Neue', Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'Cascadia Code', Menlo, Consolas, 'DejaVu Sans Mono', monospace"

REDUCED = "@media (prefers-reduced-motion: reduce){*{animation:none!important}}"


def f(x):
    return f"{x:.1f}".rstrip("0").rstrip(".")


def svg(w, h, title, desc, body, style="", defs=""):
    st = f"<style>{style}{REDUCED}</style>" if style else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-labelledby="t d"><title id="t">{esc(title)}</title><desc id="d">{esc(desc)}</desc>'
            f'{st}<defs>{defs}</defs>{body}</svg>\n')


def write(name, content):
    with open(os.path.join(OUT, name), "w") as fh:
        fh.write(content)


# ---------------------------------------------------------------- shared scene pieces
def city(rng, x0, x1, base, layers, animate, tw_ratio=0.12, avoid=None):
    """Layered skyline. layers: list of (color, min_top, max_top, min_w, max_w, win_density, win_opacity)."""
    out = []
    for color, tmin, tmax, wmin, wmax, dens, wop in layers:
        x = x0 - rng.randint(0, 30)
        while x < x1:
            w = rng.randint(wmin, wmax)
            top = rng.randint(tmin, tmax)
            if avoid and avoid[0] < x + w and x < avoid[1]:
                top = max(top, avoid[2])
            out.append(f'<rect x="{x}" y="{top}" width="{w}" height="{base - top + 2}" fill="{color}"/>')
            if rng.random() < 0.18:  # rooftop detail
                out.append(f'<rect x="{x + w * 0.3:.0f}" y="{top - 8}" width="{max(4, w * 0.25):.0f}" height="8" fill="{color}"/>')
            # windows
            cols = max(1, (w - 8) // 9)
            for r in range(int((base - top - 12) / 12)):
                for c in range(cols):
                    if rng.random() < dens:
                        wx, wy = x + 5 + c * 9, top + 8 + r * 12
                        col = AMBER if rng.random() < 0.72 else (CYAN if rng.random() < 0.5 else VIOLET)
                        op = wop * rng.uniform(0.45, 1)
                        cls = ""
                        sty = ""
                        if animate and rng.random() < tw_ratio:
                            cls = ' class="tw"'
                            sty = f' style="animation-delay:-{rng.uniform(0, 9):.1f}s"'
                        out.append(f'<rect{cls}{sty} x="{wx}" y="{wy}" width="4" height="5" fill="{col}" opacity="{op:.2f}"/>')
            x += w + rng.randint(-2, 6)
    return "".join(out)


def rain(rng, x0, x1, y0, y1, n, cls, length=(14, 30), op=(0.15, 0.45), width=1.0):
    """Tiled rain: drops drawn twice (one tile above) so translateY(tile) loops seamlessly."""
    H = y1 - y0
    drops = []
    for _ in range(n):
        x = rng.uniform(x0, x1)
        y = rng.uniform(y0, y1)
        L = rng.uniform(*length)
        o = rng.uniform(*op)
        for dy in (0, -H):
            drops.append(f'<line x1="{f(x)}" y1="{f(y + dy)}" x2="{f(x)}" y2="{f(y + dy + L)}" stroke="#CFE6FF" stroke-opacity="{o:.2f}" stroke-width="{width}" stroke-linecap="round"/>')
    return f'<g class="{cls}">{"".join(drops)}</g>'


def rain_style(name, H, dur):
    return (f".{name}{{animation:{name} {dur}s linear infinite}}"
            f"@keyframes {name}{{from{{transform:translateY(0)}}to{{transform:translateY({H}px)}}}}")


COMMON_STYLE = (
    ".tw{animation:tw 7s ease-in-out infinite}"
    "@keyframes tw{0%,100%{opacity:1}45%{opacity:.25}55%{opacity:.35}}"
    ".beacon{animation:beacon 2.6s steps(1) infinite}"
    "@keyframes beacon{0%,60%{opacity:1}61%,100%{opacity:.15}}"
)


def cars(y, x0, x1, n, rng, color, direction, dur, cls_prefix):
    out, style = [], []
    for i in range(n):
        cls = f"{cls_prefix}{i}"
        delay = rng.uniform(0, dur)
        start, end = (x0 - 40, x1 + 40) if direction > 0 else (x1 + 40, x0 - 40)
        style.append(f".{cls}{{animation:{cls} {dur}s linear infinite;animation-delay:-{delay:.1f}s}}"
                     f"@keyframes {cls}{{from{{transform:translateX({start}px)}}to{{transform:translateX({end}px)}}}}")
        out.append(f'<g class="{cls}"><circle cx="0" cy="{y}" r="1.8" fill="{color}"/>'
                   f'<circle cx="{-6 * direction}" cy="{y}" r="1.8" fill="{color}" opacity=".8"/>'
                   f'<ellipse cx="{-3 * direction}" cy="{y}" rx="9" ry="3" fill="{color}" opacity=".18"/></g>')
    return "".join(out), "".join(style)


# ================================================================ HERO
def hero(animate):
    rng = random.Random(7)
    W, H = 1280, 720
    GX0, GY0, GX1, GY1 = 74, 44, 1206, 468  # window glass
    defs = f'''
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
 <stop offset="0" stop-color="#0A1022"/><stop offset=".45" stop-color="{DEEP}"/>
 <stop offset=".8" stop-color="#211D45"/><stop offset="1" stop-color="#33264F"/></linearGradient>
<radialGradient id="moonGlow"><stop offset="0" stop-color="#C9C2FF" stop-opacity=".35"/><stop offset="1" stop-color="#C9C2FF" stop-opacity="0"/></radialGradient>
<radialGradient id="haze" cx=".5" cy="1" r=".7"><stop offset="0" stop-color="{VIOLET}" stop-opacity=".35"/><stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/></radialGradient>
<linearGradient id="glassSheen" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".06"/><stop offset=".35" stop-color="#fff" stop-opacity="0"/><stop offset=".6" stop-color="#fff" stop-opacity=".03"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<radialGradient id="lampLight" cx="300" cy="420" r="520" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="{AMBER}" stop-opacity=".55"/><stop offset=".35" stop-color="{AMBER}" stop-opacity=".16"/><stop offset="1" stop-color="{AMBER}" stop-opacity="0"/></radialGradient>
<radialGradient id="screenLight" cx="640" cy="390" r="420" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="{BLUE}" stop-opacity=".45"/><stop offset=".5" stop-color="{BLUE}" stop-opacity=".1"/><stop offset="1" stop-color="{BLUE}" stop-opacity="0"/></radialGradient>
<linearGradient id="desk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1B1622"/><stop offset="1" stop-color="#0B0A12"/></linearGradient>
<linearGradient id="hoodie" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#3A2A2E"/><stop offset=".3" stop-color="#171B30"/><stop offset=".7" stop-color="#151C34"/><stop offset="1" stop-color="#1E3260"/></linearGradient>
<linearGradient id="screenA" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0E1A33"/><stop offset="1" stop-color="#0A1328"/></linearGradient>
<linearGradient id="mug" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#E7C9A0"/><stop offset="1" stop-color="#8E7A8F"/></linearGradient>
<linearGradient id="textShade" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#060A14" stop-opacity=".75"/><stop offset="1" stop-color="#060A14" stop-opacity="0"/></linearGradient>
<clipPath id="glass"><rect x="{GX0}" y="{GY0}" width="{GX1 - GX0}" height="{GY1 - GY0}"/></clipPath>'''

    b = []
    # room
    b.append(f'<rect width="{W}" height="{H}" rx="18" fill="{NAVY}"/>')
    # ---- window glass content
    g = [f'<rect x="{GX0}" y="{GY0}" width="{GX1 - GX0}" height="{GY1 - GY0}" fill="url(#sky)"/>',
         '<circle cx="1010" cy="118" r="170" fill="url(#moonGlow)"/>',
         '<circle cx="1010" cy="118" r="24" fill="#E9E6FF" opacity=".85"/>',
         '<ellipse cx="985" cy="132" rx="70" ry="9" fill="#1A2042" opacity=".75"/><ellipse cx="1048" cy="126" rx="52" ry="7" fill="#1A2042" opacity=".6"/><ellipse cx="1010" cy="140" rx="96" ry="6" fill="#1A2042" opacity=".45"/>']
    g.append(city(rng, GX0, GX1, GY1, [
        ("#1A2445", 250, 330, 26, 60, 0.10, 0.45),
        ("#131C38", 235, 340, 30, 70, 0.20, 0.75),
    ], animate, avoid=(GX0, 560, 270)))
    # tower with beacon
    g.append(f'<rect x="842" y="176" width="34" height="300" fill="#0D1530"/><rect x="856" y="128" width="6" height="50" fill="#0D1530"/>'
             f'<circle class="beacon" cx="859" cy="126" r="4" fill="#FF5A6B"/><circle class="beacon" cx="859" cy="126" r="7" fill="#FF5A6B" opacity=".25"/>')
    for r in range(18):
        for c in range(3):
            if rng.random() < 0.5:
                g.append(f'<rect x="{847 + c * 9}" y="{186 + r * 15}" width="4" height="6" fill="{CYAN if rng.random() < .4 else AMBER}" opacity="{rng.uniform(.4, .9):.2f}"/>')
    g.append(city(rng, GX0, GX1, GY1, [("#0B1328", 300, 380, 34, 80, 0.26, 0.95)], animate, avoid=(GX0, 560, 320)))
    g.append(f'<rect x="{GX0}" y="300" width="{GX1 - GX0}" height="{GY1 - 300}" fill="url(#haze)"/>')
    # bridge with moving cars
    g.append(f'<rect x="{GX0}" y="440" width="{GX1 - GX0}" height="5" fill="#0A1124"/>')
    for x in range(GX0, GX1, 46):
        g.append(f'<rect x="{x}" y="445" width="4" height="24" fill="#0A1124"/>')
    car_style = ""
    if animate:
        c1, s1 = cars(437, GX0, GX1, 4, rng, AMBER, 1, 16, "cr")
        c2, s2 = cars(442, GX0, GX1, 3, rng, "#FF6B7A", -1, 19, "cl")
        g.append(c1 + c2)
        car_style = s1 + s2
    else:
        for x in (210, 470, 930, 1110):
            g.append(f'<circle cx="{x}" cy="437" r="1.8" fill="{AMBER}"/><circle cx="{x - 6}" cy="437" r="1.8" fill="{AMBER}"/>')
        for x in (330, 760):
            g.append(f'<circle cx="{x}" cy="442" r="1.8" fill="#FF6B7A"/><circle cx="{x + 6}" cy="442" r="1.8" fill="#FF6B7A"/>')
    # rain (two layers, slanted)
    g.append(f'<g transform="rotate(10 640 256)">{rain(rng, -80, 1380, -40, 560, 150, "r1", (16, 34), (.12, .35))}'
             f'{rain(rng, -80, 1380, -40, 560, 70, "r2", (24, 46), (.25, .5), 1.3)}</g>')
    # droplets on glass
    for _ in range(90):
        x, y, r = rng.uniform(GX0, GX1), rng.uniform(GY0, GY1), rng.uniform(1, 3.4)
        g.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="#BFD9FF" opacity="{rng.uniform(.08, .22):.2f}"/>'
                 f'<circle cx="{f(x - r * .3)}" cy="{f(y - r * .3)}" r="{f(r * .35)}" fill="#fff" opacity=".35"/>')
    if animate:
        for i in range(5):
            x = rng.uniform(GX0 + 40, GX1 - 40)
            g.append(f'<g class="slide" style="animation-delay:-{rng.uniform(0, 12):.1f}s"><path d="M{f(x)} {GY0 + 20} v{rng.randint(40, 90)}" stroke="#BFD9FF" stroke-opacity=".18" stroke-width="2" stroke-linecap="round"/>'
                     f'<circle cx="{f(x)}" cy="{GY0 + 20}" r="3" fill="#CFE6FF" opacity=".35"/></g>')
    g.append(f'<rect x="{GX0}" y="{GY0}" width="{GX1 - GX0}" height="{GY1 - GY0}" fill="url(#glassSheen)"/>')
    # text contrast shade (left)
    g.append(f'<rect x="{GX0}" y="{GY0}" width="560" height="240" fill="url(#textShade)"/>')
    b.append(f'<g clip-path="url(#glass)">{"".join(g)}</g>')

    # ---- window frame
    fr = "#0C1426"
    b.append(f'<path fill-rule="evenodd" fill="{fr}" d="M60 30h1160v452H60z M{GX0} {GY0}h{GX1 - GX0}v{GY1 - GY0}h-{GX1 - GX0}z"/>')
    b.append(f'<rect x="{GX0}" y="{GY0}" width="{GX1 - GX0}" height="{GY1 - GY0}" fill="none" stroke="#1D2A4A" stroke-width="2"/>')
    b.append(f'<rect x="636" y="{GY0}" width="8" height="{GY1 - GY0}" fill="{fr}"/>')
    b.append('<rect x="48" y="468" width="1184" height="16" rx="3" fill="#121B33"/><rect x="48" y="468" width="1184" height="2" fill="#2A3A63" opacity=".7"/>')
    # wall below window
    b.append(f'<rect x="0" y="484" width="{W}" height="80" fill="#0A0F1E"/>')
    # room light washes
    b.append(f'<rect width="{W}" height="{H}" fill="url(#screenLight)"/>')
    b.append(f'<g class="lamp"><rect width="{W}" height="{H}" fill="url(#lampLight)"/></g>')

    # ---- text overlay
    b.append(f'<text x="118" y="128" fill="{INK}" font-family="{SANS}" font-size="62" font-weight="700" letter-spacing="12">PRAGADEESH</text>')
    b.append(f'<rect x="121" y="146" width="56" height="3" rx="1.5" fill="{AMBER}"/>')
    b.append(f'<text x="118" y="184" fill="#C7D4EE" font-family="{SANS}" font-size="21">Software Developer · Applied AI · Independent Builder</text>')
    b.append(f'<text x="118" y="216" fill="{CYAN}" font-family="{MONO}" font-size="17" opacity=".9">@Pragadeesh-asp</text>')

    # ---- desk
    b.append(f'<rect x="0" y="556" width="{W}" height="{H - 556}" fill="url(#desk)"/>')
    b.append(f'<rect x="0" y="556" width="{W}" height="2" fill="{AMBER}" opacity=".18"/>')
    b.append(f'<ellipse cx="300" cy="600" rx="330" ry="60" fill="{AMBER}" opacity=".10"/>')
    b.append(f'<ellipse cx="640" cy="585" rx="360" ry="40" fill="{BLUE}" opacity=".08"/>')

    # ---- lamp (left)
    b.append(f'<path d="M210 470 L330 560 L130 560z" fill="{AMBER}" opacity=".07"/>')
    b.append('<ellipse cx="200" cy="558" rx="42" ry="8" fill="#241D24"/>'
             '<path d="M200 554 L222 452 L292 418" stroke="#2C2430" stroke-width="7" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
             '<circle cx="222" cy="452" r="6" fill="#3A2F38"/>'
             '<path d="M270 400 L330 408 L318 446 L246 432z" fill="#3B2C2E"/>'
             f'<path d="M246 432 L318 446" stroke="{AMBER}" stroke-width="3" opacity=".9"/>')
    b.append(f'<g class="lamp"><ellipse cx="282" cy="442" rx="40" ry="14" fill="{AMBER}" opacity=".55"/><ellipse cx="282" cy="442" rx="90" ry="34" fill="{AMBER}" opacity=".12"/></g>')
    # notebook + pen under lamp
    b.append(f'<path d="M110 600 L262 584 L280 616 L124 634z" fill="#E8DCC6" opacity=".85"/><path d="M190 592 L200 625" stroke="#B9A98F" stroke-width="1.5"/>'
             f'<path d="M140 606 l90 -10 M144 614 l70 -8 M148 622 l80 -9" stroke="#9C8E7A" stroke-width="1.4" opacity=".6"/>'
             f'<path d="M268 590 L300 640" stroke="{VIOLET}" stroke-width="4" stroke-linecap="round"/>')

    # ---- monitors
    def monitor(x, y, w, h, code_rng, kind):
        s = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="#05080F"/>',
             f'<rect x="{x + 6}" y="{y + 6}" width="{w - 12}" height="{h - 12}" rx="4" fill="url(#screenA)"/>']
        if kind == "code":
            yy = y + 22
            s.append(f'<rect x="{x + 6}" y="{y + 6}" width="34" height="{h - 12}" fill="#0B1428"/>')
            for i in range(10):
                s.append(f'<rect x="{x + 16}" y="{yy + i * 12}" width="12" height="3" rx="1.5" fill="#33456B"/>')
            indent = 0
            for i in range(10):
                indent = max(0, min(3, indent + code_rng.choice([-1, 0, 0, 1])))
                cx = x + 48 + indent * 14
                for _ in range(code_rng.randint(1, 3)):
                    ww = code_rng.randint(14, 56)
                    if cx + ww > x + w - 14:
                        break
                    col = code_rng.choice([BLUE, CYAN, VIOLET, AMBER, "#7D8FB3", "#7D8FB3"])
                    s.append(f'<rect x="{cx}" y="{yy + i * 12}" width="{ww}" height="4" rx="2" fill="{col}" opacity=".85"/>')
                    cx += ww + 6
            s.append(f'<rect class="cursor" x="{x + 116}" y="{yy + 10 * 12 - 2}" width="7" height="9" fill="{CYAN}"/>')
        else:  # dashboard
            s.append(f'<rect x="{x + 18}" y="{y + 18}" width="{w - 36}" height="10" rx="5" fill="#16264A"/>')
            for i, hh in enumerate([30, 46, 38, 60, 52, 74, 66, 88]):
                s.append(f'<rect x="{x + 24 + i * 16}" y="{y + 130 - hh}" width="9" height="{hh}" rx="2" fill="{BLUE if i % 3 else VIOLET}" opacity=".85"/>')
            s.append(f'<circle cx="{x + w - 52}" cy="{y + 84}" r="26" fill="none" stroke="#1F3157" stroke-width="7"/>'
                     f'<path d="M{x + w - 52} {y + 58} a26 26 0 1 1 -24.7 34" fill="none" stroke="{CYAN}" stroke-width="7" stroke-linecap="round"/>')
        return "".join(s)

    crng = random.Random(3)
    b.append('<rect x="508" y="452" width="16" height="104" fill="#0B0F1A"/><rect x="756" y="452" width="16" height="104" fill="#0B0F1A"/>'
             '<ellipse cx="516" cy="558" rx="46" ry="7" fill="#0F1422"/><ellipse cx="764" cy="558" rx="46" ry="7" fill="#0F1422"/>')
    b.append(f'<g class="scr">{monitor(390, 300, 248, 158, crng, "code")}{monitor(644, 300, 248, 158, crng, "dash")}</g>')
    b.append(f'<rect x="842" y="306" width="22" height="20" rx="2" fill="{AMBER}" opacity=".85" transform="rotate(6 853 316)"/>')  # sticky note

    # keyboard + mouse
    b.append('<rect x="452" y="598" width="376" height="30" rx="7" fill="#161A2B"/>')
    for r in range(2):
        for c in range(22):
            b.append(f'<rect x="{462 + c * 16.5:.1f}" y="{603 + r * 11}" width="12" height="7" rx="2" fill="#20263D"/>')
    b.append(f'<ellipse cx="900" cy="614" rx="18" ry="11" fill="#1A1F33"/><path d="M900 604v8" stroke="{CYAN}" stroke-width="1.5" opacity=".7"/>')

    # ---- developer (original back-view figure)
    dev = []
    dev.append('<path d="M468 720 C478 640 532 590 598 580 L682 580 C748 590 802 640 812 720z" fill="url(#hoodie)"/>')
    dev.append('<path d="M560 586 C590 610 690 610 720 586 C700 572 580 572 560 586z" fill="#1E2340"/>')  # hood
    dev.append('<path d="M640 606 v114" stroke="#0E1222" stroke-width="2" opacity=".6"/>')
    dev.append(f'<path d="M790 640 C800 660 806 690 808 720" stroke="{BLUE}" stroke-width="3" opacity=".35" fill="none"/>')
    dev.append(f'<path d="M490 640 C480 660 474 690 472 720" stroke="{AMBER}" stroke-width="3" opacity=".3" fill="none"/>')
    dev.append('<rect x="622" y="548" width="36" height="34" rx="10" fill="#2A2232"/>')  # neck
    # hair: rounded head with anime tufts at nape and crown
    dev.append('<path d="M588 520 C584 470 606 442 640 440 C676 440 698 470 694 520 '
               'L690 548 L680 534 L674 560 L662 540 L652 566 L640 544 L628 566 L618 540 L606 560 L600 534 L590 548z" fill="#0D1121"/>')
    dev.append('<path d="M604 452 L596 432 L616 446 L622 424 L634 442 L646 420 L652 442 L668 428 L668 450z" fill="#0D1121"/>')
    dev.append(f'<path d="M676 452 C690 470 694 496 692 520" stroke="{CYAN}" stroke-width="2" opacity=".55" fill="none"/>')
    dev.append(f'<path d="M646 421 L652 442 L668 428" stroke="{CYAN}" stroke-width="1.5" opacity=".45" fill="none"/>')
    dev.append(f'<path d="M598 470 C590 488 588 504 589 520" stroke="{AMBER}" stroke-width="2" opacity=".35" fill="none"/>')
    # headphones
    dev.append('<path d="M592 506 C588 450 692 450 688 506" stroke="#1C2440" stroke-width="10" fill="none" stroke-linecap="round"/>'
               f'<path d="M598 488 C606 456 674 456 682 488" stroke="{BLUE}" stroke-width="1.6" opacity=".7" fill="none"/>'
               '<rect x="574" y="494" width="24" height="44" rx="11" fill="#1B2340"/><rect x="682" y="494" width="24" height="44" rx="11" fill="#1B2340"/>'
               f'<rect x="700" y="500" width="3" height="32" rx="1.5" fill="{BLUE}" opacity=".6"/>'
               f'<circle class="led" cx="694" cy="530" r="2.6" fill="{CYAN}"/>')
    b.append(f'<g>{"".join(dev[:5])}<g transform="translate(640 566) scale(1.22) translate(-640 -566)">{"".join(dev[5:])}</g></g>')

    # ---- mug with steam, books, plant
    b.append('<path d="M1003 572 q22 0 22 16 q0 16 -22 14" stroke="#B49A86" stroke-width="7" fill="none"/>'
             '<rect x="952" y="548" width="56" height="62" rx="9" fill="url(#mug)"/>'
             '<ellipse cx="980" cy="550" rx="28" ry="6" fill="#3A2622"/>'
             f'<path d="M962 576 h36" stroke="{BLUE}" stroke-width="3" opacity=".6"/>')
    steam = ['M970 540 c-10 -14 10 -22 0 -38 c-8 -12 6 -20 2 -30',
             'M984 538 c-10 -14 10 -22 0 -40 c-8 -12 6 -20 2 -28',
             'M996 540 c-8 -12 8 -20 0 -34']
    for i, d in enumerate(steam):
        b.append(f'<path class="steam" style="animation-delay:-{i * 1.6:.1f}s" d="{d}" stroke="#DCE6F5" stroke-opacity=".35" stroke-width="3" fill="none" stroke-linecap="round"/>')
    books = [(1054, 588, 142, 22, "#3B3270"), (1062, 566, 128, 22, "#173A6B"), (1048, 546, 136, 20, "#6B4A2E")]
    for x, y, w, h, c in books:
        b.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="{c}"/><rect x="{x + 10}" y="{y + 4}" width="{w - 20}" height="2" fill="#fff" opacity=".18"/>')
    b.append('<path d="M1118 546 l-8 -32 h40 l-8 32z" fill="#2B2F45"/>'
             '<path d="M1130 514 c-14 -10 -18 -26 -6 -34 c4 12 8 20 6 34z M1132 514 c6 -16 22 -22 30 -16 c-8 8 -18 12 -30 16z M1131 514 c-2 -20 6 -32 14 -36 c0 14 -4 26 -14 36z" fill="#3E7A6A"/>')

    # vignette + frame
    b.append(f'<rect width="{W}" height="{H}" rx="18" fill="none" stroke="#1C2847" stroke-width="2"/>')

    style = ""
    if animate:
        style = (COMMON_STYLE + rain_style("r1", 600, 1.1) + rain_style("r2", 600, 0.75) + car_style +
                 ".slide{animation:slide 12s ease-in infinite}"
                 "@keyframes slide{0%{transform:translateY(0);opacity:0}10%{opacity:1}80%{opacity:1}100%{transform:translateY(380px);opacity:0}}"
                 ".scr{animation:scr 9s ease-in-out infinite}"
                 "@keyframes scr{0%,100%{opacity:1}46%{opacity:1}47%{opacity:.9}48%{opacity:1}70%{opacity:.96}}"
                 ".cursor{animation:cursor 1.1s steps(1) infinite}@keyframes cursor{0%{opacity:1}50%,100%{opacity:0}}"
                 ".lamp{animation:lamp 8s ease-in-out infinite}@keyframes lamp{0%,100%{opacity:1}50%{opacity:.85}}"
                 ".led{animation:led 3s ease-in-out infinite}@keyframes led{0%,100%{opacity:1}50%{opacity:.3}}"
                 ".steam{animation:steam 5s ease-in-out infinite}"
                 "@keyframes steam{0%{transform:translateY(8px);opacity:0}30%{opacity:1}100%{transform:translateY(-22px);opacity:0}}")
    desc = ("Original illustration: back view of a developer wearing headphones, coding on two monitors at a desk "
            "on a rainy night. Rain runs down a large window overlooking a lit city skyline with a bridge and a radio tower. "
            "A warm desk lamp, a coffee mug, a notebook, stacked books and a small plant sit on the desk. "
            "Overlaid text: PRAGADEESH. Software Developer · Applied AI · Independent Builder. @Pragadeesh-asp.")
    return svg(W, H, "Pragadeesh: rainy night coding", desc, "".join(b), style, defs)


# ================================================================ FOOTER
def footer(animate):
    rng = random.Random(21)
    W, H = 1280, 400
    defs = f'''<linearGradient id="fsky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{NAVY}"/><stop offset=".6" stop-color="{DEEP}"/><stop offset="1" stop-color="#2A2250"/></linearGradient>
<linearGradient id="street" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0F1730"/><stop offset="1" stop-color="{NAVY}"/></linearGradient>
<radialGradient id="warm" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{AMBER}" stop-opacity=".55"/><stop offset="1" stop-color="{AMBER}" stop-opacity="0"/></radialGradient>
<clipPath id="fc"><rect width="{W}" height="{H}" rx="18"/></clipPath>'''
    b = [f'<rect width="{W}" height="{H}" fill="url(#fsky)"/>']
    b.append(city(rng, 0, W, 300, [("#172142", 170, 240, 30, 70, .10, .45), ("#101934", 150, 250, 30, 80, .2, .8)], animate))
    # the distant workspace: one building with a warm lit window and a tiny figure at monitors
    b.append('<rect x="930" y="120" width="120" height="190" fill="#0C142B"/>')
    b.append('<circle cx="990" cy="186" r="60" fill="url(#warm)"/>')
    b.append(f'<rect x="968" y="170" width="44" height="30" fill="{AMBER}" opacity=".9"/>'
             f'<rect x="973" y="180" width="14" height="10" fill="{BLUE}"/><rect x="991" y="180" width="14" height="10" fill="{BLUE}"/>'
             '<circle cx="989" cy="194" r="5" fill="#2A1E22"/><rect x="983" y="197" width="12" height="4" fill="#2A1E22"/>'
             '<rect x="988" y="170" width="2" height="30" fill="#0C142B"/>')
    for r in range(10):
        for c in range(9):
            if rng.random() < .15 and not (r in (4, 5) and 3 <= c <= 6):
                b.append(f'<rect x="{938 + c * 12}" y="{132 + r * 16}" width="5" height="6" fill="{AMBER}" opacity="{rng.uniform(.3, .7):.2f}"/>')
    b.append(city(rng, 0, W, 300, [("#0A1227", 200, 270, 40, 90, .22, .9)], animate, avoid=(900, 1080, 290)))
    # street & reflections
    b.append(f'<rect x="0" y="300" width="{W}" height="{H - 300}" fill="url(#street)"/>')
    for _ in range(26):
        x = rng.uniform(0, W)
        b.append(f'<rect x="{f(x)}" y="{rng.randint(304, 330)}" width="{rng.uniform(2, 5):.1f}" height="{rng.randint(30, 80)}" fill="{AMBER if rng.random() < .7 else CYAN}" opacity="{rng.uniform(.05, .16):.2f}"/>')
    b.append('<rect x="0" y="300" width="1280" height="2" fill="#2A3A63" opacity=".6"/>')
    car_style = ""
    if animate:
        c1, s1 = cars(296, 0, W, 3, rng, AMBER, 1, 18, "fr")
        c2, s2 = cars(296, 0, W, 2, rng, "#FF6B7A", -1, 22, "fl")
        b.append(c1 + c2)
        car_style = s1 + s2
    b.append(f'<g transform="rotate(10 640 200)">{rain(rng, -80, 1380, -60, 460, 120, "r1", (14, 30), (.12, .32))}</g>')
    # text
    b.append(f'<rect x="0" y="0" width="{W}" height="120" fill="{NAVY}" opacity=".35"/>')
    b.append(f'<text x="640" y="64" text-anchor="middle" fill="{INK}" font-family="{SANS}" font-size="22" font-weight="600" letter-spacing="6">BUILT WITH CURIOSITY · CREATED BY PRAGADEESH</text>')
    b.append(f'<rect x="616" y="80" width="48" height="2" rx="1" fill="{AMBER}"/>')
    b.append(f'<text x="640" y="374" text-anchor="middle" fill="{MUTED}" font-family="{MONO}" font-size="14" opacity=".8">github.com/Pragadeesh-asp</text>')
    body = f'<g clip-path="url(#fc)">{"".join(b)}</g><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="18" fill="none" stroke="#1C2847" stroke-width="2"/>'
    style = (COMMON_STYLE + rain_style("r1", 520, 1.2) + car_style) if animate else ""
    desc = ("A quiet city at night in the rain, its lights reflected in a wet street. In the distance, one warmly lit window "
            "shows a small figure at two glowing monitors. Text: BUILT WITH CURIOSITY · CREATED BY PRAGADEESH.")
    return svg(W, H, "Built with curiosity · Created by Pragadeesh", desc, body, style, defs)


# ================================================================ SECTION BANNERS
def banner(idx, title, kicker, theme):
    W, H = 900, 110
    ink = INK if theme == "dark" else "#1F2328"
    sub = MUTED if theme == "dark" else "#59636E"
    line = "#22304F" if theme == "dark" else "#D0D7DE"
    amber = AMBER if theme == "dark" else "#B86E14"
    blue = BLUE if theme == "dark" else "#0969DA"
    drops = "".join(f'<line x1="{790 + i * 22}" y1="{26 + (i % 2) * 14}" x2="{786 + i * 22}" y2="{48 + (i % 2) * 14}" stroke="{blue}" stroke-width="2" stroke-linecap="round" opacity="{.35 + .15 * (i % 3)}"/>' for i in range(5))
    body = (f'<text x="4" y="40" fill="{amber}" font-family="{MONO}" font-size="18" letter-spacing="3">{idx} / {esc(kicker)}</text>'
            f'<text x="4" y="88" fill="{ink}" font-family="{SANS}" font-size="44" font-weight="650" letter-spacing="-.5">{esc(title)}</text>'
            f'<rect x="4" y="104" width="892" height="1" fill="{line}"/><rect x="4" y="103" width="64" height="3" rx="1.5" fill="{blue}"/>' + drops)
    return svg(W, H, f"{idx}. {title}", f"Section heading: {title}", body)


# ================================================================ ABOUT VIGNETTE
def about_vignette():
    rng = random.Random(11)
    W, H = 420, 420
    defs = f'''<linearGradient id="vs" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0B1226"/><stop offset="1" stop-color="#2A2250"/></linearGradient>
<radialGradient id="vl" cx="80" cy="300" r="300" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="{AMBER}" stop-opacity=".4"/><stop offset="1" stop-color="{AMBER}" stop-opacity="0"/></radialGradient>
<clipPath id="vg"><rect x="40" y="30" width="350" height="230"/></clipPath><clipPath id="vc"><rect width="{W}" height="{H}" rx="18"/></clipPath>'''
    b = [f'<rect width="{W}" height="{H}" fill="{NAVY}"/>']
    g = ['<rect x="40" y="30" width="350" height="230" fill="url(#vs)"/>',
         city(rng, 40, 390, 260, [("#141D3A", 150, 200, 20, 44, .15, .6), ("#0B1328", 170, 220, 24, 50, .28, .9)], False)]
    g.append(f'<g transform="rotate(10 210 140)">{rain(rng, 0, 440, 0, 300, 70, "nr", (12, 24), (.15, .4))}</g>')
    for _ in range(30):
        x, y, r = rng.uniform(40, 390), rng.uniform(30, 260), rng.uniform(1, 3)
        g.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="#CFE6FF" opacity=".18"/>')
    b.append(f'<g clip-path="url(#vg)">{"".join(g)}</g>')
    b.append('<path fill-rule="evenodd" fill="#0C1426" d="M28 18h374v254H28z M40 30h350v230H40z"/><rect x="211" y="30" width="8" height="230" fill="#0C1426"/>')
    b.append(f'<rect x="0" y="272" width="{W}" height="148" fill="#16121C"/><rect width="{W}" height="{H}" fill="url(#vl)"/>')
    # notebook with handwriting lines
    b.append('<path d="M60 330 L230 312 L246 372 L74 392z" fill="#E8DCC6" opacity=".9"/>'
             '<path d="M92 340 l110 -12 M96 352 l96 -10 M100 364 l104 -11 M104 376 l70 -7" stroke="#7E7266" stroke-width="2" opacity=".6"/>'
             f'<path d="M236 318 L272 380" stroke="{VIOLET}" stroke-width="5" stroke-linecap="round"/>')
    # mug
    b.append('<path d="M346 318 q22 0 22 16 q0 16 -22 14" stroke="#B49A86" stroke-width="7" fill="none"/>'
             '<rect x="292" y="296" width="58" height="64" rx="9" fill="#E3C79F"/><ellipse cx="321" cy="298" rx="29" ry="6" fill="#3A2622"/>'
             f'<path d="M302 324 h38" stroke="{BLUE}" stroke-width="3" opacity=".7"/>'
             '<path d="M312 286 c-8 -12 8 -20 0 -34 M328 286 c-8 -12 8 -20 0 -32" stroke="#DCE6F5" stroke-opacity=".35" stroke-width="3" fill="none" stroke-linecap="round"/>')
    body = f'<g clip-path="url(#vc)">{"".join(b)}</g><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="18" fill="none" stroke="#1C2847" stroke-width="2"/>'
    return svg(W, H, "Rainy window vignette", "A rainy window over a night city, with a notebook and a warm mug of coffee on the sill.", body, "", defs)


# ================================================================ TOOLKIT PANEL
TOOLKIT = [
    ("Languages", AMBER, ["TypeScript", "Rust", "Kotlin", "Python", "JavaScript", "SQL"]),
    ("Web & applications", BLUE, ["Next.js", "WebView2", "Streamlit", "HTML / CSS", "Tkinter"]),
    ("Backend & databases", CYAN, ["FastAPI", "Supabase", "PostgreSQL", "MySQL", "SQLite", "REST APIs"]),
    ("AI & machine learning", VIOLET, ["scikit-learn", "TensorFlow / Keras", "spaCy", "FAISS", "sentence-transformers", "LLM APIs", "RAG"]),
    ("Developer tools", "#7EE0B5", ["Git", "GitHub", "Jupyter", "Selenium", "Linux"]),
]


def toolkit():
    W = 1280
    rows = []  # (name, col, [lines of items])
    for name, col, items in TOOLKIT:
        lines, cur, x = [], [], 40
        for it in items:
            w = int(len(it) * 13.2 + 40)
            if x + w > W - 40 and cur:
                lines.append(cur); cur, x = [], 40
            cur.append((it, w)); x += w + 12
        lines.append(cur)
        rows.append((name, col, lines))
    H = 96 + sum(48 + 56 * len(l) for _, _, l in rows) + 24
    b = [f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="18" fill="{NAVY}" stroke="#1C2847" stroke-width="2"/>',
         f'<rect x="1" y="1" width="{W - 2}" height="56" rx="18" fill="#0E1730"/><rect x="1" y="40" width="{W - 2}" height="17" fill="#0E1730"/>',
         f'<circle cx="34" cy="29" r="7" fill="#FF6B7A" opacity=".8"/><circle cx="58" cy="29" r="7" fill="{AMBER}" opacity=".8"/><circle cx="82" cy="29" r="7" fill="#7EE0B5" opacity=".8"/>',
         f'<text x="640" y="36" text-anchor="middle" fill="{MUTED}" font-family="{MONO}" font-size="18">~/pragadeesh/toolkit</text>']
    y = 96
    for name, col, lines in rows:
        b.append(f'<text x="40" y="{y + 18}" fill="{col}" font-family="{MONO}" font-size="20" letter-spacing="1">❯ {esc(name.lower())}</text>')
        y += 34
        for line in lines:
            x = 40
            for it, w in line:
                b.append(f'<rect x="{x}" y="{y}" width="{w}" height="44" rx="22" fill="#101B32" stroke="#22304F"/>'
                         f'<circle cx="{x + 20}" cy="{y + 22}" r="5" fill="{col}"/>'
                         f'<text x="{x + 32}" y="{y + 30}" fill="{INK}" font-family="{SANS}" font-size="22">{esc(it)}</text>')
                x += w + 12
            y += 56
        y += 14
    desc = "Toolkit. " + " ".join(f"{n}: {', '.join(i)}." for n, _, i in TOOLKIT)
    return svg(W, H, "Toolkit", desc, "".join(b))


# ================================================================ LEVI PROJECT CARDS
PROJECTS = [
    ("levi-os", "LEVI OS", "01", ["Personal growth", "platform."], ["Next.js", "TypeScript", "Supabase"]),
    ("levi-browser", "LEVI Browser", "02", ["Windows browser with", "isolated browsing", "profiles."], ["Rust", "WebView2"]),
    ("levi-command-center", "LEVI Command Center", "03", ["AI-powered desktop", "workspace for projects,", "AI accounts, usage", "and productivity."], ["Rust"]),
    ("levi-dock", "LEVI Dock", "04", ["Companion app", "connecting devices in", "the LEVI ecosystem."], ["Kotlin"]),
]


def window_chrome(x, y, w, h, accent, title_w=60):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="#0E1730" stroke="#2A3A63"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="26" rx="12" fill="#14213F"/><rect x="{x}" y="{y + 14}" width="{w}" height="12" fill="#14213F"/>'
            f'<circle cx="{x + 16}" cy="{y + 13}" r="4" fill="#FF6B7A" opacity=".8"/><circle cx="{x + 30}" cy="{y + 13}" r="4" fill="{AMBER}" opacity=".8"/>'
            f'<circle cx="{x + 44}" cy="{y + 13}" r="4" fill="#7EE0B5" opacity=".8"/>'
            f'<rect x="{x + 60}" y="{y + 9}" width="{title_w}" height="8" rx="4" fill="{accent}" opacity=".5"/>')


def art_os():
    s = [window_chrome(110, 80, 470, 320, CYAN)]
    s.append('<rect x="110" y="106" width="90" height="294" fill="#0B1328"/>')
    for i in range(6):
        s.append(f'<rect x="126" y="{130 + i * 34}" width="{58 - (i % 3) * 10}" height="8" rx="4" fill="{BLUE if i == 1 else "#2A3A63"}"/>')
    # progress ring
    s.append(f'<circle cx="290" cy="200" r="54" fill="none" stroke="#1F2E52" stroke-width="14"/>'
             f'<path d="M290 146 A54 54 0 1 1 239.4 219" fill="none" stroke="{CYAN}" stroke-width="14" stroke-linecap="round"/>'
             f'<text x="290" y="210" text-anchor="middle" fill="{INK}" font-family="{SANS}" font-size="28" font-weight="700">72%</text>')
    # habit grid
    for r in range(4):
        for c in range(7):
            on = (r * 7 + c) % 5 != 3
            s.append(f'<rect x="{380 + c * 26}" y="{140 + r * 26}" width="20" height="20" rx="5" fill="{VIOLET if on and (r + c) % 3 == 0 else (BLUE if on else "#1A2747")}" opacity="{.9 if on else 1}"/>')
    # bars
    for i, h in enumerate([30, 44, 40, 62, 58, 80, 96]):
        s.append(f'<rect x="{240 + i * 44}" y="{380 - h}" width="28" height="{h}" rx="6" fill="{AMBER if i == 6 else BLUE}" opacity="{.95 if i == 6 else .6}"/>')
    # sprout
    s.append('<path d="M612 400 l-12 -60 h64 l-12 60z" fill="#2B2F45"/>'
             '<path d="M632 340 C632 300 640 270 652 250" stroke="#4FAF8C" stroke-width="5" fill="none" stroke-linecap="round"/>'
             '<path d="M640 296 C610 290 600 266 606 254 C628 256 642 272 640 296z M650 262 C660 236 686 228 700 236 C692 256 672 266 650 262z" fill="#4FAF8C"/>')
    s.append(f'<path d="M620 120 l4 10 l10 4 l-10 4 l-4 10 l-4 -10 l-10 -4 l10 -4z" fill="{AMBER}" opacity=".9"/>')
    return "".join(s)


def art_browser():
    s = []
    cols = [(BLUE, "A"), (VIOLET, "B"), (AMBER, "C")]
    for i, (c, letter) in enumerate(cols):
        x, y = 90 + i * 120, 70 + i * 70
        s.append(window_chrome(x, y, 380, 250, c, 90))
        s.append(f'<rect x="{x + 16}" y="{y + 40}" width="{348}" height="22" rx="11" fill="#0A1226" stroke="#22304F"/>'
                 f'<circle cx="{x + 30}" cy="{y + 51}" r="5" fill="{c}"/>'
                 f'<rect x="{x + 44}" y="{y + 47}" width="150" height="8" rx="4" fill="#2A3A63"/>')
        s.append(f'<circle cx="{x + 344}" cy="{y + 13}" r="12" fill="{c}"/><text x="{x + 344}" y="{y + 18}" text-anchor="middle" fill="{NAVY}" font-family="{SANS}" font-size="14" font-weight="700">{letter}</text>')
        for r in range(4):
            s.append(f'<rect x="{x + 16}" y="{y + 80 + r * 26}" width="{[300, 240, 280, 180][r]}" height="10" rx="5" fill="#1F2E52"/>')
        s.append(f'<rect x="{x - 6}" y="{y - 6}" width="392" height="262" rx="16" fill="none" stroke="{c}" stroke-opacity=".45" stroke-dasharray="6 8"/>')
    # shield
    s.append(f'<path d="M600 92 l40 14 v34 c0 26 -18 44 -40 52 c-22 -8 -40 -26 -40 -52 v-34z" fill="#0E1730" stroke="{CYAN}" stroke-width="3"/>'
             f'<path d="M584 140 l12 12 l22 -24" stroke="{CYAN}" stroke-width="4" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
    return "".join(s)


def art_command():
    s = [window_chrome(70, 60, 580, 360, BLUE, 120)]
    # accounts list
    s.append(f'<rect x="88" y="100" width="170" height="300" rx="10" fill="#0B1328"/>'
             f'<text x="102" y="126" fill="{MUTED}" font-family="{MONO}" font-size="13">AI ACCOUNTS</text>')
    for i, (c, u) in enumerate([(CYAN, .8), (VIOLET, .55), (AMBER, .35), (BLUE, .65), ("#7EE0B5", .2)]):
        y = 146 + i * 50
        s.append(f'<circle cx="108" cy="{y}" r="8" fill="{c}"/><rect x="124" y="{y - 8}" width="90" height="7" rx="3.5" fill="#2A3A63"/>'
                 f'<rect x="124" y="{y + 6}" width="118" height="6" rx="3" fill="#1A2747"/><rect x="124" y="{y + 6}" width="{118 * u:.0f}" height="6" rx="3" fill="{c}"/>')
    # usage gauge
    s.append(f'<rect x="272" y="100" width="180" height="150" rx="10" fill="#0B1328"/>'
             f'<text x="286" y="126" fill="{MUTED}" font-family="{MONO}" font-size="13">USAGE</text>'
             f'<path d="M302 220 A60 60 0 0 1 422 220" fill="none" stroke="#1F2E52" stroke-width="12" stroke-linecap="round"/>'
             f'<path d="M302 220 A60 60 0 0 1 398 172" fill="none" stroke="{CYAN}" stroke-width="12" stroke-linecap="round"/>'
             f'<text x="362" y="222" text-anchor="middle" fill="{INK}" font-family="{SANS}" font-size="24" font-weight="700">68%</text>')
    # sparkline
    s.append(f'<rect x="272" y="262" width="180" height="138" rx="10" fill="#0B1328"/>'
             f'<text x="286" y="288" fill="{MUTED}" font-family="{MONO}" font-size="13">FOCUS</text>'
             f'<path d="M288 370 L314 352 L338 360 L362 330 L388 338 L412 306 L436 314" stroke="{AMBER}" stroke-width="3" fill="none" stroke-linejoin="round"/>')
    # kanban
    s.append(f'<rect x="466" y="100" width="166" height="300" rx="10" fill="#0B1328"/>'
             f'<text x="480" y="126" fill="{MUTED}" font-family="{MONO}" font-size="13">PROJECTS</text>')
    for c in range(2):
        for r in range(4 - c):
            s.append(f'<rect x="{480 + c * 74}" y="{140 + r * 62}" width="64" height="52" rx="8" fill="#14213F" stroke="{[BLUE, VIOLET][c]}" stroke-opacity=".5"/>'
                     f'<rect x="{488 + c * 74}" y="{150 + r * 62}" width="40" height="6" rx="3" fill="{[BLUE, VIOLET][c]}" opacity=".8"/>'
                     f'<rect x="{488 + c * 74}" y="{162 + r * 62}" width="30" height="5" rx="2.5" fill="#2A3A63"/>')
    return "".join(s)


def art_dock(animate):
    s = []
    cx, cy = 360, 250
    nodes = [(150, 130, "phone"), (360, 82, "laptop"), (570, 130, "tablet"), (360, 410, "watch")]
    paths = []
    for i, (x, y, _) in enumerate(nodes):
        mx, my = (x + cx) / 2 + (40 if x < cx else -40 if x > cx else 60), (y + cy) / 2
        d = f"M{cx} {cy} Q{f(mx)} {f(my)} {x} {y}"
        paths.append(d)
        s.append(f'<path d="{d}" stroke="#4A5F8F" stroke-width="3" fill="none" stroke-dasharray="5 7"/>')
        if animate:
            s.append(f'<path class="pulse" style="animation-delay:-{i * .9:.1f}s" d="{d}" stroke="{CYAN}" stroke-width="3.5" fill="none" stroke-linecap="round" pathLength="100" stroke-dasharray="6 94"/>')
        else:
            s.append(f'<path d="{d}" stroke="{CYAN}" stroke-width="3.5" fill="none" stroke-linecap="round" pathLength="100" stroke-dasharray="6 94" stroke-dashoffset="-40"/>')
    # dock hub
    s.append(f'<circle cx="{cx}" cy="{cy}" r="92" fill="{BLUE}" opacity=".08"/><circle cx="{cx}" cy="{cy}" r="66" fill="#0E1730" stroke="{BLUE}" stroke-width="3"/>'
             f'<circle cx="{cx}" cy="{cy}" r="48" fill="none" stroke="{CYAN}" stroke-opacity=".4" stroke-dasharray="3 6"/>'
             f'<text x="{cx}" y="{cy + 10}" text-anchor="middle" fill="{INK}" font-family="{SANS}" font-size="30" font-weight="800" letter-spacing="2">L</text>')
    # devices
    s.append(f'<rect x="124" y="84" width="52" height="92" rx="10" fill="#14213F" stroke="{VIOLET}" stroke-width="2.5"/><rect x="132" y="96" width="36" height="62" rx="4" fill="#0B1328"/><rect x="142" y="164" width="16" height="4" rx="2" fill="{VIOLET}"/>')
    s.append(f'<rect x="308" y="44" width="104" height="66" rx="6" fill="#14213F" stroke="{BLUE}" stroke-width="2.5"/><rect x="316" y="52" width="88" height="50" rx="3" fill="#0B1328"/><path d="M296 110 h128 l-8 10 h-112z" fill="#22304F"/>')
    s.append(f'<rect x="530" y="92" width="80" height="100" rx="10" fill="#14213F" stroke="{AMBER}" stroke-width="2.5"/><rect x="538" y="102" width="64" height="78" rx="4" fill="#0B1328"/>')
    s.append(f'<rect x="338" y="384" width="44" height="52" rx="12" fill="#14213F" stroke="#7EE0B5" stroke-width="2.5"/><rect x="350" y="372" width="20" height="12" rx="3" fill="#22304F"/><rect x="350" y="436" width="20" height="12" rx="3" fill="#22304F"/>'
             f'<circle cx="360" cy="410" r="10" fill="none" stroke="#7EE0B5" stroke-width="2"/>')
    return "".join(s)


def project_card(slug, name, num, lines, stack, animate=True):
    W, H = 1280, 500
    rng = random.Random(sum(map(ord, slug)))
    IW = 720
    defs = (f'<linearGradient id="pbg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{DEEP}"/><stop offset="1" stop-color="#1B1840"/></linearGradient>'
            f'<radialGradient id="pglow" cx=".45" cy=".5" r=".6"><stop offset="0" stop-color="{BLUE}" stop-opacity=".18"/><stop offset="1" stop-color="{BLUE}" stop-opacity="0"/></radialGradient>'
            f'<clipPath id="pc"><rect x="20" y="20" width="{IW}" height="{H - 40}" rx="16"/></clipPath>')
    art = {"levi-os": art_os, "levi-browser": art_browser, "levi-command-center": art_command}.get(slug)
    art_svg = art() if art else art_dock(animate)
    # illustration panel: night bg, faint static rain texture, art
    texture = "".join(f'<line x1="{f(x)}" y1="{f(y)}" x2="{f(x - 3)}" y2="{f(y + 18)}" stroke="#CFE6FF" stroke-opacity=".07" stroke-width="1"/>'
                      for x, y in ((rng.uniform(20, IW + 20), rng.uniform(20, H - 20)) for _ in range(70)))
    b = [f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="22" fill="{NAVY}" stroke="#1C2847" stroke-width="2"/>',
         f'<g clip-path="url(#pc)"><rect x="20" y="20" width="{IW}" height="{H - 40}" fill="url(#pbg)"/><rect x="20" y="20" width="{IW}" height="{H - 40}" fill="url(#pglow)"/>{texture}'
         f'<g transform="translate(20 20)">{art_svg}</g></g>',
         f'<rect x="20" y="20" width="{IW}" height="{H - 40}" rx="16" fill="none" stroke="#22304F"/>']
    tx = IW + 64
    col_w = W - tx - 56
    tsize = min(54, int(col_w / (0.6 * len(name))))
    b.append(f'<text x="{tx}" y="92" fill="{AMBER}" font-family="{MONO}" font-size="22" letter-spacing="4">LEVI · {num}</text>')
    b.append(f'<text x="{tx}" y="{100 + tsize}" fill="{INK}" font-family="{SANS}" font-size="{tsize}" font-weight="700" letter-spacing="-.5">{esc(name)}</text>')
    y = 100 + tsize + 48
    for i, l in enumerate(lines):
        b.append(f'<text x="{tx}" y="{y + i * 34}" fill="#B8C6E0" font-family="{SANS}" font-size="27">{esc(l)}</text>')
    x, y = tx, y + (len(lines) - 1) * 34 + 26
    for st in stack:
        w = int(len(st) * 12 + 38)
        if x + w > tx + col_w:
            x, y = tx, y + 52
        b.append(f'<rect x="{x}" y="{y}" width="{w}" height="42" rx="21" fill="#101B32" stroke="#2A3A63"/>'
                 f'<text x="{x + w / 2}" y="{y + 28}" text-anchor="middle" fill="{INK}" font-family="{SANS}" font-size="20" font-weight="500">{esc(st)}</text>')
        x += w + 10
    sy = y + 64
    assert sy + 48 <= H - 20, (name, sy)
    b.append(f'<rect x="{tx}" y="{sy}" width="290" height="46" rx="23" fill="#1A1626" stroke="{AMBER}" stroke-opacity=".55"/>'
             f'<rect x="{tx + 22}" y="{sy + 21}" width="18" height="14" rx="3" fill="{AMBER}"/><path d="M{tx + 25} {sy + 21} v-5 a6 6 0 0 1 12 0 v5" stroke="{AMBER}" stroke-width="2.5" fill="none"/>'
             f'<text x="{tx + 52}" y="{sy + 31}" fill="{AMBER}" font-family="{SANS}" font-size="21" font-weight="600">Private · Coming Soon</text>')
    # universe constellation (top-right)
    pts = [(1166, 400), (1198, 424), (1174, 452), (1214, 466)]
    me = int(num) - 1
    b.append('<path d="M1166 400 L1198 424 L1174 452 L1214 466" stroke="#2A3A63" stroke-width="1.5" fill="none"/>')
    for i, (px, py) in enumerate(pts):
        b.append(f'<circle cx="{px}" cy="{py}" r="{7 if i == me else 4}" fill="{CYAN if i == me else "#3A4B73"}"/>')
    style = ""
    if slug == "levi-dock" and animate:
        style = (".pulse{animation:pulse 3.6s linear infinite}"
                 "@keyframes pulse{from{stroke-dashoffset:100}to{stroke-dashoffset:0}}")
    desc = f"{name}: {' '.join(lines)} Stack: {', '.join(stack)}. Status: Private · Coming Soon."
    return svg(W, H, name, desc, "".join(b), style, defs)


def social_preview():
    """1280x640 crop-composition derived from the static hero."""
    s = hero(False)
    return s.replace('width="1280" height="720" viewBox="0 0 1280 720"', 'width="1280" height="640" viewBox="0 40 1280 640"', 1)


# ================================================================ write all
if __name__ == "__main__":
    write("hero.svg", hero(True))
    write("hero-static.svg", hero(False))
    write("footer.svg", footer(True))
    write("footer-static.svg", footer(False))
    write("about-vignette.svg", about_vignette())
    write("toolkit.svg", toolkit())
    for idx, title, kicker, key in [("01", "About", "the developer", "about"), ("02", "Toolkit", "on the desk", "toolkit"),
                                    ("03", "The LEVI Universe", "projects", "universe"), ("04", "Night Log", "github activity", "nightlog"),
                                    ("05", "Say Hello", "contact", "contact")]:
        for th in ("dark", "light"):
            write(f"section-{key}-{th}.svg", banner(idx, title, kicker, th))
    for slug, name, num, lines, stack in PROJECTS:
        write(f"levi-{slug[5:]}.svg", project_card(slug, name, num, lines, stack, True))
        if slug == "levi-dock":
            write("levi-dock-static.svg", project_card(slug, name, num, lines, stack, False))
    write("social-preview.svg", social_preview())  # rendered to social-preview.jpg, then removed
