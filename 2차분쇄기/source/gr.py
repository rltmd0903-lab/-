"""2차 분쇄기(분쇄실 + 호퍼 + 가대) A3 시공도 R2 — 1차 도면 양식.
치수 표기: 괄호 없는 값 = 현장 실측(사용자 제공), ( ) = 사진 추정(참고).
축: X = 로터축(+ 벨트커버 쪽, - 좌측 커버 쪽), Y = 앞(공급 쪽, 0) -> 뒤(모터 쪽), Z = 바닥(FL) 기준 높이."""
import math, os, json, sys
H = os.path.dirname(os.path.abspath(__file__))

# ------------------------------------------------------------------ 실측값 (사용자 제공, 2026-12-04 현장)
M = dict(FRX=2150, FRW=2150,     # 가대 가로폭 / 세로폭
         LEG=900,                 # 받침다리 (바닥 ~ 데크 상단)
         CH=840,                  # 분쇄실 구간
         HOP=1400,                # 호퍼 구간  (합계 총높이 3,140)
         HPX=1160, HPY=770,       # 호퍼 투입구 가로 x 세로
         CHX=1300, CHY=960,       # 분쇄실 가로(축 방향) x 세로
         GL=1950, GHF=730, GHR=490,   # 벨트커버 길이, 로터쪽 높이, 모터쪽 높이
         ML=780, MW=530, MH=530,  # 모터 길이 / 폭 / 높이
         BL=860, BT=500, BH=740)  # 좌측 커버 하단 길이 / 상단 길이 / 높이
# ------------------------------------------------------------------ 추정값 (사진)
E_ = dict(CHY0=120,              # 데크 앞끝 ~ 분쇄실 앞면
          SHZ=1300,              # 로터축 EL
          HPR=80,                # 분쇄실 뒷면 ~ 호퍼 뒷면
          HPB=480, HPV=700,      # 호퍼 하단 깊이, 앞면 수직 구간
          GGAP=50, GW=250, GY0=120, GZ0=40,   # 벨트커버 위치/폭
          MGAP=90, MY0=1460, MBASE=40, MFT=40, MD=450,   # 모터 위치, 받침, 몸체 지름
          BGAP=40, BW=280, BCH=240,           # 좌측 커버 위치/폭/상부 경사 높이
          COL=150, DKT=12, TB=150, BASE=100,  # 기둥, 데크판, 상부 보, 하부 베이스
          CYLX=-300, CYLY=1250, CYLZ=2450,    # 유압실린더 하부 Y, 상부 EL
          PR=650, PM=300, ROT=500,            # 로터 풀리, 모터 풀리, 로터 회전경
          HUX0=-880, HUX1=-420, HUY0=1500, HUY1=2000, HUH=400)   # 유압유니트
if len(sys.argv) > 1:
    o_ = json.load(open(sys.argv[1])); M.update({k: v for k, v in o_.items() if k in M}); E_.update({k: v for k, v in o_.items() if k in E_})
m = type('m', (), M); e = type('e', (), E_)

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

# ================================================================== 좌표계
# X = 로터축 방향 (+ 벨트커버 쪽, - 좌측 커버 쪽), Y = 앞(0, 공급 쪽) -> 뒤(D, 모터 쪽), Z = 바닥(FL) 기준 높이
D = m.FRW                    # 가대 앞뒤 길이
XW = m.FRX / 2               # 가대 좌우 반폭
ZD = m.LEG                   # 데크 상단 EL
ZC = ZD + m.CH               # 분쇄실 상단 = 호퍼 하단 EL
ZT = ZC + m.HOP              # 총 높이
cx0, cx1 = -m.CHX / 2, m.CHX / 2                  # 분쇄실 X
cy0 = e.CHY0; cy1 = cy0 + m.CHY                    # 분쇄실 Y
RY = (cy0 + cy1) / 2; RZ = e.SHZ                   # 로터축 위치
hx = m.HPX / 2                                      # 호퍼 반폭
hy1 = cy1 - e.HPR; hy0 = hy1 - m.HPY               # 호퍼 상단 Y (투입구 770)
hb0 = hy1 - e.HPB                                  # 호퍼 하단 앞 Y
hzk = ZT - e.HPV                                   # 호퍼 앞면 꺾임 EL
gx0 = cx1 + e.GGAP; gx1 = gx0 + e.GW               # 벨트커버 X
gy0 = e.GY0; gy1 = gy0 + m.GL                      # 벨트커버 Y (길이 1950)
gz0 = ZD + e.GZ0
gzf = gz0 + m.GHF; gzr = gz0 + m.GHR               # 앞(로터)쪽 730, 뒤(모터)쪽 490
def gtop(y): return gzf + (gzr - gzf) * (y - gy0) / (gy1 - gy0)
mx1 = gx0 - e.MGAP; mx0 = mx1 - m.ML               # 모터 X (길이 780)
my0 = e.MY0; my1 = my0 + m.MW                      # 모터 Y (폭 530)
mz0 = ZD + e.MBASE; mz1 = mz0 + m.MH               # 모터 하단/상단 (높이 530)
MR = e.MD / 2; MZ = mz0 + e.MFT + MR               # 모터 몸체 반경, 축 EL
MYc = (my0 + my1) / 2
bx1 = cx0 - e.BGAP; bx0 = bx1 - e.BW               # 좌측 커버 X
by0 = RY - m.BL / 2; by1 = RY + m.BL / 2           # 하단 860
bt0 = RY - m.BT / 2; bt1 = RY + m.BT / 2           # 상단 500
bz1 = ZD + m.BH; bzk = bz1 - e.BCH                 # 높이 740, 경사 시작
c2 = e.COL / 2
LX = XW - c2; LY0 = c2; LY1 = D - c2               # 기둥 중심
ZB1 = e.BASE                                       # 하부 베이스 상단
ZT0 = ZD - e.DKT - e.TB                            # 상부 테두리 보 하단
CYL_X = e.CYLX
CB = (CYL_X, e.CYLY, ZD - 620); CT = (CYL_X, hy1 + 70, e.CYLZ)   # 실린더 하단/상단 (Y, Z)
PRr, PMr = e.PR / 2, e.PM / 2                      # 풀리 반경

