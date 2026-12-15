#!/usr/bin/env python3
"""Telemetry cards for the Pragadeesh-asp profile README (Python standard library only).

  python3 scripts/telemetry.py fetch  <user> data/telemetry.json   # needs GITHUB_TOKEN (GitHub Actions provides it)
  python3 scripts/telemetry.py render data/telemetry.json assets      # writes telemetry-*.svg (+ -static twins)

Only public data is used: the public contribution calendar and public, non-fork repositories.
"""
import datetime as dt
import json
import math
import os
import sys
import urllib.request
from xml.sax.saxutils import escape as esc

BG, PANEL, LINE = "#050607", "#0A0D0F", "#1D2A27"
INK, MUTED, DIM = "#E8E6E1", "#8A938F", "#4A5450"
TEAL, RED, VIOLET, AMBER, MINT = "#2EE6A8", "#FF4D5E", "#8B7CF6", "#FFB86B", "#7CF5D0"
SANS = "Inter, system-ui, -apple-system, 'Segoe UI', 'Helvetica Neue', Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'Cascadia Code', Menlo, Consolas, 'DejaVu Sans Mono', monospace"
LANG_COLS = [TEAL, VIOLET, AMBER, RED, MINT, "#5E6A66"]
REDUCED = "@media (prefers-reduced-motion: reduce){*{animation:none!important}}"
DEFS = (f'<pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#fff" opacity=".035"/></pattern>'
        f'<pattern id="dots" width="24" height="24" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="1" fill="{TEAL}" opacity=".10"/></pattern>')


# ---------------------------------------------------------------- fetch (GitHub Actions)
QUERY = """query($login:String!){user(login:$login){followers{totalCount}
 repositories(ownerAffiliations:OWNER,privacy:PUBLIC,isFork:false,first:100){totalCount
  nodes{stargazerCount languages(first:12){edges{size node{name}}}}}
 contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}"""


def fetch(user, out):
    req = urllib.request.Request("https://api.github.com/graphql",
                                 data=json.dumps({"query": QUERY, "variables": {"login": user}}).encode(),
                                 headers={"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}", "Content-Type": "application/json"})
    u = json.load(urllib.request.urlopen(req, timeout=30))["data"]["user"]
    repos = u["repositories"]
    sizes = {}
    for r in repos["nodes"]:
        for e in r["languages"]["edges"]:
            sizes[e["node"]["name"]] = sizes.get(e["node"]["name"], 0) + e["size"]
    tot = sum(sizes.values()) or 1
    langs = sorted(([k, round(100 * v / tot)] for k, v in sizes.items()), key=lambda x: -x[1])
    cal = u["contributionsCollection"]["contributionCalendar"]
    data = {"user": user, "generated": dt.date.today().isoformat(), "days_are_levels": False,
            "total": cal["totalContributions"], "stars": sum(r["stargazerCount"] for r in repos["nodes"]),
            "repos": repos["totalCount"], "followers": u["followers"]["totalCount"],
            "languages": langs[:5] + ([["Other", 100 - sum(p for _, p in langs[:5])]] if len(langs) > 5 else []),
            "days": {d["date"]: d["contributionCount"] for w in cal["weeks"] for d in w["contributionDays"]}}
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    json.dump(data, open(out, "w"), indent=1)


# ---------------------------------------------------------------- analysis
def analyse(data):
    days = {dt.date.fromisoformat(k): v for k, v in data["days"].items()}
    order = sorted(days)
    today = order[-1]
    best, run, best_span, start = 0, 0, None, None
    for d in order:
        if days[d] > 0:
            run = run + 1 if run and days.get(d - dt.timedelta(1), 0) > 0 else 1
            start = d if run == 1 else start
            if run >= best:
                best, best_span = run, (start, d)
        else:
            run = 0
    cur, d = 0, today if days[today] > 0 else today - dt.timedelta(1)
    end = d
    while days.get(d, 0) > 0:
        cur, d = cur + 1, d - dt.timedelta(1)
    cur_span = (d + dt.timedelta(1), end) if cur else None
    weeks = []
    for i in range(0, len(order), 7):
        weeks.append((order[i], sum(days[x] for x in order[i:i + 7])))
    return {"first": order[0], "today": today, "active": sum(1 for v in days.values() if v > 0),
            "current": cur, "cur_span": cur_span, "longest": best, "best_span": best_span, "weeks": weeks[-52:]}


