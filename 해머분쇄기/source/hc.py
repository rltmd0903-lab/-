"""2차 분쇄기(해머식) + 가대 A3 시공도 — 1차 도면 양식.
치수 표기: 괄호 없는 값 = 현장 실측(사용자 제공), ( ) = 사진 추정(참고).
축: X = 로터축(+ 플라이휠 쪽, - 벨트 쪽), Y = 수평(- 개폐 커버 쪽, + 호퍼/모터 쪽), Z = 바닥(FL) 기준 높이.
분쇄기 본체는 1차 사진 분석 형상(구 단위)을 실측 높이 1,260 기준 배율 SC로 축소해 그린다."""
import math, os, json, sys
H = os.path.dirname(os.path.abspath(__file__))

# ------------------------------------------------------------------ 실측값 (사용자 제공)
M = dict(DECK=2000,      # 바닥 ~ 가대 데크 상단
         HOP=1260,       # 데크 ~ 투입구 상단
         FLX=740, FLY=460,   # 투입구 상부 플랜지 외곽 (축 방향 x 직각 방향)
         ROTW=600,       # 로터(분쇄실) 내부 폭
         CHUTE=960,      # 데크 ~ 배출 슈트 하단
         BX=1600, BYL=2300,  # 하부 보: 축 방향 / 직각 방향
         DKX=1800)       # 데크 축 방향 길이 (제공 사진 표기 '가로폭 1800')
# ------------------------------------------------------------------ 추정값 (사진)
E_ = dict(COLC=680,      # 기둥 축방향 중심간격
          COL=150,       # 기둥·보 H-150x150
          OVX_P=670,     # 하부 보 플라이휠 쪽 돌출 (기둥 중심에서)
          PED=210, BPT=20, BPW=250,   # 받침 기둥 높이, 베이스 PL 두께/폭
          DKT=9,         # 데크 판 두께
          CHX=220, CHY=220, CHF=300, CHFZ=1600)   # 슈트 반폭, 깔때기 상단 반폭, 깔때기 하단 EL
if len(sys.argv) > 1:
    o_ = json.load(open(sys.argv[1])); M.update({k: v for k, v in o_.items() if k in M}); E_.update({k: v for k, v in o_.items() if k in E_})
m = type('m', (), M); e = type('e', (), E_)

SC = M['HOP'] / 1520.0           # 구 추정 형상 -> 실측 배율
# 구 단위 분쇄기 형상 (실치수 = 값 x SC). 투입구 플랜지는 실측에 맞춤.
G = dict(L=900, WB=900, YC=-475, YF=537, ZS=650, ZK=1076, ZCT=1440, YCT=-125, ZFT=1292, ZH=1520,
         HY0=30, HY1=30 + (M['FLY'] / SC - 30), HX=(M['FLX'] / SC - 30) / 2, HW=27, BP=25, BX=500, BY=470,
         RARC=360, XB=600, FW_D=500, FW_W=150, FW_X=875, PU_D=560, PU_W=170, PU_X=-875, SH_D=100,
         MY=950, MZ=450, MR=215, MX0=-700, MX1=130, GR=320, GX0=-1000, GX1=-745)
g = type('g', (), G)
hx = g.L / 2

