"""Pixel-art interface icons and the favicon, drawn on a 16 × 16 grid and written as crisp SVG.

    python -m dashboard.website.art.icons
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

OUT = Path(__file__).resolve().parents[1] / "assets" / "images" / "icons"
FAVICON = Path(__file__).resolve().parents[1] / "assets"
COLORS = {"k": "#182022", "r": "#D93632", "y": "#F9BE32", "c": "#F7E5BC", "t": "#168C88", "n": "#14283D",
          "o": "#F17B65", "b": "#C96B38", "w": "#FFF8E6", "l": "#9FD3CF"}
N = 16


class Grid:
    def __init__(self):
        self.g = np.full((N, N), ".", dtype="<U1")

    def px(self, x, y, c):
        if 0 <= x < N and 0 <= y < N:
            self.g[y, x] = c

    def rect(self, x0, y0, x1, y1, c):
        self.g[y0:y1 + 1, x0:x1 + 1] = c

    def disc(self, cx, cy, r, c):
        yy, xx = np.mgrid[:N, :N]
        self.g[(xx - cx) ** 2 + (yy - cy) ** 2 <= r * r + 0.5] = c

    def ring(self, cx, cy, r, c, gap=None):
        yy, xx = np.mgrid[:N, :N]
        d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
        m = (d <= r + 0.5) & (d > r - 0.9)
        if gap:
            ang = np.degrees(np.arctan2(yy - cy, xx - cx)) % 360
            m &= ~((ang >= gap[0]) & (ang <= gap[1]))
        self.g[m] = c

    def line(self, x0, y0, x1, y1, c, w=1):
        n = max(abs(x1 - x0), abs(y1 - y0)) + 1
        for t in np.linspace(0, 1, n * 2):
            x, y = round(x0 + (x1 - x0) * t), round(y0 + (y1 - y0) * t)
            for dx in range(w):
                for dy in range(w):
                    self.px(x + dx, y + dy, c)

    def outline(self, c="k"):
        filled = self.g != "."
        pad = np.pad(filled, 1)
        near = pad[:-2, 1:-1] | pad[2:, 1:-1] | pad[1:-1, :-2] | pad[1:-1, 2:]
        self.g[(~filled) & near] = c
        return self


def magnifier():
    g = Grid()
    g.disc(6, 6, 4, "l"); g.px(4, 4, "w"); g.px(5, 4, "w"); g.px(4, 5, "w")
    g.ring(6, 6, 5, "y")
    g.line(10, 10, 13, 13, "b", w=2)
    return g.outline()


def pin():
    g = Grid()
    g.disc(8, 6, 4, "r")
    for i, y in enumerate(range(9, 14)):
        g.rect(8 - max(0, 3 - i), y, 8 + max(0, 3 - i), y, "r")
    g.disc(8, 6, 1, "w")
    return g.outline()


def clock():
    g = Grid()
    g.disc(8, 8, 6, "c"); g.ring(8, 8, 6, "t")
    g.line(8, 8, 8, 4, "k"); g.line(8, 8, 11, 8, "r")
    return g.outline()


def cloud():
    g = Grid()
    g.disc(5, 9, 3, "w"); g.disc(9, 7, 4, "w"); g.disc(12, 10, 2, "w"); g.rect(4, 10, 13, 12, "w")
    g.rect(4, 12, 13, 12, "c")
    return g.outline()


def chart():
    g = Grid()
    g.rect(2, 8, 4, 13, "t"); g.rect(6, 4, 8, 13, "r"); g.rect(10, 6, 12, 13, "y")
    g.rect(1, 14, 14, 14, "k")
    return g.outline()


def network():
    g = Grid()
    g.line(3, 4, 12, 5, "r", w=2); g.line(3, 4, 7, 12, "r", w=2); g.line(12, 5, 7, 12, "r", w=2)
    g.disc(3, 4, 2, "t"); g.disc(12, 5, 2, "y"); g.disc(7, 12, 2, "t")
    return g.outline()


def clusters():
    g = Grid()
    for x, y in ((3, 4), (5, 3), (4, 6), (6, 5)):
        g.disc(x, y, 1, "r")
    for x, y in ((10, 10), (12, 9), (11, 12), (13, 11)):
        g.disc(x, y, 1, "t")
    g.disc(11, 4, 1, "y"); g.disc(4, 11, 1, "y")
    return g.outline()


def folder():
    g = Grid()
    g.rect(1, 4, 6, 5, "b"); g.rect(1, 5, 14, 13, "y"); g.rect(1, 7, 14, 7, "b")
    return g.outline()


def download():
    g = Grid()
    g.rect(7, 1, 8, 8, "t")
    for i in range(4):
        g.rect(4 + i, 7 + i, 11 - i, 7 + i, "t")
    g.rect(2, 12, 13, 13, "n"); g.rect(2, 10, 3, 12, "n"); g.rect(12, 10, 13, 12, "n")
    return g.outline()


def reset():
    g = Grid()
    g.ring(7, 8, 5, "r", gap=(300, 359))
    g.ring(7, 8, 4, "r", gap=(300, 359))
    for i, y in enumerate(range(6, 10)):
        g.rect(10 + i, y, 15 - i, y, "r")
    return g.outline()


def book():
    g = Grid()
    g.rect(1, 3, 7, 12, "c"); g.rect(8, 3, 14, 12, "w"); g.rect(7, 3, 8, 13, "r")
    for y in (5, 7, 9):
        g.rect(2, y, 5, y, "b"); g.rect(10, y, 13, y, "t")
    return g.outline()


def monitor():
    g = Grid()
    g.rect(1, 2, 14, 10, "c"); g.rect(2, 3, 13, 9, "n")
    g.rect(3, 7, 4, 8, "y"); g.rect(6, 5, 7, 8, "r"); g.rect(9, 6, 10, 8, "t")
    g.rect(6, 11, 9, 12, "c"); g.rect(4, 13, 11, 13, "c")
    return g.outline()


def person():
    g = Grid()
    g.disc(8, 5, 3, "o"); g.rect(5, 1, 11, 3, "b"); g.rect(4, 3, 12, 3, "b")
    g.disc(8, 14, 5, "t"); g.rect(0, 15, 15, 15, ".")
    return g.outline()


def forecast():
    g = Grid()
    pts = [(1, 11), (4, 8), (6, 10), (9, 5)]
    for (a, b), (c, d) in zip(pts, pts[1:]):
        g.line(a, b, c, d, "r", w=2)
    for x, y in ((11, 4), (13, 3)):
        g.rect(x, y, x + 1, y + 1, "y")
    return g.outline()


def calendar():
    g = Grid()
    g.rect(1, 3, 14, 13, "w"); g.rect(1, 3, 14, 5, "r"); g.rect(4, 1, 4, 4, "k"); g.rect(11, 1, 11, 4, "k")
    for y in (7, 9, 11):
        for x in (3, 6, 9, 12):
            g.px(x, y, "n")
    g.rect(9, 9, 10, 10, "y")
    return g.outline()


ICONS = {"search": magnifier, "pin": pin, "clock": clock, "cloud": cloud, "chart": chart, "network": network,
         "clusters": clusters, "folder": folder, "download": download, "reset": reset, "story": book,
         "explorer": monitor, "team": person, "forecast": forecast, "calendar": calendar}


def to_svg(grid):
    rects = []
    for y in range(N):
        x = 0
        while x < N:
            c = grid.g[y, x]
            if c == ".":
                x += 1
                continue
            run = 1
            while x + run < N and grid.g[y, x + run] == c:
                run += 1
            rects.append(f'<rect x="{x}" y="{y}" width="{run}" height="1" fill="{COLORS[c]}"/>')
            x += run
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {N} {N}" shape-rendering="crispEdges">'
            + "".join(rects) + "</svg>\n")


def to_image(grid, scale):
    rgba = np.zeros((N, N, 4), dtype=np.uint8)
    for code, hexc in COLORS.items():
        rgba[grid.g == code] = [int(hexc[i:i + 2], 16) for i in (1, 3, 5)] + [255]
    return Image.fromarray(rgba, "RGBA").resize((N * scale, N * scale), Image.Resampling.NEAREST)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name, draw in ICONS.items():
        (OUT / f"{name}.svg").write_text(to_svg(draw()))
    mark = magnifier()
    (OUT.parent / "favicon.svg").write_text(to_svg(mark))
    to_image(mark, 4).save(FAVICON / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48), (64, 64)])
    if len(sys.argv) > 1:  # optional preview sheet: python -m dashboard.website.art.icons preview.png
        sheet = Image.new("RGBA", (len(ICONS) * 72, 72), (247, 229, 188, 255))
        for i, draw in enumerate(ICONS.values()):
            sheet.alpha_composite(to_image(draw(), 4), (i * 72 + 4, 4))
        sheet.save(sys.argv[1])
    print(f"{len(ICONS)} icons written to {OUT}")
