"""Render the profile SVGs into assets/, in the style of devanshchoubey.me.

    python3 tools/gen_svgs.py                 # everything
    python3 tools/gen_svgs.py card            # only the stats card
    python3 tools/gen_svgs.py leaderboard     # only the leaderboard

Inputs: data/council.webp (the site's artwork), data/stats.json (written by
tools/fetch_stats.py) and data/leaderboard.json (written by
tools/lint_issue.py). The SVGs use CSS animation and no scripts, so they work
inside a GitHub README <img>. Images cannot load other files there, so the
artwork is embedded in the banner.
"""
import base64
import json
import random
import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
DATA = ROOT / "data"

BG = "#110f0e"
CREAM = "#fff3da"
SAND = "#d8c6ae"
GOLD = "#f7c780"
BRONZE = "#846543"
LINE = "#43372c"
TEAL = "#97e5d4"
SERIF = 'Georgia,"Times New Roman","Liberation Serif",serif'
SANS = '-apple-system,BlinkMacSystemFont,"Segoe UI","Noto Sans",Helvetica,Arial,sans-serif'


def esc(value):
    return escape(str(value), quote=True)


def load_json(path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return default


def fmt_int(n):
    return f"{n:,}" if isinstance(n, int) else "-"


def svg(w, h, label, body, style="", defs=""):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}">
<title>{esc(label)}</title>
<defs>{defs}</defs>
<style>
  .serif{{font-family:{SERIF}}}.sans{{font-family:{SANS}}}
  {style}
  @media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
{body}
</svg>
"""


def frame(w, h):
    return f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="14" fill="{BG}" stroke="{LINE}"/>'


# ---------------------------------------------------------------- banner
def banner():
    W, H = 1200, 600
    art = base64.b64encode((DATA / "council.webp").read_bytes()).decode()
    rnd = random.Random(4)
    css = [".glow{animation:glow 5s ease-in-out infinite}@keyframes glow{0%,100%{opacity:.25}50%{opacity:.9}}"
           ".spark{opacity:0;animation:rise 7s ease-out infinite}"
           "@keyframes rise{0%{opacity:0;transform:translateY(0)}20%{opacity:.9}100%{opacity:0;transform:translateY(-190px)}}"]
    sparks = []
    for i in range(22):
        css.append(f".s{i}{{animation-duration:{rnd.uniform(5, 9):.1f}s;animation-delay:-{rnd.uniform(0, 9):.1f}s}}")
        sparks.append(f'<circle class="spark s{i}" cx="{rnd.uniform(610, 800):.0f}" cy="{rnd.uniform(400, 435):.0f}" '
                      f'r="{rnd.uniform(1.2, 2.6):.1f}" fill="{rnd.choice([TEAL, GOLD])}"/>')
    defs = (f'<clipPath id="round"><rect width="{W}" height="{H}" rx="18"/></clipPath>'
            f'<linearGradient id="shade" x1="0" y1="0" x2="0" y2="1"><stop offset=".48" stop-color="{BG}" stop-opacity="0"/>'
            f'<stop offset=".78" stop-color="{BG}" stop-opacity=".88"/><stop offset="1" stop-color="{BG}"/></linearGradient>'
            f'<radialGradient id="heart"><stop offset="0" stop-color="{TEAL}" stop-opacity=".75"/><stop offset="1" stop-color="{TEAL}" stop-opacity="0"/></radialGradient>')
    body = f"""<g clip-path="url(#round)">
