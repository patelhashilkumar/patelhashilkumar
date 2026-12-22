"""Draw the last year of GitHub contributions as a 3D notebook-style SVG.

Standard library only. Run from the repository root: python3 tools/graph.py
"""
import datetime
import pathlib
import re
import sys
import urllib.request

USER = "patelhashilkumar"
OUT = pathlib.Path(__file__).resolve().parent.parent / "assets" / "activity.svg"
FACES = [  # top, left, right
    ("#F1EADA", "#DDD4BF", "#E7DFCC"),
    ("#C3EBE2", "#8CCFC1", "#A8DED3"),
    ("#F9C34B", "#D99A1E", "#EDB032"),
    ("#F07CA0", "#C9527A", "#E0668D"),
    ("#EC0B9C", "#A80670", "#CF0888"),
]


def fetch():
    request = urllib.request.Request(
        f"https://github.com/users/{USER}/contributions", headers={"User-Agent": "profile-graph"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read().decode("utf-8")


def parse(page):
    cells = {}
    for tag in re.findall(r"<td[^>]*data-date=[^>]*>", page):
        attr = dict(re.findall(r'([\w-]+)="([^"]*)"', tag))
        cells[attr["id"]] = (datetime.date.fromisoformat(attr["data-date"]), int(attr["data-level"]))
    days = []
    for ident, text in re.findall(r'<tool-tip[^>]*\bfor="([^"]+)"[^>]*>([^<]*)</tool-tip>', page):
        if ident in cells:
            found = re.match(r"\s*([\d,]+|No) contributions?", text)
            if not found:
                raise ValueError(f"unexpected tooltip: {text!r}")
            count = 0 if found[1] == "No" else int(found[1].replace(",", ""))
            days.append((*cells[ident], count))
    if len(days) < 360 or len(days) != len(cells):
        raise ValueError(f"read {len(days)} of {len(cells)} days; GitHub's page may have changed")
    return sorted(days)


def stats(days):
    longest = run = 0
    for _, _, count in days:
        run = run + 1 if count else 0
        longest = max(longest, run)
    best = max(days, key=lambda d: d[2])
    return {
        "total": sum(d[2] for d in days),
        "active": sum(1 for d in days if d[2]),
        "longest": longest,
        "best": best[2],
        "best_date": f"{best[0]:%b} {best[0].day}",
    }


def draw(days):
    s = stats(days)
    dx, dy, ox, oy = 19, 10, 190, 190
    first = days[0][0]
    start = first - datetime.timedelta((first.weekday() + 1) % 7)  # Sunday
    top = max(s["best"], 1)
    bars = []
    for date, level, count in days:
        week, day = divmod((date - start).days, 7)
        x = ox + (week - day) * dx * 0.95
        y = oy + (week + day) * dy * 0.95
        h = 5 if not count else 12 + 130 * (count / top) ** 0.5
        a, b = dx * 0.86, dy * 0.86
        t, l, r = FACES[level]
        bars.append((week + day, week, (
            f'<g class="bar" style="animation-delay:{week * 0.025:.3f}s">'
            f'<title>{count} on {date.isoformat()}</title>'
            f'<path fill="{l}" d="M{x - a:.1f} {y - h:.1f}L{x:.1f} {y + b - h:.1f}V{y + b:.1f}L{x - a:.1f} {y:.1f}Z"/>'
            f'<path fill="{r}" d="M{x:.1f} {y + b - h:.1f}L{x + a:.1f} {y - h:.1f}V{y:.1f}L{x:.1f} {y + b:.1f}Z"/>'
            f'<path fill="{t}" d="M{x:.1f} {y - b - h:.1f}L{x + a:.1f} {y - h:.1f}L{x:.1f} {y + b - h:.1f}L{x - a:.1f} {y - h:.1f}Z"/>'
            '</g>')))
    bars.sort(key=lambda bar: bar[0])

    def note(x, y, angle, fill, number, label, delay):
        return (f'<g transform="translate({x} {y}) rotate({angle} 90 55)"><g class="drop" style="animation-delay:{delay}s">'
                f'<rect x="4" y="6" width="180" height="110" fill="#1A1A1A" opacity=".08"/>'
                f'<rect width="180" height="110" fill="{fill}"/><text class="n" x="18" y="58">{number}</text>'
                f'<text class="h" x="18" y="92">{label}</text></g></g>')

    notes = "".join([
        note(850, 100, -4, "#F9C34B", s["total"], "contributions", 0.3),
        note(1055, 130, 3, "#C3EBE2", s["active"], "active days", 0.45),
        note(60, 520, 3, "#F07CA0", s["longest"], "day best streak", 0.6),
        note(265, 560, -3, "#E7C1E1", s["best"], f"best day, {s['best_date']}", 0.75),
    ])
    label = f"3D graph of {s['total']} GitHub contributions in the last year"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 720" role="img" aria-label="{label}">
<style>
.title{{font:900 46px Georgia,serif;fill:#1A1A1A}}
.h{{font:19px 'Segoe Print','Comic Sans MS',cursive;fill:#1A1A1A}}
.n{{font:900 44px Georgia,serif;fill:#1A1A1A}}
.bar{{transform-box:fill-box;transform-origin:50% 100%;animation:rise .9s cubic-bezier(.22,1.4,.36,1) both}}
.drop{{animation:drop .8s cubic-bezier(.22,1.4,.36,1) both}}
@keyframes rise{{from{{transform:scaleY(0);opacity:0}}}}
@keyframes drop{{from{{transform:translateY(-30px);opacity:0}}}}
@media (prefers-reduced-motion:reduce){{.bar,.drop{{animation:none}}}}
</style>
<defs><pattern id="g" width="28" height="28" patternUnits="userSpaceOnUse"><rect width="28" height="28" fill="#A3B8FA"/><path d="M28 0H0V28" fill="none" stroke="#7B83EB" stroke-width="1.5"/></pattern></defs>
<rect width="1280" height="720" rx="18" fill="#FAF6EF"/>
<path fill="url(#g)" d="M1262 720H760l30-24 24 8 28-20 22 6 34-22 20 5 30-24 30 8 26-18 34 4 28-22 26 6 36-26 30 10 34-20 28 4 30-16 30 8V702Q1280 720 1262 720Z"/>
<text class="title" x="50" y="78">A year of building, in <tspan fill="#EC0B9C">3D</tspan></text>
<text class="h" x="52" y="116">every block is one day · taller means more contributions</text>
{"".join(bar[2] for bar in bars)}
{notes}
<text class="h" x="52" y="150">updated {days[-1][0].isoformat()}</text>
</svg>
'''


def check():
    """Self-check of the parser on a tiny page, so a changed GitHub layout cannot pass silently."""
    try:
        parse("<td data-date=\"2026-01-01\" id=\"a\" data-level=\"0\">")
    except ValueError:
        return
    raise AssertionError("parser accepted a page with no days")


if __name__ == "__main__":
    check()
    page = pathlib.Path(sys.argv[1]).read_text(encoding="utf-8") if len(sys.argv) > 1 else fetch()
    data = parse(page)
    OUT.write_text(draw(data), encoding="utf-8", newline="\n")
    print(stats(data))
