"""해머식 분쇄기 A3 drawing in the 1차 template format.
Geometry is parametric (mm). Values marked EST are photo estimates -> replace with tape measurements.
Axes: X = rotor shaft (+ flywheel end, - belt end), Y = horizontal (- hinged cover side, + hopper/motor side),
Z = up from the support deck (housing base plate underside = 0)."""
import math, os, json, sys
H = os.path.dirname(os.path.abspath(__file__))

# ------------------------------------------------------------------ geometry (EST unless measured)
G = dict(
    L=900,        # housing length along shaft (cover face)                      EST
    WB=900,       # lower body width (Y)                                         EST
    YC=-475,      # cover outer face Y                                           EST
    YF=537,       # fixed half outer face Y                                      EST
    ZS=650,       # rotor shaft height                                           EST
    ZK=1076,      # cover knuckle (vertical face -> slope)                       EST
    ZCT=1440,     # cover top                                                    EST
    YCT=-125,     # cover top flat starts at this Y                               EST
    ZFT=1292,     # fixed half top / hopper base                                 EST
    ZH=1520,      # hopper top (flange)                                          EST
    HY0=30, HY1=590, HX=420,   # hopper flange: Y from/to, half length X           EST
    HW=40,        # hopper wall offset inside flange
    BP=25,        # base plate thickness
    BX=500, BY=470,            # base plate half sizes                         EST
    RARC=360,     # rib arc radius on end faces (~ rotor swing circle)            EST
    XB=600,       # bearing centre |X|                                            EST
    FW_D=500, FW_W=150, FW_X=875,   # flywheel dia / width / centre X           EST
    PU_D=560, PU_W=170, PU_X=-875,  # rotor V-pulley (inside guard)             EST
    SH_D=100,     # shaft diameter                                                EST
    MY=950, MZ=450, MR=215, MX0=-700, MX1=130,   # motor axis Y,Z, radius, DE/NDE X  EST
    GR=320, GX0=-1000, GX1=-745,                 # belt guard radius and X span     EST
)
if len(sys.argv) > 1:
    G.update(json.load(open(sys.argv[1])))