K = 1 / 30.0     # 1:30
INK = '#000'; RED = '#C8102E'
o = []
def add(s): o.append(s)
def line(x1, y1, x2, y2, w=0.25, c=INK, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    add(f'<line x1="{x1:.3f}" y1="{y1:.3f}" x2="{x2:.3f}" y2="{y2:.3f}" stroke="{c}" stroke-width="{w}"{d}/>')
def path(d, w=0.3, fill='#fff', dash=None):
    ds = f' stroke-dasharray="{dash}"' if dash else ''
    add(f'<path d="{d}" fill="{fill}" stroke="{INK}" stroke-width="{w}" stroke-linejoin="round" fill-rule="evenodd"{ds}/>')
def text(x, y, s, fam, size, weight=400, anchor='start', tl=None, adj='spacing', rot=0, ls=0, c=INK):
    t = f' textLength="{tl:.3f}" lengthAdjust="{adj}"' if tl else ''
    r = f' transform="rotate({rot} {x:.3f} {y:.3f})"' if rot else ''
    l = f' letter-spacing="{ls}"' if ls else ''
    add(f'<text x="{x:.3f}" y="{y:.3f}" font-family="{fam}" font-size="{size:.3f}" font-weight="{weight}" '
        f'text-anchor="{anchor}" fill="{c}"{t}{l}{r}>{s}</text>')

# ------------------------------------------------------------------ 템플릿 서식 (1차 스캔 실측)
from PIL import ImageFont
_CAL = ImageFont.truetype('/usr/share/fonts/truetype/crosextra/Caladea-Bold.ttf', 1000)
SERIF_FS = 5.1; KR = 'Pretendard'; DIMF = 'Liberation Sans'; DIM_FS = 4.9 / 0.708; PITCH = 2.45
KR_LBL_FS = 4.3 / 0.858; KR_LBL_LS = 0.9
KR_S = 3.0 / 0.858          # 부재 주기 (작은 글씨)
AL, AW, EXT, GAP, DW = 3.5, 1.4, 4.0, 1.8, 0.25
CL = '5 1 0.8 1'            # 일점쇄선
HID = '1.2 0.8'             # 숨은선
def stext(x, y, s, target, fs=None, ls=0.42, anchor='start'):
    fs = fs or SERIF_FS
    w = _CAL.getlength(s) / 1000 * fs + ls * (len(s) - 1)
    sx = target / w if target else 1.0
    if anchor == 'middle': x = x - (target or w) / 2
    add(f'<text transform="translate({x:.3f} {y:.3f}) scale({sx:.4f} 1)" font-family="Caladea" font-weight="700" '
        f'font-size="{fs:.3f}" letter-spacing="{ls}" fill="{INK}">{s}</text>')
def tw_dim(s): return sum(PITCH if ch.isdigit() else 1.25 for ch in s)
def dimtext(x, y, s, rot=0):
    text(x, y, s, DIMF, DIM_FS, 400, 'middle', tl=tw_dim(s), adj='spacingAndGlyphs', rot=rot)
def label(x, y, s, anchor='start'):
    text(x, y, s, KR, KR_LBL_FS, 400, anchor, ls=KR_LBL_LS)
def slabel(x, y, s, anchor='start'):
    text(x, y, s, KR, KR_S, 400, anchor, ls=0.3)
def arrow(x, y, ang):
    a = math.radians(ang)
    bx, by = x - AL * math.cos(a), y - AL * math.sin(a)
    px, py = -math.sin(a) * AW / 2, math.cos(a) * AW / 2
    add(f'<path d="M{x:.3f} {y:.3f} L{bx+px:.3f} {by+py:.3f} L{bx-px:.3f} {by-py:.3f} Z" fill="{INK}"/>')
def dim_h(x1, x2, y, ys1, ys2, val, tx=None, ext=True):
    if ext:
        for xx, ys in ((x1, ys1), (x2, ys2)):
            s = 1 if y > ys else -1
            line(xx, ys + s * 1.0, xx, y + s * 1.5, DW)
    line(x1, y, x2, y, DW); arrow(x1, y, 180); arrow(x2, y, 0)
    dimtext(tx if tx is not None else (x1 + x2) / 2, y - GAP + 0.6, val)
def dim_v(y1, y2, x, xs1, xs2, val, side=-1, ty=None):
    for yy, xs in ((y1, xs1), (y2, xs2)):
        s = 1 if x > xs else -1
        line(xs + s * 1.0, yy, x + s * 1.5, yy, DW)
    line(x, y1, x, y2, DW); arrow(x, min(y1, y2), -90); arrow(x, max(y1, y2), 90)
    tx = x - GAP + 0.6 if side < 0 else x + GAP - 0.6 + 4.9
    dimtext(tx, ty if ty is not None else (y1 + y2) / 2, val, rot=-90)
def leader(x0, y0, x1, y1, x2=None):
    line(x0, y0, x1, y1, DW); add(f'<circle cx="{x0:.3f}" cy="{y0:.3f}" r="0.45" fill="{INK}"/>')
    if x2 is not None: line(x1, y1, x2, y1, DW)
def bubble(x, y, s, r=2.8):
    add(f'<circle cx="{x:.3f}" cy="{y:.3f}" r="{r}" fill="#fff" stroke="{INK}" stroke-width="0.3"/>')
    text(x, y + 1.15, s, DIMF, 3.2 / 0.716, 400, 'middle')
def level(x, y, s, side=1, xl=None):
    """건축 레벨 기호: 수평 지시선 + ▽ + EL 표기. x = 기호 위치, xl = 지시선 시작"""
    if xl is not None: line(xl, y, x + side * 22, y, 0.2)
    add(f'<path d="M{x:.3f} {y:.3f} L{x-1.4:.3f} {y-2.2:.3f} L{x+1.4:.3f} {y-2.2:.3f} Z" fill="none" stroke="{INK}" stroke-width="0.25"/>')
    text(x + side * 2.4, y - 0.9, s, DIMF, 2.9 / 0.716, 400, 'start' if side > 0 else 'end')
def ground(x0, x1, y):
    line(x0, y, x1, y, 0.5)
    xx = x0 + 1.0
    while xx < x1 - 1.5:
        line(xx, y + 0.3, xx - 1.6, y + 1.9, 0.18); xx += 2.2
def E(v): return f'({int(round(v / 10.0) * 10)})'
def Mv(v): return f'{int(round(v))}'

# ------------------------------------------------------------------ 뷰 (화가 알고리즘)
class View:
    def __init__(s, ox, oy, k):
        s.ox, s.oy, s.k, s.items = ox, oy, k, []
    def P(s, u, v): return (s.ox + s.k * u, s.oy - s.k * v)
    def poly(s, depth, pts, w=0.3, fill='#fff', dash=None):
        s.items.append((depth, 'p', pts, w, (fill, dash)))
    def rect(s, depth, u0, v0, u1, v1, w=0.3, fill='#fff', dash=None):
        s.poly(depth, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], w, fill, dash)
    def circ(s, depth, u, v, r, w=0.3, fill='#fff', dash=None):
        s.items.append((depth, 'c', (u, v, r), w, (fill, dash)))
    def ln(s, depth, u0, v0, u1, v1, w=0.25, dash=None):
        s.items.append((depth, 'l', (u0, v0, u1, v1, dash), w, None))
    def arc(s, depth, u, v, r, a0, a1, w=0.3, dash=None):
        s.items.append((depth, 'a', (u, v, r, a0, a1, dash), w, None))
    def render(s):
        for depth, kind, gg, w, st in sorted(s.items, key=lambda t: t[0]):
            if kind == 'p':
                d = 'M' + ' L'.join('%.3f %.3f' % s.P(*p) for p in gg) + ' Z'
                path(d, w, st[0], st[1])
            elif kind == 'c':
                x, y = s.P(gg[0], gg[1]); ds = f' stroke-dasharray="{st[1]}"' if st[1] else ''
                add(f'<circle cx="{x:.3f}" cy="{y:.3f}" r="{s.k*gg[2]:.3f}" fill="{st[0]}" stroke="{INK}" stroke-width="{w}"{ds}/>')
            elif kind == 'l':
                x0, y0 = s.P(gg[0], gg[1]); x1, y1 = s.P(gg[2], gg[3]); line(x0, y0, x1, y1, w, dash=gg[4])
            elif kind == 'a':
                u, v, r, a0, a1, dash = gg
                x0, y0 = s.P(u + r * math.cos(math.radians(a0)), v + r * math.sin(math.radians(a0)))
                x1, y1 = s.P(u + r * math.cos(math.radians(a1)), v + r * math.sin(math.radians(a1)))
                large = 1 if abs(a1 - a0) > 180 else 0
                ds = f' stroke-dasharray="{dash}"' if dash else ''
                add(f'<path d="M{x0:.3f} {y0:.3f} A{s.k*r:.3f} {s.k*r:.3f} 0 {large} 0 {x1:.3f} {y1:.3f}" fill="none" stroke="{INK}" stroke-width="{w}"{ds}/>')

def stadium(c1, c2, r, n=24):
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
def hsec(V, depth, u, v, b=150, h=150, tw=7, tf=10, w=0.25):
    """H형강 단면 (u,v = 중심, 플랜지 수평)"""
    pts = [(-b/2, -h/2), (b/2, -h/2), (b/2, -h/2+tf), (tw/2, -h/2+tf), (tw/2, h/2-tf), (b/2, h/2-tf), (b/2, h/2),
           (-b/2, h/2), (-b/2, h/2-tf), (-tw/2, h/2-tf), (-tw/2, -h/2+tf), (-b/2, -h/2+tf)]
    V.poly(depth, [(u + a, v + c) for a, c in pts], w)

