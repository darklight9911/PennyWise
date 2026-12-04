"""Generate mobile/rive/penny/scene.rml: Penny, the pennyWise panda mascot.

    python3 -I mobile/rive/tool/gen_penny.py
    rive mobile/rive/penny --verify

One transparent 400x400 artboard, "Penny", bound to the "Mascot" view model:

    mood  number  0 idle, 1 wave, 2 happy, 3 celebrate, 4 worried,
                  5 thinking, 6 sleeping, 7 thumbsUp
                  (PandaMood in lib/core/widgets/panda_mascot.dart)
    tap   trigger a short giggle; also fired by tapping the panda

Penny is drawn from art/penny.svg (standing, arms down) through
penny_art.py. Her thumbs-up arms come from the older art/panda.svg through
panda.py, recoloured to match; they show only when celebrating (both) and
for thumbsUp (one). Effects use the app palette from PLAN.md section 7b.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import panda as pandalib  # noqa: E402
import penny_art  # noqa: E402
from penny_art import path_item, ellipse_item  # noqa: E402

OUT = os.path.join(HERE, "..", "penny", "scene.rml")

SIZE = 400
CX, CY = 200, 228          # where the SVG point ORIGIN lands
ORIGIN = (1000, 733)       # neck centre in art/penny.svg
SCALE = 0.28               # SVG units -> artboard pixels
ART = penny_art.Art(os.path.join(HERE, "..", "art", "penny.svg"), SCALE, ORIGIN, (CX, CY))
OLD = pandalib.Panda(os.path.join(HERE, "..", "art", "panda.svg"))

MOODS = ["idle", "wave", "happy", "celebrate", "worried", "thinking", "sleeping", "thumbsUp"]

# palette (PLAN.md 7b) plus a coin gold for celebrations
PRIMARY, SECONDARY, OUTLINE = "FF2C706E", "FF729D99", "FFD9D2C5"
GOLD, GOLD_DARK, SWEAT = "FFF2B544", "FFC98A1B", "FF9FD4F0"
INK = "#234545"            # outline colour of art/penny.svg
# the old art's colours -> the new art's, for the borrowed thumbs-up arms
OLD_TINT = {"#777781": "#739B9A", "#626272": "#66908E", "#371B45": "#234545", "#D3DDEA": "#DCEBEC"}
# how the old arms are fitted onto the new shoulders
THUMB_PH = 320             # old panda height that gives a matching arm thickness
THUMB_OUT, THUMB_DY, THUMB_ROT = 0.0, 10.0, 0.30  # outward, down (px), lean outward (rad): base tucks under the torso


def f(v):
    s = ("%.3f" % v).rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


class Ids:
    n = 100

    def __call__(self):
        Ids.n += 1
        return "0:%d" % Ids.n


new_id = Ids()


def B(p):
    """An SVG point relative to (CX, CY), in artboard pixels."""
    return ((p[0] - ORIGIN[0]) * SCALE, (p[1] - ORIGIN[1]) * SCALE)


def rel(p, q):
    """SVG point p relative to SVG point q, in artboard pixels."""
    return ((p[0] - q[0]) * SCALE, (p[1] - q[1]) * SCALE)


# ------------------------------------------------------------------ drawing
def fill(c):
    return '<Fill name="F"><SolidColor colorValue="%s" name="C"/></Fill>' % c


def stroke(c, t):
    return ('<Stroke thickness="%s" cap="round" join="round" name="S"><SolidColor colorValue="%s" name="C"/></Stroke>'
            % (f(t), c))


def ellipse(x, y, w, h, paint, name="Ellipse"):
    return ('<Shape x="%s" y="%s" name="%s"><Ellipse width="%s" height="%s" name="P"/>%s</Shape>'
            % (f(x), f(y), name, f(w), f(h), paint))


def rrect(x, y, w, h, r, paint, name="Rect"):
    return ('<Shape x="%s" y="%s" name="%s"><Rectangle width="%s" height="%s" cornerRadiusTL="%s" name="P"/>%s</Shape>'
            % (f(x), f(y), name, f(w), f(h), f(r), paint))


def star(x, y, r, c, name="Sparkle"):
    return ('<Shape x="%s" y="%s" name="%s"><Star width="%s" height="%s" points="4" innerRadius="0.35" name="P"/>%s</Shape>'
            % (f(x), f(y), name, f(2 * r), f(2 * r), fill(c)))


def heart(x, y, s, c, name="Heart"):
    """A heart from two cubic segments: top dip -> right lobe -> tip -> left lobe."""
    import math

    def v(px, py, ix, iy, ox, oy):
        px, py, ix, iy, ox, oy = (k * s for k in (px, py, ix, iy, ox, oy))
        return ('<CubicDetachedVertex x="%s" y="%s" inRotation="%.4f" inDistance="%s" outRotation="%.4f" outDistance="%s"/>'
                % (f(px), f(py), math.atan2(iy - py, ix - px), f(math.hypot(ix - px, iy - py)),
                   math.atan2(oy - py, ox - px), f(math.hypot(ox - px, oy - py))))
    verts = v(0, -0.18, -0.3, -0.62, 0.3, -0.62) + v(0, 0.5, 0.9, -0.15, -0.9, -0.15)
    return ('<Shape x="%s" y="%s" name="%s"><PointsPath isClosed="true" name="P">%s</PointsPath>%s</Shape>'
            % (f(x), f(y), name, verts, fill(c)))


def zed(x, y, s, c, name="Z"):
    pts = [(-s, -s), (s, -s), (-s, s), (s, s)]
    v = "".join('<StraightVertex x="%s" y="%s"/>' % (f(px), f(py)) for px, py in pts)
    return ('<Shape x="%s" y="%s" name="%s"><PointsPath isClosed="false" name="P">%s</PointsPath>%s</Shape>'
            % (f(x), f(y), name, v, stroke(c, max(2.5, s * 0.35))))


def coin(s):
    return (ellipse(0, 0, s * 0.45, s * 0.45, stroke(GOLD_DARK, s * 0.07), name="Coin mark")
            + ellipse(0, 0, s, s, fill(GOLD) + stroke(GOLD_DARK, s * 0.08), name="Coin face"))


def node(inner, name, nid, x=0, y=0, attrs=""):
    return '<Node x="%s" y="%s" name="%s" id="%s"%s>%s</Node>' % (f(x), f(y), name, nid, attrs, inner)


# ------------------------------------------------------------------ animation
def kf(value, frame, interp):
    if interp == "ease":
        return ('<KeyFrameDouble value="%s" frame="%d" interpolationType="cubic">'
                '<CubicEaseInterpolator x1="0.42" y1="0" x2="0.58" y2="1"/></KeyFrameDouble>' % (f(value), frame))
    if interp == "out":
        return ('<KeyFrameDouble value="%s" frame="%d" interpolationType="cubic">'
                '<CubicEaseInterpolator x1="0.2" y1="0.9" x2="0.3" y2="1"/></KeyFrameDouble>' % (f(value), frame))
    return '<KeyFrameDouble value="%s" frame="%d" interpolationType="%s"/>' % (f(value), frame, interp)


ANIMS = []


def anim(name, duration, tracks, loop="loop"):
    """tracks: {(object id, property): [(frame, value, interp?)]}"""
    aid = new_id()
    objs = {}
    for (oid, prop), keys in tracks.items():
        objs.setdefault(oid, []).append(
            '<KeyedProperty property="%s">%s</KeyedProperty>'
            % (prop, "".join(kf(k[1], k[0], k[2] if len(k) > 2 else "linear") for k in keys)))
    body = "".join('<KeyedObject objectId="%s">%s</KeyedObject>' % (o, "".join(p)) for o, p in objs.items())
    ANIMS.append('<LinearAnimation loopValue="%s" duration="%d" name="%s" id="%s">%s</LinearAnimation>'
                 % (loop, duration, name, aid, body))
    return aid


# ------------------------------------------------------------------ Penny's parts
VM, VMI, P_MOOD, P_TAP = new_id(), new_id(), new_id(), new_id()
AB, STYLE, SM = new_id(), new_id(), new_id()
N = {k: new_id() for k in (
    "bounce", "root", "head", "browL", "browR", "eyeL", "eyeR", "happyL", "happyR", "sleepL", "sleepR",
    "mouthOpen", "mouthSmall", "mouthO", "mouthHmm", "blush", "body", "armL", "armR", "thumbL", "thumbR",
    "hearts", "sweat", "dots", "zzz", "coins", "sparkles", "shadow")}
COINS = [new_id() for _ in range(3)]
DOTS = [new_id() for _ in range(3)]
ZEDS = [new_id() for _ in range(3)]
HIT = new_id()

NECK = (1000, 722)
SHOULDER_L, SHOULDER_R = (858, 748), (1142, 748)
EYE_L, EYE_R = (900, 528), (1100, 528)
BROW_L, BROW_R = (871, 392), (1129, 392)
MOUTH = (1000, 620)


def part(name, idx, pivot, parent, extra=None, attrs=""):
    """A node at `pivot` (SVG) inside a parent pivoted at `parent` (SVG)."""
    x, y = rel(pivot, parent)
    return node(ART.shapes(idx, pivot=pivot, name="Penny " + name, extra=extra), name, N[name], x=x, y=y, attrs=attrs)


# the art draws body and both arms as one outline; split it so arms move
TORSO = path_item("M 870 722 C 845 790 818 880 816 958 C 817 1040 900 1097 1000 1097 "
                  "C 1100 1097 1183 1040 1184 958 C 1182 880 1155 790 1130 722 Z", "#739B9A")
ARM = ("M 882 722 C 820 735 775 755 750 790 C 715 840 695 910 686 975 C 680 1015 700 1036 737 1036 "
       "C 772 1036 796 1020 801 990 C 804 972 809 962 816 958 C 822 880 845 800 885 745 Z")
ARM_L, ARM_R = path_item(ARM, "#739B9A"), path_item(ARM, "#739B9A", mirror=True)

# extra face pieces drawn in the art's style
HAPPY = "M 866 540 C 880 500 920 500 934 540"
SLEEP = "M 866 524 C 882 552 918 552 934 524"
NOSE_LINE = "M 1000 580 L 1000 600"
EXPR = {
    "happyL": [path_item(HAPPY, "none", INK, 12)],
    "happyR": [path_item(HAPPY, "none", INK, 12, mirror=True)],
    "sleepL": [path_item(SLEEP, "none", INK, 11)],
    "sleepR": [path_item(SLEEP, "none", INK, 11, mirror=True)],
    "mouthSmall": [path_item(NOSE_LINE + " M 974 604 C 988 622 1012 622 1026 604", "none", INK, 8)],
    "mouthO": [path_item(NOSE_LINE, "none", INK, 8), ellipse_item(1000, 628, 17, 21, INK)],
    "mouthHmm": [path_item(NOSE_LINE + " M 978 614 C 992 606 1008 618 1024 608", "none", INK, 8)],
    "blush": [ellipse_item(820, 604, 34, 17, "#F08A88"), ellipse_item(1180, 604, 34, 17, "#F08A88")],
}


def expr(name, pivot):
    return node(ART.shapes([], pivot=pivot, name="Penny " + name, extra=EXPR[name]), name, N[name],
                *rel(pivot, NECK), attrs=' opacity="0"')


def thumb(side):
    """An old thumbs-up arm, recoloured, pivoted at the new shoulder."""
    key = "armL" if side == "L" else "armR"
    px, py = OLD.PIVOTS[key]
    out = -1 if side == "L" else 1  # outward direction on screen
    shapes = OLD._shapes(OLD.PARTS[key], THUMB_PH / OLD.h, px * THUMB_PH, py * THUMB_PH, "Penny thumb" + side, OLD_TINT)
    x, y = B(SHOULDER_L if side == "L" else SHOULDER_R)
    return node(node(shapes, "Thumb fit", new_id(), x=out * THUMB_OUT, y=THUMB_DY, attrs=' rotation="%s"' % f(out * THUMB_ROT)),
                "thumb" + side, N["thumb" + side], x=x, y=y, attrs=' opacity="0"')


face = (part("browL", [21], BROW_L, NECK) + part("browR", [27], BROW_R, NECK)
        + expr("happyL", EYE_L) + expr("happyR", EYE_R) + expr("sleepL", EYE_L) + expr("sleepR", EYE_R)
        + part("eyeL", [23, 24, 25, 26], EYE_L, NECK) + part("eyeR", [29, 30, 31, 32], EYE_R, NECK)
        + expr("mouthSmall", MOUTH) + expr("mouthO", MOUTH) + expr("mouthHmm", MOUTH)
        + part("mouthOpen", [34, 35, 36], MOUTH, NECK)
        + expr("blush", MOUTH))
head = node(face + ART.shapes([14, 15, 16, 17, 18, 19, 20, 22, 28, 33], pivot=NECK, name="Penny head"),
            "head", N["head"], *B(NECK))
body = node(ART.shapes([12, 13], pivot=ORIGIN, name="Penny belly", extra=[TORSO]), "body", N["body"])
arms = (thumb("L") + thumb("R")
        + node(ART.shapes([6, 8], pivot=SHOULDER_L, name="Penny armL", extra=[ARM_L]), "armL", N["armL"], *B(SHOULDER_L))
        + node(ART.shapes([9, 11], pivot=SHOULDER_R, name="Penny armR", extra=[ARM_R]), "armR", N["armR"], *B(SHOULDER_R)))
legs = ART.shapes([1, 2, 3, 4], pivot=ORIGIN, name="Penny legs")
root = node(head + body + arms + legs, "Mood", N["root"])

# ------------------------------------------------------------------ effects (artboard pixels around Penny)
HEAD_TOP = B((1000, 172))[1]
effects = (
    node(heart(-78, 0, 34, "FFE0566A") + heart(80, -18, 26, "FFF08A9A"), "Hearts", N["hearts"], y=HEAD_TOP + 8, attrs=' opacity="0"')
    + node(ellipse(0, 0, 13, 20, fill(SWEAT)), "Sweat", N["sweat"], x=70, y=HEAD_TOP + 60, attrs=' opacity="0"')
    + node("".join(node(ellipse(0, 0, 13, 13, fill(PRIMARY)), "Dot", d, x=(k - 1) * 20) for k, d in enumerate(DOTS))
           + ellipse(0, 0, 84, 38, fill("FFFBF9F5") + stroke(OUTLINE, 2), name="Bubble")
           + ellipse(-36, 28, 14, 14, fill("FFFBF9F5") + stroke(OUTLINE, 2), name="Bubble tail"),
           "Thought", N["dots"], x=92, y=HEAD_TOP - 18, attrs=' opacity="0"')
    + node("".join(node(zed(0, 0, 6 + 2.5 * k, SECONDARY), "Zed", z, x=62 + 16 * k, y=HEAD_TOP + 40 - 20 * k)
                   for k, z in enumerate(ZEDS)), "Sleep", N["zzz"], attrs=' opacity="0"')
    + node("".join(node(coin(30), "Coin", c, x=(k - 1) * 70, y=HEAD_TOP - 6) for k, c in enumerate(COINS)),
           "Coins", N["coins"], attrs=' opacity="0"')
    + node(star(-105, HEAD_TOP + 30, 11, GOLD) + star(110, HEAD_TOP + 55, 9, SECONDARY)
           + star(95, HEAD_TOP - 5, 7, GOLD) + star(-90, HEAD_TOP - 15, 8, SECONDARY), "Sparkles", N["sparkles"], attrs=' opacity="0"')
)
penny = node(effects + root, "Bounce", N["bounce"], x=CX, y=CY)
shadow = node(ART.shapes([0], pivot=ORIGIN, name="Penny shadow"), "Shadow", N["shadow"], x=CX, y=CY)
hit = ('<Shape x="%s" y="%s" name="Tap area" id="%s"><Ellipse width="190" height="310" name="P"/>'
       '<Fill name="F"><SolidColor colorValue="00000000" name="C"/></Fill></Shape>' % (f(CX), f(CY), HIT))


# ------------------------------------------------------------------ moods
def base():
    t = {}
    for k in ("root",):
        t.update({(N[k], "x"): 0, (N[k], "y"): 0, (N[k], "rotation"): 0, (N[k], "scaleX"): 1, (N[k], "scaleY"): 1})
    t[(N["head"], "rotation")] = 0
    for k in ("eyeL", "eyeR"):
        t[(N[k], "scaleY")] = 1
        t[(N[k], "opacity")] = 1
        x, y = rel({"eyeL": EYE_L, "eyeR": EYE_R}[k], NECK)
        t[(N[k], "x")], t[(N[k], "y")] = x, y
    for k, p in (("browL", BROW_L), ("browR", BROW_R)):
        t[(N[k], "rotation")] = 0
        t[(N[k], "y")] = rel(p, NECK)[1]
    for k in ("happyL", "happyR", "sleepL", "sleepR", "mouthSmall", "mouthO", "mouthHmm", "blush",
              "thumbL", "thumbR", "hearts", "sweat", "dots", "zzz", "coins", "sparkles"):
        t[(N[k], "opacity")] = 0
    t[(N["mouthOpen"], "opacity")] = 1
    for k in ("armL", "armR"):
        t[(N[k], "rotation")] = 0
        t[(N[k], "opacity")] = 1
    t[(N["shadow"], "scaleX")] = 1
    t[(N["shadow"], "scaleY")] = 1
    return t


def mood(name, duration, keys, loop="loop"):
    t = {k: [(0, v, "hold")] for k, v in base().items()}
    for (who, prop), ks in keys.items():
        t[(N.get(who, who), prop)] = ks
    return anim(name, duration, t, loop)


def show(*names):
    return {(n, "opacity"): [(0, 1, "hold")] for n in names}


def hide(*names):
    return {(n, "opacity"): [(0, 0, "hold")] for n in names}


E = "ease"
EYE_Y = rel(EYE_L, NECK)[1]
BROW_Y = rel(BROW_L, NECK)[1]
A = {}
A["idle"] = mood("Idle", 180, {
    ("root", "scaleY"): [(0, 1, E), (90, 1.012, E), (180, 1)],
    ("root", "scaleX"): [(0, 1, E), (90, 0.994, E), (180, 1)],
    ("head", "rotation"): [(0, -0.025, E), (90, 0.025, E), (180, -0.025)],
    ("eyeL", "scaleY"): [(0, 1, "hold"), (140, 1), (145, 0.1), (150, 1), (180, 1)],
    ("eyeR", "scaleY"): [(0, 1, "hold"), (140, 1), (145, 0.1), (150, 1), (180, 1)],
    ("armL", "rotation"): [(0, 0, E), (90, 0.04, E), (180, 0)],
    ("armR", "rotation"): [(0, 0, E), (90, -0.04, E), (180, 0)],
})
A["wave"] = mood("Wave", 60, {
    ("armR", "rotation"): [(0, -1.55, E), (15, -1.95, E), (30, -1.55, E), (45, -1.95, E), (60, -1.55)],
    ("head", "rotation"): [(0, 0.05, E), (30, 0.08, E), (60, 0.05)],
    ("root", "rotation"): [(0, -0.02, E), (30, -0.035, E), (60, -0.02)],
    ("browL", "y"): [(0, BROW_Y - 5, "hold")], ("browR", "y"): [(0, BROW_Y - 5, "hold")],
} | show("blush"))
A["happy"] = mood("Happy", 48, {
    ("root", "y"): [(0, 0, E), (24, -9, E), (48, 0)],
    ("root", "scaleY"): [(0, 0.98, E), (24, 1.02, E), (48, 0.98)],
    ("head", "rotation"): [(0, -0.05, E), (24, 0.05, E), (48, -0.05)],
    ("armL", "rotation"): [(0, 0.05, E), (24, 0.2, E), (48, 0.05)],
    ("armR", "rotation"): [(0, -0.05, E), (24, -0.2, E), (48, -0.05)],
    ("browL", "y"): [(0, BROW_Y - 6, "hold")], ("browR", "y"): [(0, BROW_Y - 6, "hold")],
    ("shadow", "scaleX"): [(0, 1, E), (24, 0.93, E), (48, 1)],
} | show("happyL", "happyR", "blush", "hearts") | hide("eyeL", "eyeR"))
coin_tracks = {}
for k, c in enumerate(COINS):
    o = k * 10
    coin_tracks[(c, "y")] = [(0, HEAD_TOP + 4), (o, HEAD_TOP + 4, "out"), (o + 30, HEAD_TOP - 40), (60, HEAD_TOP - 40)]
    coin_tracks[(c, "rotation")] = [(0, 0), (60, 6.283 * (1 if k % 2 else -1))]
    coin_tracks[(c, "scaleX")] = [(0, 1, E), (15, 0.2, E), (30, 1, E), (45, 0.2, E), (60, 1)]
A["celebrate"] = mood("Celebrate", 60, {
    ("root", "y"): [(0, 0, E), (20, -30, E), (40, 0, E), (60, 0)],
    ("root", "scaleY"): [(0, 0.94, E), (8, 1.05, E), (36, 1.02, E), (44, 0.94, E), (60, 0.94)],
    ("root", "scaleX"): [(0, 1.04, E), (8, 0.97, E), (36, 0.98, E), (44, 1.04, E), (60, 1.04)],
    ("thumbL", "rotation"): [(0, 0.08, E), (20, -0.12, E), (40, 0.08, E), (60, 0.08)],
    ("thumbR", "rotation"): [(0, -0.08, E), (20, 0.12, E), (40, -0.08, E), (60, -0.08)],
    ("browL", "y"): [(0, BROW_Y - 8, "hold")], ("browR", "y"): [(0, BROW_Y - 8, "hold")],
    ("sparkles", "opacity"): [(0, 1), (15, 0.3), (30, 1), (45, 0.3), (60, 1)],
    ("shadow", "scaleX"): [(0, 1, E), (20, 0.78, E), (40, 1), (60, 1)],
    ("shadow", "scaleY"): [(0, 1, E), (20, 0.78, E), (40, 1), (60, 1)],
} | show("thumbL", "thumbR", "happyL", "happyR", "blush", "coins") | hide("armL", "armR", "eyeL", "eyeR") | coin_tracks)
A["worried"] = mood("Worried", 90, {
    ("root", "x"): [(0, -1.5), (6, 1.5), (12, -1.5), (18, 1.5), (24, 0), (90, 0)],
    ("head", "rotation"): [(0, -0.06, E), (45, -0.09, E), (90, -0.06)],
    ("browL", "rotation"): [(0, -0.32, "hold")], ("browR", "rotation"): [(0, 0.32, "hold")],
    ("browL", "y"): [(0, BROW_Y - 4, "hold")], ("browR", "y"): [(0, BROW_Y - 4, "hold")],
    ("eyeL", "scaleY"): [(0, 1.08, "hold")], ("eyeR", "scaleY"): [(0, 1.08, "hold")],
    ("armL", "rotation"): [(0, -0.12, "hold")], ("armR", "rotation"): [(0, 0.12, "hold")],
    ("sweat", "opacity"): [(0, 0), (20, 1), (70, 1), (90, 0)],
} | show("mouthO") | hide("mouthOpen"))
A["thinking"] = mood("Thinking", 90, {
    ("head", "rotation"): [(0, 0.08, E), (45, 0.11, E), (90, 0.08)],
    ("eyeL", "y"): [(0, EYE_Y - 6, "hold")], ("eyeR", "y"): [(0, EYE_Y - 6, "hold")],
    ("eyeL", "x"): [(0, rel(EYE_L, NECK)[0] + 4, "hold")], ("eyeR", "x"): [(0, rel(EYE_R, NECK)[0] + 4, "hold")],
    ("browR", "y"): [(0, BROW_Y - 9, "hold")], ("browR", "rotation"): [(0, 0.12, "hold")],
    ("armR", "rotation"): [(0, -0.45, E), (45, -0.52, E), (90, -0.45)],
} | show("mouthHmm", "dots") | hide("mouthOpen")
  | {(d, "y"): [(0, 0), (k * 12, 0, E), (k * 12 + 12, -8, E), (k * 12 + 24, 0), (90, 0)] for k, d in enumerate(DOTS)})
A["sleeping"] = mood("Sleeping", 150, {
    ("root", "scaleY"): [(0, 0.99, E), (75, 1.02, E), (150, 0.99)],
    ("head", "rotation"): [(0, 0.12, "hold")],
    ("armL", "rotation"): [(0, 0.04, "hold")], ("armR", "rotation"): [(0, -0.04, "hold")],
} | show("sleepL", "sleepR", "mouthSmall", "zzz") | hide("eyeL", "eyeR", "mouthOpen")
  | {k2: v for k, z in enumerate(ZEDS) for k2, v in {
      (z, "opacity"): [(0, 0), (k * 40, 0), (k * 40 + 20, 1), (k * 40 + 70, 0), (150, 0)],
      (z, "y"): [(0, HEAD_TOP + 40 - 20 * k), (k * 40, HEAD_TOP + 40 - 20 * k), (k * 40 + 70, HEAD_TOP + 10 - 20 * k), (150, HEAD_TOP + 10 - 20 * k)],
  }.items()})
A["thumbsUp"] = mood("Thumbs up", 72, {
    ("thumbR", "rotation"): [(0, 0, E), (12, -0.12, "out"), (24, 0, E), (72, 0)],
    ("root", "y"): [(0, 0, E), (12, -6, E), (24, 0), (72, 0)],
    ("head", "rotation"): [(0, 0.06, "hold")],
    ("browR", "y"): [(0, BROW_Y - 6, "hold")],
    ("armL", "rotation"): [(0, 0.03, E), (36, 0.06, E), (72, 0.03)],
} | show("thumbR", "happyR", "blush") | hide("armR", "eyeR"))

A_REST = anim("Tap rest", 1, {(N["bounce"], "scaleX"): [(0, 1, "hold")], (N["bounce"], "scaleY"): [(0, 1, "hold")],
                              (N["bounce"], "y"): [(0, CY, "hold")]}, loop="oneShot")
A_TAP = anim("Tap giggle", 30, {
    (N["bounce"], "scaleX"): [(0, 1.06, "out"), (8, 0.95, E), (18, 1.02, E), (30, 1)],
    (N["bounce"], "scaleY"): [(0, 0.92, "out"), (8, 1.05, E), (18, 0.99, E), (30, 1)],
    (N["bounce"], "y"): [(0, CY), (8, CY - 14, E), (18, CY, E), (30, CY)],
}, loop="oneShot")


# ------------------------------------------------------------------ state machine
def bind(prop, key, write=False):
    return '<DataBindContext sourcePathIds="%s-%s" propertyKey="%d"%s/>' % (VM, prop, key, ' direction="true"' if write else "")


def mood_is(k):
    return ('<TransitionViewModelCondition><TransitionPropertyViewModelComparator><BindablePropertyNumber>%s'
            '</BindablePropertyNumber></TransitionPropertyViewModelComparator><TransitionValueNumberComparator value="%d"/>'
            '</TransitionViewModelCondition>' % (bind(P_MOOD, 636), k))


TAP_COND = ('<TransitionViewModelCondition><TransitionPropertyViewModelComparator><BindablePropertyTrigger>%s'
            '</BindablePropertyTrigger></TransitionPropertyViewModelComparator><TransitionValueTriggerComparator/>'
            '</TransitionViewModelCondition>' % bind(P_TAP, 686))

state_ids = [new_id() for _ in MOODS]
states = []
for k, m in enumerate(MOODS):
    ts = "".join('<StateTransition stateToId="%s" duration="250" enableEarlyExit="true">%s</StateTransition>'
                 % (state_ids[j], mood_is(j)) for j in range(len(MOODS)) if j != k)
    states.append('<AnimationState x="%d" y="%d" animationId="%s" id="%s">%s</AnimationState>'
                  % (160 + 200 * k, 160 * (k % 2), A[m], state_ids[k], ts))
mood_layer = ('<StateMachineLayer name="Mood" id="%s"><AnyState x="160" y="-160"/><ExitState x="1800" y="-160"/>'
              '<EntryState x="0" y="0"><StateTransition stateToId="%s"/></EntryState>%s</StateMachineLayer>'
              % (new_id(), state_ids[0], "".join(states)))
s_rest, s_tap = new_id(), new_id()
tap_layer = ('<StateMachineLayer name="Tap" id="%s"><AnyState x="160" y="-160">'
             '<StateTransition stateToId="%s" duration="0">%s</StateTransition></AnyState><ExitState x="600" y="-160"/>'
             '<EntryState x="0" y="0"><StateTransition stateToId="%s"/></EntryState>'
             '<AnimationState x="160" y="0" animationId="%s" id="%s"/>'
             '<AnimationState x="360" y="0" animationId="%s" reset="true" id="%s">'
             '<StateTransition stateToId="%s" enableExitTime="true" exitTimeIsPercetange="true" exitTime="100"/></AnimationState>'
             '</StateMachineLayer>' % (new_id(), s_tap, TAP_COND, s_rest, A_REST, s_rest, A_TAP, s_tap, s_rest))
listener = ('<StateMachineListenerSingle targetId="%s" listenerTypeValue="click" name="Tap"><ListenerViewModelChange>'
            '<BindablePropertyTrigger propertyValue="1">%s</BindablePropertyTrigger></ListenerViewModelChange>'
            '</StateMachineListenerSingle>' % (HIT, bind(P_TAP, 686, write=True)))
machine = '<StateMachine name="Mascot" id="%s">%s%s%s</StateMachine>' % (SM, mood_layer, tap_layer, listener)

doc = (
    '<Rive version="1" kind="fragment">\n'
    '<Artboard defaultStateMachineId="%s" viewModelId="%s" viewModelInstanceId="%s" styleId="%s" '
    'width="%d" height="%d" name="Penny" id="%s"><LayoutComponentStyle name="Style" id="%s"/>%s%s%s%s%s</Artboard>\n'
    '<ViewModel defaultInstanceId="%s" name="Mascot" id="%s">'
    '<ViewModelPropertyNumber name="mood" id="%s"/><ViewModelPropertyTrigger name="tap" id="%s"/>'
    '<ViewModelInstance exports="true" name="Default" id="%s">'
    '<ViewModelInstanceNumber propertyValue="0" viewModelPropertyId="%s"/></ViewModelInstance></ViewModel>\n'
    '</Rive>\n'
    % (SM, VM, VMI, STYLE, SIZE, SIZE, AB, STYLE, machine, hit, penny, shadow, "".join(ANIMS),
       VMI, VM, P_MOOD, P_TAP, VMI, P_MOOD))
with open(OUT, "w") as fh:
    fh.write(doc)
print("wrote %s (%d bytes)" % (os.path.relpath(OUT), len(doc)))
