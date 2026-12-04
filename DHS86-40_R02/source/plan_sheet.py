"""국제플라텍 300평 공장 — 1차 분쇄기 배치 평면도 (A3, 1:150)."""
import os
from svgkit import *

W = '/tmp/claude-0/-home-user--/660b7770-ac40-517c-8faa-2285644f0a82/scratchpad/work'
OUT = W + '/out'
K = 1000 / 150.0                 # mm per metre
X0, Y0 = 30.0, 40.0              # sheet position of render top-left (world x=-1, y=-1.5)
P = lambda x, y: (X0 + (y + 1.5) * K, Y0 + (x + 1.0) * K)   # world (x, y) -> sheet
BW, BL = 22.0, 45.0
MX, MY = 9.0, 24.5

s = S()
s.rect(10, 10, 400, 277, 0.5); s.rect(8, 8, 404, 281, 0.18)
if os.path.exists(f'{OUT}/F3_plan.png'):
    s.image(X0, Y0, 48 * K, 24 * K, f'file://{OUT}/F3_plan.png', blend=False)
# building outline
ax, ay = P(0, 0); bx, by = P(BW, BL)
s.rect(ax, ay, bx - ax, by - ay, 0.45, '#1b2228')

# column grid
for i in range(7):
    y = min(i * 7.5, BL)
    gx, gy = P(-0.2, y)
    s.centerline(gx, Y0 - 1, gx, P(BW + 0.4, y)[1], c='#7a8792')
    s.circle(gx, Y0 - 4.5, 2.8, 0.25)
    s.text(gx, Y0 - 3.6, str(i + 1), 2.6, 'middle', 800)
for j, x in enumerate((0.2, BW - 0.2)):
    gx, gy = P(x, 0)
    s.centerline(X0 - 1 + 10, gy, P(x, BL)[0] + 2, gy, c='#7a8792')
s.circle(X0 + 5.5, P(0.2, 0)[1], 2.8, 0.25); s.text(X0 + 5.5, P(0.2, 0)[1] + 0.9, 'A', 2.6, 'middle', 800)
s.circle(X0 + 5.5, P(BW - 0.2, 0)[1], 2.8, 0.25); s.text(X0 + 5.5, P(BW - 0.2, 0)[1] + 0.9, 'B', 2.6, 'middle', 800)

# grid spacing dims (top)
for i in range(6):
    xa = P(0, i * 7.5)[0]; xb = P(0, (i + 1) * 7.5)[0]
    s.dim_h(xa, xb, Y0 - 8, Y0 - 8, Y0 - 10.5, '7,500', size=2.2, gap=0.4, over=1.0)
# overall length (bottom)
yb = P(BW, 0)[1]
s.dim_h(P(0, 0)[0], P(0, BL)[0], yb + 1, yb + 1, yb + 9, '45,000', size=3.0)
# zone dims (bottom row 2)
for (a, b, lab) in ((1.0, 13.6, '12,600'), (14.4, 30.6, '16,200'), (31.4, 40.4, '9,000')):
    s.dim_h(P(0, a)[0], P(0, b)[0], P(15.5, 0)[1], P(15.5, 0)[1], yb + 3.5, lab, size=2.2, gap=0.5, over=1.0)
# width (right side)
xr = P(0, BL)[0]
s.dim_v(P(0, 0)[1], P(BW, 0)[1], xr + 1, xr + 1, xr + 8, '22,000', size=3.0, side=1)
s.dim_v(P(16.3, 0)[1], P(20.7, 0)[1], P(0, 41.5)[0], P(0, 41.5)[0], xr + 3.5, '4,400', size=2.0, side=1)
# granulator location
gx, gy = P(MX, MY)
s.centerline(gx - 8, gy, gx + 8, gy, c='#c0392b'); s.centerline(gx, gy - 8, gx, gy + 8, c='#c0392b')
s.dim_v(P(0, 0)[1], gy, P(0, MY)[0] - 9, gx - 2, P(0, MY)[0] - 9.5, '9,000', size=2.1, side=-1)
s.dim_h(P(0, 0)[0], gx, P(0.5, 0)[1], gy - 2, P(MX - 3.2, 0)[1] + 0.2, '24,500', size=2.1)