# ================================================================== 가대 (실치수, Z = FL 기준)
CX = e.COLC / 2                      # 기둥 X = ±CX
CY = m.BYL / 2 - e.COL / 2           # 기둥 Y = ±CY (하부 보 외곽 2300 에 맞춤)
BX0 = -CX - (m.BX - e.COLC - e.OVX_P); BX1 = CX + e.OVX_P      # 하부 X 보 범위 (길이 1600)
DX0 = BX0 - (m.DKX - m.BX) / 2; DX1 = BX1 + (m.DKX - m.BX) / 2  # 데크 X 범위 (길이 1800)
ZB0 = e.BPT + e.PED; ZB1 = ZB0 + e.COL                         # 하부 보 하단/상단
ZD1 = m.DECK; ZD0 = ZD1 - e.DKT - e.COL                        # 데크 보 하단
ZCH = m.DECK - m.CHUTE                                         # 슈트 하단 EL
c2 = e.COL / 2

def stand_front(V):           # u = X, v = Z, depth = -Y
    for sy in (1, -1):                        # 먼 쪽(+Y) 먼저
        dep = -sy * CY
        for sx in (-1, 1):
            V.rect(dep - 80, sx * CX - e.BPW / 2, 0, sx * CX + e.BPW / 2, e.BPT)
            V.rect(dep - 79, sx * CX - c2, e.BPT, sx * CX + c2, ZB0)
        V.rect(dep + 75, BX0, ZB0, BX1, ZB1)
        V.ln(dep + 76, BX0, ZB0 + 10, BX1, ZB0 + 10, 0.15); V.ln(dep + 76, BX0, ZB1 - 10, BX1, ZB1 - 10, 0.15)
        for sx in (-1, 1):
            V.rect(dep + 75, sx * CX - c2, ZB1, sx * CX + c2, ZD0)
    # 배출 슈트
    V.poly(300, [(-e.CHF, ZD0), (e.CHF, ZD0), (e.CHX + 20, e.CHFZ), (-e.CHX - 20, e.CHFZ)])
    V.rect(301, -e.CHX - 30, e.CHFZ - 12, e.CHX + 30, e.CHFZ)
    V.rect(300, -e.CHX, ZCH, e.CHX, e.CHFZ - 12)
    for xx in (-e.CHX + 60, 0, e.CHX - 60): V.circ(302, xx, e.CHFZ - 6, 10, 0.2)
    # 데크 (가장자리 보 + 판)
    V.rect(1150, DX0, ZD0, DX1, ZD1 - e.DKT); V.rect(1151, DX0, ZD1 - e.DKT, DX1, ZD1)
    V.ln(1152, DX0, ZD0 + 10, DX1, ZD0 + 10, 0.15)

def stand_side(V):            # u = Y, v = Z, depth = X
    for sx in (-1, 1):
        dep = sx * CX
        for sy in (-1, 1):
            V.rect(dep - 80, sy * CY - e.BPW / 2, 0, sy * CY + e.BPW / 2, e.BPT)
            V.rect(dep - 79, sy * CY - c2, e.BPT, sy * CY + c2, ZB0)
        V.rect(dep + 75, -m.BYL / 2, ZB0, m.BYL / 2, ZB1)
        V.ln(dep + 76, -m.BYL / 2, ZB0 + 10, m.BYL / 2, ZB0 + 10, 0.15); V.ln(dep + 76, -m.BYL / 2, ZB1 - 10, m.BYL / 2, ZB1 - 10, 0.15)
        for sy in (-1, 1):
            V.rect(dep + 75, sy * CY - c2, ZB1, sy * CY + c2, ZD0)
            V.ln(dep + 76, sy * CY - c2 + 10, ZB1, sy * CY - c2 + 10, ZD0, 0.15)
            V.ln(dep + 76, sy * CY + c2 - 10, ZB1, sy * CY + c2 - 10, ZD0, 0.15)
    for sy in (-1, 1):                         # X 하부 보 끝 (H 단면)
        hsec(V, BX1, sy * CY, (ZB0 + ZB1) / 2)
    V.poly(250, [(-e.CHF, ZD0), (e.CHF, ZD0), (e.CHY + 20, e.CHFZ), (-e.CHY - 20, e.CHFZ)])
    V.rect(251, -e.CHY - 30, e.CHFZ - 12, e.CHY + 30, e.CHFZ)
    V.rect(250, -e.CHY, ZCH, e.CHY, e.CHFZ - 12)
    V.rect(DX1, -m.BYL / 2, ZD0, m.BYL / 2, ZD1 - e.DKT); V.rect(DX1 + 1, -m.BYL / 2, ZD1 - e.DKT, m.BYL / 2, ZD1)
    V.ln(DX1 + 2, -m.BYL / 2, ZD0 + 10, m.BYL / 2, ZD0 + 10, 0.15)

def stand_plan(V):            # u = X, v = Y
    V.rect(0, DX0, -m.BYL / 2, DX1, m.BYL / 2, 0.35)
    for sy in (-1, 1):        # 숨은선: 하부 보, 기둥
        for yy in (sy * CY - c2, sy * CY + c2):
            V.ln(1, BX0, yy, BX1, yy, 0.18, HID)
    for sx in (-1, 1):
        for xx in (sx * CX - c2, sx * CX + c2):
            V.ln(1, xx, -m.BYL / 2, xx, m.BYL / 2, 0.18, HID)
        for sy in (-1, 1):
            V.rect(2, sx * CX - c2, sy * CY - c2, sx * CX + c2, sy * CY + c2, 0.25, 'none', HID)
    V.ln(1, BX0, -CY - c2, BX0, CY + c2, 0.18, HID); V.ln(1, BX1, -CY - c2, BX1, CY + c2, 0.18, HID)