RIBS_X = [-hx + m.HPX * k / 5 for k in range(1, 5)]          # 호퍼 뒷면 리브
RIBS_Y = [hy0 + 160, hy0 + 400, hy0 + 620]                     # 호퍼 옆면 리브

# ================================================================== 배면도 (모터 쪽에서 봄): u = X, v = Z, depth = Y
def rear(V):
    # 가대: 먼 쪽(앞) 기둥/보 먼저
    for yy, dep in ((LY0, 0), (LY1, D)):
        V.rect(dep - 5, -XW, 0, XW, ZB1)
        V.ln(dep - 4, -XW, ZB1 - 12, XW, ZB1 - 12, 0.15)
        for sx in (-1, 1):
            V.rect(dep - 3, sx * LX - c2, ZB1, sx * LX + c2, ZT0)
            V.ln(dep - 2, sx * LX - c2 + 12, ZB1, sx * LX - c2 + 12, ZT0, 0.15)
            V.ln(dep - 2, sx * LX + c2 - 12, ZB1, sx * LX + c2 - 12, ZT0, 0.15)
    V.rect(D + 1, -XW, ZT0, XW, ZD - e.DKT)
    V.ln(D + 2, -XW, ZT0 + 12, XW, ZT0 + 12, 0.15); V.ln(D + 2, -XW, ZD - e.DKT - 12, XW, ZD - e.DKT - 12, 0.15)
    V.rect(D + 3, -XW, ZD - e.DKT, XW, ZD)
    # 유압유니트 (데크 아래, 추정)
    V.rect(e.HUY1, e.HUX0, ZB1, e.HUX1, ZB1 + e.HUH)
    V.rect(e.HUY1 + 1, e.HUX0 + 60, ZB1 + e.HUH, e.HUX0 + 260, ZB1 + e.HUH + 150)
    V.circ(e.HUY1 + 2, e.HUX1 - 110, ZB1 + e.HUH + 80, 80)
    V.circ(e.HUY1 + 3, e.HUX1 - 110, ZB1 + e.HUH + 80, 30, 0.2)
    # 실린더 바렐 (데크 아래)
    V.rect(CB[1] + 5, CYL_X - 60, CB[2], CYL_X + 60, ZD - 40)
    V.rect(CB[1] + 6, CYL_X - 30, CB[2] - 70, CYL_X + 30, CB[2])
    # 분쇄실
    V.rect(cy1, cx0, ZD, cx1, ZC - 30)
    V.rect(cy1 + 30, cx0 - 30, RZ - 15, cx1 + 30, RZ + 15)
    V.rect(cy1 + 30, cx0 - 30, ZC - 30, cx1 + 30, ZC)
    V.rect(cy1 + 30, cx0 - 30, ZD, cx1 + 30, ZD + 30)
    for k in range(9):
        xx = cx0 + 60 + k * (m.CHX - 120) / 8
        V.circ(cy1 + 31, xx, RZ, 9, 0.2); V.circ(cy1 + 31, xx, ZC - 15, 9, 0.2)
    V.rect(cy1 + 2, cx0, RZ - 15 - 380, cx1, RZ - 15, 0.2, 'none', HID)      # 하부 스크린 받침 (숨은선)
    # 베어링 하우징 (우측)
    V.rect(RY + 120, cx1, RZ - 110, gx0, RZ + 110)
    # 호퍼
    V.rect(hy1, -hx, ZC, hx, ZT)
    V.ln(hy1 + 1, -hx, ZT - 30, hx, ZT - 30, 0.25)
    for xx in RIBS_X:
        V.rect(hy1 + 60, xx - 15, ZC + 20, xx + 15, ZT - 30)
    V.rect(hy1 + 61, -hx - 20, ZC, hx + 20, ZC + 30)
    # 좌측 커버 (적색)
    V.rect(by1, bx0, ZD, bx1, bzk)
    V.rect(bt1, bx0, bzk, bx1, bz1)
    V.ln(bt1 + 1, bx0 + 40, ZD + 250, bx1 - 40, ZD + 250, 0.15)
    # 기어드 모터 (좌측 커버 외측, 추정)
    V.rect(by0 + 400, bx0 - 120, ZD + 60, bx0, ZD + 240)
    V.rect(by0 + 401, bx0 - 150, ZD + 90, bx0 - 120, ZD + 210)
    # 모터 받침 레일
    V.rect(my1 + 30, mx0 + 50, ZD, mx1 - 30, mz0)
    for xx in (mx0 + 140, mx1 - 120):
        V.rect(my1 + 31, xx - 50, mz0, xx + 50, mz0 + e.MFT + 30)
    # 모터 (팬커버 + 몸체 + 단자함)
    V.rect(my1, mx0, MZ - MR + 25, mx0 + 130, MZ + MR - 25)
    V.rect(my1 + 1, mx0 + 130, MZ - MR, mx1 - 40, MZ + MR)
    for k in range(1, 10):
        zz = MZ - MR + k * 2 * MR / 10
        V.ln(my1 + 2, mx0 + 160, zz, mx1 - 90, zz, 0.13)
    V.rect(my1 + 1, mx1 - 40, MZ - MR + 30, mx1, MZ + MR - 30)
    V.rect(MYc + 40, mx1 - 300, MZ + MR - 10, mx1 - 90, mz1)
    V.rect(my1 + 5, mx1, MZ - 40, gx0 + 20, MZ + 40, 0.25)
    # 벨트커버 (적색, 경사 상면)
    V.rect(gy1 - 10, gx0, gzr, gx1, gzf)
    V.rect(gy1, gx0, gz0, gx1, gzr)
    V.rect(gy1 + 1, gx0 + 70, gz0 + 140, gx1 - 70, gz0 + 160, 0.2)
    # 실린더 로드 (데크 위)
    V.rect(CT[1] + 300, CYL_X - 22, ZD - 40, CYL_X + 22, CT[2] - 60)
    V.rect(CT[1] + 301, CYL_X - 45, CT[2] - 60, CYL_X + 45, CT[2] + 60)
    V.circ(CT[1] + 302, CYL_X, CT[2], 18, 0.25)
    V.rect(hy1 + 62, CYL_X - 70, CT[2] - 90, CYL_X + 70, CT[2] + 110)
    # 축 중심선
    V.ln(9999, bx0 - 60, RZ, gx1 + 60, RZ, 0.18, CL)

