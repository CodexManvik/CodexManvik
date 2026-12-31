"""Draws the README art in assets/ from public GitHub data. Standard library only.

Usage: GITHUB_TOKEN=... python scripts/build.py
"""
import datetime as dt
import json
import os
import random
import textwrap
import urllib.request
from html import escape
from pathlib import Path

LOGIN = "CodexManvik"
REFRESH_COMMIT = "Refresh README art"
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"

# file name, repo, description
CARDS = [
    ("intelliops", "intelliops", "Groups alert storms into incidents, proposes a fix and waits for a person to approve it."),
    ("watermarking", "Deep-Learning-Based-Watermarking", "Hides 256 bits inside an image, invisibly. They survive JPEG and noise."),
    ("aethel", "Aethel", "A desktop AI agent that runs 100% on your machine and learns skills from its own work."),
    ("agentic-rag", "Agentic-Rag-for-Distributed-Content", "Multi-agent RAG that says \"not enough evidence\" instead of making things up."),
]

GREEN, INK, MUTED, PANEL, LINE = "#3fdc5a", "#f0f6fc", "#9aa5b1", "#151b23", "#2a323d"
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"

# shorter names for the monitor, so the commit message gets the room
SHORT = {"CodexManvik.github.io": "site", "discord-plugins": "plugins"}

# 5x7 bitmap font, one hex pair per row
FONT = {k: [int(v[i:i + 2], 16) for i in range(0, 14, 2)] for k, v in {
    "A": "0e11111f111111", "B": "1e11111e11111e", "C": "0e11101010110e", "D": "1e11111111111e",
    "E": "1f10101e10101f", "F": "1f10101e101010", "G": "0e11101711110f", "H": "1111111f111111",
    "I": "0e04040404040e", "J": "0702020202120c", "K": "11121418141211", "L": "1010101010101f",
    "M": "111b1515111111", "N": "11191513111111", "O": "0e11111111110e", "P": "1e11111e101010",
    "Q": "0e11111115120d", "R": "1e11111e141211", "S": "0f10100e01011e", "T": "1f040404040404",
    "U": "1111111111110e", "V": "11111111110a04", "W": "11111115151b11", "X": "11110a040a1111",
    "Y": "11110a04040404", "Z": "1f01020408101f", "0": "0e11131519110e", "1": "040c040404040e",
    "2": "0e11010204081f", "3": "1f02040201110e", "4": "02060a121f0202", "5": "1f101e0101110e",
    "6": "0608101e11110e", "7": "1f010204080808", "8": "0e11110e11110e", "9": "0e11110f01020c",
    ">": "10080402040810", ",": "00000000040408", " ": "00000000000000",
}.items()}