# ================================================================== 분쇄기 본체 (구 단위, Z = 데크 기준)
def front(V):
    d = lambda y: -y
    V.rect(d(g.MY + g.MR), g.MX0, g.MZ - g.MR, g.MX1, g.MZ + g.MR)
    for k in range(1, 7):
        zz = g.MZ - g.MR + k * 2 * g.MR / 7
        V.ln(d(g.MY + g.MR) + 1, g.MX0 + 120, zz, g.MX1 - 60, zz, 0.15)
    V.rect(d(g.MY + g.MR) + 1, g.MX0 + 60, 0, g.MX1 - 90, g.MZ - g.MR - 5)
    V.rect(d(g.HY1), -g.HX, g.ZFT, g.HX, g.ZH - 25)
    V.rect(d(g.HY1) + 1, -g.HX - 15, g.ZH - 25, g.HX + 15, g.ZH)
    V.rect(d(g.YF), -hx, g.ZS, hx, g.ZFT)
    V.rect(d(g.BY), -g.BX, 0, g.BX, g.BP)
    for x in (-430, -230, -30, 170, 370):
        V.poly(d(g.YC) + 2, [(x, g.BP), (x + 50, g.BP), (x + 50, g.BP + 110)], 0.25)
    V.rect(d(-g.WB / 2), -hx, g.BP, hx, g.ZS - 15)
    for x in (-200, 200):
        V.rect(d(-g.WB / 2) + 1, x - 15, g.BP + 110, x + 15, g.ZS - 15, 0.25)
    V.rect(d(g.YC - 25), -hx - 20, g.ZS - 15, hx + 20, g.ZS + 15)
    V.rect(d(g.YC), -hx, g.ZS + 15, hx, g.ZCT)
    V.ln(d(g.YC) + 1, -hx, g.ZK, hx, g.ZK, 0.3)
    for x in (-210, 210):
        V.rect(d(g.YC) + 2, x - 18, g.ZS + 15, x + 18, g.ZCT)
    V.poly(d(g.YC) + 3, [(-30, 1260), (30, 1260), (30, 1360), (-30, 1360)], 0.3)
    for x in (-330, 0, 330):
        for z in (800, 950):
            V.circ(d(g.YC) + 3, x, z, 14, 0.25)
    # 숨은선: 로터 (폭 600 실측, 직경 추정)
    rw = M['ROTW'] / SC / 2
    V.rect(d(g.YC) + 4, -rw, g.ZS - g.RARC + 30, rw, g.ZS + g.RARC - 30, 0.2, 'none', HID)
    for s in (-1, 1):
        V.circ(d(-560), s * (hx + 40), g.ZS + 55, 45)
        V.circ(d(-560) + 1, s * (hx + 40), g.ZS + 55, 18, 0.25)
        V.rect(d(-200), s * (hx + 10), 1180, s * (hx + 75), 1250)
    for s in (-1, 1):
        V.rect(d(-210), s * g.XB - 75, 470, s * g.XB + 75, 540)
        V.poly(d(-130), [(s * g.XB - 65, 540), (s * g.XB + 65, 540), (s * g.XB + 65, 760), (s * g.XB - 65, 760)])
        V.rect(d(-210) - 1, s * (hx + 5), 330, s * (g.XB - 75), 540)
    V.rect(d(-g.SH_D / 2), g.PU_X, g.ZS - g.SH_D / 2, g.FW_X, g.ZS + g.SH_D / 2, 0.25)
    V.rect(d(-g.FW_D / 2), g.FW_X - g.FW_W / 2, g.ZS - g.FW_D / 2, g.FW_X + g.FW_W / 2, g.ZS + g.FW_D / 2)
    V.ln(d(-g.FW_D / 2) + 1, g.FW_X - g.FW_W / 2 + 18, g.ZS - g.FW_D / 2, g.FW_X - g.FW_W / 2 + 18, g.ZS + g.FW_D / 2)
    V.ln(d(-g.FW_D / 2) + 1, g.FW_X + g.FW_W / 2 - 18, g.ZS - g.FW_D / 2, g.FW_X + g.FW_W / 2 - 18, g.ZS + g.FW_D / 2)
    zlo = min(g.ZS, g.MZ) - g.GR; zhi = max(g.ZS, g.MZ) + g.GR
    V.rect(d(-g.GR), g.GX0, zlo, g.GX1, zhi)
    V.rect(d(-g.GR) + 1, g.GX0 + 25, zlo + 25, g.GX1 - 25, zhi - 25, 0.2)
    V.ln(9999, g.GX0 - 60, g.ZS, g.FW_X + g.FW_W / 2 + 60, g.ZS, 0.18, CL)     # 축 중심선

def side(V):
    d = lambda x: x
    V.poly(d(g.GX0), stadium((0, g.ZS), (g.MY, g.MZ), g.GR))
    V.rect(d(g.MX0) + 1, g.MY - g.MR - 40, 0, g.MY + g.MR + 40, g.MZ - g.MR - 5)
    V.circ(d(g.MX1), g.MY, g.MZ, g.MR)
    V.circ(d(g.MX1) + 1, g.MY, g.MZ, g.MR - 45, 0.25)
    for k in range(-3, 4):
        yy = g.MY + k * 35; h = math.sqrt(max((g.MR - 45) ** 2 - (k * 35) ** 2, 0))
        V.ln(d(g.MX1) + 2, yy, g.MZ - h, yy, g.MZ + h, 0.12)
        V.ln(d(g.MX1) + 2, g.MY - h, g.MZ + k * 35, g.MY + h, g.MZ + k * 35, 0.12)
    df = d(hx)
    V.rect(df - 2, -g.BY, 0, g.BY, g.BP)
    for y in (-g.BY + 20, g.BY - 70):
        V.poly(df + 5, [(y, g.BP), (y + 50, g.BP), (y + 25, g.BP + 120)], 0.25)
    V.rect(df, -g.WB / 2, g.BP, g.WB / 2, g.ZS - 15)
    V.rect(df + 3, g.YC - 25, g.ZS - 15, g.YF + 25, g.ZS + 15)
    cov = [(g.YC, g.ZS + 15), (g.YC, g.ZK), (g.YCT, g.ZCT), (0, g.ZCT), (0, g.ZS + 15)]
    V.poly(df, cov)
    V.poly(df, [(0, g.ZS + 15), (0, g.ZFT), (g.YF, g.ZFT), (g.YF, g.ZS + 15)])
    V.poly(df - 1, [(g.HY0, g.ZFT), (g.HY0, g.ZH - 25), (g.HY1, g.ZH - 25), (g.HY1, g.ZFT)])
    V.rect(df - 1, g.HY0 - 15, g.ZH - 25, g.HY1 + 15, g.ZH)
    V.arc(df + 1, 0, g.ZS, g.RARC, 90, 180, 0.35); V.arc(df + 1, 0, g.ZS, g.RARC, 0, 90, 0.35)
    for (y, z) in ((-260, 760), (-120, 880), (150, 880), (300, 760), (-380, 980), (420, 980), (-200, 1180), (420, 1180)):
        V.circ(df + 1, y, z, 14, 0.25)
    V.circ(df + 1, -250, 850, 30, 0.3); V.circ(df + 1, 200, 850, 30, 0.3)
    V.circ(df + 10, -560, g.ZS + 55, 45); V.circ(df + 11, -560, g.ZS + 55, 18, 0.25)
    V.rect(df + 10, -245, 1185, -165, 1255); V.rect(df + 10, 45, 1185, 115, 1255)
    V.rect(df + 11, -165, 1205, 45, 1235, 0.25)
    for y in range(-155, 40, 22):
        V.ln(df + 12, y, 1205, y + 10, 1235, 0.15)
    V.rect(d(g.XB) - 1, -210, 470, 210, 540)
    V.circ(d(g.XB), 0, g.ZS, 135)
    V.circ(d(g.FW_X), 0, g.ZS, g.FW_D / 2)
    V.circ(d(g.FW_X) + 1, 0, g.ZS, g.FW_D / 2 - 45, 0.25)
    V.circ(d(g.FW_X) + 1, 0, g.ZS, 85, 0.3)
    V.circ(d(g.FW_X) + 2, 0, g.ZS, g.SH_D / 2, 0.3)
    for k in range(5):
        a = math.radians(90 + 72 * k)
        V.circ(d(g.FW_X) + 2, 150 * math.cos(a), g.ZS + 150 * math.sin(a), 32, 0.25)
    V.circ(d(g.FW_X) + 3, 0, g.ZS, g.RARC - 20, 0.2, 'none', HID)              # 로터 회전원 (숨은선)
    V.ln(9999, -g.FW_D / 2 - 60, g.ZS, g.FW_D / 2 + 60, g.ZS, 0.18, CL)
    V.ln(9999, 0, g.ZS - g.FW_D / 2 - 60, 0, g.ZS + g.FW_D / 2 + 60, 0.18, CL)