# equipment markers
eq = [
    ('1', '1차 분쇄기 DHS86/40', '37 kW · 500 kg/h', (MX, MY), (MX - 4.6, MY + 3.2)),
    ('2', '투입 벨트컨베이어', 'B 1,000 · 경사 약 12° (검토치)', (MX, 19.0), (MX - 3.6, 17.2)),
    ('3', '이송 블로워', '분쇄물 공기 이송', (10.2, 24.9), (12.8, 21.5)),
    ('4', '사이클론 + 톤백 배출', 'Ø1,100 · 로터리 밸브', (13.6, 28.2), (14.6, 31.0)),
    ('5', '백필터 집진기', '호퍼 집진덕트 Ø150 연결', (2.6, 29.0), (6.0, 31.0)),
    ('6', '제어반 (MCC)', '전원·인버터·인터록', (3.5, 23.2), (6.4, 20.4)),
    ('7', '정비용 호이스트', '모노레일 · SWL 2 t', (MX, 25.6), (MX + 3.2, 26.3)),
    ('8', '원료 베일 적치장', '베일 1,100 × 1,200', (7.5, 7.5), (12.4, 6.5)),
    ('9', '제품 톤백 적치장', '톤백 1,100 × 1,100 (파렛트)', (9.0, 34.5), (13.6, 36.6)),
    ('10', '지게차 통로', '폭 4,400 · 일방향 표시', (18.5, 22.0), (18.5, 26.2)),
    ('11', '출입 셔터', '5,000 × 5,000 (2개소)', (21.8, 6.0), (19.0, 10.8)),
    ('12', '사무실 · 휴게실', '8,700 × 3,550', (4.6, 43.1), (6.5, 39.6)),
    ('13', '조작반 (비상정지)', '컨베이어 투입부', (MX - 1.56, 17.04), (MX - 3.0, 14.9)),
]
for k, a, b, tgt, mk in eq:
    tx, ty = P(*tgt); mx_, my_ = P(*mk)
    s.line(tx, ty, mx_, my_, 0.22, '#c0392b')
    s.circle(tx, ty, 0.6, 0, '#c0392b', '#c0392b')
    s.circle(mx_, my_, 2.7, 0.3, '#c0392b', '#fff')
    s.text(mx_, my_ + 0.9, k, 2.5, 'middle', 800, c='#c0392b')

# title
s.text(14, 18.5, '공장 배치 평면도', 5.2, 'start', 800)
s.text(14, 23.5, '국제플라텍 300평 공장  ·  1차 분쇄기 DHS86/40 설치 검토  ·  SCALE 1 : 150 (A3)', 2.4, 'start', 600, c='#56606a')

# right column: process flow
RX = 356
s.text(RX, 42, '공정 흐름', 3.2, 'start', 800)
s.text(RX, 46, 'PROCESS FLOW', 1.8, 'start', 600, c='#56606a', ls=0.2)
flow = [('8', '원료 베일 입고·적치'), ('2', '벨트컨베이어 투입'), ('1', '1차 분쇄 (Ø10 스크린)'), ('3', '블로워 공기 이송'),
        ('4', '사이클론 분리 → 톤백'), ('9', '제품 톤백 적치·출하')]
for i, (k, t) in enumerate(flow):
    y = 50 + i * 14.0
    s.rect(RX, y, 50, 10.5, 0.3, ACC if k == '1' else '#1b2228', '#e8f1ec' if k == '1' else '#fff', rx=1.2)
    s.circle(RX + 5.5, y + 5.25, 2.6, 0.28, '#c0392b', '#fff'); s.text(RX + 5.5, y + 6.15, k, 2.3, 'middle', 800, c='#c0392b')
    s.text(RX + 10, y + 6.3, t, 2.35, 'start', 700)
    if i < len(flow) - 1:
        s.line(RX + 25, y + 10.5, RX + 25, y + 13.4, 0.3)
        s.arrow(RX + 25, y + 13.9, 90, 1.8, 1.2)
s.rect(RX, 50 + 6 * 14.0 - 1, 50, 14, 0.25, '#7a8792', '#f5f6f4', rx=1.2)
s.text(RX + 2.5, 50 + 6 * 14.0 + 4.2, '집진 계통', 2.2, 'start', 800)
s.text(RX + 2.5, 50 + 6 * 14.0 + 8.6, '호퍼 Ø150 + 사이클론 배기 → ⑤', 2.0, 'start', 500)