def fmt(d, year=False):
    return f"{d.day} {d:%b}" + (f" {d.year}" if year else "")


def span(s):
    if not s:
        return "no active streak"
    a, b = s
    return fmt(a, a.year != b.year) + " – " + fmt(b, True) if a != b else fmt(a, True)


# ---------------------------------------------------------------- drawing helpers
def svg(w, h, title, desc, body, style):
    st = f"<style>{style}{REDUCED}</style>" if style else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="t d">'
            f'<title id="t">{esc(title)}</title><desc id="d">{esc(desc)}</desc>{st}<defs>{DEFS}</defs>{body}</svg>\n')


def frame(W, H, label, right):
    return (f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="14" fill="{BG}" stroke="{LINE}" stroke-width="2"/>'
            f'<rect width="{W}" height="{H}" rx="14" fill="url(#dots)"/>'
            f'<rect x="1" y="1" width="{W - 2}" height="44" rx="14" fill="#0C1012"/><rect x="1" y="30" width="{W - 2}" height="15" fill="#0C1012"/>'
            f'<rect x="1" y="44" width="{W - 2}" height="1" fill="{LINE}"/>'
            f'<circle cx="26" cy="23" r="6" fill="{RED}" opacity=".85"/><circle cx="46" cy="23" r="6" fill="{AMBER}" opacity=".85"/><circle cx="66" cy="23" r="6" fill="{TEAL}" opacity=".85"/>'
            f'<text x="{W / 2}" y="28" text-anchor="middle" fill="{MUTED}" font-family="{MONO}" font-size="15">{esc(label)}</text>'
            f'<text x="{W - 24}" y="28" text-anchor="end" fill="{TEAL}" font-family="{MONO}" font-size="14" letter-spacing="2">{esc(right)}</text>')


def flame(cx, cy, s=1.0, cls=""):
    c = f' class="{cls}"' if cls else ""
    return (f'<g transform="translate({cx} {cy}) scale({s})"><g{c}><path d="M0 -20 C9 -9 14 -2 14 7 C14 16 7 22 0 22 C-7 22 -14 16 -14 7 C-14 -1 -8 -6 -5 -12 '
            f'C-3 -5 -1 -3 2 -2 C3 -9 1 -15 0 -20Z" fill="{AMBER}"/><path d="M0 4 C5 9 6 12 6 15 C6 19 3 22 0 22 C-3 22 -6 19 -6 15 C-6 11 -2 8 0 4Z" fill="{RED}"/></g></g>')