def plan(V):
    V.rect(g.BP, -g.BX, -g.BY, g.BX, g.BY)
    V.rect(g.MZ + g.MR, g.MX0, g.MY - g.MR, g.MX1, g.MY + g.MR)
    for k in range(1, 7):
        yy = g.MY - g.MR + k * 2 * g.MR / 7
        V.ln(g.MZ + g.MR + 1, g.MX0 + 120, yy, g.MX1 - 60, yy, 0.15)
    V.rect(g.MZ + g.MR + 2, -350, g.MY - 60, -150, g.MY + g.MR + 30)
    V.rect(g.MZ - g.MR + 1, g.MX0 + 60, g.MY - g.MR - 40, g.MX1 - 90, g.MY + g.MR + 40, 0.25)
    V.rect(g.ZS + 15, -hx - 20, g.YC - 25, hx + 20, g.YF + 25)
    for s in (-1, 1):
        V.rect(540, s * g.XB - 75, -210, s * g.XB + 75, 210)
        V.rect(785, s * g.XB - 65, -135, s * g.XB + 65, 135)
        V.circ(g.ZS + 60, s * (hx + 40), -560, 45)
    V.rect(g.ZS + g.SH_D / 2, g.PU_X, -g.SH_D / 2, g.FW_X, g.SH_D / 2, 0.25)
    V.rect(g.ZS + g.FW_D / 2, g.FW_X - g.FW_W / 2, -g.FW_D / 2, g.FW_X + g.FW_W / 2, g.FW_D / 2)
    zhi = max(g.ZS, g.MZ) + g.GR
    V.poly(zhi, [(g.GX0, -g.GR), (g.GX1, -g.GR), (g.GX1, g.MY + g.GR), (g.GX0, g.MY + g.GR)])
    V.ln(zhi + 1, g.GX0 + 25, -g.GR + 25, g.GX0 + 25, g.MY + g.GR - 25, 0.2)
    V.ln(zhi + 1, g.GX1 - 25, -g.GR + 25, g.GX1 - 25, g.MY + g.GR - 25, 0.2)
    V.rect(g.ZFT, -hx, 0, hx, g.YF)
    V.rect(g.ZCT, -hx, g.YC, hx, 0)
    V.ln(g.ZCT + 1, -hx, g.YCT, hx, g.YCT, 0.3)
    for x in (-210, 210):
        V.rect(g.ZCT + 2, x - 18, g.YC, x + 18, 0)
    for s in (-1, 1):
        V.rect(1255, s * (hx + 10), -245, s * (hx + 75), 115)
    V.rect(g.ZH, -g.HX - 15, g.HY0 - 15, g.HX + 15, g.HY1 + 15)
    V.rect(g.ZH + 1, -g.HX + g.HW, g.HY0 + g.HW, g.HX - g.HW, g.HY1 - g.HW, 0.3)
    i0, i1 = g.HY0 + g.HW, g.HY1 - g.HW; ins = 95
    for (x0, y0, x1, y1) in ((-g.HX + g.HW, i0, -g.HX + g.HW + ins, i0 + ins), (g.HX - g.HW, i0, g.HX - g.HW - ins, i0 + ins),
                             (-g.HX + g.HW, i1, -g.HX + g.HW + ins, i1 - ins), (g.HX - g.HW, i1, g.HX - g.HW - ins, i1 - ins)):
        V.ln(g.ZH + 2, x0, y0, x1, y1, 0.2)
    V.rect(g.ZH + 2, -g.HX + g.HW + ins, i0 + ins, g.HX - g.HW - ins, i1 - ins, 0.2)
    V.ln(9999, g.GX0 - 60, 0, g.FW_X + g.FW_W / 2 + 60, 0, 0.18, CL)

# ------------------------------------------------------------------ 배치
FLY = 244.0                                  # 정면·측면 바닥선 (FL)
FOX = 72.0                                   # 정면·평면 X=0
SOX = 196.0                                  # 측면 Y=0
PY0 = 114.0 - K * (m.BYL / 2)                # 평면 Y=0 (데크 하단 y=114)
CZ0 = FLY - K * m.DECK                       # 분쇄기 Z=0 (데크 상단)
KC = K * SC

Vsf = View(FOX, FLY, K); stand_front(Vsf); Vsf.render()
Vcf = View(FOX, CZ0, KC); front(Vcf); Vcf.render()
Vss = View(SOX, FLY, K); stand_side(Vss); Vss.render()
Vcs = View(SOX, CZ0, KC); side(Vcs); Vcs.render()
Vsp = View(FOX, PY0, K); stand_plan(Vsp); Vsp.render()
Vcp = View(FOX, PY0, KC); plan(Vcp); Vcp.render()

def F(X, Z): return (FOX + K * X, FLY - K * Z)          # 실치수 (Z = FL 기준)
def S(Y, Z): return (SOX + K * Y, FLY - K * Z)
def Pp(X, Y): return (FOX + K * X, PY0 - K * Y)
def r(v): return v * SC                                  # 구 단위 -> 실치수

# 바닥(지반) 표시
ground(F(min(g.GX0 * SC, DX0) - 80, 0)[0], F(DX1 + 80, 0)[0], FLY)
ground(S(-m.BYL / 2 - 120, 0)[0], S(m.BYL / 2 + 120, 0)[0], FLY)