# ================================================================== 우측면도 (벨트커버 쪽에서 봄): u = D - Y, v = Z, depth = X
def side(V):
    u = lambda y: D - y
    def R(dep, y0, z0, y1, z1, w=0.3, fill='#fff', dash=None): V.rect(dep, u(y1), z0, u(y0), z1, w, fill, dash)
    def L(dep, y0, z0, y1, z1, w=0.25, dash=None): V.ln(dep, u(y0), z0, u(y1), z1, w, dash)
    # 가대
    for xx in (-LX, LX):
        R(xx - 5, 0, 0, D, ZB1); L(xx - 4, 0, ZB1 - 12, D, ZB1 - 12, 0.15)
        for yy in (LY0, LY1):
            R(xx - 3, yy - c2, ZB1, yy + c2, ZT0)
            L(xx - 2, yy - c2 + 12, ZB1, yy - c2 + 12, ZT0, 0.15); L(xx - 2, yy + c2 - 12, ZB1, yy + c2 - 12, ZT0, 0.15)
    R(e.HUX0, e.HUY0, ZB1, e.HUY1, ZB1 + e.HUH)
    R(e.HUX0 + 1, e.HUY0 + 80, ZB1 + e.HUH, e.HUY0 + 300, ZB1 + e.HUH + 150)
    V.poly(CYL_X - 1, [(u(CB[1] - 60), CB[2]), (u(CB[1] + 60), CB[2]), (u(CB[1] + 60), ZD - 40), (u(CB[1] - 60), ZD - 40)])
    R(XW, 0, ZT0, D, ZD - e.DKT); L(XW + 1, 0, ZT0 + 12, D, ZT0 + 12, 0.15); L(XW + 1, 0, ZD - e.DKT - 12, D, ZD - e.DKT - 12, 0.15)
    R(XW + 1, 0, ZD - e.DKT, D, ZD)
    # 실린더 로드 (경사)
    cyl = [(CB[1], ZD - 40), (CT[1], CT[2])]
    a = math.atan2(CT[2] - (ZD - 40), u(CT[1]) - u(CB[1])); px, pz = -math.sin(a) * 22, math.cos(a) * 22
    V.poly(CYL_X, [(u(cyl[0][0]) + px, cyl[0][1] + pz), (u(cyl[1][0]) + px, cyl[1][1] + pz),
                   (u(cyl[1][0]) - px, cyl[1][1] - pz), (u(cyl[0][0]) - px, cyl[0][1] - pz)])
    R(CYL_X + 1, CT[1] - 60, CT[2] - 50, CT[1] + 60, CT[2] + 50); V.circ(CYL_X + 2, u(CT[1]), CT[2], 18, 0.25)
    # 모터 (대부분 벨트커버 뒤)
    V.circ(mx1, u(MYc), MZ, MR)
    R(mx1 - 1, my0 - 20, ZD, my1 + 20, mz0)
    # 분쇄실
    R(cx1, cy0, ZD, cy1, ZC - 30)
    R(cx1 + 30, cy0 - 30, RZ - 15, cy1 + 30, RZ + 15)
    R(cx1 + 30, cy0 - 30, ZC - 30, cy1 + 30, ZC)
    R(cx1 + 30, cy0 - 30, ZD, cy1 + 30, ZD + 30)
    for k in range(6):
        yy = cy0 + 60 + k * (m.CHY - 120) / 5
        V.circ(cx1 + 31, u(yy), ZC - 15, 9, 0.2)
    R(gx0 - 1, RY - 120, RZ - 110, RY + 120, RZ + 110)                     # 베어링 하우징
    # 호퍼 옆면 (뒷면 수직, 앞면 하부 경사)
    hp = [(hy1, ZC), (hy1, ZT), (hy0, ZT), (hy0, hzk), (hb0, ZC)]
    V.poly(hx, [(u(y), z) for y, z in hp])
    L(hx + 1, hy1, ZT - 30, hy0, ZT - 30, 0.25)
    L(hx + 1, hy0, hzk, hy1, hzk, 0.15)
    for yy in RIBS_Y:
        zb = ZC + 20 if yy >= hb0 else hzk - (hzk - ZC) * (yy - hy0) / (hb0 - hy0) + 20
        R(hx + 30, yy - 15, zb, yy + 15, ZT - 30)
    R(hx + 2, hy1, ZC + 20, hy1 + 60, ZT - 30)
    R(hx + 31, hb0 - 20, ZC, hy1 + 20, ZC + 30)
    # 힌지 (호퍼 앞쪽 하단)
    V.circ(hx + 40, u(hb0 - 40), ZC + 60, 45); V.circ(hx + 41, u(hb0 - 40), ZC + 60, 18, 0.25)
    # 벨트커버 (최전면)
    V.poly(gx1, [(u(gy0), gz0), (u(gy1), gz0), (u(gy1), gzr), (u(gy0), gzf)])
    V.ln(gx1 + 1, u(gy0 + 40), gz0 + 40, u(gy1 - 40), gz0 + 40, 0.15)
    hdl = (gy0 + gy1) / 2
    R(gx1 + 2, hdl - 150, gz0 + 160, hdl + 150, gz0 + 190, 0.25)
    for yy in (gy0 + 300, gy1 - 300):
        V.circ(gx1 + 2, u(yy), gz0 + 25, 10, 0.2)
    # 숨은선: 풀리, 벨트, 로터
    V.circ(gx1 + 3, u(RY), RZ, PRr, 0.2, 'none', HID)
    V.circ(gx1 + 3, u(MYc), MZ, PMr, 0.2, 'none', HID)
    for s in (1, -1):
        V.ln(gx1 + 3, u(RY), RZ + s * PRr, u(MYc), MZ + s * PMr, 0.18, HID)
    V.circ(gx1 + 3, u(RY), RZ, e.ROT / 2, 0.2, 'none', HID)
    V.ln(9999, u(RY) - 0, RZ - PRr - 60, u(RY), RZ + PRr + 60, 0.18, CL)
    V.ln(9999, u(RY) - PRr - 60, RZ, u(RY) + PRr + 60, RZ, 0.18, CL)