K = 1 / 20.0     # scale 1:20
INK = '#000'; RED = '#C8102E'
o = []
def add(s): o.append(s)
def line(x1, y1, x2, y2, w=0.25, c=INK, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    add(f'<line x1="{x1:.3f}" y1="{y1:.3f}" x2="{x2:.3f}" y2="{y2:.3f}" stroke="{c}" stroke-width="{w}"{d}/>')
def path(d, w=0.3, fill='#fff'):
    add(f'<path d="{d}" fill="{fill}" stroke="{INK}" stroke-width="{w}" stroke-linejoin="round" fill-rule="evenodd"/>')
def text(x, y, s, fam, size, weight=400, anchor='start', tl=None, adj='spacing', rot=0, ls=0, c=INK):
    t = f' textLength="{tl:.3f}" lengthAdjust="{adj}"' if tl else ''
    r = f' transform="rotate({rot} {x:.3f} {y:.3f})"' if rot else ''
    l = f' letter-spacing="{ls}"' if ls else ''
    add(f'<text x="{x:.3f}" y="{y:.3f}" font-family="{fam}" font-size="{size:.3f}" font-weight="{weight}" '
        f'text-anchor="{anchor}" fill="{c}"{t}{l}{r}>{s}</text>')

# ------------------------------------------------------------------ template styles (measured from 1차 scan)
from PIL import ImageFont
_CAL = ImageFont.truetype('/usr/share/fonts/truetype/crosextra/Caladea-Bold.ttf', 1000)
SERIF_FS = 5.1; KR = 'Pretendard'; DIMF = 'Liberation Sans'; DIM_FS = 4.9 / 0.708; PITCH = 2.45
KR_LBL_FS = 4.3 / 0.858; KR_LBL_LS = 0.9
AL, AW, EXT, GAP, DW = 3.5, 1.4, 4.0, 1.8, 0.25
def stext(x, y, s, target, fs=None, ls=0.42, anchor='start'):
    fs = fs or SERIF_FS
    w = _CAL.getlength(s) / 1000 * fs + ls * (len(s) - 1)
    sx = target / w if target else 1.0
    if anchor == 'middle': x = x - (target or w) / 2
    add(f'<text transform="translate({x:.3f} {y:.3f}) scale({sx:.4f} 1)" font-family="Caladea" font-weight="700" '
        f'font-size="{fs:.3f}" letter-spacing="{ls}" fill="{INK}">{s}</text>')
def dimtext(x, y, s, rot=0):
    w = sum(PITCH if ch.isdigit() else 1.25 for ch in s)
    text(x, y, s, DIMF, DIM_FS, 400, 'middle', tl=w, adj='spacingAndGlyphs', rot=rot)
def label(x, y, s, anchor='start'):
    text(x, y, s, KR, KR_LBL_FS, 400, anchor, ls=KR_LBL_LS)
def arrow(x, y, ang):
    a = math.radians(ang)
    bx, by = x - AL * math.cos(a), y - AL * math.sin(a)
    px, py = -math.sin(a) * AW / 2, math.cos(a) * AW / 2
    add(f'<path d="M{x:.3f} {y:.3f} L{bx+px:.3f} {by+py:.3f} L{bx-px:.3f} {by-py:.3f} Z" fill="{INK}"/>')
def dim_h(x1, x2, y, ys1, ys2, val):
    s = 1 if y > ys1 else -1
    line(x1, ys1, x1, y + s * EXT, DW); line(x2, ys2, x2, y + s * EXT, DW)
    line(x1, y, x2, y, DW); arrow(x1, y, 180); arrow(x2, y, 0)
    dimtext((x1 + x2) / 2, y - GAP, val)
def dim_v(y1, y2, x, xs1, xs2, val, side=-1):
    for yy, xs in ((y1, xs1), (y2, xs2)):
        s = 1 if x > xs else -1
        line(xs, yy, x + s * EXT, yy, DW)
    line(x, y1, x, y2, DW); arrow(x, min(y1, y2), -90); arrow(x, max(y1, y2), 90)
    tx = x - GAP if side < 0 else x + GAP + 4.9
    dimtext(tx, (y1 + y2) / 2, val, rot=-90)

# ------------------------------------------------------------------ view helper: painter's algorithm
class View:
    def __init__(s, ox, oy):        # ox,oy: sheet position of model (0,0) of this view; v up
        s.ox, s.oy, s.items = ox, oy, []
    def P(s, u, v): return (s.ox + K * u, s.oy - K * v)
    def poly(s, depth, pts, w=0.3, fill='#fff'):
        s.items.append((depth, 'p', pts, w, fill))
    def rect(s, depth, u0, v0, u1, v1, w=0.3, fill='#fff'):
        s.poly(depth, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], w, fill)
    def circ(s, depth, u, v, r, w=0.3, fill='#fff'):
        s.items.append((depth, 'c', (u, v, r), w, fill))
    def ln(s, depth, u0, v0, u1, v1, w=0.25, dash=None):
        s.items.append((depth, 'l', (u0, v0, u1, v1, dash), w, None))
    def arc(s, depth, u, v, r, a0, a1, w=0.3):
        s.items.append((depth, 'a', (u, v, r, a0, a1), w, None))
    def render(s):
        for depth, kind, g, w, fill in sorted(s.items, key=lambda t: t[0]):
            if kind == 'p':
                d = 'M' + ' L'.join('%.3f %.3f' % s.P(*p) for p in g) + ' Z'
                path(d, w, fill)
            elif kind == 'c':
                x, y = s.P(g[0], g[1])
                add(f'<circle cx="{x:.3f}" cy="{y:.3f}" r="{K*g[2]:.3f}" fill="{fill}" stroke="{INK}" stroke-width="{w}"/>')
            elif kind == 'l':
                x0, y0 = s.P(g[0], g[1]); x1, y1 = s.P(g[2], g[3]); line(x0, y0, x1, y1, w, dash=g[4])
            elif kind == 'a':
                u, v, r, a0, a1 = g
                x0, y0 = s.P(u + r * math.cos(math.radians(a0)), v + r * math.sin(math.radians(a0)))
                x1, y1 = s.P(u + r * math.cos(math.radians(a1)), v + r * math.sin(math.radians(a1)))
                large = 1 if abs(a1 - a0) > 180 else 0
                add(f'<path d="M{x0:.3f} {y0:.3f} A{K*r:.3f} {K*r:.3f} 0 {large} 0 {x1:.3f} {y1:.3f}" fill="none" stroke="{INK}" stroke-width="{w}"/>')

