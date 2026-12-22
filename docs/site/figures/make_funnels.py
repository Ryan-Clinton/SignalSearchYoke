"""The two count figures of the site's pages, drawn as plain SVG from the counts their pages give (no data read)."""
import math
from html import escape
from pathlib import Path

INK, INK2, BLUE, GRID = "#191919", "#666666", "#257de0", "#e5e5e5"
FIGURES = {
    "gaia-funnel.svg": ("Gaia DR4 stars north of −5°, brighter than G 14: the funnel (22 December 2026)", [
        ("With enough measurements to judge", 2479160), ("of them single in Gaia's images", 1598684),
        ("that faded by the fixed rules", 13720), ("and not in VSX", 3834), ("and of no kind Gaia names", 892),
        ("with a fade a second measurement confirms", 529)]),
    "interference-funnel.svg": ("KIC 8462852, Green Bank, 25 May 2017: 308 blocks from 1818 to 2721 MHz", [
        ("hits at S/N 10 or more", 72555), ("events (hits joined across the looks)", 27823),
        ("called interference by the cadence test", 27423), ("unconfirmed", 389), ("candidates", 11),
        ("candidates left unexplained by the checks", 0)]),
}
W, LABEL_W, ROW, TOP, BAR_MAX = 820, 330, 34, 52, 380
for name, (title, rows) in FIGURES.items():
    top = max(v for _, v in rows)
    scale = BAR_MAX / math.log10(top)
    h = TOP + ROW * len(rows) + 30
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}" '
           f'font-family="system-ui, -apple-system, Segoe UI, sans-serif" font-size="14" role="img">',
           f'<rect width="{W}" height="{h}" fill="#ffffff"/>',
           f'<text x="16" y="28" fill="{INK}" font-size="15" font-weight="600">{escape(title)}</text>']
    for i, (label, v) in enumerate(rows):
        y = TOP + i * ROW
        out.append(f'<text x="{LABEL_W - 12}" y="{y + 17}" fill="{INK}" text-anchor="end">{escape(label)}</text>')
        w = scale * math.log10(v) if v > 1 else (2 if v == 1 else 0)
        if w:
            out.append(f'<rect x="{LABEL_W}" y="{y + 4}" width="{w:.1f}" height="20" rx="4" fill="{BLUE}"/>')
        out.append(f'<text x="{LABEL_W + w + 8:.1f}" y="{y + 18}" fill="{INK}">{v:,}</text>')
    out.append(f'<text x="{LABEL_W}" y="{h - 10}" fill="{INK2}" font-size="12">Bar lengths on a logarithmic scale; '
               'the numbers are the counts.</text>')
    out.append("</svg>")
    Path(__file__).with_name(name).write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")
    print(name)