# ================================================================== 평면도: u = X, v = -Y, depth = Z
def plan(V):
    def R(dep, x0, y0, x1, y1, w=0.3, fill='#fff', dash=None): V.rect(dep, x0, -y0, x1, -y1, w, fill, dash)
    def L(dep, x0, y0, x1, y1, w=0.25, dash=None): V.ln(dep, x0, -y0, x1, -y1, w, dash)
    R(ZD, -XW, 0, XW, D, 0.35)
    for sx in (-1, 1):
        for sy in (LY0, LY1):
            R(ZD + 1, sx * LX - c2, sy - c2, sx * LX + c2, sy + c2, 0.22, 'none', HID)
    R(ZD + 1, e.HUX0, e.HUY0, e.HUX1, e.HUY1, 0.2, 'none', HID)
    # 좌측 커버
    R(bzk, bx0, by0, bx1, by1)
    R(bz1, bx0, bt0, bx1, bt1)
    R(ZD + 240, bx0 - 120, by0 + 280, bx0, by0 + 520)
    R(ZD + 241, bx0 - 150, by0 + 320, bx0 - 120, by0 + 480)
    # 분쇄실 플랜지
    R(ZC, cx0 - 30, cy0 - 30, cx1 + 30, cy1 + 30)
    for k in range(9):
        xx = cx0 + 60 + k * (m.CHX - 120) / 8
        for yy in (cy0 - 15, cy1 + 15):
            V.circ(ZC + 1, xx, -yy, 9, 0.2)
    R(RZ + 110, cx1, RY - 120, gx0, RY + 120)
    # 모터
    R(mz0, mx0 + 50, my0 - 20, mx1 - 30, my1 + 20, 0.25)
    R(MZ + MR - 25, mx0, my0 + 25, mx0 + 130, my1 - 25)
    R(MZ + MR, mx0 + 130, my0, mx1 - 40, my1)
    for k in range(1, 8):
        yy = my0 + k * m.MW / 8
        L(MZ + MR + 1, mx0 + 160, yy, mx1 - 90, yy, 0.13)
    R(MZ + MR, mx1 - 40, my0 + 30, mx1, my1 - 30)
    R(mz1, mx1 - 300, MYc - 120, mx1 - 90, MYc + 120)
    # 벨트커버
    R(gzf, gx0, gy0, gx1, gy1)
    L(gzf + 1, gx0 + 30, gy0 + 30, gx0 + 30, gy1 - 30, 0.15); L(gzf + 1, gx1 - 30, gy0 + 30, gx1 - 30, gy1 - 30, 0.15)
    # 실린더 + 브래킷
    R(CT[2] + 60, CYL_X - 70, hy1, CYL_X + 70, CT[1] + 60)
    V.circ(CT[2] + 61, CYL_X, -CT[1], 22, 0.25)
    # 호퍼 (상단 투입구 1160 x 770)
    for yy in RIBS_Y:
        for sx in (-1, 1):
            R(ZT - 30, sx * hx if sx > 0 else -hx - 60, yy - 15, sx * hx + 60 if sx > 0 else -hx, yy + 15)
    for xx in RIBS_X:
        R(ZT - 30, xx - 15, hy1, xx + 15, hy1 + 60)
    R(ZT, -hx, hy0, hx, hy1)
    R(ZT + 1, -hx + 25, hy0 + 25, hx - 25, hy1 - 25, 0.25)
    R(ZT + 2, -hx + 25, hb0, hx - 25, hy1 - 25, 0.2)
    for sx in (-1, 1):
        L(ZT + 3, sx * (hx - 25), hy0 + 25, sx * (hx - 25), hb0, 0.15)
    # 로터축 중심선
    L(9999, bx0 - 60, RY, gx1 + 60, RY, 0.18, CL)