def stadium(c1, c2, r, n=24):
    """outline of two circles joined by tangents (2D)"""
    (x1, y1), (x2, y2) = c1, c2
    a = math.atan2(y2 - y1, x2 - x1)
    pts = []
    for i in range(n + 1):
        t = a + math.pi / 2 + math.pi * i / n
        pts.append((x1 + r * math.cos(t), y1 + r * math.sin(t)))
    for i in range(n + 1):
        t = a - math.pi / 2 + math.pi * i / n
        pts.append((x2 + r * math.cos(t), y2 + r * math.sin(t)))
    return pts

g = type('g', (), G)
hx = g.L / 2

# ================================================================== FRONT VIEW  (from cover side, -Y; u = X, v = Z, depth = -Y)
def front(V):
    d = lambda y: -y          # larger = nearer
    # motor (far)
    V.rect(d(g.MY + g.MR), g.MX0, g.MZ - g.MR, g.MX1, g.MZ + g.MR)
    for k in range(1, 7):
        zz = g.MZ - g.MR + k * 2 * g.MR / 7
        V.ln(d(g.MY + g.MR) + 1, g.MX0 + 120, zz, g.MX1 - 60, zz, 0.15)
    V.rect(d(g.MY + g.MR) + 1, g.MX0 + 60, 0, g.MX1 - 90, g.MZ - g.MR - 5)        # motor base/slide
    # hopper
    V.rect(d(g.HY1), -g.HX, g.ZFT, g.HX, g.ZH - 25)
    V.rect(d(g.HY1) + 1, -g.HX - 15, g.ZH - 25, g.HX + 15, g.ZH)
    # fixed half (behind cover)
    V.rect(d(g.YF), -hx, g.ZS, hx, g.ZFT)
    # base plate + gussets
    V.rect(d(g.BY), -g.BX, 0, g.BX, g.BP)
    for x in (-430, -230, -30, 170, 370):
        V.poly(d(g.YC) + 2, [(x, g.BP), (x + 50, g.BP), (x + 50, g.BP + 110)], 0.25)
    # lower body
    V.rect(d(-g.WB / 2), -hx, g.BP, hx, g.ZS - 15)
    for x in (-200, 200):
        V.rect(d(-g.WB / 2) + 1, x - 15, g.BP + 110, x + 15, g.ZS - 15, 0.25)
    # split flange
    V.rect(d(g.YC - 25), -hx - 20, g.ZS - 15, hx + 20, g.ZS + 15)
    # cover: vertical face to knuckle, sloped face to top
    V.rect(d(g.YC), -hx, g.ZS + 15, hx, g.ZCT)
    V.ln(d(g.YC) + 1, -hx, g.ZK, hx, g.ZK, 0.3)
    for x in (-210, 210):     # ribs
        V.rect(d(g.YC) + 2, x - 18, g.ZS + 15, x + 18, g.ZCT)
    V.poly(d(g.YC) + 3, [(-30, 1260), (30, 1260), (30, 1360), (-30, 1360)], 0.3)   # lifting lug
    for x in (-330, 0, 330):
        for z in (800, 950):
            V.circ(d(g.YC) + 3, x, z, 14, 0.25)
    # hinge bosses (bottom of cover, each end) and tension screws (top, each end)
    for s in (-1, 1):
        V.circ(d(-560), s * (hx + 40), g.ZS + 55, 45)
        V.circ(d(-560) + 1, s * (hx + 40), g.ZS + 55, 18, 0.25)
        V.rect(d(-200), s * (hx + 10), 1180, s * (hx + 75), 1250)
    # bearings + shaft + flywheel + guard
    for s in (-1, 1):
        V.rect(d(-210), s * g.XB - 75, 470, s * g.XB + 75, 540)                   # pillow block base
        V.poly(d(-130), [(s * g.XB - 65, 540), (s * g.XB + 65, 540), (s * g.XB + 65, 760), (s * g.XB - 65, 760)])
        V.rect(d(-210) - 1, s * (hx + 5), 330, s * (g.XB - 75), 540)              # pedestal bracket
    V.rect(d(-g.SH_D / 2), g.PU_X, g.ZS - g.SH_D / 2, g.FW_X, g.ZS + g.SH_D / 2, 0.25)
    V.rect(d(-g.FW_D / 2), g.FW_X - g.FW_W / 2, g.ZS - g.FW_D / 2, g.FW_X + g.FW_W / 2, g.ZS + g.FW_D / 2)
    V.ln(d(-g.FW_D / 2) + 1, g.FW_X - g.FW_W / 2 + 18, g.ZS - g.FW_D / 2, g.FW_X - g.FW_W / 2 + 18, g.ZS + g.FW_D / 2)
    V.ln(d(-g.FW_D / 2) + 1, g.FW_X + g.FW_W / 2 - 18, g.ZS - g.FW_D / 2, g.FW_X + g.FW_W / 2 - 18, g.ZS + g.FW_D / 2)
    zlo = min(g.ZS, g.MZ) - g.GR; zhi = max(g.ZS, g.MZ) + g.GR
    V.rect(d(-g.GR), g.GX0, zlo, g.GX1, zhi)
    V.rect(d(-g.GR) + 1, g.GX0 + 25, zlo + 25, g.GX1 - 25, zhi - 25, 0.2)
    V.ln(-9999, -1150, 0, 1100, 0, 0.35)     # deck line