# ---------------------------------------------------------------- card 1: streaks
def streak_card(data, a, animate):
    W, H = 1280, 440
    sync = a["today"].strftime("%d %b %Y").upper()
    b = [frame(W, H, "pragadeesh@levi: ~/telemetry --streaks", f"SYNC {sync}")]
    a_ = (lambda c, d=0: f' class="{c}"' + (f' style="animation-delay:{d}s"' if d else "")) if animate else (lambda c, d=0: "")
    for x in (427, 853):
        b.append(f'<rect x="{x}" y="96" width="1" height="200" fill="{LINE}"/>')
    # left: total
    b.append(f'<g{a_("rise", .1)}><text x="213" y="118" text-anchor="middle" fill="{TEAL}" font-family="{MONO}" font-size="15" letter-spacing="3">TOTAL CONTRIBUTIONS</text>'
             f'<text x="213" y="210" text-anchor="middle" fill="{INK}" font-family="{SANS}" font-size="80" font-weight="800">{data["total"]}</text>'
             f'<text x="213" y="256" text-anchor="middle" fill="{MUTED}" font-family="{MONO}" font-size="16">{fmt(a["first"], True)} – present</text></g>')
    # centre: current streak ring
    cx, cy, r = 640, 182, 72
    b.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{LINE}" stroke-width="10"/>')
    b.append(f'<circle{a_("draw", .2)} cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{TEAL}" stroke-width="10" pathLength="1" '
             f'stroke-dasharray="1 0" transform="rotate(-90 {cx} {cy})" stroke-linecap="round"/>')
    b.append(f'<g{a_("spin")} style="transform-origin:{cx}px {cy}px"><circle cx="{cx}" cy="{cy}" r="{r + 16}" fill="none" stroke="{TEAL}" stroke-opacity=".35" stroke-width="2" stroke-dasharray="3 9"/></g>')
    b.append(f'<circle cx="{cx}" cy="{cy - r}" r="20" fill="{BG}"/>{flame(cx, cy - r - 2, .85, "flick" if animate else "")}')
    b.append(f'<text x="{cx}" y="{cy + 22}" text-anchor="middle" fill="{INK}" font-family="{SANS}" font-size="62" font-weight="800">{a["current"]}</text>')
    b.append(f'<text x="{cx}" y="{cy + 112}" text-anchor="middle" fill="{TEAL}" font-family="{MONO}" font-size="15" letter-spacing="3">CURRENT STREAK</text>'
             f'<text x="{cx}" y="{cy + 138}" text-anchor="middle" fill="{MUTED}" font-family="{MONO}" font-size="16">{span(a["cur_span"])}</text>')
    # right: longest
    b.append(f'<g{a_("rise", .3)}><text x="1067" y="118" text-anchor="middle" fill="{TEAL}" font-family="{MONO}" font-size="15" letter-spacing="3">LONGEST STREAK</text>'
             f'<text x="1067" y="210" text-anchor="middle" fill="{INK}" font-family="{SANS}" font-size="80" font-weight="800">{a["longest"]}<tspan font-size="26" fill="{MUTED}" font-weight="600"> days</tspan></text>'
             f'<text x="1067" y="256" text-anchor="middle" fill="{MUTED}" font-family="{MONO}" font-size="16">{span(a["best_span"])}</text></g>')
    # stat strip
    stats = [("★", f'{data["stars"]}', "STARS"), ("◆", f'{data["repos"]}', "PUBLIC REPOS"), ("▲", f'{a["active"]}', "ACTIVE DAYS"), ("●", f'{data["followers"]}', "FOLLOWER" if data["followers"] == 1 else "FOLLOWERS")]
    cw = (W - 80 - 3 * 16) / 4
    for i, (ic, v, lab) in enumerate(stats):
        x = 40 + i * (cw + 16)
        b.append(f'<g{a_("rise", .45 + .1 * i)}><rect x="{x}" y="358" width="{cw}" height="56" fill="{PANEL}" stroke="{LINE}"/>'
                 f'<rect x="{x}" y="358" width="3" height="56" fill="{LANG_COLS[i]}"/>'
                 f'<text x="{x + 24}" y="393" font-family="{MONO}" font-size="17"><tspan fill="{LANG_COLS[i]}">{ic}</tspan>'
                 f'<tspan fill="{INK}" font-weight="700"> {v}</tspan><tspan fill="{MUTED}">  {lab}</tspan></text></g>')
    b.append(f'<rect width="{W}" height="{H}" rx="14" fill="url(#scan)"/>')
    style = ""
    if animate:
        style = (".draw{animation:draw 1.8s cubic-bezier(.3,.8,.3,1) both}@keyframes draw{from{stroke-dasharray:0 1}to{stroke-dasharray:1 0}}"
                 ".spin{animation:spin 14s linear infinite}@keyframes spin{to{transform:rotate(360deg)}}"
                 ".flick{transform-box:fill-box;transform-origin:50% 100%;animation:flick 1.3s ease-in-out infinite alternate}"
                 "@keyframes flick{0%{transform:scale(1,1)}50%{transform:scale(.92,1.08)}100%{transform:scale(1.05,.95)}}"
                 ".rise{animation:rise .8s ease-out both}@keyframes rise{from{opacity:.35;transform:translateY(10px)}to{opacity:1;transform:none}}")
    desc = (f"GitHub telemetry for {data['user']}: {data['total']} contributions since {fmt(a['first'], True)}. "
            f"Current streak {a['current']} days ({span(a['cur_span'])}). Longest streak {a['longest']} days ({span(a['best_span'])}). "
            f"{data['stars']} stars, {data['repos']} public repositories, {a['active']} active days, {data['followers']} followers.")
    return svg(W, H, "Streaks and stats", desc, "".join(b), style)


