"""2차 분쇄기 A3 drawing, format copied from the 1차 template sheet (measured from scan).
All units mm, A3 landscape 420 x 297. Views 1:25 traced from the user's drawing."""
import json, math, os
H = os.path.dirname(os.path.abspath(__file__))
TR = json.load(open(H + '/traced.json'))

K = 0.04                     # 1:25
DYP, DYF = 4.0, 7.0          # vertical shift of plan / front+side vs. user's sheet
FX0 = 407 / (2858 / 420)     # front & plan frame-left x  (59.81)
SX0 = 1394 / (2858 / 420)    # side frame-left x
GY = 1548 / (2858 / 420) + DYF   # ground line
PY0 = 744 / (2858 / 420) + DYP   # plan depth-0 line

def F(X, Y): return (FX0 + K * X, GY - K * Y)
def Sd(X, Y): return (SX0 + K * X, GY - K * Y)
def P(X, D): return (FX0 + K * X, PY0 - K * D)

INK = '#000'
RED = '#C8102E'
o = []
def add(s): o.append(s)
def line(x1, y1, x2, y2, w=0.25, c=INK):
    add(f'<line x1="{x1:.3f}" y1="{y1:.3f}" x2="{x2:.3f}" y2="{y2:.3f}" stroke="{c}" stroke-width="{w}" stroke-linecap="butt"/>')
def poly(pts, w=0.3, fill='none', close=True, c=INK):
    d = 'M' + ' L'.join(f'{x:.3f} {y:.3f}' for x, y in pts) + (' Z' if close else '')
    add(f'<path d="{d}" fill="{fill}" stroke="{c}" stroke-width="{w}" stroke-linejoin="round"/>')
def circ(x, y, r, w=0.3, fill='none'):
    add(f'<circle cx="{x:.3f}" cy="{y:.3f}" r="{r:.3f}" fill="{fill}" stroke="{INK}" stroke-width="{w}"/>')
def text(x, y, s, fam, size, weight=400, anchor='start', tl=None, adj='spacing', rot=0, ls=0, c=INK):
    t = f' textLength="{tl:.3f}" lengthAdjust="{adj}"' if tl else ''
    r = f' transform="rotate({rot} {x:.3f} {y:.3f})"' if rot else ''
    l = f' letter-spacing="{ls}"' if ls else ''
    add(f'<text x="{x:.3f}" y="{y:.3f}" font-family="{fam}" font-size="{size:.3f}" font-weight="{weight}" '
        f'text-anchor="{anchor}" fill="{c}"{t}{l}{r}>{s}</text>')

from PIL import ImageFont
_CAL = ImageFont.truetype('/usr/share/fonts/truetype/crosextra/Caladea-Bold.ttf', 1000)
def stext(x, y, s, target, fs=None, ls=0.42, anchor='start'):
    """serif bold table text: tracked by ls (mm) then squeezed horizontally to the template width"""
    fs = fs or SERIF_FS
    w = _CAL.getlength(s) / 1000 * fs + ls * (len(s) - 1)
    sx = target / w if target else 1.0
    if anchor == 'middle': x = x - (target or w) / 2
    add(f'<text transform="translate({x:.3f} {y:.3f}) scale({sx:.4f} 1)" font-family="Caladea" font-weight="700" '
        f'font-size="{fs:.3f}" letter-spacing="{ls}" fill="{INK}">{s}</text>')
# ---- measured template text styles -------------------------------------------------
SERIF = "Caladea"          # bold serif of the spec table, cap height 3.4
SERIF_FS = 5.1
KR = "Pretendard"
DIMF = "Liberation Sans"   # narrow numerals: digit height 4.9, pitch 2.45
DIM_FS = 4.9 / 0.708
PITCH = 2.45
def dimtext(x, y, s, rot=0):
    w = sum(PITCH if ch.isdigit() else 1.25 for ch in s)
    text(x, y, s, DIMF, DIM_FS, 400, 'middle', tl=w, adj='spacingAndGlyphs', rot=rot)
KR_LBL_FS = 4.3 / 0.858     # label glyph height 4.3 (집진덕트)
KR_LBL_LS = 0.9
def label(x, y, s, anchor='start'):
    text(x, y, s, KR, KR_LBL_FS, 400, anchor, ls=KR_LBL_LS)

AL, AW = 3.5, 1.4          # arrow length / width (closed, filled)
EXT = 4.0                  # extension beyond dim line
GAP = 1.8                  # text gap above dim line
DW = 0.25
def arrow(x, y, ang):
    a = math.radians(ang)
    bx, by = x - AL * math.cos(a), y - AL * math.sin(a)
    px, py = -math.sin(a) * AW / 2, math.cos(a) * AW / 2
    add(f'<path d="M{x:.3f} {y:.3f} L{bx+px:.3f} {by+py:.3f} L{bx-px:.3f} {by-py:.3f} Z" fill="{INK}"/>')