# ================================================================== SIDE VIEW (from flywheel end +X; u = Y, v = Z, depth = X)
def side(V):
    d = lambda x: x
    # belt guard (far end)
    V.poly(d(g.GX0), stadium((0, g.ZS), (g.MY, g.MZ), g.GR))
    # motor
    V.rect(d(g.MX0), g.MY - g.MR + 40, g.MZ - g.MR - 5, g.MY + g.MR - 40, 0) if False else None
    V.rect(d(g.MX0) + 1, g.MY - g.MR - 40, 0, g.MY + g.MR + 40, g.MZ - g.MR - 5)   # motor base
    V.circ(d(g.MX1), g.MY, g.MZ, g.MR)
    V.circ(d(g.MX1) + 1, g.MY, g.MZ, g.MR - 45, 0.25)
    for k in range(-3, 4):     # fan-cover grille
        yy = g.MY + k * 35; h = math.sqrt(max((g.MR - 45) ** 2 - (k * 35) ** 2, 0))
        V.ln(d(g.MX1) + 2, yy, g.MZ - h, yy, g.MZ + h, 0.12)
        V.ln(d(g.MX1) + 2, g.MY - h, g.MZ + k * 35, g.MY + h, g.MZ + k * 35, 0.12)
    # housing end face
    df = d(hx)
    V.rect(df - 2, -g.BY, 0, g.BY, g.BP)                                   # base plate
    for y in (-g.BY + 20, g.BY - 70):
        V.poly(df + 5, [(y, g.BP), (y + 50, g.BP), (y + 25 if y < 0 else y + 25, g.BP + 120)], 0.25)
    V.rect(df, -g.WB / 2, g.BP, g.WB / 2, g.ZS - 15)                     # lower body
    V.rect(df + 3, g.YC - 25, g.ZS - 15, g.YF + 25, g.ZS + 15)           # split flange
    cov = [(g.YC, g.ZS + 15), (g.YC, g.ZK), (g.YCT, g.ZCT), (0, g.ZCT), (0, g.ZS + 15)]
    V.poly(df, cov)                                                        # cover profile
    V.poly(df, [(0, g.ZS + 15), (0, g.ZFT), (g.YF, g.ZFT), (g.YF, g.ZS + 15)])   # fixed half
    V.poly(df - 1, [(g.HY0, g.ZFT), (g.HY0, g.ZH - 25), (g.HY1, g.ZH - 25), (g.HY1, g.ZFT)])     # hopper
    V.rect(df - 1, g.HY0 - 15, g.ZH - 25, g.HY1 + 15, g.ZH)
    V.arc(df + 1, 0, g.ZS, g.RARC, 90, 180, 0.35); V.arc(df + 1, 0, g.ZS, g.RARC, 0, 90, 0.35)
    for (y, z) in ((-260, 760), (-120, 880), (150, 880), (300, 760), (-380, 980), (420, 980), (-200, 1180), (420, 1180)):
        V.circ(df + 1, y, z, 14, 0.25)
    V.circ(df + 1, -250, 850, 30, 0.3); V.circ(df + 1, 200, 850, 30, 0.3)
    # hinge boss + tension screw
    V.circ(df + 10, -560, g.ZS + 55, 45); V.circ(df + 11, -560, g.ZS + 55, 18, 0.25)
    V.rect(df + 10, -245, 1185, -165, 1255); V.rect(df + 10, 45, 1185, 115, 1255)
    V.rect(df + 11, -165, 1205, 45, 1235, 0.25)
    for y in range(-155, 40, 22):
        V.ln(df + 12, y, 1205, y + 10, 1235, 0.15)
    # bearing + flywheel
    V.rect(d(g.XB) - 1, -210, 470, 210, 540)
    V.circ(d(g.XB), 0, g.ZS, 135)
    V.circ(d(g.FW_X), 0, g.ZS, g.FW_D / 2)
    V.circ(d(g.FW_X) + 1, 0, g.ZS, g.FW_D / 2 - 45, 0.25)
    V.circ(d(g.FW_X) + 1, 0, g.ZS, 85, 0.3)
    V.circ(d(g.FW_X) + 2, 0, g.ZS, g.SH_D / 2, 0.3)
    for k in range(5):
        a = math.radians(90 + 72 * k)
        V.circ(d(g.FW_X) + 2, 150 * math.cos(a), g.ZS + 150 * math.sin(a), 32, 0.25)
    V.ln(-9999, g.YC - 250, 0, g.MY + g.GR + 120, 0, 0.35)