<image href="data:image/webp;base64,{art}" width="{W}" height="{H}"/>
<circle class="glow" cx="705" cy="265" r="62" fill="url(#heart)"/>
<ellipse class="glow" cx="702" cy="432" rx="150" ry="34" fill="url(#heart)"/>
{"".join(sparks)}
<rect width="{W}" height="{H}" fill="url(#shade)"/>
<text x="56" y="512" class="serif" font-size="64" fill="{CREAM}">Devansh Choubey</text>
<text x="58" y="556" class="sans" font-size="25" fill="{SAND}">I build AI agents, and write about how they work.</text>
<text x="{W-56}" y="556" class="sans" font-size="23" fill="{GOLD}" text-anchor="end">devanshchoubey.me &#8594;</text>
</g>"""
    return svg(W, H, "Devansh Choubey. I build AI agents, and write about how they work. Read more at devanshchoubey.me.",
               body, "\n".join(css), defs)


# ---------------------------------------------------------------- stats card
def card(stats):
    W, H = 880, 150
    items = [
        (fmt_int(stats.get("contributions")), "contributions in the last year"),
        (fmt_int(stats.get("stars")), "stars"),
        (fmt_int(stats.get("public_repos")), "public repos"),
    ]
    cols = [40, 470, 670]
    out = []
    for x, (value, label) in zip(cols, items):
        out.append(f'<text x="{x}" y="80" class="serif" font-size="46" fill="{GOLD}">{esc(value)}</text>'
                   f'<text x="{x}" y="112" class="sans" font-size="16" fill="{SAND}">{esc(label)}</text>')
    for x in cols[1:]:
        out.append(f'<path d="M{x-34} 38 V112" stroke="{LINE}"/>')
    label = "GitHub stats: " + ", ".join(f"{v} {l}" for v, l in items)
    return svg(W, H, label, frame(W, H) + "\n" + "".join(out))


# ---------------------------------------------------------------- leaderboard
def leaderboard(board):
    total = board.get("total", 0) if isinstance(board.get("total"), int) else 0
    codes = board.get("codes") or {}
    top = sorted(((c, n) for c, n in codes.items() if isinstance(n, int) and n > 0),
                 key=lambda kv: (-kv[1], kv[0]))[:6]
    W = 880
    if not top or total <= 0:
        H = 120
        body = f"""{frame(W, H)}
<text x="40" y="56" class="serif" font-size="24" fill="{CREAM}">No Dockerfiles checked yet</text>
<text x="40" y="86" class="sans" font-size="16" fill="{SAND}">Paste yours and it will be the first.</text>"""
        return svg(W, H, "No Dockerfiles checked yet. Paste yours and it will be the first.", body)

    H = 110 + 34 * len(top)
    noun = "Dockerfile" if total == 1 else "Dockerfiles"
    out, y = [], 112
    for code, n in top:
        pct = round(100 * n / total)
        out.append(f'<text x="40" y="{y}" class="sans" font-size="15" font-weight="700" fill="{CREAM}">{esc(code)}</text>'
                   f'<text x="130" y="{y}" class="sans" font-size="15" fill="{SAND}">{n} of {total}</text>'
                   f'<rect x="260" y="{y-12}" width="520" height="14" rx="3" fill="{LINE}"/>'
                   f'<rect x="260" y="{y-12}" width="{max(2, round(5.2 * pct))}" height="14" rx="3" fill="{GOLD}"/>'
                   f'<text x="796" y="{y}" class="sans" font-size="14" fill="{SAND}">{pct}%</text>')
        y += 34
    body = f"""{frame(W, H)}
<text x="40" y="50" class="serif" font-size="24" fill="{CREAM}">What radolint finds most often</text>
<text x="40" y="74" class="sans" font-size="14" fill="{SAND}">across {total} {noun} from visitors</text>
{"".join(out)}"""
    return svg(W, H, f"Most common radolint findings across {total} visitor {noun}", body)


# ---------------------------------------------------------------- lint button
def button():
    W, H = 340, 56
    body = f"""<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="27" fill="{BG}" stroke="{BRONZE}" stroke-width="1.5"/>
<text x="{W/2:.0f}" y="35" class="sans" font-size="18" font-weight="600" fill="{GOLD}" text-anchor="middle">Check your Dockerfile &#8594;</text>"""
    return svg(W, H, "Check your Dockerfile", body)


def main(argv):
    targets = {
        "banner": ("banner.svg", banner),
        "card": ("stats.svg", lambda: card(load_json(DATA / "stats.json", {}))),
        "leaderboard": ("leaderboard.svg", lambda: leaderboard(load_json(DATA / "leaderboard.json", {}))),
        "button": ("lint-button.svg", button),
    }
    wanted = argv or list(targets)
    unknown = [t for t in wanted if t not in targets]
    if unknown:
        sys.exit(f"unknown target(s): {', '.join(unknown)}; choose from {', '.join(targets)}")
    ASSETS.mkdir(exist_ok=True)
    for t in wanted:
        name, fn = targets[t]
        (ASSETS / name).write_text(fn(), encoding="utf-8")
        print("wrote", f"assets/{name}")


if __name__ == "__main__":
    main(sys.argv[1:])