def dim_h(x1, x2, y, ys1, ys2, val):
    """horizontal dim at y; ext lines from object points y=ys1 (at x1) / ys2 (at x2)"""
    s = 1 if y > ys1 else -1
    line(x1, ys1, x1, y + s * EXT, DW); line(x2, ys2, x2, y + s * EXT, DW)
    line(x1, y, x2, y, DW); arrow(x1, y, 180); arrow(x2, y, 0)
    dimtext((x1 + x2) / 2, y - GAP, val)
def dim_v(y1, y2, x, xs1, xs2, val, side=-1):
    """vertical dim at x; ext lines from object points x=xs1 (at y1) / xs2 (at y2); text on left (side=-1) or right"""
    for yy, xs in ((y1, xs1), (y2, xs2)):
        s = 1 if x > xs else -1
        line(xs, yy, x + s * EXT, yy, DW)
    line(x, y1, x, y2, DW); arrow(x, min(y1, y2), -90); arrow(x, max(y1, y2), 90)
    tx = x - GAP if side < 0 else x + GAP + 4.9
    dimtext(tx, (y1 + y2) / 2, val, rot=-90)

# ---- sheet frame -------------------------------------------------------------------
BW = 0.6
add(f'<rect x="10" y="10" width="400" height="277" fill="none" stroke="{INK}" stroke-width="{BW}"/>')

# ---- views (traced linework) -------------------------------------------------------
# hydraulic power unit, drawn first so traced linework lies on top
def hpu_front():
    t = [F(150, 75), F(560, 75), F(560, 300), F(150, 300)]
    poly(t, 0.3, '#fff')
    poly([F(180, 300), F(250, 300), F(250, 335), F(180, 335)], 0.3, '#fff')        # filler/breather
    poly([F(290, 300), F(400, 300), F(400, 350), F(290, 350)], 0.3, '#fff')        # valve block
    for xx in (315, 365):
        poly([F(xx - 6, 350), F(xx + 6, 350), F(xx + 6, 430), F(xx - 6, 430)], 0.25, '#fff')
    cx, cy = F(470, 382); circ(cx, cy, 82 * K, 0.3, '#fff'); circ(cx, cy, 30 * K, 0.25)   # motor end
    for i in range(3):
        line(*F(160 + i * 6, 120 + i * 0), *F(160 + i * 6, 120), 0.2)
    lx, ly = F(150, 190)
    return lx, ly
def hpu_side():
    poly([Sd(130, 75), Sd(470, 75), Sd(470, 300), Sd(130, 300)], 0.3, '#fff')
    poly([Sd(150, 300), Sd(420, 300), Sd(420, 464), Sd(150, 464)], 0.3, '#fff')    # motor body (axis along depth)
    for k in range(1, 6):
        yy = 300 + k * 164 / 6
        line(*Sd(150, yy), *Sd(420, yy), 0.15)
    # cylinder tube below the deck lies in front of the unit
    poly([Sd(546, 473), Sd(640, 473), Sd(515, 238), Sd(440, 222)], 0.0, '#fff')

hpu_side()
hlx, hly = hpu_front()
add(f'<g fill="{INK}" fill-rule="evenodd" stroke="none"><path transform="translate(0,{DYP})" d="{TR["plan"]}"/>'
    f'<path transform="translate(0,{DYF})" d="{TR["front"]}"/>'
    f'<path transform="translate(0,{DYF})" d="{TR["side"]}"/></g>')