# ================================================================== PLAN (from above; u = X, v = Y, depth = Z)
def plan(V):
    V.rect(g.BP, -g.BX, -g.BY, g.BX, g.BY)                                        # base plate
    V.rect(g.MZ + g.MR, g.MX0, g.MY - g.MR, g.MX1, g.MY + g.MR)                   # motor body
    for k in range(1, 7):
        yy = g.MY - g.MR + k * 2 * g.MR / 7
        V.ln(g.MZ + g.MR + 1, g.MX0 + 120, yy, g.MX1 - 60, yy, 0.15)
    V.rect(g.MZ + g.MR + 2, -350, g.MY - 60, -150, g.MY + g.MR + 30)             # terminal box
    V.rect(g.MZ - g.MR + 1, g.MX0 + 60, g.MY - g.MR - 40, g.MX1 - 90, g.MY + g.MR + 40, 0.25)   # base
    V.rect(g.ZS + 15, -hx - 20, g.YC - 25, hx + 20, g.YF + 25)                    # split flange
    for s in (-1, 1):
        V.rect(540, s * g.XB - 75, -210, s * g.XB + 75, 210)                      # bearing base
        V.rect(785, s * g.XB - 65, -135, s * g.XB + 65, 135)                      # bearing body
        V.circ(g.ZS + 60, s * (hx + 40), -560, 45)                                # hinge boss
    V.rect(g.ZS + g.SH_D / 2, g.PU_X, -g.SH_D / 2, g.FW_X, g.SH_D / 2, 0.25)
    V.rect(g.ZS + g.FW_D / 2, g.FW_X - g.FW_W / 2, -g.FW_D / 2, g.FW_X + g.FW_W / 2, g.FW_D / 2)
    zhi = max(g.ZS, g.MZ) + g.GR
    V.poly(zhi, [(g.GX0, -g.GR), (g.GX1, -g.GR), (g.GX1, g.MY + g.GR), (g.GX0, g.MY + g.GR)])
    V.ln(zhi + 1, g.GX0 + 25, -g.GR + 25, g.GX0 + 25, g.MY + g.GR - 25, 0.2)
    V.ln(zhi + 1, g.GX1 - 25, -g.GR + 25, g.GX1 - 25, g.MY + g.GR - 25, 0.2)
    V.rect(g.ZFT, -hx, 0, hx, g.YF)                                               # fixed half top
    V.rect(g.ZCT, -hx, g.YC, hx, 0)                                               # cover (plan)
    V.ln(g.ZCT + 1, -hx, g.YCT, hx, g.YCT, 0.3)                                   # slope / flat edge
    for x in (-210, 210):
        V.rect(g.ZCT + 2, x - 18, g.YC, x + 18, 0)
    for s in (-1, 1):                                                             # tension screws
        V.rect(1255, s * (hx + 10), -245, s * (hx + 75), 115)
    V.rect(g.ZH, -g.HX - 15, g.HY0 - 15, g.HX + 15, g.HY1 + 15)                   # hopper flange
    V.rect(g.ZH + 1, -g.HX + g.HW, g.HY0 + g.HW, g.HX - g.HW, g.HY1 - g.HW, 0.3)    # opening
    V.ln(g.ZH + 2, -g.HX + g.HW, g.HY0 + g.HW, -g.HX + g.HW + 120, g.HY0 + g.HW + 120, 0.2)
    V.ln(g.ZH + 2, g.HX - g.HW, g.HY0 + g.HW, g.HX - g.HW - 120, g.HY0 + g.HW + 120, 0.2)
    V.ln(g.ZH + 2, -g.HX + g.HW, g.HY1 - g.HW, -g.HX + g.HW + 120, g.HY1 - g.HW - 120, 0.2)
    V.ln(g.ZH + 2, g.HX - g.HW, g.HY1 - g.HW, g.HX - g.HW - 120, g.HY1 - g.HW - 120, 0.2)
    V.rect(g.ZH + 2, -g.HX + g.HW + 120, g.HY0 + g.HW + 120, g.HX - g.HW - 120, g.HY1 - g.HW - 120, 0.2)

