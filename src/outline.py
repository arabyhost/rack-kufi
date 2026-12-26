"""Turns cells into TrueType outlines.

A drawing is a dict {(x, y): shape}. '#' is a full cell; ◢ ◣ ◤ ◥ are half cells,
for slanted strokes. Neighbouring cells melt into one outline, then its corners
are rounded.
"""
from math import hypot

CELL = {'#': ((0, 0), (0, 1), (1, 1), (1, 0)), '◢': ((0, 0), (1, 1), (1, 0)), '◣': ((0, 0), (0, 1), (1, 0)),
        '◤': ((0, 0), (0, 1), (1, 1)), '◥': ((0, 1), (1, 1), (1, 0))}


def loops(cells):
    """The outlines of a drawing, as lists of grid points, clockwise outside."""
    edges = {}
    for (x, y), shape in cells.items():
        pts = [(x + a, y + b) for a, b in CELL[shape]]
        for a, b in zip(pts, pts[1:] + pts[:1]):
            if (b, a) in edges:
                del edges[(b, a)]
            else:
                edges[(a, b)] = True
    start = {}
    for a, b in edges:
        start.setdefault(a, []).append(b)
    out = []
    while start:
        first = min(start)
        path, here, came = [first], first, None
        while True:
            nexts = start[here]
            if len(nexts) == 1 or came is None:
                nxt = nexts.pop(0)
            else:  # two outlines touch in one point: turn right, so that they stay two
                dx, dy = here[0] - came[0], here[1] - came[1]
                nxt = min(nexts, key=lambda n: dx * (n[1] - here[1]) - dy * (n[0] - here[0]))
                nexts.remove(nxt)
            if not nexts:
                del start[here]
            came, here = here, nxt
            if here == first:
                break
            path.append(here)
        n = len(path)
        out.append([p for i, p in enumerate(path) if (p[0] - path[i - 1][0]) * (path[(i + 1) % n][1] - p[1])
                    != (p[1] - path[i - 1][1]) * (path[(i + 1) % n][0] - p[0])])
    return out


def draw(pen, cells, radius, place):
    """radius(point, outside, shortest edge) in cells; place(x, y) gives font units."""
    for path in loops(cells):
        n = len(path)
        pts = []
        for i, p in enumerate(path):
            a, b = path[i - 1], path[(i + 1) % n]
            va, vb = (a[0] - p[0], a[1] - p[1]), (b[0] - p[0], b[1] - p[1])
            la, lb = hypot(*va), hypot(*vb)
            cross = (p[0] - a[0]) * (b[1] - p[1]) - (p[1] - a[1]) * (b[0] - p[0])
            r = min(radius(p, cross < 0, min(la, lb)), la / 2, lb / 2)
            if va[0] * vb[0] + va[1] * vb[1] > .5 * la * lb:  # a sharp corner keeps its shape
                r = min(r, .4)
            if r <= 0:
                pts.append([place(*p)])
            else:
                pts.append([place(p[0] + va[0] / la * r, p[1] + va[1] / la * r), place(*p), place(p[0] + vb[0] / lb * r, p[1] + vb[1] / lb * r)])
        begin = pts[0][-1]
        pen.moveTo(begin)
        for q in pts[1:]:
            pen.lineTo(q[0])
            if len(q) == 3:
                pen.qCurveTo(q[1], q[2])
        if len(pts[0]) == 3:
            pen.lineTo(pts[0][0])
            pen.qCurveTo(pts[0][1], pts[0][2])
        pen.closePath()