# bottom band: equipment legend
LY = 218
s.text(14, LY - 2, '설비 범례  EQUIPMENT', 2.8, 'start', 800)
colw = (8, 44, 54)
for i, (k, a, b, _, _) in enumerate(eq):
    col = i // 7
    r = i % 7
    x = 14 + col * 124
    y = LY + r * 6.4
    s.circle(x + 3, y + 3.0, 2.3, 0.28, '#c0392b', '#fff'); s.text(x + 3, y + 3.85, k, 2.1, 'middle', 800, c='#c0392b')
    s.text(x + 8, y + 3.9, a, 2.3, 'start', 700)
    s.text(x + 56, y + 3.9, b, 2.05, 'start', 500, c='#3d4750')
    s.line(x, y + 6.0, x + 118, y + 6.0, 0.1, '#c9cfd3')

# area table (right column)
AX, AY = 356, 166
s.text(AX, AY - 2.5, '면적 검토', 3.0, 'start', 800)
areas = [('건축 면적', '990.0 ㎡', '299.5 평'), ('원료 적치장', '182.7 ㎡', '55.3 평'),
         ('분쇄 구역', '234.9 ㎡', '71.1 평'), ('제품 적치장', '130.5 ㎡', '39.5 평'),
         ('지게차 통로', '약 176 ㎡', '약 53 평'), ('사무실·휴게실', '30.9 ㎡', '9.3 평')]
for i, (a, b, c) in enumerate(areas):
    y = AY + i * 5.6
    if i == 0:
        s.rect(AX, y, 54, 5.4, 0, fill='#e8f1ec')
    s.text(AX + 1, y + 3.7, a, 2.0, 'start', 700 if i == 0 else 600)
    s.text(AX + 39, y + 3.7, b, 2.0, 'end', 700)
    s.text(AX + 53.5, y + 3.7, c, 1.9, 'end', 500, c='#56606a')
    s.line(AX, y + 5.4, AX + 54, y + 5.4, 0.1, '#c9cfd3')
s.text(AX, AY + 6 * 5.6 + 3.2, '1평 = 3.3058 ㎡ · 바닥 표시선 기준', 1.7, 'start', 500, c='#56606a')

# title block
TX, TY, TW, TH = 272, 245, 138, 42
s.rect(TX, TY, TW, TH, 0.45)
s.rect(TX, TY, TW, 11, 0, fill=GREEN)
s.text(TX + 3, TY + 5.0, '공장 배치 평면도', 4.0, 'start', 800, c='#fff')
s.text(TX + 3, TY + 9.0, 'PLANT LAYOUT — GRANULATING LINE', 2.0, 'start', 600, c='#cfe3d6', ls=0.15)
s.text(TX + TW - 3, TY + 7.4, 'R02', 5.0, 'end', 800, c='#fff', family='JetBrains Mono')
rows = [(('설치처', '국제플라텍 (300평 공장)'), ('도면번호', 'DHS8640-LY-001')),
        (('척도', '1 : 150  (A3)'), ('단위', 'mm')),
        (('비고', '공장 치수는 표준 직사각 가정'), ('일자', '2026. 12. 03'))]
for i, row in enumerate(rows):
    y = TY + 11 + i * 6.2
    s.line(TX, y, TX + TW, y, 0.15)
    for j, (a, b) in enumerate(row):
        x = TX + j * 75
        s.text(x + 1.5, y + 2.6, a, 1.6, 'start', 600, c='#66707a')
        s.text(x + 1.5, y + 5.4, b, 2.2, 'start', 700)
    s.line(TX + 75, y, TX + 75, y + 6.2, 0.15)
y = TY + 11 + 3 * 6.2
s.line(TX, y, TX + TW, y, 0.15)
s.text(TX + 1.5, y + 3.2, '※ 실제 공장 실측 치수(기둥 위치·출입구·전원 인입 위치) 수령 후 수정', 1.9, 'start', 700, c='#c0392b')
s.text(TX + 1.5, y + 7.0, '※ 설비 외 표현(베일·톤백·지게차 등)은 배치 검토용 개념 형상', 1.9, 'start', 600, c='#56606a')

open(f'{OUT}/PLAN_sheet.html', 'w').write(page(s.svg()))
print('ok')
