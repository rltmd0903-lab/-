"""DHS86/40 General Arrangement drawing — A3, 1:25, third-angle projection."""
import json, os
from svgkit import *

W = '/tmp/claude-0/-home-user--/660b7770-ac40-517c-8faa-2285644f0a82/scratchpad/work'
OUT = W + '/out'
K = 40.0                       # mm per metre at 1:25
PX = 3.6 / 2000 * 1000 / 25    # sheet mm per render pixel (ortho 3.6 m / 2000 px)

F = lambda x, z: (110 + K * x, 268 - K * z)        # front view   (x, z)
T = lambda x, y: (110 + K * x, 98 - K * y)         # top view     (x, y)
R = lambda y, z: (212 + K * y, 268 - K * z)        # right view   (y, z)

s = S()
# ------------------------------------------------------------------ sheet frame
s.rect(0.5, 0.5, 419, 296, 0.0, fill='#fff')
s.rect(10, 10, 400, 277, 0.5)
s.rect(8, 8, 404, 281, 0.18)
for i in range(8):                                    # zone ticks
    x = 10 + 400 * i / 8
    s.line(x, 8, x, 10, 0.18); s.line(x, 287, x, 289, 0.18)
    s.text(x + 25, 9.6, str(i + 1), 1.6, 'middle', 500, c='#888')
    s.text(x + 25, 288.6, str(i + 1), 1.6, 'middle', 500, c='#888')
for j in range(6):
    y = 10 + 277 * j / 6
    s.line(8, y, 10, y, 0.18); s.line(410, y, 412, y, 0.18)
    s.text(9, y + 277 / 12 + 0.6, 'ABCDEF'[j], 1.6, 'middle', 500, c='#888')
    s.text(411, y + 277 / 12 + 0.6, 'ABCDEF'[j], 1.6, 'middle', 500, c='#888')

# ------------------------------------------------------------------ view images
def img(name, x, y, op=1.0):
    p = f'{OUT}/{name}.png'
    if os.path.exists(p):
        s.image(x, y, 144, 144, f'file://{p}', op=op)

img('L_top', 110 + K * -0.45 - 72, 98 - 72)
img('L_front', 110 + K * -0.45 - 72, 268 - K * 1.5 - 72)
img('L_right', 212 + K * 0.1 - 72, 268 - K * 1.5 - 72)

# view titles
def vtitle(x, y, ko, en, scale='1 : 25'):
    s.text(x, y, ko, 3.6, 'middle', 800)
    s.line(x - 14, y + 1.3, x + 14, y + 1.3, 0.35)
    s.text(x, y + 4.4, f'{en}  ·  SCALE {scale}', 1.9, 'middle', 600, c='#56606a', ls=0.2)

vtitle(62, 152, '정면도', 'FRONT VIEW')
vtitle(196, 136, '우측면도', 'RIGHT SIDE VIEW')
vtitle(T(-0.45, 0)[0] - 52, 22, '평면도', 'TOP VIEW')

# ------------------------------------------------------------------ FRONT dimensions
x0, y0 = F(-0.792, 0); x1, _ = F(0.792, 0)
s.dim_h(x0, x1, F(0, 0.70)[1], F(0, 0.70)[1], 274.5, '1,584', sub=None)
xb, _ = F(-1.70, 0)
s.dim_h(xb, x1, y0 - 1.0, y0 - 1.0, 282.0, '(2,492)', size=2.4)
# heights on the right of the front view
xr = F(0.792, 0)[0]
s.dim_v(F(0, 0)[1], F(0, 1.461)[1], xr + 1, xr + 1, xr + 7, '1,461', side=1)
s.dim_v(F(0, 1.461)[1], F(0, 2.907)[1], xr - 12, xr - 12, xr + 7, '1,439', side=1)
s.dim_v(F(0, 0)[1], F(0, 2.907)[1], xr + 1, F(0.56, 2.907)[0], xr + 15, '2,907', side=1)
s.leader(*F(0.07, 2.99), F(0.62, 3.25)[0], F(0.62, 3.25)[1], '집진덕트 Ø150  (+90 돌출, 검토치)', 2.1)
s.centerline(*F(-0.92, 1.0), *F(0.92, 1.0))
s.text(F(-0.95, 1.0)[0] - 1, F(-0.95, 1.0)[1] - 0.8, '로터 CL', 1.9, 'end', 600, c='#2a6f9e')
s.centerline(*F(0, -0.12), *F(0, 3.12))

