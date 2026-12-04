"""조감도 callout sheets (HTML) for F1 (overall) and F2 (granulator zone)."""
import json, os, sys

W = '/tmp/claude-0/-home-user--/660b7770-ac40-517c-8faa-2285644f0a82/scratchpad/work'
OUT = W + '/out'

LAB = {
    'granulator': ('1', '1차 분쇄기 DHS86/40', '37 kW · Ø400 · 500 kg/h'),
    'conveyor': ('2', '투입 벨트컨베이어', '원료 베일 → 투입구 H2,190'),
    'blower': ('3', '이송 블로워', '분쇄물 공기 이송'),
    'cyclone': ('4', '사이클론 + 톤백 배출', '로터리 밸브 · 톤백 스탠드'),
    'collector': ('5', '백필터 집진기', '호퍼 Ø150 덕트 연결'),
    'mcc': ('6', '제어반 (MCC)', '전원 · 인터록'),
    'hoist': ('7', '정비용 호이스트', '모노레일 · SWL 2 t'),
    'bales': ('8', '원료 베일 적치장', '약 183 ㎡'),
    'product': ('9', '제품 톤백 적치장', '약 131 ㎡'),
    'aisle': ('10', '지게차 통로', '폭 4.4 m'),
    'shutter': ('11', '출입 셔터', '5 × 5 m · 2개소'),
    'office': ('12', '사무실 · 휴게실', '약 31 ㎡'),
}


def build(img, anchors, offsets, out_html, W_, H_, title, sub, keys):
    A = json.load(open(anchors))
    sc = W_ / 3000 if 'F1' in img else W_ / 2400
    items = []
    for k in keys:
        if k not in A:
            continue
        ax, ay = A[k][0] * sc, A[k][1] * sc
        dx, dy = offsets.get(k, (40, -80))
        lx, ly = ax + dx, ay + dy
        n, t, s = LAB[k]
        side = 'left' if dx >= 0 else 'right'
        items.append(f'''
<svg class="ld" width="{W_}" height="{H_}"><line x1="{ax:.1f}" y1="{ay:.1f}" x2="{lx:.1f}" y2="{ly:.1f}"/><circle cx="{ax:.1f}" cy="{ay:.1f}" r="4.5"/></svg>
<div class="cl {side}" style="left:{lx:.1f}px;top:{ly:.1f}px"><b>{n}</b><div><h4>{t}</h4><p>{s}</p></div></div>''')
    html = f'''<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><style>
html,body{{margin:0;padding:0}}
body{{width:{W_}px;height:{H_}px;position:relative;overflow:hidden;font-family:Pretendard,sans-serif;background:#222}}
.bg{{position:absolute;inset:0;width:{W_}px;height:{H_}px}}
.ld{{position:absolute;left:0;top:0;pointer-events:none}}
.ld line{{stroke:#fff;stroke-width:2.2;filter:drop-shadow(0 1px 2px rgba(0,0,0,.55))}}
.ld circle{{fill:#c0392b;stroke:#fff;stroke-width:2}}
.cl{{position:absolute;display:flex;gap:10px;align-items:center;background:rgba(255,255,255,.94);border-radius:10px;padding:8px 14px 8px 8px;
     box-shadow:0 6px 18px rgba(0,0,0,.22);transform:translate(0,-50%);white-space:nowrap}}
.cl.right{{transform:translate(-100%,-50%)}}
.cl b{{display:grid;place-items:center;width:30px;height:30px;border-radius:50%;background:#c0392b;color:#fff;font-size:16px;font-weight:800}}
.cl h4{{margin:0;font-size:17px;font-weight:800;color:#18201c;letter-spacing:-.2px}}
.cl p{{margin:2px 0 0;font-size:13px;font-weight:600;color:#56606a}}
.hd{{position:absolute;left:0;top:0;right:0;padding:30px 44px 60px;background:linear-gradient(180deg,rgba(7,22,16,.78),rgba(7,22,16,0));color:#fff}}
.hd .k{{font:700 15px 'JetBrains Mono',monospace;color:#9fe0bd;letter-spacing:1px}}
.hd h1{{margin:6px 0 4px;font-size:40px;font-weight:800;letter-spacing:-.5px}}
.hd p{{margin:0;font-size:18px;font-weight:600;color:#e3ece7}}
.ft{{position:absolute;left:0;right:0;bottom:0;padding:16px 44px;background:rgba(255,255,255,.92);display:flex;justify-content:space-between;align-items:center;font-size:14px;color:#3d4750;font-weight:600}}
.ft .r{{font:700 14px 'JetBrains Mono',monospace;color:#0E5A3F}}
.sw{{display:inline-block;width:14px;height:14px;border-radius:3px;vertical-align:-2px;margin:0 6px 0 16px}}
</style></head><body>
<img class="bg" src="file://{img}">
{''.join(items)}
<div class="hd"><div class="k">DHS86/40 · R02 · 조감도</div><h1>{title}</h1><p>{sub}</p></div>
<div class="ft"><span>제공 도면 기반 3D 배치 검토 · 공장 형상은 22.0 × 45.0 m 표준 직사각(처마 8.0 m) 가정 — 실측 후 수정
<span class="sw" style="background:#DFCBA5"></span>RAL 1015 아이보리<span class="sw" style="background:#123D2D"></span>RAL 6005 녹색
<span class="sw" style="background:#E8B800"></span>바닥 안전선</span><span class="r">국제플라텍 · 2026.12.03</span></div>
</body></html>'''
    open(out_html, 'w').write(html)


if __name__ == '__main__':
    off1 = json.loads(os.environ.get('OFF1', '{}'))
    off2 = json.loads(os.environ.get('OFF2', '{}'))
    build(f'{OUT}/F1_aerial.png', f'{OUT}/F1_aerial.json', off1, f'{OUT}/AERIAL1.html', 1500, 938,
          '국제플라텍 300평 공장 — 1차 분쇄기 배치 조감도', '22.0 × 45.0 m · 990 ㎡ (약 300평) · 원료 적치 → 분쇄 → 제품 적치 일방향 흐름',
          ['granulator', 'conveyor', 'cyclone', 'collector', 'mcc', 'bales', 'product', 'shutter', 'office', 'hoist'])
    build(f'{OUT}/F2_close.png', f'{OUT}/F2_close_anch.json', off2, f'{OUT}/AERIAL2.html', 1500, 938,
          '분쇄 라인 상세 조감도', '투입 컨베이어 → 1차 분쇄기 → 블로워 공기 이송 → 사이클론·톤백 / 집진',
          ['granulator', 'conveyor', 'blower', 'cyclone', 'collector', 'mcc', 'hoist', 'product'])