line(*Sd(2202, 2640), *Sd(2202, 1862), 0.32)
# ---- dimensions ----------------------------------------------------------------------
# plan: hopper top width 1160
yh = P(0, 2205)[1]
dim_h(P(418, 0)[0], P(1582, 0)[0], yh - 5.4, yh, yh, '1160')
# front: body width 1300, overall width 2140, height (2640)
yt = F(0, 2640)[1]
dim_h(F(349, 0)[0], F(1649, 0)[0], yt - 4.4, F(0, 1240)[1], F(0, 1240)[1], '1300')
dim_h(F(0, 0)[0], F(2140, 0)[0], GY + 10.5, GY, GY, '2140')
dim_v(yt, GY, F(2140, 0)[0] + 12.6, F(1598, 0)[0], F(2165, 0)[0], '(2640)')
# side: 1240 + 1400 chain on the left, 770 and 2470 on the right, 2150 below
xl = SX0 - 9.6
dim_v(Sd(0, 1240)[1], GY, xl, Sd(1090, 0)[0], Sd(-30, 0)[0], '1240')
dim_v(yt, Sd(0, 1240)[1], xl, Sd(1550, 0)[0], Sd(1090, 0)[0], '1400')
dim_h(Sd(0, 0)[0], Sd(2150, 0)[0], GY + 10.5, GY, GY, '2150')
x770 = Sd(2200, 0)[0] + 11.0
dim_v(yt, Sd(0, 1870)[1], x770, Sd(2200, 0)[0], Sd(2200, 0)[0], '770')
x2470 = x770 + 15.9
y2470 = Sd(0, 2470)[1]
dim_v(y2470, GY, x2470, Sd(2230, 0)[0], Sd(2180, 0)[0], '2470')
label(x2470 + 2.0, y2470 - 1.6, '공급 컨베이어 끝')
# hydraulic unit label (leader)
lx2, ly2 = hlx - 2, GY + 4.5
add(f'<path d="M{F(260,150)[0]:.3f} {F(260,150)[1]:.3f} L{FX0-3:.3f} {F(0,150)[1]+0:.3f}" stroke="{INK}" stroke-width="{DW}" fill="none"/>')
add(f'<circle cx="{F(260,150)[0]:.3f}" cy="{F(260,150)[1]:.3f}" r="0.45" fill="{INK}"/>')
label(FX0 - 4, F(0, 150)[1] + 1.6, '유압유니트', 'end')

# ---- title -----------------------------------------------------------------------
TITLE_FS = 9.2 / 0.814
text(203.0, 38.3 - 0.056 * TITLE_FS, '2차 분쇄기', KR, TITLE_FS, 300, tl=54.6)

# ---- specification table ------------------------------------------------------------
TX0, TX1, TSPLIT = 310.0, 410.0, 378.0
TY0, HDR, RH = 10.0, 5.4, 6.75
rows_y = [TY0, TY0 + HDR] + [TY0 + HDR + RH * i for i in range(1, 11)]
TB = rows_y[-1]
add(f'<rect x="{TX0}" y="{TY0}" width="{TX1-TX0}" height="{TB-TY0:.3f}" fill="#fff" stroke="{INK}" stroke-width="{BW}"/>')
for yy in rows_y[1:-1]:
    line(TX0, yy, TX1, yy, 0.35)
line(TSPLIT, rows_y[2], TSPLIT, TB, 0.35)
def rb(i): return rows_y[i + 1] - 1.45           # baseline in row i
stext((TX0 + TX1) / 2 + 0.6, TY0 + HDR - 1.1, 'SPECIFICATION', 32.9, anchor='middle')
KR_T = 3.3 / 0.858
text(317.5, rb(1) + 0.0, '설비명:', KR, KR_T, 500, tl=12.9, adj='spacingAndGlyphs')
text(333.7, rb(1), '분쇄 및 분리설비', KR, KR_T, 500, tl=28.8, adj='spacingAndGlyphs')
text(370.0, rb(1), '2차분쇄기', KR, KR_T, 500, tl=16.7, adj='spacingAndGlyphs')
LAB = [('MODEL', 317.5, 15.0), ('MOTOR', 312.5, 15.2), ('ROTARY  CUTTER  DIAMETER', 312.5, 62.1),
       ('ROTARY  CUTTER', 312.5, 37.5), ('STATIONARY  CUTTER', 312.5, 47.5), ('SCREEN  HOLE', 312.5, 31.7),
       ('R.P.M.', 312.5, 13.75)]
for i, (s, x, w) in enumerate(LAB):
    stext(x, rb(i + 2), s.replace('  ', ' '), w)
VAL = ['미확인', None, '미확인', '미확인', '미확인', '미확인', '미확인']
for i, v in enumerate(VAL):
    if v:
        text(380.8, rb(i + 2), v, KR, KR_T, 700)
stext(378.4, rb(3), '86kW*115HP*4P', 31.2, ls=0.25)
text(312.5, rb(9), '분쇄생산량', KR, KR_T, 700, tl=19.6, adj='spacingAndGlyphs')
stext(332.1, rb(9), ':', None)
text(333.6, rb(9), '미확인', KR, KR_T, 700)

# ---- red block (bottom right, as template) -----------------------------------------------
add(f'<rect x="298" y="237" width="112" height="50" fill="none" stroke="{RED}" stroke-width="0.6"/>')

svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="420mm" height="297mm" viewBox="0 0 420 297">'
       '<rect width="420" height="297" fill="#fff"/>' + ''.join(o) + '</svg>')
open(H + '/2nd.svg', 'w').write(svg)
html = ('<!DOCTYPE html><html><head><meta charset="utf-8"><style>@page{size:420mm 297mm;margin:0}'
        'html,body{margin:0;padding:0}svg{display:block}</style></head><body>' + svg + '</body></html>')
open(H + '/2nd.html', 'w').write(html)
print('ok', round(TB, 2))