# ------------------------------------------------------------------ layout
XL = g.GX0 - 30; XR = g.FW_X + g.FW_W / 2          # overall X extents
YLo = -575 - 45; YHi = g.MY + g.GR                  # overall Y extents (hinge boss .. guard end)
FOX = 75 - K * XL          # front/plan x of X=0
GY = 210.0                 # deck line on sheet
SOX = 230 - K * YLo        # side x of Y=0
PCY = 72.0

Vf = View(FOX, GY); front(Vf); Vf.render()
Vs = View(SOX, GY); side(Vs); Vs.render()
Vp = View(FOX, PCY + K * ((YHi + YLo) / 2)); plan(Vp); Vp.render()

def F(X, Z): return Vf.P(X, Z)
def S(Y, Z): return Vs.P(Y, Z)
def Pp(X, Y): return Vp.P(X, Y)

# ------------------------------------------------------------------ dimensions (parentheses = photo estimate)
def E(v): return f'({int(round(v / 10.0) * 10)})'
# front: overall length below, housing length above, heights right
dim_h(F(XL + 30, 0)[0], F(XR, 0)[0], GY + 10.5, F(0, zhi_ := max(g.ZS, g.MZ) - g.GR)[1] * 0 + GY, GY, E(XR - XL - 30))
dim_h(F(-hx, 0)[0], F(hx, 0)[0], F(0, g.ZH)[1] - 5.0, F(0, g.ZCT)[1], F(0, g.ZCT)[1], E(g.L))
xr = F(XR, 0)[0] + 10
dim_v(F(0, g.ZS)[1], GY, xr, F(g.FW_X, 0)[0], F(XR, 0)[0], E(g.ZS))
dim_v(F(0, g.ZH)[1], GY, xr + 14.5, F(g.HX + 15, 0)[0], F(XR, 0)[0], E(g.ZH))
# side: widths below, hopper on top, heights left
dim_h(S(-g.WB / 2, 0)[0], S(g.WB / 2, 0)[0], GY + 10.5, GY, GY, E(g.WB))
dim_h(S(YLo, 0)[0], S(YHi, 0)[0], GY + 22.5, S(0, g.ZS)[1], S(0, g.MZ)[1], E(YHi - YLo))
dim_h(S(g.HY0 - 15, 0)[0], S(g.HY1 + 15, 0)[0], S(0, g.ZH)[1] - 5.0, S(0, g.ZH)[1], S(0, g.ZH)[1], E(g.HY1 - g.HY0 + 30))
xl = S(YLo, 0)[0] - 8
dim_v(S(0, g.ZFT)[1], GY, xl, S(g.HY0, 0)[0], S(-g.BY, 0)[0], E(g.ZFT))
dim_v(S(0, g.ZH)[1], S(0, g.ZFT)[1], xl, S(g.HY0, 0)[0], S(g.HY0, 0)[0], E(g.ZH - g.ZFT))
# plan: hopper opening
yo0, yo1 = Pp(0, g.HY1 - g.HW)[1], Pp(0, g.HY0 + g.HW)[1]
dim_h(Pp(-g.HX + g.HW, 0)[0], Pp(g.HX - g.HW, 0)[0], Pp(0, g.MY + g.GR)[1] - 6.0, yo0, yo0, E(2 * (g.HX - g.HW)))
dim_v(yo0, yo1, Pp(XR, 0)[0] + 9, Pp(g.HX - g.HW, 0)[0], Pp(g.HX - g.HW, 0)[0], E(g.HY1 - g.HY0 - 2 * g.HW), side=1)
# labels
def leader(x0, y0, x1, y1):
    line(x0, y0, x1, y1, DW); add(f'<circle cx="{x0:.3f}" cy="{y0:.3f}" r="0.45" fill="{INK}"/>')