# ------------------------------------------------------------------ 배치
FLY = 244.0                       # 배면·측면 바닥선 (FL)
FOX = 72.0                        # 배면·평면 X=0
SOX = 165.0                       # 측면 u=0 (모터 쪽 끝)
PTOP = 42.0                       # 평면 Y=0 (앞끝)
Vr = View(FOX, FLY, K); rear(Vr); Vr.render()
Vs = View(SOX, FLY, K); side(Vs); Vs.render()
Vp = View(FOX, PTOP, K); plan(Vp); Vp.render()
def F(X, Z): return (FOX + K * X, FLY - K * Z)
def S(Y, Z): return (SOX + K * (D - Y), FLY - K * Z)
def Pp(X, Y): return (FOX + K * X, PTOP + K * Y)

ground(F(-XW - 160, 0)[0], F(XW + 120, 0)[0], FLY)
ground(S(D + 120, 0)[0], S(-120, 0)[0], FLY)

# ------------------------------------------------------------------ 그리드
yb_f = 275.5
for i, sx in enumerate((-1, 1)):
    x = F(sx * LX, 0)[0]
    line(x, yb_f - 2.8, x, F(0, ZD)[1], 0.18, dash=CL); bubble(x, yb_f, str(i + 1))
    yy = (LY0, LY1)[i]
    x = S(yy, 0)[0]
    line(x, yb_f - 2.8, x, S(0, ZD)[1], 0.18, dash=CL); bubble(x, yb_f, 'AB'[i])
    xp = Pp(sx * LX, 0)[0]; ybp = Pp(0, 0)[1] - 22.5
    line(xp, ybp + 2.8, xp, Pp(0, D)[1] + 2, 0.18, dash=CL); bubble(xp, ybp, str(i + 1))
    yp = Pp(0, yy)[1]; xl_ = Pp(-XW, 0)[0] - 20.5
    line(xl_ + 2.8, yp, Pp(XW, 0)[0] + 2, yp, 0.18, dash=CL); bubble(xl_, yp, 'AB'[i])

# ------------------------------------------------------------------ 배면도 치수
y1, y2 = FLY + 8.5, FLY + 17.0
xa, xb, xc, xd = F(-XW, 0)[0], F(-LX, 0)[0], F(LX, 0)[0], F(XW, 0)[0]
dim_h(xb, xc, y1, FLY, FLY, E(2 * LX))
dim_h(xa, xd, y2, F(0, ZB1)[1], F(0, ZB1)[1], Mv(m.FRX))
xL0 = F(bx0 - 150, 0)[0]
xL1, xL2 = xL0 - 6.5, xL0 - 15.0
yD, yC, yT = F(0, ZD)[1], F(0, ZC)[1], F(0, ZT)[1]
dim_v(yD, FLY, xL1, F(-XW, 0)[0], F(-XW, 0)[0], Mv(m.LEG))
dim_v(yC, yD, xL1, F(cx0 - 30, 0)[0], F(-XW, 0)[0], Mv(m.CH))
dim_v(yT, yC, xL1, F(-hx, 0)[0], F(cx0 - 30, 0)[0], Mv(m.HOP))
dim_v(yT, FLY, xL2, F(-hx, 0)[0], F(-XW, 0)[0], Mv(ZT))
dim_h(F(-hx, 0)[0], F(hx, 0)[0], yT - 5.5, yT, yT, Mv(m.HPX))
dim_h(F(cx0, 0)[0], F(cx1, 0)[0], F(0, 1510)[1], 0, 0, Mv(m.CHX), ext=False)
xr = F(XW, 0)[0]; xm = xr + 6.0
level(xm, yT, f'EL+{ZT:,}', 1, xl=F(hx, 0)[0] + 1.0)
level(xm, yC, f'EL+{ZC:,}', 1, xl=F(cx1 + 30, 0)[0] + 1.0)
level(xm, F(0, RZ)[1], f'(EL+{RZ:,})', 1, xl=F(gx1, 0)[0] + 1.0)
level(xm, yD, f'EL+{ZD:,}', 1, xl=xr + 1.0)
level(xm, FLY, 'FL±0', 1, xl=xr + 1.0)