# ------------------------------------------------------------------ 그리드 (기둥 중심선)
yb_f = 275.5
for i, sx in enumerate((-1, 1)):
    x = F(sx * CX, 0)[0]
    line(x, yb_f - 2.8, x, F(0, ZD1)[1], 0.18, dash=CL); bubble(x, yb_f, str(i + 1))
    x = S(sx * CY, 0)[0]
    line(x, yb_f - 2.8, x, S(0, ZD1)[1], 0.18, dash=CL); bubble(x, yb_f, 'AB'[i])
    xp = Pp(sx * CX, 0)[0]
    line(xp, Pp(0, m.BYL / 2)[1] - 22.5 + 2.8, xp, Pp(0, -m.BYL / 2)[1] + 2, 0.18, dash=CL); bubble(xp, Pp(0, m.BYL / 2)[1] - 22.5, str(i + 1))
    yp = Pp(0, sx * CY)[1]      # A = -Y (아래), B = +Y (위)
    xl_ = Pp(DX0, 0)[0] - 20.5
    line(xl_ + 2.8, yp, Pp(DX1, 0)[0] + 2, yp, 0.18, dash=CL); bubble(xl_, yp, 'AB'[i])

# ------------------------------------------------------------------ 치수
# 정면: 하부 (그리드 체인, 하부 보 1600)
y1, y2 = FLY + 8.5, FLY + 17.0
xa, xb, xc, xd = F(BX0, 0)[0], F(-CX, 0)[0], F(CX, 0)[0], F(BX1, 0)[0]
yb = F(0, ZB0)[1]
dim_h(xa, xb, y1, yb, FLY, E(-CX - BX0), tx=xa - 6.2)
dim_h(xb, xc, y1, FLY, FLY, E(e.COLC))
dim_h(xc, xd, y1, FLY, yb, E(BX1 - CX))
dim_h(xa, xd, y2, yb, yb, Mv(m.BX))
# 정면: 좌측 높이 (실측)
xL1, xL2 = F(min(g.GX0 * SC, DX0), 0)[0] - 7.0, F(min(g.GX0 * SC, DX0), 0)[0] - 16.0
yd, yh = F(0, ZD1)[1], F(0, ZD1 + m.HOP)[1]
xs_h = F(-(g.HX + 15) * SC, 0)[0]
dim_v(yd, FLY, xL1, F(DX0, 0)[0], F(BX0, 0)[0], Mv(m.DECK))
dim_v(yh, yd, xL1, xs_h, F(DX0, 0)[0], Mv(m.HOP))
dim_v(yh, FLY, xL2, xs_h, F(BX0, 0)[0], Mv(m.DECK + m.HOP))
# 정면: 상부 (투입구 740 실측, 분쇄기 전장 추정)
xf0, xf1 = F(-(g.HX + 15) * SC, 0)[0], F((g.HX + 15) * SC, 0)[0]
dim_h(xf0, xf1, yh - 5.0, yh, yh, Mv(m.FLX))
xg0, xg1 = F(g.GX0 * SC, 0)[0], F((g.FW_X + g.FW_W / 2) * SC, 0)[0]
dim_h(xg0, xg1, yh - 13.0, F(0, ZD1 + r(max(g.ZS, g.MZ) + g.GR))[1], F(0, ZD1 + r(g.ZS + g.FW_D / 2))[1],
      E(r(g.FW_X + g.FW_W / 2 - g.GX0)))
# 정면: 우측 레벨
xr = F(DX1, 0)[0]
xm = xr + 6.0
level(xm, F(0, ZD1 + m.HOP)[1], 'EL+3,260', 1, xl=xf1 + 1.0)
level(xm, F(0, ZD1 + r(g.ZS))[1], f'(EL+{int(round(ZD1 + r(g.ZS), -1)):,})', 1, xl=F((g.FW_X + g.FW_W / 2) * SC, 0)[0] + 1.0)
level(xm, F(0, ZD1)[1], 'EL+2,000', 1, xl=xr + 1.0)
level(xm, F(0, ZCH)[1], 'EL+1,040', 1, xl=F(e.CHX, 0)[0] + 1.0)
level(xm, FLY, 'FL±0', 1, xl=xr + 1.0)
# 정면: 슈트 960 (실측) — 슈트 좌측

# 측면: 하부 (그리드 체인 + 2300)
ya_, yb_ = S(-m.BYL / 2, 0)[0], S(m.BYL / 2, 0)[0]
ycA, ycB = S(-CY, 0)[0], S(CY, 0)[0]
dim_h(ycA, ycB, y1, FLY, FLY, E(2 * CY))
dim_h(ya_, yb_, y2, S(0, ZB0)[1], S(0, ZB0)[1], Mv(m.BYL))
# 측면: 상부 투입구 460 (실측)
yt = S(0, ZD1 + m.HOP)[1]
dim_h(S((g.HY0 - 15) * SC, 0)[0], S((g.HY1 + 15) * SC, 0)[0], yt - 5.0, yt, yt, Mv(m.FLY))
# 측면: 우측 (슈트 하단, 축 높이)
xsr = S(m.BYL / 2, 0)[0]
dim_v(S(0, ZD1)[1], S(0, ZCH)[1], xsr + 8.0, S(e.CHY, 0)[0], S(e.CHY, 0)[0], Mv(m.CHUTE), side=1)
dim_v(S(0, ZD1 + r(g.ZS))[1], S(0, ZD1)[1], xsr + 8.0, S(r(g.MY + g.MR), 0)[0], xsr, E(r(g.ZS)), side=1)
dim_v(S(0, ZD1 + m.HOP)[1], S(0, ZD1 + r(g.ZS))[1], xsr + 8.0, S((g.HY1 + 15) * SC, 0)[0], S(r(g.MY + g.MR), 0)[0], E(m.HOP - r(g.ZS)), side=1)
# 측면: 좌측 분쇄기 폭 (추정)

# 평면: 상부 X (그리드 + 데크 1800), 좌측 Y (그리드 + 2300)
pt = Pp(0, m.BYL / 2)[1]
dim_h(Pp(-CX, 0)[0], Pp(CX, 0)[0], pt - 6.5, pt - 22.5 + 2.8, pt - 22.5 + 2.8, E(e.COLC), ext=False)
dim_h(Pp(DX0, 0)[0], Pp(DX1, 0)[0], pt - 13.5, pt, pt, Mv(m.DKX))
pl = Pp(DX0, 0)[0]
dim_v(Pp(0, CY)[1], Pp(0, -CY)[1], pl - 6.5, pl - 20.5 + 2.8, pl - 20.5 + 2.8, E(2 * CY))
dim_v(Pp(0, m.BYL / 2)[1], Pp(0, -m.BYL / 2)[1], pl - 13.5, pl, pl, Mv(m.BYL))