def rect(x, y, w, h, fill, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" {extra}/>'


def pixel_text(s, x, y, px, fill):
    d = "".join(
        f"M{x + (i * 6 + c) * px:g} {y + r * px:g}h{px}v{px}h-{px}z"
        for i, ch in enumerate(s) for r, bits in enumerate(FONT[ch]) for c in range(5) if bits >> (4 - c) & 1
    )
    return f'<path d="{d}" fill="{fill}"/>'


def text(s, x, y, size, fill=INK, font=SANS, weight=400, extra=""):
    return (f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" {extra}>{escape(s)}</text>')


def clip(s, n):
    return s if len(s) <= n else s[:n - 1].rstrip() + "…"


def save(name, w, h, title, body, panel=True):
    bg = f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="12" fill="{PANEL}" stroke="{LINE}"/>' if panel else ""
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">'
           f"<title>{escape(title)}</title>{bg}{body}</svg>\n")
    (OUT / f"{name}.svg").write_text(svg, encoding="utf-8", newline="\n")


def fetch():
    query = """query($login:String!){user(login:$login){
      name followers{totalCount}
      repositories(first:100,ownerAffiliations:OWNER,privacy:PUBLIC,isFork:false,orderBy:{field:PUSHED_AT,direction:DESC}){
        totalCount nodes{name stargazerCount primaryLanguage{name color}
          defaultBranchRef{target{... on Commit{history(first:20){nodes{messageHeadline committedDate author{user{login}}}}}}}}}
      contributionsCollection{totalCommitContributions totalPullRequestContributions
        contributionCalendar{totalContributions weeks{contributionDays{date contributionCount contributionLevel}}}}}}"""
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        json.dumps({"query": query, "variables": {"login": LOGIN}}).encode(),
        {"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "User-Agent": "readme-art"})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = json.load(r)
    if data.get("errors"):
        raise SystemExit(data["errors"])
    return data["data"]["user"]


def recent_commits(repos, n=12):
    found = []
    for repo in repos:
        if not repo["defaultBranchRef"]:
            continue
        for c in repo["defaultBranchRef"]["target"]["history"]["nodes"]:
            author = (c["author"]["user"] or {}).get("login")
            if author == LOGIN and not c["messageHeadline"].startswith((REFRESH_COMMIT, "Merge ")):
                found.append((c["committedDate"], repo["name"], c["messageHeadline"]))
    # At most three per repo, so one busy project doesn't fill the screen.
    seen, picked = {}, []
    for c in sorted(found, reverse=True):
        seen[c[1]] = seen.get(c[1], 0) + 1
        if seen[c[1]] <= 3:
            picked.append(c)
    return [f"{SHORT.get(name, clip(name, 10))}: {msg}" for _, name, msg in picked[:n]]


def streaks(days):
    best = run = 0
    for d in days:
        run = run + 1 if d["contributionCount"] else 0
        best = max(best, run)
    # Today may simply not have started yet, so it doesn't break the streak.
    tail = days if days[-1]["contributionCount"] else days[:-1]
    current = 0
    for d in reversed(tail):
        if not d["contributionCount"]:
            break
        current += 1
    return current, best


def room(name, commits, languages):
    b = ['<defs><clipPath id="r"><rect width="880" height="448" rx="14"/></clipPath>'
         '<clipPath id="s"><rect x="340" y="124" width="216" height="124"/></clipPath>'
         '<clipPath id="w"><rect x="40" y="56" width="200" height="152"/></clipPath></defs>'
         '<g clip-path="url(#r)" shape-rendering="crispEdges">']
    b.append(rect(0, 0, 880, 352, "#1d2133"))
    b += [rect(x, 0, 20, 352, "#212640") for x in range(0, 880, 40)]
    # floor
    b.append(rect(0, 344, 880, 8, "#5a3b28") + rect(0, 352, 880, 96, "#3a2720"))
    b += [rect(0, y, 880, 2, "#2c1d18") for y in (376, 400, 424)]
    b += [rect(x, y, 2, 24, "#2c1d18") for y, xs in ((352, (120, 390, 700)), (376, (250, 560, 810)), (400, (70, 440, 660)), (424, (320, 600))) for x in xs]
    b.append(rect(270, 380, 330, 8, "#46517f") + rect(254, 388, 362, 24, "#39426b") + rect(270, 412, 330, 8, "#46517f")
             + "".join(rect(x, 396, 12, 8, "#e0a458") for x in range(278, 600, 32)))
    # window: drifting clouds over a stepped sun
    b.append(rect(32, 48, 216, 168, "#10131f") + rect(40, 56, 200, 152, "#74bdf5") + '<g clip-path="url(#w)">')
    b.append(rect(176, 80, 32, 48, "#ffd34d") + rect(168, 88, 48, 32, "#ffd34d") + rect(184, 88, 16, 32, "#ffe489"))
    b.append(rect(40, 184, 200, 24, "#4f9a5b") + rect(72, 176, 64, 8, "#4f9a5b") + rect(184, 176, 40, 8, "#4f9a5b"))
    for y, dur, begin in ((80, 38, -8), (136, 54, -30)):
        cloud = rect(0, y + 8, 56, 16, "#f4f9ff") + rect(8, y, 24, 8, "#f4f9ff") + rect(8, y + 24, 40, 4, "#cfe4f7")
        b.append(f'<g>{cloud}<animateTransform attributeName="transform" type="translate" from="-20 0" to="250 0" dur="{dur}s" begin="{begin}s" repeatCount="indefinite"/></g>')
    b.append("</g>" + rect(136, 56, 8, 152, "#10131f") + rect(40, 128, 200, 8, "#10131f")
             + rect(24, 216, 232, 8, "#8a5a3c") + rect(24, 224, 232, 4, "#5f3c28"))
    # name sign
    w = len(name) * 6 * 4 - 4
    x = 440 - w // 2
    b.append(rect(x - 20, 36, w + 40, 60, "#10131f") + rect(x - 14, 42, w + 28, 48, "#f6ead2")
             + rect(x - 14, 86, w + 28, 4, "#d9c49c") + pixel_text(name, x, 52, 4, "#2a2436"))
    # clock
    b.append(rect(744, 36, 48, 64, "#10131f") + rect(736, 44, 64, 48, "#10131f") + rect(748, 42, 40, 52, "#f6ead2") + rect(742, 48, 52, 40, "#f6ead2"))
    b.append(rect(766, 52, 4, 18, "#2a2436") + rect(766, 66, 16, 4, "#2a2436"))
    b.append('<g>' + rect(767, 50, 2, 18, "#e5534b") + '<animateTransform attributeName="transform" type="rotate" calcMode="discrete" values="'
             + ";".join(f"{a} 768 68" for a in range(0, 360, 30)) + '" dur="12s" repeatCount="indefinite"/></g>')
    # shelves: one book per language, wider for the ones used in more repos
    for y in (176, 248):
        b.append(rect(680, y, 176, 8, "#8a5a3c") + rect(680, y + 8, 176, 4, "#5f3c28"))
    bx = 688
    for i, (_, color, count) in enumerate(languages[:6]):
        bw, bh = min(16 + 2 * count, 30), (52, 44, 56, 40, 48, 44)[i]
        if bx + bw > 850:
            break
        b.append(rect(bx, 176 - bh, bw, bh, color) + rect(bx, 184 - bh, bw, 4, "#ffffff", 'opacity=".45"')
                 + rect(bx + bw - 4, 176 - bh, 4, bh, "#000000", 'opacity=".22"'))
        bx += bw + 2
    b.append(rect(696, 216, 40, 32, "#b8563a") + rect(696, 216, 40, 6, "#d06c4c") + rect(704, 200, 8, 16, "#3fa34d")
             + rect(716, 192, 8, 24, "#53c062") + rect(728, 204, 6, 12, "#3fa34d"))
    b.append(rect(780, 208, 48, 40, "#e0a458") + rect(784, 212, 40, 32, "#273152") + rect(792, 228, 24, 16, "#53c062") + rect(808, 216, 8, 8, "#ffd34d"))
    # floor plant
    b.append(rect(140, 312, 56, 8, "#c96b4a") + rect(144, 320, 48, 44, "#a9553a") + rect(164, 256, 8, 56, "#2e8540"))
    b += [rect(*r, c) for *r, c in ((140, 264, 24, 12, "#3fa34d"), (132, 252, 16, 12, "#3fa34d"), (172, 276, 24, 12, "#3fa34d"),
                                    (188, 264, 16, 12, "#53c062"), (160, 236, 16, 20, "#53c062"), (148, 288, 16, 10, "#2e8540"))]
    # desk
    b.append(rect(264, 272, 368, 12, "#9a6543") + rect(264, 284, 368, 10, "#6f4630") + rect(276, 294, 14, 74, "#5f3c28") + rect(606, 294, 14, 74, "#5f3c28"))
    b.append(rect(524, 294, 82, 40, "#7d5037") + rect(556, 310, 18, 5, "#e0a458"))
    # lamp and its light
    b.append('<path d="M288 156h28l26 116h-76z" fill="#ffd34d" opacity=".13"/>' + rect(284, 136, 36, 20, "#ffd34d") + rect(292, 128, 20, 8, "#e0a458")
             + rect(300, 156, 4, 108, "#4b5470") + rect(288, 264, 28, 8, "#4b5470"))
    # monitor with the commit log
    b.append(rect(330, 114, 236, 144, "#444d63") + rect(334, 118, 228, 136, "#0b1016") + rect(430, 258, 36, 8, "#363e52") + rect(408, 266, 80, 6, "#444d63"))
    lines = ["$ git log --oneline"] + commits
    lh, total = 15, 15 * len(lines)
    rows = "".join(
        text(clip(s, 35), 346, 138 + lh * (k * len(lines) + i), 10, "#e6edf3" if i == 0 else "#56d364", MONO)
        for k in range(2) for i, s in enumerate(lines))
    # Two copies only cover the loop if one copy is at least as tall as the screen.
    move = (f'<animateTransform attributeName="transform" type="translate" from="0 0" to="0 -{total}" dur="{len(lines) * 2.2:g}s" repeatCount="indefinite"/>'
            if total >= 124 else "")
    b.append(f'<g clip-path="url(#s)"><g>{rows}{move}</g></g>')
    # mug and steam
    b.append(rect(580, 246, 24, 26, "#f6ead2") + rect(604, 252, 8, 4, "#f6ead2") + rect(608, 256, 4, 8, "#f6ead2") + rect(604, 264, 8, 4, "#f6ead2"))
    for sx, begin in ((586, 0), (594, -1.5)):
        b.append(f'<rect x="{sx}" y="234" width="4" height="8" fill="#ffffff" opacity="0"><animate attributeName="y" values="238;214" dur="3s" begin="{begin}s" repeatCount="indefinite"/>'
                 f'<animate attributeName="opacity" values="0;.5;0" dur="3s" begin="{begin}s" repeatCount="indefinite"/></rect>')
    # cat: tail flicks, eyes blink
    o, dark = "#e8954a", "#b96b2c"
    b.append(rect(700, 332, 76, 28, o) + rect(708, 324, 60, 8, o) + rect(764, 312, 40, 32, o) + rect(764, 304, 8, 8, o) + rect(796, 304, 8, 8, o)
             + rect(720, 324, 8, 16, dark) + rect(738, 324, 8, 16, dark) + rect(780, 312, 8, 6, dark)
             + rect(712, 360, 20, 6, o) + rect(760, 360, 24, 6, "#f6ead2") + rect(782, 332, 6, 4, "#f2a7a0"))
    b.append('<g fill="#1d2133"><rect x="772" y="322" width="5" height="7"/><rect x="792" y="322" width="5" height="7"/>'
             '<animate attributeName="opacity" calcMode="discrete" values="1;0;1" keyTimes="0;.95;.98" dur="5s" repeatCount="indefinite"/></g>')
    tails = (rect(676, 352, 28, 8, o) + rect(668, 344, 8, 8, dark), rect(684, 344, 16, 8, o) + rect(676, 324, 8, 24, o) + rect(676, 316, 8, 8, dark))
    for t, vals in zip(tails, ("1;0", "0;1")):
        b.append(f'<g opacity="{vals[0]}">{t}<animate attributeName="opacity" calcMode="discrete" values="{vals}" dur="3s" repeatCount="indefinite"/></g>')
    b.append("</g>")
    save("room", 880, 448, f"{name.title()}'s pixel studio", "".join(b), panel=False)


def about(user):
    b = pixel_text("> ABOUT", 36, 36, 2.5, GREEN) + text(user["name"], 36, 104, 30, weight=700)
    for i, line in enumerate(("Final-year CS (AI/ML). I build LLM systems that keep working", "when nobody's watching: retrieval, agents, local inference.")):
        b += text(line, 36, 138 + 24 * i, 16.5, "#d5dce4")
    stars = sum(r["stargazerCount"] for r in user["repositories"]["nodes"])
    b += text(f'{user["followers"]["totalCount"]} followers · {user["repositories"]["totalCount"]} repositories · ★ {stars} star{"s" * (stars != 1)}', 36, 194, 13, MUTED, MONO)
    b += rect(716, 48, 136, 136, "#f0f6fc") + rect(718, 50, 132, 132, "#0d1117") + rect(720, 52, 128, 128, "#ffffff")
    rows = (ROOT / "scripts/avatar.txt").read_text().split("\n")
    b += '<g shape-rendering="crispEdges">' + "".join(
        rect(720 + 2 * x, 52 + 2 * y, 2, 2, "#" + c) for y, row in enumerate(rows) for x, c in enumerate(row.split()) if c != "ffffff") + "</g>"
    save("about", 880, 230, f'About {user["name"]}', b)


def stats(items):
    b = ""
    for x, (value, label) in zip((36, 250, 464, 664), items):
        b += pixel_text(value, x, 20, 4, INK) + pixel_text(label, x, 62, 2, MUTED)
    save("stats", 880, 94, ", ".join(f"{v} {l.lower()}" for v, l in items), b)


def card(name, repo, desc):
    lang = repo["primaryLanguage"] or {"name": "", "color": MUTED}
    # A mirrored sprite seeded by the repo name, so it stays the same between runs.
    rng = random.Random(repo["name"])
    b = rect(20, 24, 100, 100, lang["color"], 'opacity=".28" rx="6"') + '<g shape-rendering="crispEdges">'
    for y in range(11):
        for x in range(6):
            if rng.random() < .55:
                for cx in {x, 10 - x}:
                    b += rect(26 + 8 * cx, 30 + 8 * y, 8, 8, lang["color"])
    b += "</g>" + text(clip(repo["name"], 30), 138, 40, 15, font=MONO, weight=700)
    for i, line in enumerate(textwrap.wrap(desc, 40)[:3]):
        b += text(line, 138, 64 + 19 * i, 13.5, MUTED)
    b += text(f'★ {repo["stargazerCount"]}', 138, 146, 14, GREEN, MONO)
    b += f'<circle cx="{404 - 8 * len(lang["name"])}" cy="141" r="5" fill="{lang["color"]}"/>'
    b += text(lang["name"], 414, 146, 13, MUTED, MONO, extra='text-anchor="end"')
    save(name, 434, 166, f'{repo["name"]}: {desc}', b)


def activity(cal, current, best):
    shades = {"NONE": "#222a34", "FIRST_QUARTILE": "#0e4429", "SECOND_QUARTILE": "#006d32", "THIRD_QUARTILE": "#26a641", "FOURTH_QUARTILE": "#39d353"}
    b = pixel_text("> ACTIVITY", 36, 34, 2.5, GREEN)
    for i, week in enumerate(cal["weeks"][-26:]):
        for d in week["contributionDays"]:
            row = (dt.date.fromisoformat(d["date"]).weekday() + 1) % 7
            b += rect(36 + 19 * i, 80 + 19 * row, 16, 16, shades[d["contributionLevel"]], 'rx="2"')
    for i, (label, value) in enumerate((("CURRENT STREAK", f"{current} days"), ("BEST STREAK", f"{best} days"), ("LAST 12 MONTHS", f'{cal["totalContributions"]:,}'))):
        b += text(label, 590, 72 + 56 * i, 12, MUTED, MONO, extra='letter-spacing="1"') + text("1 day" if value == "1 days" else value, 590, 98 + 56 * i, 24, weight=700)
    save("activity", 880, 240, f'{cal["totalContributions"]:,} contributions in the last 12 months', b)


def main():
    OUT.mkdir(exist_ok=True)
    user = fetch()
    repos = user["repositories"]["nodes"]
    langs = {}
    for r in repos:
        if r["primaryLanguage"]:
            n, c = r["primaryLanguage"]["name"], r["primaryLanguage"]["color"] or MUTED
            langs[n] = (n, c, langs.get(n, (n, c, 0))[2] + 1)
    contrib = user["contributionsCollection"]
    cal = contrib["contributionCalendar"]
    current, best = streaks([d for w in cal["weeks"] for d in w["contributionDays"]])
    room(user["name"].upper(), recent_commits(repos), sorted(langs.values(), key=lambda l: -l[2]))
    about(user)
    stats([(str(contrib["totalCommitContributions"]), "COMMITS"), (str(contrib["totalPullRequestContributions"]), "PULL REQS"),
           (str(sum(r["stargazerCount"] for r in repos)), "STARS"), (f"{best}D", "BEST STREAK")])
    save("projects", 880, 48, "Projects", rect(0, 0, 880, 48, PANEL, 'rx="10"') + pixel_text("> PROJECTS", 20, 13, 3, GREEN)
         + f'<path d="M216 24h640" stroke="{LINE}" stroke-width="2" stroke-dasharray="6 6"/>', panel=False)
    by_name = {r["name"]: r for r in repos}
    for name, repo, desc in CARDS:
        card(name, by_name[repo], desc)
    activity(cal, current, best)


if __name__ == "__main__":
    main()