# ------------------------------------------------------------------ RIGHT dimensions
ya, yb = R(-0.835, 0)[0], R(0.835, 0)[0]
s.dim_h(ya, yb, R(0, 0)[1] - 0.5, R(0, 0)[1] - 0.5, 275.5, '1,670')
xr2 = R(0.835, 0)[0]
s.dim_v(R(0, 0)[1], R(0, 2.19)[1], xr2 + 1, R(0.66, 2.19)[0] + 1, xr2 + 7, '2,190', side=1, sub=None)
s.dim_v(R(0, 0)[1], R(0, 2.907)[1], xr2 + 1, R(0.45, 2.907)[0] + 1, xr2 + 15, '2,907', side=1)
s.leader(*R(0.60, 2.62), 236, 141, '투입구  2,190 ~ 2,850', 2.0)
cx, cy = R(-0.4, 1.0)
s.centerline(cx - 16, cy, cx + 16, cy); s.centerline(cx, cy - 16, cx, cy + 16)
s.leader(cx + 1.5, cy + 1.5, cx - 22, cy + 36, '로터 Ø400 · 500 rpm', 2.0, anchor='end')

# ------------------------------------------------------------------ TOP dimensions
xl, xrr = T(-0.792, 0)[0], T(0.792, 0)[0]
ytop = T(0, 0.835)[1]
s.dim_h(xl, xrr, ytop - 1, ytop - 1, ytop - 8, '1,584')
s.dim_h(T(-1.70, 0)[0], xrr, T(0, -0.14)[1], ytop - 1, ytop - 15, '(2,492)', size=2.4)
s.dim_v(T(0, -0.835)[1], T(0, 0.835)[1], T(0.65, 0)[0] + 1, T(0.65, 0)[0] + 1, T(0.792, 0)[0] + 8, '1,670', side=1)
s.centerline(*T(0, -1.0), *T(0, 1.0))

# ------------------------------------------------------------------ NOTES (above right view)
nx, ny = 180, 24
s.text(nx, ny, 'NOTES  주기', 3.0, 'start', 800)
s.line(nx, ny + 1.4, nx + 84, ny + 1.4, 0.3)
notes = [
    '1.  치수 단위 mm. 무괄호 치수는 제공 도면(DHS86/40) 표기값.',
    '2.  ( ) 치수 및 "검토치"는 3D 모델 기준 참고값 — 제작사 확인 필요.',
    '3.  도장: 본체·호퍼 RAL 1015 Light Ivory / 프레임·커버 RAL 6005 Moss Green.',
    '4.  호퍼는 유압 실린더로 전방 틸팅 개방 (칼날 교체·스크린 청소).',
    '5.  정비 공간: 장비 외곽에서 1,000 이상, 호퍼 개방측 2,000 이상 확보 권장.',
    '6.  앵커·바닥 하중·전원(37 kW + 블로워) 조건은 설치 전 현장 확인.',
    '7.  집진덕트 Ø150 은 플렉시블 연결 (호퍼 틸팅 대응).',
]
for i, n in enumerate(notes):
    s.text(nx, ny + 6.5 + i * 4.6, n, 2.15, 'start', 500)
# paint swatches
for i, (hx, nm) in enumerate((('#E1CFAB', 'RAL 1015  아이보리'), ('#123D2D', 'RAL 6005  녹색'), ('#7C868C', '모터  회색(표준)'))):
    sx = nx + i * 29
    s.rect(sx, ny + 41, 6, 4, 0.15, fill=hx)
    s.text(sx + 7.5, ny + 44, nm, 1.9, 'start', 600)