# ------------------------------------------------------------------ 주기 (지시선)
fx, fy = F(r(g.FW_X), ZD1 + r(g.ZS + g.FW_D / 2) - 30)
leader(fx, fy, fx + 6, fy - 9, fx + 21); label(fx + 6.5, fy - 9.8, '플라이휠')
gx, gy_ = F(r(g.GX0 + 60), ZD1 + r(max(g.ZS, g.MZ) + g.GR) - 40)
leader(gx, gy_, 35.0, 128.0, 14.0); label(14.0, 127.2, '벨트커버', 'start')
kx, ky = F(CX + c2 - 20, 1300)
leader(kx, ky, 95.0, 197.0, 131.0); slabel(95.5, 196.2, '기둥 H-150×150 (추정)')
bx_, by_ = F(BX1 - 150, (ZB0 + ZB1) / 2)
leader(bx_, by_, 112.0, 229.0, 150.0); slabel(112.5, 228.2, '하부 보 H-150×150 (추정)')
ux, uy = F(e.CHX - 40, 1250)
leader(ux, uy, 95.0, 222.0, 112.0); slabel(95.5, 221.2, '배출 슈트')
dx_, dy_ = F(DX1 - 100, ZD1 - 70)
leader(dx_, dy_, 108.0, 188.0, 140.0); slabel(108.5, 187.2, '데크 보 H-150 (추정)')
# 측면
mx_, my_ = S(r(g.MY), ZD1 + r(g.MZ + g.MR))
leader(mx_, my_, mx_ + 5, my_ - 12, mx_ + 18); label(mx_ + 5.5, my_ - 12.8, '모터')
tx_, ty_ = S(r(-60), ZD1 + r(1220))
leader(tx_, ty_, 166.0, 128.0, 136.0); label(136.0, 127.2, '텐션 스크류', 'start')
vx_, vy_ = S(r(-300), ZD1 + r(1250))
leader(vx_, vy_, 162.0, 142.0, 137.0); label(137.0, 141.2, '개폐 커버', 'start')
hx_, hy_ = S(r(-560), ZD1 + r(g.ZS + 55))
leader(hx_, hy_, 160.0, 158.0, 140.0); slabel(140.0, 157.2, '커버 힌지', 'start')
px_, py_ = S(CY + 60, e.BPT / 2)
leader(px_, py_, px_ + 8, py_ - 9, px_ + 34); slabel(px_ + 8.5, py_ - 9.8, 'BASE PL (상세 B)')
# 평면
ix, iy = Pp(r(g.HX - 80), r(g.HY1 - 80))
leader(ix, iy, 113.0, 62.0, 128.0); label(113.5, 61.2, '투입구')
qx, qy = Pp(r(g.MX1 - 60), r(g.MY + 60))
leader(qx, qy, 113.0, 47.0, 125.0); label(113.5, 46.2, '모터')
ex, ey = Pp(DX1 - 150, -m.BYL / 2 + 200)
leader(ex, ey, ex + 7, ey + 6, ex + 22); slabel(ex + 7.5, ey + 5.2, '데크')

# ------------------------------------------------------------------ 상세 A: 투입구 (1:10)
KA = 1 / 15.0
ax0, ay0 = 200.0, 75.0           # 플랜지 중심
fxh, fyh = m.FLX / 2, m.FLY / 2
ixh, iyh = r(g.HX - g.HW), r(g.HY1 - g.HY0 - 2 * g.HW) / 2
def A(x, y): return (ax0 + KA * x, ay0 - KA * y)
x0, y0 = A(-fxh, fyh); add(f'<rect x="{x0:.3f}" y="{y0:.3f}" width="{KA*m.FLX:.3f}" height="{KA*m.FLY:.3f}" fill="#fff" stroke="{INK}" stroke-width="0.35"/>')
x0, y0 = A(-ixh, iyh); add(f'<rect x="{x0:.3f}" y="{y0:.3f}" width="{KA*2*ixh:.3f}" height="{KA*2*iyh:.3f}" fill="#fff" stroke="{INK}" stroke-width="0.3"/>')
rw2 = m.ROTW / 2
for sx in (-1, 1):
    xx = A(sx * rw2, 0)[0]; line(xx, A(0, iyh)[1], xx, A(0, -iyh)[1], 0.22, dash=HID)
    for sy in (-1, 1):       # 내부 경사 라이너 모서리
        line(*A(sx * ixh, sy * iyh), *A(sx * (rw2 - 20), sy * (iyh - 70)), 0.18)
line(*A(-rw2 + 20, iyh - 70), *A(rw2 - 20, iyh - 70), 0.18); line(*A(-rw2 + 20, -iyh + 70), *A(rw2 - 20, -iyh + 70), 0.18)
nx, ny = 6, 4                     # 볼트 구멍 (추정)
for i in range(nx):
    xx = -fxh + 30 + i * (m.FLX - 60) / (nx - 1)
    for yy in (-fyh + 22, fyh - 22):
        cxh, cyh = A(xx, yy); add(f'<circle cx="{cxh:.3f}" cy="{cyh:.3f}" r="{KA*11:.3f}" fill="#fff" stroke="{INK}" stroke-width="0.2"/>')
for j in range(1, ny - 1):
    yy = -fyh + 22 + j * (m.FLY - 44) / (ny - 1)
    for xx in (-fxh + 22, fxh - 22):
        cxh, cyh = A(xx, yy); add(f'<circle cx="{cxh:.3f}" cy="{cyh:.3f}" r="{KA*11:.3f}" fill="#fff" stroke="{INK}" stroke-width="0.2"/>')
line(A(-fxh - 25, 0)[0], ay0, A(fxh + 25, 0)[0], ay0, 0.18, dash=CL)
line(ax0, A(0, fyh + 25)[1], ax0, A(0, -fyh - 25)[1], 0.18, dash=CL)
ytop = A(0, fyh)[1]
dim_h(*[A(-fxh, 0)[0], A(fxh, 0)[0]], ytop - 6.0, ytop, ytop, Mv(m.FLX))
yo = A(0, iyh)[1]
dim_h(A(-ixh, 0)[0], A(ixh, 0)[0], ytop - 13.5, yo, yo, E(2 * ixh))
ybot = A(0, -fyh)[1]
dim_h(A(-rw2, 0)[0], A(rw2, 0)[0], ybot + 7.5, A(0, -iyh)[1], A(0, -iyh)[1], Mv(m.ROTW))
xrA = A(fxh, 0)[0]
dim_v(A(0, fyh)[1], A(0, -fyh)[1], xrA + 6.0, xrA, xrA, Mv(m.FLY), side=1)
dim_v(A(0, iyh)[1], A(0, -iyh)[1], xrA + 14.0, A(ixh, 0)[0], A(ixh, 0)[0], E(2 * iyh), side=1)
slabel(ax0, ybot + 13.6, '로터 폭 600 (분쇄실 내부, 실측)', 'middle')
text(ax0, ybot + 22.0, '상세 A  투입구 평면', KR, 4.0 / 0.858, 500, 'middle')
text(ax0, ybot + 26.5, 'S = 1 : 15', DIMF, 2.9 / 0.716, 400, 'middle')

