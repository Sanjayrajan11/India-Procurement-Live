"""Original isometric miniature scenes for the India Procurement Monitor premium edition.

Every shape is drawn here in code (no stock art, no AI images, no brands). Consistent camera
(true isometric), single light from the upper left, one colour grade. Output: SVG strings.
Run:  python scenes.py <out_dir>   -> <name>.svg for each scene
"""
import math, os, sys

S = 11.0                 # px per world unit
CX, CY = 240.0, 150.0    # screen position of world origin (back corner of the tile)
W, H = 480, 430          # viewBox

# colour grade
NAVY, GRAPH, TEAL, CYAN, AMBER, RED = "#16213A", "#26324D", "#14B8A6", "#22D3EE", "#F59E0B", "#EF4444"
SKIN = ["#C68A5E", "#8D5A3B", "#E0B48A", "#A86F48"]


def P(x, y, z=0.0):
    return (CX + (x - y) * 0.8660254 * S, CY + (x + y) * 0.5 * S - z * S)


def hx(c):
    c = c.lstrip("#"); return [int(c[i:i + 2], 16) for i in (0, 2, 4)]


def shade(c, f):
    r = hx(c)
    r = [min(255, int(v + (255 - v) * f)) if f > 0 else int(v * (1 + f)) for v in r]
    return "#%02X%02X%02X" % tuple(r)


def poly(pts, fill, extra=""):
    return '<polygon points="%s" fill="%s"%s/>' % (" ".join("%.1f,%.1f" % p for p in pts), fill, extra)