# ------------------------------------------------------------------ 우측면도 치수
ya_, yb_ = S(D, 0)[0], S(0, 0)[0]
dim_h(S(LY1, 0)[0], S(LY0, 0)[0], y1, FLY, FLY, E(LY1 - LY0))
dim_h(ya_, yb_, y2, S(0, ZB1)[1], S(0, ZB1)[1], Mv(m.FRW))
yt = S(0, ZT)[1]
dim_h(S(hy1, 0)[0], S(hy0, 0)[0], yt - 5.5, yt, yt, Mv(m.HPY))
dim_h(S(gy1, 0)[0], S(gy0, 0)[0], S(0, gz0 + 330)[1], 0, 0, Mv(m.GL), ext=False)
dim_v(S(0, gzr)[1], S(0, gz0)[1], ya_ - 6.5, S(gy1, 0)[0], S(gy1, 0)[0], Mv(m.GHR))
dim_v(S(0, gzf)[1], S(0, gz0)[1], yb_ + 7.0, S(gy0, 0)[0], S(gy0, 0)[0], Mv(m.GHF), side=1)
dim_v(S(0, ZT)[1], S(0, ZC)[1], yb_ + 7.0, S(hy0, 0)[0], S(cy0 - 30, 0)[0], Mv(m.HOP), side=1)
# 분쇄실 960 (실측) : 호퍼 아래 분쇄실 상단 플랜지 위치에 표기
dim_h(S(cy1, 0)[0], S(cy0, 0)[0], S(0, ZC + 160)[1], S(0, ZC)[1], S(0, ZC)[1], Mv(m.CHY))

# ------------------------------------------------------------------ 평면도 치수
pt = Pp(0, 0)[1]
dim_h(Pp(-hx, 0)[0], Pp(hx, 0)[0], pt - 6.5, Pp(0, hy0)[1], Pp(0, hy0)[1], Mv(m.HPX))
dim_h(Pp(-XW, 0)[0], Pp(XW, 0)[0], pt - 13.5, pt, pt, Mv(m.FRX))
pl = Pp(-XW, 0)[0]
dim_v(Pp(0, 0)[1], Pp(0, cy0)[1], pl - 6.5, pl, pl, E(cy0), ty=Pp(0, cy0)[1] - 5.2)
dim_v(Pp(0, cy0)[1], Pp(0, cy1)[1], pl - 6.5, Pp(bx0, 0)[0], Pp(bx0, 0)[0], Mv(m.CHY))
dim_v(Pp(0, cy1)[1], Pp(0, D)[1], pl - 6.5, pl, pl, E(D - cy1))
dim_v(Pp(0, 0)[1], Pp(0, D)[1], pl - 13.5, pl, pl, Mv(m.FRW))
pr = Pp(XW, 0)[0]
dim_v(Pp(0, hy0)[1], Pp(0, hy1)[1], pr + 6.5, Pp(gx1, 0)[0], Pp(gx1, 0)[0], Mv(m.HPY), side=1)
dim_v(Pp(0, gy0)[1], Pp(0, gy1)[1], pr + 15.0, Pp(gx1, 0)[0], Pp(gx1, 0)[0], Mv(m.GL), side=1)
pb = Pp(0, D)[1]
dim_h(Pp(mx0, 0)[0], Pp(mx1, 0)[0], pb + 6.0, Pp(0, my1)[1], Pp(0, my1 + 20)[1], Mv(m.ML))
dim_v(Pp(0, my0)[1], Pp(0, my1)[1], Pp(mx0 - 100, 0)[0], Pp(mx0, 0)[0], Pp(mx0, 0)[0], Mv(m.MW))

# ------------------------------------------------------------------ 주기 (지시선)
# 배면도
lx_r = 116.0
def callout(px, py, tx, ty, s, small=False, anchor='start', lw=None):
    x2 = tx + (lw if lw else (len(s) * (2.2 if small else 3.3) + 2)) * (1 if anchor == 'start' else -1)
    leader(px, py, tx, ty, x2)
    (slabel if small else label)(tx + (0.5 if anchor == 'start' else -0.5), ty - 0.8, s, anchor)