# ------------------------------------------------------------------ ISO view + balloons (right column)
IX, IY, IW = 272, 13, 136
IH = 124
iso_scale = 124 / 2000
if os.path.exists(f'{OUT}/L_iso.png'):
    s.image(IX + (IW - IH) / 2, IY, IH, IH, f'file://{OUT}/L_iso.png')
s.text(IX + 2, IY + 4, '등각 투상도', 3.0, 'start', 800)
s.text(IX + 2, IY + 7.6, 'ISOMETRIC  ·  NTS  ·  후면 좌측', 1.8, 'start', 600, c='#56606a')
parts = [
    ('1', '투입 호퍼', '리브 보강 판금 · 틸팅식'),
    ('2', '투입구', '개구 H 2,190 ~ 2,850 · 고무 커튼'),
    ('3', '집진 덕트', 'Ø150'),
    ('4', '호퍼 틸팅 실린더', '유압식 · 개방 45°(검토치)'),
    ('5', '분쇄실', '회전날 18EA / 고정날 6EA'),
    ('6', '플라이휠 커버', '로터 Ø400 · 500 rpm'),
    ('7', '주 구동모터', '37 kW (50 HP) 4P · V-벨트'),
    ('8', '이송 블로워', '분쇄물 공기 이송 (사양 협의)'),
    ('9', '배출 배관', '스크린 Ø10 통과물'),
    ('10', '베이스 프레임', '각관 □100 (검토치)'),
    ('11', '레벨링 풋', '높이 조절식'),
]
anch = {}
p = f'{OUT}/L_iso.json'
if os.path.exists(p):
    anch = json.load(open(p))
left_slots, right_slots = [], []
for k, _, _ in parts:
    if k in anch:
        ax, ay = IX + (IW - IH) / 2 + anch[k][0] * iso_scale, IY + anch[k][1] * iso_scale
        (left_slots if ax < IX + IW * 0.5 else right_slots).append((k, ax, ay))
for col, slots, bx in (('L', left_slots, IX + 6), ('R', right_slots, IX + IW - 6)):
    slots.sort(key=lambda t: t[2])
    n = len(slots)
    for i, (k, ax, ay) in enumerate(slots):
        by = IY + 20 + i * ((IH - 28) / max(n - 1, 1))
        s.line(ax, ay, bx + (2.6 if col == 'L' else -2.6), by, 0.14)
        s.circle(ax, ay, 0.5, 0, INK, INK)
        s.circle(bx, by, 2.6, 0.22)
        s.text(bx, by + 0.95, k, 2.4, 'middle', 800)

# parts list
PY = 143
s.text(IX, PY - 1.5, '부품표  PARTS LIST', 2.6, 'start', 800)
s.rect(IX, PY, IW, 4.0 * (len(parts) + 1), 0.3)
s.rect(IX, PY, IW, 4.0, 0.0, fill='#e9eee9')
cols = (IX, IX + 8, IX + 44, IX + IW)
for i, h in enumerate(('No', '품명', '사양 / 비고')):
    s.text(cols[i] + (4 if i == 0 else 1.5), PY + 2.9, h, 1.9, 'middle' if i == 0 else 'start', 800)
for i, (k, a, b) in enumerate(parts):
    y = PY + 4.0 * (i + 1)
    s.line(IX, y, IX + IW, y, 0.12)
    s.text(cols[0] + 4, y + 2.9, k, 1.9, 'middle', 700)
    s.text(cols[1] + 1.5, y + 2.9, a, 1.9, 'start', 600)
    s.text(cols[2] + 1.5, y + 2.9, b, 1.85, 'start', 500)
for c in cols[1:3]:
    s.line(c, PY, c, PY + 4.0 * (len(parts) + 1), 0.12)