class Scene:
    def __init__(self):
        self.items = []          # (depth, svg)

    def add(self, depth, svg):
        self.items.append((depth, svg))

    # ---------- primitives ----------
    def box(self, x, y, z, w, d, h, c, top=None, depth=None, ribs=0, windows=0, glow=False):
        top_c = top or shade(c, 0.18)
        s = []
        s.append(poly([P(x, y + d, z), P(x + w, y + d, z), P(x + w, y + d, z + h), P(x, y + d, z + h)], c))
        s.append(poly([P(x + w, y, z), P(x + w, y + d, z), P(x + w, y + d, z + h), P(x + w, y, z + h)], shade(c, -0.32)))
        s.append(poly([P(x, y, z + h), P(x + w, y, z + h), P(x + w, y + d, z + h), P(x, y + d, z + h)], top_c))
        if ribs:                                     # container ribs on the long face
            for i in range(1, ribs):
                a, b = P(x + w * i / ribs, y + d, z + 0.15), P(x + w * i / ribs, y + d, z + h - 0.15)
                s.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="0.8"/>' % (*a, *b, shade(c, -0.22)))
        if windows:                                   # rows of lit windows on both faces
            for fl in range(windows):
                zz = z + 0.8 + fl * (h - 1.2) / max(windows, 1)
                for i in range(int(w // 1.6)):
                    xx = x + 0.6 + i * 1.6
                    q = [P(xx, y + d, zz), P(xx + 0.8, y + d, zz), P(xx + 0.8, y + d, zz + 0.7), P(xx, y + d, zz + 0.7)]
                    s.append(poly(q, CYAN if (i + fl) % 3 else "#FDE68A", ' opacity="0.75"'))
                for i in range(int(d // 1.6)):
                    yy = y + 0.6 + i * 1.6
                    q = [P(x + w, yy, zz), P(x + w, yy + 0.8, zz), P(x + w, yy + 0.8, zz + 0.7), P(x + w, yy, zz + 0.7)]
                    s.append(poly(q, CYAN, ' opacity="0.45"'))
        self.add(depth if depth is not None else x + y + (w + d) / 2 + z * 0.01, "".join(s))

    def cyl(self, x, y, z, r, h, c, depth=None, top=None):
        (sx, sy) = P(x, y, z)
        (tx, ty) = P(x, y, z + h)
        rx, ry = r * S * 1.2247, r * S * 0.7071
        gid = "g%d" % len(self.items)
        s = ('<defs><linearGradient id="%s" x1="0" x2="1"><stop offset="0" stop-color="%s"/><stop offset="0.45" stop-color="%s"/>'
             '<stop offset="1" stop-color="%s"/></linearGradient></defs>' % (gid, shade(c, 0.1), c, shade(c, -0.4)))
        s += '<path d="M%.1f %.1f L%.1f %.1f A%.1f %.1f 0 0 0 %.1f %.1f L%.1f %.1f Z" fill="url(#%s)"/>' % (
            tx - rx, ty, sx - rx, sy, rx, ry, sx + rx, sy, tx + rx, ty, gid)
        s += '<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="%s"/>' % (tx, ty, rx, ry, top or shade(c, 0.25))
        self.add(depth if depth is not None else x + y, s)

    def person(self, x, y, shirt, hat=None, skin=0, depth=None, laptop=False):
        bx, by = P(x, y, 0)
        k = S / 11.0
        s = '<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="#000" opacity="0.28"/>' % (bx + 2 * k, by, 5 * k, 2 * k)
        s += '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="1" fill="#1E293B"/>' % (bx - 3 * k, by - 9 * k, 2.4 * k, 9 * k)
        s += '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="1" fill="#0F172A"/>' % (bx + 0.6 * k, by - 9 * k, 2.4 * k, 9 * k)
        s += '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%.1f" fill="%s"/>' % (bx - 4 * k, by - 19 * k, 8 * k, 11 * k, 2.5 * k, shirt)
        s += '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="1" fill="%s"/>' % (bx + 1.5 * k, by - 19 * k, 2.5 * k, 11 * k, shade(shirt, -0.3))
        s += '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (bx, by - 23 * k, 3.6 * k, SKIN[skin % 4])
        if hat:
            s += '<path d="M%.1f %.1f A%.1f %.1f 0 0 1 %.1f %.1f Z" fill="%s"/>' % (bx - 4.2 * k, by - 23.5 * k, 4.2 * k, 4 * k, bx + 4.2 * k, by - 23.5 * k, hat)
            s += '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/>' % (bx - 5 * k, by - 24 * k, 10 * k, 1.2 * k, shade(hat, -0.2))
        else:
            s += '<path d="M%.1f %.1f A%.1f %.1f 0 0 1 %.1f %.1f Z" fill="#1F2937"/>' % (bx - 3.7 * k, by - 23.5 * k, 3.7 * k, 3.4 * k, bx + 3.7 * k, by - 23.5 * k)
        if laptop:
            s += '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#CBD5E1"/>' % (bx - 6 * k, by - 15 * k, 7 * k, 5 * k)
            s += '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" opacity="0.85"/>' % (bx - 5.4 * k, by - 14.4 * k, 5.8 * k, 3.6 * k, CYAN)
        self.add(depth if depth is not None else x + y + 0.5, s)

    def line3(self, pts, c, wdt=1.2, depth=0, extra=""):
        sp = [P(*p) for p in pts]
        self.add(depth, '<polyline points="%s" fill="none" stroke="%s" stroke-width="%.1f" stroke-linecap="round" stroke-linejoin="round"%s/>' % (
            " ".join("%.1f,%.1f" % q for q in sp), c, wdt, extra))

    def flat(self, pts, c, depth=-50, extra=""):
        self.add(depth, poly([P(*p) for p in pts], c, extra))

    def tree(self, x, y, h=3.0, depth=None):
        bx, by = P(x, y, 0)
        tx, ty = P(x, y, h)
        k = S / 11.0
        s = '<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="#000" opacity="0.25"/>' % (bx + 3 * k, by, 7 * k, 2.6 * k)
        s += '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#5B4636"/>' % (bx - 1 * k, by - 9 * k, 2 * k, 9 * k)
        s += '<path d="M%.1f %.1f L%.1f %.1f L%.1f %.1f Z" fill="#0F766E"/>' % (tx, ty - 6 * k, bx - 8 * k, by - 7 * k, bx + 8 * k, by - 7 * k)
        s += '<path d="M%.1f %.1f L%.1f %.1f L%.1f %.1f Z" fill="#115E59"/>' % (tx, ty - 6 * k, bx, by - 7 * k, bx + 8 * k, by - 7 * k)
        self.add(depth if depth is not None else x + y + 0.4, s)

    def cone(self, x, y):
        bx, by = P(x, y, 0)
        self.add(x + y + 0.3, '<path d="M%.1f %.1f L%.1f %.1f L%.1f %.1f Z" fill="%s"/><rect x="%.1f" y="%.1f" width="5" height="1.4" fill="#FFF"/>' % (
            bx, by - 9, bx - 3.5, by, bx + 3.5, by, "#F97316", bx - 2.5, by - 5))

    def road(self, x0, y0, x1, y1, width=3.0, axis="x"):
        if axis == "x":
            pts = [(x0, y0, 0.01), (x1, y0, 0.01), (x1, y0 + width, 0.01), (x0, y0 + width, 0.01)]
            dash = [(x0 + 0.5, y0 + width / 2, 0.02), (x1 - 0.5, y0 + width / 2, 0.02)]
        else:
            pts = [(x0, y0, 0.01), (x0 + width, y0, 0.01), (x0 + width, y1, 0.01), (x0, y1, 0.01)]
            dash = [(x0 + width / 2, y0 + 0.5, 0.02), (x0 + width / 2, y1 - 0.5, 0.02)]
        self.flat(pts, "#0B1220", depth=-40)
        self.line3(dash, "#FBBF24", 1.0, depth=-39, extra=' stroke-dasharray="5 5" opacity="0.8"')

    def truck(self, x, y, body=TEAL, depth=None):
        d0 = depth if depth is not None else x + y
        self.box(x, y, 0.5, 5.2, 2.0, 2.3, body, depth=d0, ribs=6)
        self.box(x + 5.4, y + 0.1, 0.5, 1.6, 1.8, 1.8, "#E2E8F0", depth=d0 + 0.6)
        q = [P(x + 7.0, y + 0.4, 1.4), P(x + 7.0, y + 1.6, 1.4), P(x + 7.0, y + 1.6, 2.1), P(x + 7.0, y + 0.4, 2.1)]
        self.add(d0 + 0.7, poly(q, "#0EA5E9", ' opacity="0.8"'))
        for wx in (x + 1.0, x + 4.0, x + 6.2):
            cx_, cy_ = P(wx, y + 2.0, 0.4)
            self.add(d0 + 0.8, '<ellipse cx="%.1f" cy="%.1f" rx="4" ry="4.4" fill="#0B1220"/><ellipse cx="%.1f" cy="%.1f" rx="1.6" ry="1.8" fill="#64748B"/>' % (cx_, cy_, cx_, cy_))

    def svg(self, title):
        body = "".join(s for _, s in sorted(self.items, key=lambda t: t[0]))
        defs = ('<defs><radialGradient id="sh" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="#000" stop-opacity="0.55"/>'
                '<stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>'
                '<linearGradient id="tt" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#22304F"/><stop offset="1" stop-color="#151F36"/></linearGradient></defs>')
        return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="40 40 400 360" width="400" height="360"><title>%s</title>%s%s</svg>'
                % (title, defs, body))


def tile(sc, n=20.0):
    sx, sy = P(n / 2, n / 2, -1.6)
    sc.add(-100, '<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="url(#sh)"/>' % (sx, sy + 34, n * S * 0.95, n * S * 0.36))
    sc.box(0, 0, -1.4, n, n, 1.4, NAVY, top="url(#tt)", depth=-90)
    for i in range(1, int(n)):                       # faint survey grid
        sc.line3([(i, 0, 0.005), (i, n, 0.005)], "#2B3A5C", 0.5, depth=-80)
        sc.line3([(0, i, 0.005), (n, i, 0.005)], "#2B3A5C", 0.5, depth=-80)
    sc.line3([(0, n, 0), (n, n, 0), (n, 0, 0)], CYAN, 1.2, depth=-79, extra=' opacity="0.7"')
    sc.line3([(0, n, 0), (0, 0, 0), (n, 0, 0)], CYAN, 0.8, depth=-79, extra=' opacity="0.25"')


def crane(sc, x, y, h=13.0, jib=11.0):
    d = x + y + 0.2
    sc.box(x - 0.6, y - 0.6, 0, 2.2, 2.2, 0.6, "#334155", depth=d)
    for i in range(int(h)):
        sc.box(x, y, 0.6 + i, 1.0, 1.0, 0.92, AMBER, depth=d + 0.01 * i)
    sc.box(x - 2.5, y, 0.6 + h, jib + 2.5, 1.0, 0.7, AMBER, depth=d + 0.3)
    sc.box(x - 2.6, y - 0.2, 0.6 + h - 1.2, 1.6, 1.4, 1.2, "#475569", depth=d + 0.31)
    sc.box(x + 0.1, y + 0.1, 1.3 + h, 0.8, 0.8, 1.6, AMBER, depth=d + 0.32)
    sc.line3([(x + 0.5, y + 0.5, 2.9 + h), (x + jib, y + 0.5, 1.3 + h)], "#FCD34D", 0.8, depth=d + 0.33)
    sc.line3([(x + jib * 0.75, y + 0.5, 0.6 + h), (x + jib * 0.75, y + 0.5, 5.2)], "#CBD5E1", 0.7, depth=d + 0.34)
    sc.box(x + jib * 0.75 - 0.8, y - 0.3, 3.8, 1.6, 1.6, 1.4, "#64748B", depth=d + 0.35)


def site_building(sc, x, y, floors=4):
    for f in range(floors):
        z = f * 2.6
        sc.box(x, y, z, 6, 5, 0.35, "#94A3B8", depth=x + y + 5 + f * 0.01)
        if f < floors - 1:
            for cx_, cy_ in [(x, y), (x + 5.6, y), (x, y + 4.6), (x + 5.6, y + 4.6), (x + 2.8, y + 4.6)]:
                sc.box(cx_, cy_, z + 0.35, 0.4, 0.4, 2.25, "#CBD5E1", depth=x + y + 5 + f * 0.01 + 0.005)
    sc.line3([(x + 6.3, y + 5.3, 0), (x + 6.3, y + 5.3, floors * 2.6 - 1.5)], "#F59E0B", 0.8, depth=x + y + 12)
    sc.line3([(x + 0.0, y + 5.3, 0), (x + 0.0, y + 5.3, floors * 2.6 - 1.5)], "#F59E0B", 0.8, depth=x + y + 12)
    for f in range(1, floors):
        sc.line3([(x, y + 5.3, f * 2.6 - 0.3), (x + 6.3, y + 5.3, f * 2.6 - 0.3)], "#F59E0B", 0.8, depth=x + y + 12)


def excavator(sc, x, y):
    d = x + y + 1
    sc.box(x, y, 0, 4.2, 0.8, 0.8, "#1F2937", depth=d)
    sc.box(x, y + 2.0, 0, 4.2, 0.8, 0.8, "#1F2937", depth=d + 0.1)
    sc.box(x + 0.6, y + 0.4, 0.8, 3.0, 2.2, 1.4, AMBER, depth=d + 0.2)
    sc.box(x + 0.7, y + 0.5, 2.2, 1.4, 1.6, 1.3, "#FBBF24", depth=d + 0.3)
    sc.line3([(x + 3.4, y + 1.5, 2.0), (x + 5.6, y + 1.5, 4.0), (x + 7.0, y + 1.5, 1.4)], AMBER, 3.0, depth=d + 0.4)
    bx, by = P(x + 7.0, y + 1.5, 1.4)
    sc.add(d + 0.45, '<path d="M%.1f %.1f l5 -2 l2 7 l-8 2 Z" fill="#B45309"/>' % (bx - 3, by - 2))


def scene_works():
    sc = Scene(); tile(sc)
    sc.road(0, 15, 20, 0, 3.2, "x")
    site_building(sc, 2.0, 2.0, 4)
    crane(sc, 11.5, 3.0)
    excavator(sc, 10.0, 9.5)
    sc.box(4.0, 10.5, 0, 3.0, 2.0, 0.9, "#78716C", depth=17)          # aggregate heap base
    for i, (px, py) in enumerate([(9.0, 12.6), (14.5, 12.2), (7.2, 9.3), (16.2, 8.0)]):
        sc.person(px, py, "#F59E0B", hat="#F8FAFC", skin=i)
    for cx_ in (3, 6, 9, 12):
        sc.cone(cx_, 14.4)
    sc.tree(18.2, 2.0); sc.tree(18.5, 5.0, 2.6)
    sc.truck(12.0, 15.6, body="#475569", depth=30)
    return sc.svg("Works: construction site (illustration)")


def scene_goods():
    sc = Scene(); tile(sc)
    sc.road(0, 15.5, 20, 0, 3.2, "x")
    sc.box(1.5, 1.5, 0, 9.0, 7.0, 4.2, "#334155", depth=12)
    roof = [P(1.5, 1.5, 4.2), P(10.5, 1.5, 4.2), P(10.5, 5.0, 5.8), P(1.5, 5.0, 5.8)]
    roof2 = [P(1.5, 5.0, 5.8), P(10.5, 5.0, 5.8), P(10.5, 8.5, 4.2), P(1.5, 8.5, 4.2)]
    gab = [P(10.5, 1.5, 4.2), P(10.5, 5.0, 5.8), P(10.5, 8.5, 4.2)]
    sc.add(12.1, poly(roof, "#475569") + poly(roof2, "#3B4A63") + poly(gab, "#1E293B"))
    for i in range(3):
        q = [P(2.4 + i * 2.8, 8.5, 0.05), P(4.4 + i * 2.8, 8.5, 0.05), P(4.4 + i * 2.8, 8.5, 2.6), P(2.4 + i * 2.8, 8.5, 2.6)]
        sc.add(12.2, poly(q, "#0F172A") + "".join('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#334155" stroke-width="0.7"/>' % (*P(2.4 + i * 2.8, 8.5, z), *P(4.4 + i * 2.8, 8.5, z)) for z in (0.6, 1.2, 1.8, 2.4)))
    q = [P(10.5, 2.5, 3.0), P(10.5, 7.5, 3.0), P(10.5, 7.5, 3.6), P(10.5, 2.5, 3.6)]
    sc.add(12.3, poly(q, CYAN, ' opacity="0.55"'))
    cols = [TEAL, "#1D4ED8", AMBER, "#0F766E", "#334155"]
    for i in range(3):
        sc.box(12.5, 1.0 + i * 2.6, 0, 6.0, 2.4, 2.5, cols[i], ribs=8)
    sc.box(12.5, 1.0, 2.5, 6.0, 2.4, 2.5, cols[3], ribs=8)
    for i in range(3):                                    # pallets with cartons
        for j in range(2):
            sc.box(2.0 + i * 2.2, 10.3 + j * 0.1, 0, 1.6, 1.6, 0.25, "#92400E", depth=12 + 10.3 + i)
            sc.box(2.1 + i * 2.2, 10.4, 0.25, 1.4, 1.4, 1.1 + 0.4 * ((i + j) % 2), "#C08A4E", depth=12.1 + 10.3 + i)
    # forklift
    sc.box(9.0, 11.0, 0.3, 2.0, 1.4, 1.2, AMBER, depth=21)
    sc.line3([(8.8, 11.2, 0.3), (8.8, 11.2, 3.0)], "#1F2937", 1.6, depth=21.1)
    sc.line3([(8.8, 12.2, 0.3), (8.8, 12.2, 3.0)], "#1F2937", 1.6, depth=21.1)
    sc.line3([(8.8, 11.4, 0.4), (7.4, 11.4, 0.4)], "#94A3B8", 1.4, depth=21.2)
    sc.line3([(8.8, 12.0, 0.4), (7.4, 12.0, 0.4)], "#94A3B8", 1.4, depth=21.2)
    sc.person(10.0, 11.8, "#F59E0B", hat="#FBBF24", skin=1, depth=21.3)
    sc.person(5.5, 13.3, TEAL, hat="#F8FAFC", skin=2)
    sc.person(14.0, 9.8, "#F59E0B", hat="#F8FAFC", skin=0)
    sc.truck(2.0, 16.0, body=TEAL, depth=30); sc.truck(11.5, 16.0, body="#1D4ED8", depth=31)
    return sc.svg("Goods: warehouse and logistics (illustration)")


def desk(sc, x, y, w=3.2, d=1.6, screen=True):
    dd = x + y + 1
    sc.box(x, y, 0, w, d, 1.3, "#475569", depth=dd)
    if screen:
        sc.box(x + 0.5, y + 0.2, 1.3, 1.4, 0.9, 0.08, "#CBD5E1", depth=dd + 0.1)
        q = [P(x + 0.5, y + 0.25, 1.4), P(x + 1.9, y + 0.25, 1.4), P(x + 1.9, y + 0.25, 2.4), P(x + 0.5, y + 0.25, 2.4)]
        sc.add(dd + 0.11, poly(q, CYAN, ' opacity="0.85"'))
    sc.box(x + 2.2, y + 0.4, 1.3, 0.8, 1.0, 0.35, "#F8FAFC", depth=dd + 0.12)


def scene_consulting():
    sc = Scene(); tile(sc)
    sc.flat([(1, 1, 0.01), (19, 1, 0.01), (19, 13, 0.01), (1, 13, 0.01)], "#1C2945", depth=-45)
    # presentation wall with a chart
    sc.box(1.0, 1.0, 0, 11.0, 0.5, 5.6, "#1E293B", depth=2)
    q = [P(2.0, 1.5, 1.4), P(10.5, 1.5, 1.4), P(10.5, 1.5, 5.0), P(2.0, 1.5, 5.0)]
    bars = "".join(poly([P(2.8 + i * 1.5, 1.52, 1.8), P(3.7 + i * 1.5, 1.52, 1.8), P(3.7 + i * 1.5, 1.52, 1.8 + hh), P(2.8 + i * 1.5, 1.52, 1.8 + hh)], c)
                   for i, (hh, c) in enumerate([(1.2, TEAL), (1.9, CYAN), (1.5, TEAL), (2.6, CYAN), (2.1, AMBER)]))
    sc.add(2.1, poly(q, "#0B1220") + bars)
    # meeting table with people
    sc.cyl(7.0, 7.0, 0, 2.8, 1.3, "#64748B", depth=14)
    sc.box(5.8, 6.2, 1.3, 1.2, 0.9, 0.3, "#F8FAFC", depth=14.1)
    sc.box(7.6, 7.2, 1.3, 1.1, 0.8, 0.25, "#E2E8F0", depth=14.1)
    for i, (px, py) in enumerate([(4.0, 7.5), (7.2, 10.3), (9.9, 8.3), (6.0, 4.4)]):
        sc.person(px, py, ["#1E3A8A", "#334155", "#0F766E", "#1E3A8A"][i], skin=i, depth=14.5 if py > 6 else 13.5)
    # desks
    for i in range(3):
        desk(sc, 13.0, 2.0 + i * 3.2)
        sc.person(16.8, 2.9 + i * 3.2, "#334155", skin=i + 1)
    # document stacks + briefcase
    for i, hh in enumerate([0.9, 1.4, 0.6]):
        sc.box(2.0 + i * 1.3, 14.5, 0, 1.0, 1.3, hh, "#F1F5F9", depth=17 + i)
    sc.box(7.0, 15.0, 0, 1.8, 0.7, 1.2, "#7C2D12", depth=22)
    sc.tree(18.0, 15.5, 2.4); sc.tree(1.6, 11.0, 2.0)
    return sc.svg("Consultant services: advisory team (illustration)")


def rack(sc, x, y, h=5.0):
    sc.box(x, y, 0, 1.6, 1.6, h, "#1E293B", depth=x + y + 1.6)
    for i in range(int(h / 0.6)):
        a = P(x + 0.2, y + 1.6, 0.4 + i * 0.6)
        b = P(x + 1.4, y + 1.6, 0.4 + i * 0.6)
        col = CYAN if i % 3 else "#34D399"
        sc.add(x + y + 1.61, '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1.1" opacity="0.9"/>' % (*a, *b, col))


def scene_services():
    sc = Scene(); tile(sc)
    sc.road(16.0, 0, 0, 20, 3.0, "y")
    sc.flat([(1, 1, 0.01), (14, 1, 0.01), (14, 9, 0.01), (1, 9, 0.01)], "#1C2945", depth=-45)
    for i in range(5):
        rack(sc, 2.0 + i * 2.2, 2.0)
    for i in range(5):
        rack(sc, 2.0 + i * 2.2, 5.6, 4.2)
    sc.line3([(2.8, 2.0, 5.6), (11.6, 2.0, 5.6)], "#0EA5E9", 1.4, depth=30, extra=' opacity="0.6"')
    sc.box(10.5, 11.0, 0, 3.0, 2.4, 2.2, "#475569", depth=24)         # cooling / generator unit
    sc.cyl(11.5, 12.2, 2.2, 0.8, 0.3, "#94A3B8", depth=24.2)
    # antenna mast with dish
    sc.line3([(4.0, 13.0, 0), (4.0, 13.0, 8.5)], "#CBD5E1", 1.6, depth=18)
    dx, dy = P(4.0, 13.0, 8.0)
    sc.add(18.1, '<ellipse cx="%.1f" cy="%.1f" rx="6" ry="9" fill="#E2E8F0" transform="rotate(-25 %.1f %.1f)"/>' % (dx - 6, dy, dx - 6, dy))
    sc.add(18.2, '<circle cx="%.1f" cy="%.1f" r="2.2" fill="%s"/>' % (dx, dy - 6, RED))
    # service van
    sc.box(16.4, 12.0, 0.5, 2.2, 4.5, 2.2, "#E2E8F0", depth=31)
    sc.box(16.4, 16.5, 0.5, 2.2, 1.0, 1.6, "#CBD5E1", depth=31.2)
    q = [P(16.4, 13.2, 1.3), P(16.4, 15.8, 1.3), P(16.4, 15.8, 2.2), P(16.4, 13.2, 2.2)]
    sc.add(31.3, poly(q, TEAL))
    for i, (px, py) in enumerate([(8.0, 10.6), (13.5, 9.6), (6.5, 15.5)]):
        sc.person(px, py, TEAL, hat="#F8FAFC" if i == 2 else None, skin=i + 2, laptop=(i == 0))
    sc.tree(9.5, 17.5, 2.4); sc.tree(12.5, 17.8, 2.8)
    return sc.svg("Non-consulting services: field and facility services (illustration)")


def scene_ecosystem():
    sc = Scene(); tile(sc)
    sc.road(0, 9.0, 20, 0, 2.4, "x"); sc.road(9.0, 0, 0, 20, 2.4, "y")
    site_building(sc, 1.5, 1.5, 3)
    crane(sc, 6.5, 1.0, h=10.0, jib=6.0)
    sc.box(12.5, 1.5, 0, 6.0, 5.0, 3.2, "#334155", depth=14)
    rf = [P(12.5, 1.5, 3.2), P(18.5, 1.5, 3.2), P(18.5, 4.0, 4.4), P(12.5, 4.0, 4.4)]
    rf2 = [P(12.5, 4.0, 4.4), P(18.5, 4.0, 4.4), P(18.5, 6.5, 3.2), P(12.5, 6.5, 3.2)]
    sc.add(14.1, poly(rf, "#475569") + poly(rf2, "#3B4A63") + poly([P(18.5, 1.5, 3.2), P(18.5, 4.0, 4.4), P(18.5, 6.5, 3.2)], "#1E293B"))
    sc.truck(12.0, 7.0, body=TEAL, depth=21)
    for i in range(3):
        rack(sc, 2.0 + i * 2.0, 13.0, 4.0)
    sc.cyl(15.5, 15.5, 0, 2.2, 1.2, "#64748B", depth=31)
    for i, (px, py, c, hat) in enumerate([(14.0, 13.4, "#1E3A8A", None), (17.4, 14.2, "#0F766E", None), (15.0, 18.3, "#334155", None),
                                          (4.5, 7.5, AMBER, "#F8FAFC"), (7.5, 17.5, TEAL, None)]):
        sc.person(px, py, c, hat=hat, skin=i)
    sc.tree(18.6, 9.0 + 3.0, 2.4); sc.tree(1.0, 18.5, 2.2)
    return sc.svg("All categories: procurement ecosystem (illustration)")


def scene_review():
    sc = Scene(); tile(sc)
    sc.flat([(1, 1, 0.01), (19, 1, 0.01), (19, 19, 0.01), (1, 19, 0.01)], "#1C2945", depth=-45)
    sc.box(3.0, 3.0, 0, 9.0, 5.0, 1.4, "#475569", depth=12)       # review table
    for i in range(4):
        sc.box(3.6 + i * 2.1, 3.6, 1.4, 1.6, 2.2, 0.15 + 0.25 * (i % 3), "#F1F5F9", depth=12.2 + i * 0.01)
        for j in range(3):
            a, b = P(3.8 + i * 2.1, 4.0 + j * 0.6, 1.6 + 0.25 * (i % 3)), P(5.0 + i * 2.1, 4.0 + j * 0.6, 1.6 + 0.25 * (i % 3))
            sc.add(12.3 + i * 0.01, '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#94A3B8" stroke-width="0.8"/>' % (*a, *b))
    # magnifier over the documents
    mx, my = P(8.0, 5.0, 4.2)
    sc.add(13, '<circle cx="%.1f" cy="%.1f" r="22" fill="%s" fill-opacity="0.18" stroke="#E2E8F0" stroke-width="4"/>'
                '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#B45309" stroke-width="7" stroke-linecap="round"/>' % (
                    mx, my, CYAN, mx + 16, my + 16, mx + 34, my + 34))
    # signal flags (amber = review signal, never a verdict)
    for i, (fx, fy, c) in enumerate([(14.5, 3.0, AMBER), (16.0, 6.0, AMBER), (14.0, 9.0, RED)]):
        sc.line3([(fx, fy, 0), (fx, fy, 3.2)], "#CBD5E1", 1.3, depth=fx + fy)
        tx, ty = P(fx, fy, 3.2)
        sc.add(fx + fy + 0.01, '<path d="M%.1f %.1f l12 3 l-12 4 Z" fill="%s"/>' % (tx, ty, c))
    desk(sc, 4.0, 12.0)
    desk(sc, 9.0, 13.5)
    for i, (px, py, c) in enumerate([(3.0, 9.6, "#1E3A8A"), (8.6, 9.8, "#334155"), (12.3, 8.0, "#0F766E"), (7.6, 14.8, "#1E3A8A")]):
        sc.person(px, py, c, skin=i)
    for i, hh in enumerate([1.0, 1.6, 2.2, 1.3]):
        sc.box(14.0 + i * 1.2, 14.0, 0, 0.9, 3.0, hh, "#CBD5E1", depth=28 + i)
    sc.tree(18.4, 18.0, 2.2)
    return sc.svg("Review desk: signals to examine, not verdicts (illustration)")


def scene_datahub():
    sc = Scene(); tile(sc)
    sc.flat([(1, 1, 0.01), (19, 1, 0.01), (19, 19, 0.01), (1, 19, 0.01)], "#1C2945", depth=-45)
    # source building (open data publisher)
    sc.box(1.5, 1.5, 0, 5.0, 4.0, 6.0, "#334155", windows=4, depth=8)
    # pipeline
    for pts in [[(6.5, 3.5, 1.0), (10.0, 3.5, 1.0), (10.0, 8.0, 1.0)], [(10.0, 11.5, 1.0), (10.0, 14.5, 1.0), (14.0, 14.5, 1.0)]]:
        sc.line3(pts, "#0E7490", 6.0, depth=9)
        sc.line3(pts, CYAN, 2.0, depth=9.1, extra=' stroke-dasharray="3 7" opacity="0.9"')
    # database stack
    for i in range(3):
        sc.cyl(10.0, 9.8, i * 1.3, 2.2, 1.1, "#1E3A8A" if i % 2 else "#1D4ED8", depth=20 + i * 0.1, top="#3B82F6")
    # dashboard screen
    sc.box(14.0, 12.5, 0, 4.0, 1.0, 0.6, "#334155", depth=27)
    sc.line3([(16.0, 13.0, 0.6), (16.0, 13.0, 2.0)], "#94A3B8", 2.0, depth=27.1)
    q = [P(14.0, 13.0, 2.0), P(18.5, 13.0, 2.0), P(18.5, 13.0, 5.4), P(14.0, 13.0, 5.4)]
    bars = "".join(poly([P(14.6 + i * 0.9, 13.02, 2.4), P(15.2 + i * 0.9, 13.02, 2.4), P(15.2 + i * 0.9, 13.02, 2.4 + hh), P(14.6 + i * 0.9, 13.02, 2.4 + hh)], c)
                   for i, (hh, c) in enumerate([(0.8, TEAL), (1.5, CYAN), (1.1, TEAL), (2.4, CYAN), (1.8, "#34D399")]))
    sc.add(27.2, poly(q, "#0B1220") + bars)
    sc.person(12.5, 16.5, "#0F766E", skin=1, laptop=True)
    sc.person(7.0, 10.0, "#1E3A8A", skin=2)
    tx, ty = P(10.0, 9.8, 5.2)                                       # status check badge
    sc.add(40, '<circle cx="%.1f" cy="%.1f" r="9" fill="#10B981"/><path d="M%.1f %.1f l3.5 3.5 l6 -7" stroke="#FFF" stroke-width="2.4" fill="none"/>' % (
        tx + 24, ty - 6, tx + 19.5, ty - 6))
    sc.tree(17.5, 3.0, 2.6); sc.tree(3.0, 17.0, 2.2)
    return sc.svg("Data pipeline: source, database, dashboard (illustration)")


SCENES = {"works": scene_works, "goods": scene_goods, "consulting": scene_consulting, "services": scene_services,
          "ecosystem": scene_ecosystem, "review": scene_review, "datahub": scene_datahub}

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "scenes"
    os.makedirs(out, exist_ok=True)
    for k, f in SCENES.items():
        open(os.path.join(out, k + ".svg"), "w").write(f())
    print("written", len(SCENES))