qx, qy = F(hx - 120, 2700); callout(qx, qy, lx_r, 160.0, '호퍼')
qx, qy = F(cx1 - 80, 1600); callout(qx, qy, lx_r, 176.0, '분쇄실')
qx, qy = F(gx1 - 60, 1150); callout(qx, qy, lx_r, 206.5, '벨트커버', small=True)
qx, qy = F(mx1 - 200, MZ - 120); callout(qx, qy, lx_r, 224.5, '모터 L780×W530×H530', small=True)
qx, qy = F(e.HUX1 - 60, ZB1 + 200); callout(qx, qy, lx_r, 236.0, '유압유니트 (추정)', small=True)
# 우측면도
rx = 258.0
qx, qy = S(hb0 - 40, ZC + 60); callout(qx, qy, rx, 196.0, '호퍼 힌지 (추정)', small=True)
qx, qy = S(CT[1], CT[2]); callout(qx, qy, 152.0, 146.0, '유압실린더 (호퍼 틸팅)', small=True, anchor='end', lw=26)
qx, qy = S(RY + 200, RZ + 240); callout(qx, qy, rx, 210.0, '로터 풀리 (숨은선)', small=True)
qx, qy = S(MYc + 60, MZ - PMr + 20); callout(qx, qy, rx, 218.0, '모터 풀리 (숨은선)', small=True)
qx, qy = S(LY0, 400); callout(qx, qy, rx, 226.0, '기둥 H-150 (추정)', small=True)
# 평면도
qx, qy = Pp(hx - 140, hy0 + 140); callout(qx, qy, 125.0, 54.0, '투입구 (상세 A)')
qx, qy = Pp(mx0 + 300, my0 + 120); callout(qx, qy, 125.0, 100.0, '모터')
qx, qy = Pp(gx0 + 125, gy1 - 300); callout(qx, qy, 125.0, 88.0, '벨트커버', small=True)
qx, qy = Pp(bx0 + 140, RY + 280); callout(qx, qy, 14.0, 121.5, '좌측 커버 (상세 B)', small=True)

# ------------------------------------------------------------------ 상세 A: 호퍼 투입구 평면 (1:20)
KA = 1 / 20.0
ax0, ay0 = 206.0, 80.0
def A(x, y): return (ax0 + KA * x, ay0 + KA * (y - (hy0 + hy1) / 2))
def arect(x0, y0, x1, y1, w=0.3, dash=None):
    p0 = A(x0, y0); add(f'<rect x="{p0[0]:.3f}" y="{p0[1]:.3f}" width="{KA*(x1-x0):.3f}" height="{KA*(y1-y0):.3f}" fill="#fff" stroke="{INK}" stroke-width="{w}"' + (f' stroke-dasharray="{dash}"' if dash else '') + '/>')
for yy in RIBS_Y:
    arect(-hx - 60, yy - 15, -hx, yy + 15, 0.25); arect(hx, yy - 15, hx + 60, yy + 15, 0.25)
for xx in RIBS_X: arect(xx - 15, hy1, xx + 15, hy1 + 60, 0.25)
arect(-hx, hy0, hx, hy1, 0.4)
arect(-hx + 25, hy0 + 25, hx - 25, hy1 - 25, 0.25)
arect(-hx + 25, hb0, hx - 25, hy1 - 25, 0.25)
for sx in (-1, 1): line(*A(sx * (hx - 25), hy0 + 25), *A(sx * (hx - 25), hb0), 0.18)
for k in range(1, 4):
    yy = hy0 + 25 + k * (hb0 - hy0 - 25) / 4
    line(*A(-hx + 25, yy), *A(hx - 25, yy), 0.12)
x0_, y0_ = A(-(m.CHX / 2 + 30), cy0 - 30); add(f'<rect x="{x0_:.3f}" y="{y0_:.3f}" width="{KA*(m.CHX+60):.3f}" height="{KA*(m.CHY+60):.3f}" fill="none" stroke="{INK}" stroke-width="0.22" stroke-dasharray="{HID}"/>')
line(A(-hx - 90, 0)[0], A(0, RY)[1], A(hx + 90, 0)[0], A(0, RY)[1], 0.18, dash=CL)
line(ax0, A(0, hy0 - 60)[1], ax0, A(0, hy1 + 90)[1], 0.18, dash=CL)
ytA = A(0, cy0 - 30)[1]
dim_h(A(-hx, 0)[0], A(hx, 0)[0], ytA - 5.5, A(0, hy0)[1], A(0, hy0)[1], Mv(m.HPX))
xrA = A(m.CHX / 2 + 30, 0)[0]
dim_v(A(0, hy0)[1], A(0, hy1)[1], xrA + 5.5, A(hx + 60, 0)[0], A(hx + 60, 0)[0], Mv(m.HPY), side=1)
dim_v(A(0, cy0)[1], A(0, cy1)[1], xrA + 13.0, xrA, xrA, Mv(m.CHY), side=1)
xlA = A(-m.CHX / 2 - 30, 0)[0]
dim_v(A(0, hb0)[1], A(0, hy1)[1], xlA - 5.5, A(-hx, 0)[0], A(-hx, 0)[0], E(hy1 - hb0))
ybA = A(0, cy1 + 30)[1]
slabel(ax0, ybA + 5.0, '파선: 분쇄실 플랜지 1,300×960 (실측)', 'middle')
slabel(ax0, ybA + 9.2, '호퍼 하단 배출부 깊이 (480) 추정', 'middle')
text(ax0, ybA + 16.5, '상세 A  호퍼 투입구 평면', KR, 4.0 / 0.858, 500, 'middle')
text(ax0, ybA + 21.0, 'S = 1 : 20', DIMF, 2.9 / 0.716, 400, 'middle')