fx, fy = F(g.FW_X, g.ZS + g.FW_D / 2 - 40); leader(fx, fy, fx + 8, fy - 9); label(fx + 8.5, fy - 9.6, '플라이휠')
gx, gy_ = F(g.GX0 + 60, max(g.ZS, g.MZ) + g.GR - 60); leader(gx, gy_, gx - 2, gy_ - 13); label(gx - 2.5, gy_ - 14, '벨트커버', 'start')
mx, my = Pp(g.MX1 - 60, g.MY + 60); leader(mx, my, mx + 9, my - 4)
label(mx + 9.5, my - 4.6, '모터', 'start')
ix, iy = Pp(g.HX - g.HW - 60, g.HY1 - g.HW - 60); leader(ix, iy, ix + 14, iy - 22); label(ix + 14.5, iy - 22.6, '투입구')
cx_, cy_ = S(-300, 1260); leader(cx_, cy_, cx_ - 4, S(0, g.ZH)[1] - 9); label(cx_ - 4.5, S(0, g.ZH)[1] - 9.6, '개폐 커버', 'end')

# ------------------------------------------------------------------ frame, title, spec table, red block
BW = 0.6
add(f'<rect x="10" y="10" width="400" height="277" fill="none" stroke="{INK}" stroke-width="{BW}"/>')
TITLE = os.environ.get('TITLE', '해머 분쇄기')
TITLE_FS = 9.2 / 0.814
tw = 54.6 / 5 * len(TITLE.replace(' ', '')) + 5.0 * TITLE.count(' ')
text(203.0, 38.3 - 0.056 * TITLE_FS, TITLE, KR, TITLE_FS, 300, tl=tw)
TX0, TX1, TSPLIT = 310.0, 410.0, 378.0
TY0, HDR, RH = 10.0, 5.4, 6.75
rows_y = [TY0, TY0 + HDR] + [TY0 + HDR + RH * i for i in range(1, 11)]
TB = rows_y[-1]
add(f'<rect x="{TX0}" y="{TY0}" width="{TX1-TX0}" height="{TB-TY0:.3f}" fill="#fff" stroke="{INK}" stroke-width="{BW}"/>')
for yy in rows_y[1:-1]: line(TX0, yy, TX1, yy, 0.35)
line(TSPLIT, rows_y[2], TSPLIT, TB, 0.35)
def rb(i): return rows_y[i + 1] - 1.45
KR_T = 3.3 / 0.858
stext((TX0 + TX1) / 2 + 0.6, TY0 + HDR - 1.1, 'SPECIFICATION', 32.9, anchor='middle')
NAME2 = TITLE.replace(' ', '')
text(317.5, rb(1), '설비명:', KR, KR_T, 500, tl=12.9, adj='spacingAndGlyphs')
text(333.7, rb(1), '분쇄 및 분리설비', KR, KR_T, 500, tl=28.8, adj='spacingAndGlyphs')
text(370.0, rb(1), NAME2, KR, KR_T, 500, tl=min(3.34 * len(NAME2), 38.5), adj='spacingAndGlyphs')
LAB = [('MODEL', 317.5, 15.0), ('MOTOR', 312.5, 15.2), ('ROTARY CUTTER DIAMETER', 312.5, 62.1),
       ('ROTARY CUTTER', 312.5, 37.5), ('STATIONARY CUTTER', 312.5, 47.5), ('SCREEN HOLE', 312.5, 31.7), ('R.P.M.', 312.5, 13.75)]