# ------------------------------------------------------------------ 상세 B: 기둥 하부 (1:10)
bx0, by0 = 333.0, 214.0           # 기둥 중심, FL
def B(u, z): return (bx0 + KA * u, by0 - KA * z)
ground(B(-260, 0)[0], B(260, 0)[0], by0)
def brect(u0, z0, u1, z1, w=0.3, dash=None):
    x0, yy0 = B(u0, z1); add(f'<rect x="{x0:.3f}" y="{yy0:.3f}" width="{KA*(u1-u0):.3f}" height="{KA*(z1-z0):.3f}" fill="#fff" stroke="{INK}" stroke-width="{w}"' + (f' stroke-dasharray="{dash}"' if dash else '') + '/>')
brect(-e.BPW / 2, 0, e.BPW / 2, e.BPT)
brect(-c2, e.BPT, c2, ZB0)
for uu in (-c2 + 10, c2 - 10): line(*B(uu, e.BPT), *B(uu, ZB0), 0.18)
brect(-260, ZB0, 260, ZB1)
line(*B(-260, ZB0 + 10), *B(260, ZB0 + 10), 0.18); line(*B(-260, ZB1 - 10), *B(260, ZB1 - 10), 0.18)
brect(-c2, ZB1, c2, ZB1 + 260)
for uu in (-c2 + 10, c2 - 10): line(*B(uu, ZB1), *B(uu, ZB1 + 260), 0.18)
zc = ZB1 + 260                    # 파단선
xa1, xa2 = B(-c2 - 15, zc)[0], B(c2 + 15, zc)[0]; yz = B(0, zc)[1]
add(f'<path d="M{xa1:.3f} {yz:.3f} L{(xa1+xa2)/2-1.2:.3f} {yz:.3f} L{(xa1+xa2)/2-0.4:.3f} {yz-1.6:.3f} L{(xa1+xa2)/2+0.4:.3f} {yz+1.6:.3f} L{(xa1+xa2)/2+1.2:.3f} {yz:.3f} L{xa2:.3f} {yz:.3f}" fill="none" stroke="{INK}" stroke-width="0.25"/>')
for su in (-1, 1):                # 앵커볼트
    xx = B(su * 95, 0)[0]
    line(xx, B(0, e.BPT + 30)[1], xx, B(0, -120)[1], 0.25, dash=HID)
    add(f'<rect x="{xx-1.3:.3f}" y="{B(0, e.BPT + 18)[1]:.3f}" width="2.6" height="{KA*18:.3f}" fill="#fff" stroke="{INK}" stroke-width="0.25"/>')
line(bx0, B(0, -40)[1], bx0, B(0, zc + 30)[1], 0.18, dash=CL)
xr_b = B(260, 0)[0]
dim_v(B(0, ZB0)[1], B(0, e.BPT)[1], xr_b + 5.5, B(c2, 0)[0], B(c2, 0)[0], E(e.PED), side=1)
dim_v(B(0, ZB1)[1], B(0, ZB0)[1], xr_b + 5.5, xr_b, xr_b, E(e.COL), side=1)
dim_h(B(-e.BPW / 2, 0)[0], B(e.BPW / 2, 0)[0], by0 + 7.5, by0, by0, E(e.BPW))
lx = B(-260, 0)[0] - 6.0
def bl(z, s_, ux):
    yy = B(0, z)[1]; slabel(lx - 1.0, yy + 1.0, s_, 'end'); line(lx, yy, B(ux, 0)[0], yy, DW)
    add(f'<circle cx="{B(ux, 0)[0]:.3f}" cy="{yy:.3f}" r="0.45" fill="{INK}"/>')
bl(ZB1 + 200, '기둥 H-150×150 (추정)', -c2)
bl((ZB0 + ZB1) / 2, '하부 보 H-150×150 (추정)', -260)
bl(ZB0 - 90, '받침 H-150 (추정)', -c2)
bl(e.BPT / 2, 'BASE PL 250×250×20 (추정)', -e.BPW / 2)
bl(-80, '앵커볼트 (규격 미확인)', -95)
text(bx0 + 6, by0 + 17.0, '상세 B  기둥 하부', KR, 4.0 / 0.858, 500, 'middle')
text(bx0 + 6, by0 + 21.5, 'S = 1 : 10', DIMF, 2.9 / 0.716, 400, 'middle')

# ------------------------------------------------------------------ 뷰 이름
def vtitle(x, y, s, sc):
    text(x, y, s, KR, 4.0 / 0.858, 500, 'start')
    text(x + 15.5, y, sc, DIMF, 2.9 / 0.716, 400, 'start')
    line(x, y + 1.6, x + 33, y + 1.6, 0.35)
vtitle(113.0, 104.0, '평면도', 'S = 1 : 30')
vtitle(104.0, 277.0, '정면도', 'S = 1 : 30')
vtitle(250.0, 277.0, '측면도', 'S = 1 : 30')

# ------------------------------------------------------------------ NOTE
nx0, ny0 = 304.0, 94.0
text(nx0, ny0, 'NOTE', DIMF, 3.4 / 0.716, 700)
NOTES = ['1. 치수 단위 mm, 높이는 바닥(FL) 기준.',
         '2. 괄호 없는 치수 = 현장 실측값.',
         '3. ( ) 치수 = 사진 비례 추정값 (참고).',
         '4. 분쇄기 본체 형상은 실측 높이 1,260 기준 비례.',
         '5. 가대 부재 규격·기둥 위치는 사진·영상 판독 추정.',
         '6. 진동피더·계단·난간·집진기는 별도 설비 (미표기).']
for i, s_ in enumerate(NOTES):
    text(nx0, ny0 + 6.0 + 5.2 * i, s_, KR, 3.0 / 0.858, 400)

# ------------------------------------------------------------------ 도곽, 제목, 사양표, 적색 박스 (템플릿 동일)
BW = 0.6
add(f'<rect x="10" y="10" width="400" height="277" fill="none" stroke="{INK}" stroke-width="{BW}"/>')
TITLE = os.environ.get('TITLE', '2차 분쇄기')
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
print('ok  SC=%.4f  stand X %.0f..%.0f deck %.0f..%.0f  crusher X %.0f..%.0f  Y %.0f..%.0f  shaft EL %.0f' % (
    SC, BX0, BX1, DX0, DX1, r(g.GX0), r(g.FW_X + g.FW_W / 2), r(g.YC), r(g.MY + g.GR), ZD1 + r(g.ZS)))
