"""Self-contained SVG cards for the GitHub profile."""
import math
from pathlib import Path
from xml.etree import ElementTree
from xml.sax.saxutils import escape


def render(key, total, data, date):
    lc = key == "leetcode"
    accent = "#ffb64b" if lc else "#70bcff"
    name, handle = ("LeetCode", "ShX_malik") if lc else ("Codeforces", "shX_malik")
    if lc:
        colors = ["#40dbbb", accent, "#ff7497"]
        rows = list(zip(("Easy", "Medium", "Hard"), data))
        segments = data
        number, label = str(total), "SOLVED"
        footer = "Problem difficulty"
    else:
        accepted, attempts, best = data
        colors = [accent, "#384964"]
        segments = [accepted, attempts - accepted]
        rows = [("Solved", total), ("Accepted", accepted), ("Submissions", attempts)]
        number, label = f"{accepted / attempts:.0%}", "ACCEPTED"
        footer = f"Top problem rating  ·  {best or '—'}"
    summary = f"{name} · {number} {label.lower()} · " + " · ".join(f"{k} {v}" for k, v in rows)
    icon = Path(f"assets/{key}.svg").read_text().split("<path", 1)[1].split("</svg>")[0]
    svg = [f'''<svg xmlns="http://www.w3.org/2000/svg" width="440" height="280" viewBox="0 0 440 280" font-family="Arial, sans-serif">
<title>{escape(summary)}</title>
<defs><linearGradient id="bg" x2="1" y2="1">
<stop stop-color="#1c263d"/><stop offset="1" stop-color="#0e1423"/></linearGradient></defs>
<rect x="1" y="1" width="438" height="278" rx="20" fill="url(#bg)" stroke="#36425a"/>
<g transform="translate(23 19) scale(1.25)" fill="{accent}"><path{icon}</g>
<path d="M24 65H416 M24 231H416" stroke="#33405a"/>
''']

    def text(x, y, content, size=16, color="#f3f7ff", weight=400, anchor="start"):
        svg.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{escape(str(content))}</text>')

    muted = "#b2c1da"
    text(64, 42, name, 23, weight=700)
    text(415, 41, handle, 16, accent, 700, "end")
    circumference = 2 * math.pi * 60
    offset = 0
    for value, color in zip(segments, colors):
        if not value:
            continue
        length = circumference * value / sum(segments)
        gap = min(4, length / 4) if value < sum(segments) else 0
        svg.append(f'<circle cx="107" cy="148" r="60" fill="none" stroke="{color}" stroke-width="13" transform="rotate(-90 107 148)" stroke-dasharray="{length-gap:.4f} {circumference:.4f}" stroke-dashoffset="{-offset:.4f}"/>')
        offset += length
    text(107, 153, number, 36 if len(number) < 4 else 30, weight=700, anchor="middle")
    text(107, 175, label, 12, muted, 700, "middle")
    for i, (key_label, value) in enumerate(rows):
        y = 114 + 40 * i
        if lc:
            svg.append(f'<circle cx="214" cy="{y-6}" r="5" fill="{colors[i]}"/>')
        text(230 if lc else 207, y, key_label, 17, muted)
        text(409, y, value, 21, weight=700, anchor="end")
    text(24, 260, footer, 15, accent, 700)
    text(415, 260, date, 15, muted, anchor="end")
    output = "\n".join(svg + ["</svg>"])
    ElementTree.fromstring(output)
    Path(f"assets/{key}-stats.svg").write_text(output + "\n")
    print(summary)
