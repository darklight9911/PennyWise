"""Read art/penny.svg (the standing Penny) into Rive RML shapes.

The SVG is plain data: <g>, <path>, <ellipse> and <circle> with fill,
stroke, stroke-width and translate/scale/matrix transforms. Every element
becomes one item; items are grouped into movable parts by their index (see
PARTS), and the single body-and-arms outline is replaced by a torso and two
arms (split_body) so the arms can move on their own.
"""
import math
import re
import xml.etree.ElementTree as ET

from panda import parse_path, f  # same path parser and number format

NS = "{http://www.w3.org/2000/svg}"
NUM = re.compile(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?")


def mul(a, b):
    """Compose two 2D affine matrices (a after b)."""
    a1, b1, c1, d1, e1, f1 = a
    a2, b2, c2, d2, e2, f2 = b
    return (a1 * a2 + c1 * b2, b1 * a2 + d1 * b2, a1 * c2 + c1 * d2, b1 * c2 + d1 * d2,
            a1 * e2 + c1 * f2 + e1, b1 * e2 + d1 * f2 + f1)


def parse_transform(t):
    m = (1, 0, 0, 1, 0, 0)
    for name, args in re.findall(r"(matrix|translate|scale)\s*\(([^)]*)\)", t or ""):
        v = [float(x) for x in NUM.findall(args)]
        if name == "matrix":
            n = tuple(v)
        elif name == "translate":
            n = (1, 0, 0, 1, v[0], v[1] if len(v) > 1 else 0)
        else:
            n = (v[0], 0, 0, v[1] if len(v) > 1 else v[0], 0, 0)
        m = mul(m, n)
    return m


def apply(m, p):
    return (m[0] * p[0] + m[2] * p[1] + m[4], m[1] * p[0] + m[3] * p[1] + m[5])


def color(c, op=1.0):
    h = c.lstrip("#").upper()
    if len(h) == 3:
        h = "".join(k * 2 for k in h)
    return "%02X%s" % (round(op * 255), h)


def load(svg_path):
    """Items in document order (back to front)."""
    root = ET.parse(svg_path).getroot()
    items = []

    def walk(el, m, inh):
        for ch in el:
            tag = ch.tag.replace(NS, "")
            attrs = dict(inh)
            for k in ("fill", "stroke", "stroke-width", "opacity"):
                if ch.get(k) is not None:
                    attrs[k] = ch.get(k)
            cm = mul(m, parse_transform(ch.get("transform")))
            if tag == "g":
                walk(ch, cm, attrs)
                continue
            item = {"fill": attrs.get("fill", "#000000"), "stroke": attrs.get("stroke", "none"),
                    "sw": float(attrs.get("stroke-width", 1)), "op": float(attrs.get("opacity", 1)),
                    "mirror": cm[0] < 0}
            if tag == "path":
                subs = []
                for start, segs, closed in parse_path(ch.get("d")):
                    subs.append((apply(cm, start), [tuple(apply(cm, p) for p in s) for s in segs], closed))
                item.update(kind="path", subs=subs)
            elif tag in ("ellipse", "circle"):
                cx, cy = float(ch.get("cx")), float(ch.get("cy"))
                rx = float(ch.get("rx") or ch.get("r"))
                ry = float(ch.get("ry") or ch.get("r"))
                item.update(kind="ellipse", c=apply(cm, (cx, cy)), rx=rx * abs(cm[0]), ry=ry * abs(cm[3]))
            else:
                continue
            items.append(item)

    walk(root, (1, 0, 0, 1, 0, 0), {})
    return items


def _vertices(start, segs, closed, tx):
    pts = [start] + [s[2] for s in segs]
    n = len(segs)
    if closed and n and math.dist(pts[-1], pts[0]) < 0.01:
        verts = [(pts[k], segs[k - 1][1], segs[k][0]) for k in range(n)]
    else:
        verts = [(pts[k], segs[k - 1][1] if k > 0 else pts[k], segs[k][0] if k < n else pts[k]) for k in range(n + 1)]
    out = []
    for p, vin, vout in verts:
        P, I, O = tx(p), tx(vin), tx(vout)
        di, do = math.dist(P, I), math.dist(P, O)
        ri = math.atan2(I[1] - P[1], I[0] - P[0]) if di > 1e-4 else 0.0
        ro = math.atan2(O[1] - P[1], O[0] - P[0]) if do > 1e-4 else 0.0
        out.append('<CubicDetachedVertex x="%s" y="%s" inRotation="%.4f" inDistance="%s" outRotation="%.4f" outDistance="%s"/>'
                   % (f(P[0]), f(P[1]), ri, f(di), ro, f(do)))
    return "".join(out)


class Art:
    """The standing Penny, mapped onto the artboard.

    `origin` is the SVG point placed at artboard (ax, ay); `scale` maps SVG
    units to artboard pixels.
    """

    def __init__(self, svg_path, scale, origin, anchor):
        self.items = load(svg_path)
        self.s = scale
        self.ox, self.oy = origin
        self.ax, self.ay = anchor

    def to_board(self, p):
        return ((p[0] - self.ox) * self.s + self.ax, (p[1] - self.oy) * self.s + self.ay)

    def shapes(self, idx, pivot=(0, 0), name="Penny", extra=None):
        """RML for item indices (given back to front, like the SVG), relative to an SVG pivot point."""
        px, py = pivot
        tx = lambda p: ((p[0] - px) * self.s, (p[1] - py) * self.s)
        items = list(extra or []) + [self.items[k] for k in idx]  # extras go at the back
        out = []
        for k, it in enumerate(items):
            paints = ""
            if it["fill"] not in ("none", None):
                paints += '<Fill name="F"><SolidColor colorValue="%s" name="C"/></Fill>' % color(it["fill"], it["op"])
            if it["stroke"] not in ("none", None) and it["sw"] > 0:
                paints += ('<Stroke thickness="%s" cap="round" join="round" name="S"><SolidColor colorValue="%s" name="C"/></Stroke>'
                           % (f(it["sw"] * self.s), color(it["stroke"], it["op"])))
            if not paints:
                continue
            if it["kind"] == "ellipse":
                X, Y = tx(it["c"])
                out.append('<Shape x="%s" y="%s" name="%s e%d"><Ellipse width="%s" height="%s" name="P"/>%s</Shape>'
                           % (f(X), f(Y), name, k, f(2 * it["rx"] * self.s), f(2 * it["ry"] * self.s), paints))
            else:
                paths = "".join('<PointsPath isClosed="%s" name="p">%s</PointsPath>'
                                % ("true" if closed else "false", _vertices(st, sg, closed, tx))
                                for st, sg, closed in it["subs"] if sg)
                out.append('<Shape name="%s s%d">%s%s</Shape>' % (name, k, paths, paints))
        out.reverse()  # SVG is back to front, Rive draws the first child on top
        return "".join(out)


def path_item(d, fill, stroke="#234545", sw=10, mirror=False):
    """An extra item from SVG path data in SVG coordinates (optionally mirrored about x=1000)."""
    m = (-1, 0, 0, 1, 2000, 0) if mirror else (1, 0, 0, 1, 0, 0)
    subs = [(apply(m, st), [tuple(apply(m, p) for p in s) for s in sg], cl) for st, sg, cl in parse_path(d)]
    return {"kind": "path", "subs": subs, "fill": fill, "stroke": stroke, "sw": sw, "op": 1.0, "mirror": mirror}


def ellipse_item(cx, cy, rx, ry, fill, stroke="none", sw=0):
    return {"kind": "ellipse", "c": (cx, cy), "rx": rx, "ry": ry, "fill": fill, "stroke": stroke, "sw": sw, "op": 1.0}