# spec table (from supplied drawing)
SY = PY + 4.0 * (len(parts) + 1) + 6.5
spec = [('설비명', '분쇄 및 분리설비  1차 분쇄기'), ('MODEL', 'DHS86/40'), ('MOTOR', '37 kW × 50 HP × 4P'),
        ('ROTARY CUTTER DIA.', 'Ø400 mm'), ('ROTARY CUTTER', '18 EA'), ('STATIONARY CUTTER', '6 EA'),
        ('SCREEN HOLE', 'Ø10'), ('R.P.M.', '500'), ('분쇄 생산량', '500 kg/hr')]
s.text(IX, SY - 1.5, '사양  SPECIFICATION', 2.6, 'start', 800)
s.rect(IX, SY, IW, 3.75 * len(spec), 0.3)
for i, (a, b) in enumerate(spec):
    y = SY + 3.75 * i
    if i:
        s.line(IX, y, IX + IW, y, 0.12)
    s.rect(IX, y, 46, 3.75, 0, fill='#f3f5f2')
    s.text(IX + 1.5, y + 2.75, a, 1.85, 'start', 700)
    s.text(IX + 47.5, y + 2.75, b, 1.95, 'start', 600 if i != 1 else 800)
s.line(IX + 46, SY, IX + 46, SY + 3.75 * len(spec), 0.12)

# ------------------------------------------------------------------ TITLE BLOCK
TX, TY, TW, TH = 272, 245, 138, 42
s.rect(TX, TY, TW, TH, 0.45)
s.rect(TX, TY, TW, 11, 0, fill=GREEN)
s.text(TX + 3, TY + 5.0, '1차 분쇄기  일반 배치도', 4.0, 'start', 800, c='#fff')
s.text(TX + 3, TY + 9.0, 'GRANULATOR DHS86/40 — GENERAL ARRANGEMENT', 2.0, 'start', 600, c='#cfe3d6', ls=0.15)
s.text(TX + TW - 3, TY + 7.4, 'R02', 5.0, 'end', 800, c='#fff', family='JetBrains Mono')
rows = [
    (('설치처', '국제플라텍 (300평 공장, 설치 검토)'), ('도면번호', 'DHS8640-GA-001')),
    (('척도', '1 : 25  (A3)'), ('단위', 'mm')),
    (('투상법', '제3각법'), ('일자', '2026. 12. 03')),
]
for i, row in enumerate(rows):
    y = TY + 11 + i * 6.2
    s.line(TX, y, TX + TW, y, 0.15)
    for j, (a, b) in enumerate(row):
        x = TX + j * 75
        w = 75 if j == 0 else TW - 75
        s.text(x + 1.5, y + 2.6, a, 1.6, 'start', 600, c='#66707a')
        s.text(x + 1.5, y + 5.4, b, 2.25, 'start', 700)
    s.line(TX + 75, y, TX + 75, y + 6.2, 0.15)
# projection symbol (third angle)
px, py = TX + 60, TY + 11 + 2 * 6.2 + 3.1
s.circle(px + 7, py, 1.9, 0.18, fill='none'); s.circle(px + 7, py, 0.8, 0.18, fill='none')
s.add(f'<path d="M{px - 1:.2f},{py - 1.9:.2f} L{px + 3.5:.2f},{py - 1.1:.2f} L{px + 3.5:.2f},{py + 1.1:.2f} L{px - 1:.2f},{py + 1.9:.2f} Z" fill="none" stroke="{INK}" stroke-width="0.18"/>')
# sign boxes
y = TY + 11 + 3 * 6.2
s.line(TX, y, TX + TW, y, 0.15)
for j, nm in enumerate(('작성', '검토', '승인', '제작사 확인')):
    x = TX + j * (TW / 4)
    s.text(x + 1.5, y + 2.6, nm, 1.6, 'start', 600, c='#66707a')
    if j:
        s.line(x, y, x, TY + TH, 0.15)
s.text(TX + 1.5, y + 7.2, '3D 검토', 2.1, 'start', 700, c=ACC)

open(f'{OUT}/GA_sheet.html', 'w').write(page(s.svg()))
print('ok')