# ---------------------------------------------------------------- card 2: activity + languages
def signal_card(data, a, animate):
    W, H = 1280, 440
    b = [frame(W, H, "pragadeesh@levi: ~/telemetry --signal", "52 WEEKS")]
    gx, gy, gw, gh = 76, 120, 700, 230
    b.append(f'<text x="44" y="92" fill="{TEAL}" font-family="{MONO}" font-size="15" letter-spacing="3">ACTIVITY // CONTRIBUTIONS PER WEEK</text>')
    for i in range(5):
        y = gy + gh * i / 4
        b.append(f'<rect x="{gx}" y="{y:.1f}" width="{gw}" height="1" fill="{LINE}" opacity="{1 if i == 4 else .6}"/>')
    weeks = a["weeks"]
    top = max(v for _, v in weeks) or 1
    n = len(weeks)
    pts = [(gx + gw * i / (n - 1), gy + gh - gh * v / top) for i, (_, v) in enumerate(weeks)]
    line = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    b.append('<linearGradient id="area" x1="0" y1="0" x2="0" y2="1">'
             f'<stop offset="0" stop-color="{TEAL}" stop-opacity=".35"/><stop offset="1" stop-color="{TEAL}" stop-opacity="0"/></linearGradient>')
    cls = (lambda c: f' class="{c}"') if animate else (lambda c: "")
    b.append(f'<path{cls("fade")} d="{line} L{gx + gw} {gy + gh} L{gx} {gy + gh}Z" fill="url(#area)"/>')
    b.append(f'<path{cls("line")} d="{line}" fill="none" stroke="{TEAL}" stroke-width="3" stroke-linejoin="round" pathLength="1" stroke-dasharray="1 0"/>')
    pk = max(range(n), key=lambda i: weeks[i][1])
    px, py = pts[pk]
    b.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="6" fill="{BG}" stroke="{AMBER}" stroke-width="3"/>'
             f'<text x="{min(px, gx + gw - 4):.1f}" y="{py - 16:.1f}" text-anchor="end" fill="{AMBER}" font-family="{MONO}" font-size="14">PEAK · wk of {fmt(weeks[pk][0])}</text>')
    seen = set()
    for i, (d, _) in enumerate(weeks):
        if d.day <= 7 and d.month not in seen and i % 1 == 0:
            seen.add(d.month)
            b.append(f'<text x="{gx + gw * i / (n - 1):.1f}" y="{gy + gh + 26}" text-anchor="middle" fill="{DIM}" font-family="{MONO}" font-size="13">{d:%b}</text>')
    if animate:
        b.append(f'<g class="sweep"><rect x="{gx}" y="{gy - 8}" width="2" height="{gh + 8}" fill="{TEAL}" opacity=".7"/>'
                 f'<rect x="{gx - 40}" y="{gy - 8}" width="40" height="{gh + 8}" fill="{TEAL}" opacity=".06"/></g>')
    # languages donut
    b.append(f'<rect x="822" y="68" width="1" height="340" fill="{LINE}"/>')
    b.append(f'<text x="856" y="92" fill="{TEAL}" font-family="{MONO}" font-size="15" letter-spacing="3">LANGUAGES // PUBLIC CODE</text>')
    cx, cy, r = 950, 250, 82
    b.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{LINE}" stroke-width="24"/>')
    acc = 0.0
    langs = data["languages"]
    for i, (name, pct) in enumerate(langs):
        f = pct / 100
        gap = .006
        d = f' class="seg" style="animation-delay:{.25 + .18 * i:.2f}s"' if animate else ""
        b.append(f'<circle{d} cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{LANG_COLS[i % 6]}" stroke-width="24" pathLength="1" '
                 f'stroke-dasharray="{max(f - gap, .001):.4f} {1 - max(f - gap, .001):.4f}" stroke-dashoffset="{-acc:.4f}" transform="rotate(-90 {cx} {cy})"/>')
        acc += f
    b.append(f'<text x="{cx}" y="{cy - 4}" text-anchor="middle" fill="{INK}" font-family="{SANS}" font-size="30" font-weight="800">{langs[0][1]}%</text>'
             f'<text x="{cx}" y="{cy + 20}" text-anchor="middle" fill="{MUTED}" font-family="{MONO}" font-size="13">{esc(langs[0][0])}</text>')
    if animate:
        b.append(f'<g class="spin" style="transform-origin:{cx}px {cy}px"><circle cx="{cx}" cy="{cy}" r="{r + 22}" fill="none" stroke="{TEAL}" stroke-opacity=".3" stroke-width="2" stroke-dasharray="2 10"/></g>')
    for i, (name, pct) in enumerate(langs):
        y = 150 + i * 42
        c = LANG_COLS[i % 6]
        bar = f' class="grow" style="animation-delay:{.3 + .12 * i:.2f}s"' if animate else ""
        b.append(f'<rect x="1066" y="{y - 12}" width="10" height="10" fill="{c}"/>'
                 f'<text x="1084" y="{y - 2}" fill="{INK}" font-family="{MONO}" font-size="15">{esc(name)}</text>'
                 f'<text x="1238" y="{y - 2}" text-anchor="end" fill="{MUTED}" font-family="{MONO}" font-size="15">{pct}%</text>'
                 f'<rect x="1066" y="{y + 7}" width="172" height="3" fill="{LINE}"/>'
                 f'<rect{bar} x="1066" y="{y + 7}" width="{172 * pct / 100:.1f}" height="3" fill="{c}"/>')
    b.append(f'<text x="44" y="{H - 22}" fill="{DIM}" font-family="{MONO}" font-size="13">[ src // github public contributions · public non-fork repos · refreshed daily ]</text>')
    b.append(f'<rect width="{W}" height="{H}" rx="14" fill="url(#scan)"/>')
    style = ""
    if animate:
        style = (".line{animation:draw 2.4s ease-out both}@keyframes draw{from{stroke-dasharray:0 1}to{stroke-dasharray:1 0}}"
                 ".fade{animation:fade 2.4s ease-out both}@keyframes fade{from{opacity:0}to{opacity:1}}"
                 f".sweep{{animation:sweep 6s linear 2.4s infinite both}}@keyframes sweep{{from{{transform:translateX(0)}}to{{transform:translateX({gw}px)}}}}"
                 ".seg{animation:seg .9s ease-out both}@keyframes seg{from{opacity:0;stroke-width:0}to{opacity:1;stroke-width:24}}"
                 ".grow{transform-box:fill-box;animation:grow 1s ease-out both}@keyframes grow{from{transform:scaleX(0)}to{transform:scaleX(1)}}"
                 ".spin{animation:spin 18s linear infinite}@keyframes spin{to{transform:rotate(-360deg)}}")
    desc = (f"Contribution activity per week over the last year, peaking in the week of {fmt(weeks[pk][0], True)}. Languages across public code: "
            + ", ".join(f"{n} {p}%" for n, p in langs) + ".")
    return svg(W, H, "Activity and languages", desc, "".join(b), style)


def render(src, out):
    data = json.load(open(src))
    a = analyse(data)
    os.makedirs(out, exist_ok=True)
    for name, fn in (("telemetry-streaks", streak_card), ("telemetry-signal", signal_card)):
        open(os.path.join(out, f"{name}.svg"), "w").write(fn(data, a, True))
        open(os.path.join(out, f"{name}-static.svg"), "w").write(fn(data, a, False))
    return a


if __name__ == "__main__":
    if sys.argv[1] == "fetch":
        fetch(sys.argv[2], sys.argv[3])
    else:
        print(render(sys.argv[2], sys.argv[3]))