# ------------------------------------------------------------------ 상세 B: 좌측 커버 측면 (1:20)
bxc, byf = 350.0, 208.0
def Bp(y, z): return (bxc + KA * (y - RY), byf - KA * z)
line(Bp(by0 - 160, 0)[0], byf, Bp(by1 + 160, 0)[0], byf, 0.4)
xx = Bp(by0 - 150, 0)[0]
while xx < Bp(by1 + 150, 0)[0]:
    line(xx, byf + 0.3, xx - 1.6, byf + 1.9, 0.18); xx += 2.2
pts = [(by0, 0), (by1, 0), (by1, m.BH - e.BCH), (bt1, m.BH), (bt0, m.BH), (by0, m.BH - e.BCH)]
add('<path d="M' + ' L'.join('%.3f %.3f' % Bp(*p) for p in pts) + f' Z" fill="#fff" stroke="{INK}" stroke-width="0.4"/>')
line(*Bp(by0, m.BH - e.BCH), *Bp(by1, m.BH - e.BCH), 0.18)
add(f'<rect x="{Bp(RY - 150, 0)[0]:.3f}" y="{Bp(0, 300)[1]:.3f}" width="{KA*300:.3f}" height="{KA*20:.3f}" fill="#fff" stroke="{INK}" stroke-width="0.25"/>')
cxB, cyB = Bp(RY, RZ - ZD)
add(f'<circle cx="{cxB:.3f}" cy="{cyB:.3f}" r="{KA*110:.3f}" fill="none" stroke="{INK}" stroke-width="0.22" stroke-dasharray="{HID}"/>')
line(cxB - 7, cyB, cxB + 7, cyB, 0.18, dash=CL); line(cxB, cyB - 7, cxB, cyB + 7, 0.18, dash=CL)
dim_h(Bp(bt0, 0)[0], Bp(bt1, 0)[0], Bp(0, m.BH)[1] - 5.5, Bp(0, m.BH)[1], Bp(0, m.BH)[1], Mv(m.BT))
dim_h(Bp(by0, 0)[0], Bp(by1, 0)[0], byf + 7.5, byf, byf, Mv(m.BL))
dim_v(Bp(0, m.BH)[1], byf, Bp(by1, 0)[0] + 7.5, Bp(bt1, 0)[0], Bp(by1, 0)[0], Mv(m.BH), side=1)
dim_v(Bp(0, m.BH)[1], Bp(0, m.BH - e.BCH)[1], Bp(by0, 0)[0] - 6.0, Bp(bt0, 0)[0], Bp(by0, 0)[0], E(e.BCH))
slabel(Bp(by0, 0)[0] - 1.0, cyB + 1.0, '축 중심', 'end')
text(bxc, byf + 17.0, '상세 B  좌측 커버 측면', KR, 4.0 / 0.858, 500, 'middle')
text(bxc, byf + 21.5, 'S = 1 : 20', DIMF, 2.9 / 0.716, 400, 'middle')

# ------------------------------------------------------------------ 뷰 이름
def vtitle(x, y, s, sc, wl=33):
    text(x, y, s, KR, 4.0 / 0.858, 500, 'start')
    text(x + wl - 17.5, y, sc, DIMF, 2.9 / 0.716, 400, 'start')
    line(x, y + 1.6, x + wl, y + 1.6, 0.35)
vtitle(116.0, 18.0, '평면도', 'S = 1 : 30')
vtitle(55.0, 280.5, '배면도', 'S = 1 : 30')
vtitle(184.0, 280.5, '우측면도', 'S = 1 : 30', 38)

# ------------------------------------------------------------------ NOTE
nx0, ny0 = 304.0, 94.0
text(nx0, ny0, 'NOTE', DIMF, 3.4 / 0.716, 700)
NOTES = ['1. 치수 단위 mm, 높이는 바닥(FL) 기준.',
         '2. 괄호 없는 치수 = 현장 실측값 (2026.12.04).',
         '3. ( ) 치수 = 사진 비례 추정값 (참고).',
         '4. 총높이 3,140 = 받침다리 900 + 분쇄실 840 + 호퍼 1,400.',
         '5. 로터·풀리 지름, 축 높이, 가대 부재 규격은 추정.',
         '6. 공급 컨베이어·배출 설비는 별도 (미표기).']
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
    elif len(v) > 9: stext(378.4, rb(i + 2), v, 31.2, ls=0.25)
    else: stext(380.5, rb(i + 2), v, None)
text(312.5, rb(9), '분쇄생산량', KR, KR_T, 700, tl=19.6, adj='spacingAndGlyphs')
stext(332.1, rb(9), ':', None); text(333.6, rb(9), os.environ.get('CAP', '미확인'), KR, KR_T, 700)

svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="420mm" height="297mm" viewBox="0 0 420 297">'
       '<rect width="420" height="297" fill="#fff"/>' + ''.join(o) + '</svg>')
OUT = os.environ.get('OUT', H + '/gr')
open(OUT + '.svg', 'w').write(svg)
open(OUT + '.html', 'w').write('<!DOCTYPE html><html><head><meta charset="utf-8"><style>@page{size:420mm 297mm;margin:0}'
                               'html,body{margin:0;padding:0}svg{display:block}</style></head><body>' + svg + '</body></html>')
print('ok  ZT=%d  rotor Y=%d Z=%d  motor X %d..%d Y %d..%d' % (ZT, RY, RZ, mx0, mx1, my0, my1))