for i, (s_, x, w) in enumerate(LAB): stext(x, rb(i + 2), s_, w)
VAL = json.loads(os.environ.get('VALS', '["미확인","미확인","미확인","미확인","미확인","미확인","미확인"]'))
for i, v in enumerate(VAL):
    if any('가' <= ch <= '힣' for ch in v): text(380.8, rb(i + 2), v, KR, KR_T, 700)
    else: stext(380.5, rb(i + 2), v, None)
text(312.5, rb(9), '분쇄생산량', KR, KR_T, 700, tl=19.6, adj='spacingAndGlyphs')
stext(332.1, rb(9), ':', None); text(333.6, rb(9), os.environ.get('CAP', '미확인'), KR, KR_T, 700)
add(f'<rect x="298" y="237" width="112" height="50" fill="none" stroke="{RED}" stroke-width="0.6"/>')

svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="420mm" height="297mm" viewBox="0 0 420 297">'
       '<rect width="420" height="297" fill="#fff"/>' + ''.join(o) + '</svg>')
OUT = os.environ.get('OUT', H + '/hc')
open(OUT + '.svg', 'w').write(svg)
open(OUT + '.html', 'w').write('<!DOCTYPE html><html><head><meta charset="utf-8"><style>@page{size:420mm 297mm;margin:0}'
                               'html,body{margin:0;padding:0}svg{display:block}</style></head><body>' + svg + '</body></html>')
print('ok', 'X', XR - XL - 30, 'Y', YHi - YLo)
