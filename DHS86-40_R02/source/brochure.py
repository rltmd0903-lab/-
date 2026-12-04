"""8-page proposal (16:9) — DHS86/40 1차 분쇄기 · 국제플라텍 300평 공장 설치 제안."""
W = '/tmp/claude-0/-home-user--/660b7770-ac40-517c-8faa-2285644f0a82/scratchpad/work'
O = W + '/out'
f = lambda n: f'file://{O}/{n}'

SPEC = [('설비명', '분쇄 및 분리설비 · 1차 분쇄기'), ('모델', 'DHS86/40'), ('주 구동모터', '37 kW × 50 HP × 4P'),
        ('로터 직경', 'Ø400 mm'), ('회전날 / 고정날', '18 EA / 6 EA'), ('스크린 홀', 'Ø10'), ('회전수', '500 rpm'),
        ('분쇄 생산량', '500 kg/hr'), ('본체 외형 (W×D×H)', '1,584 × 1,670 × 2,907 mm'), ('투입구 하단 높이', '2,190 mm'),
        ('집진 덕트', 'Ø150'), ('도장', 'RAL 1015 아이보리 / RAL 6005 녹색')]


def spec_rows(rows):
    return ''.join(f'<tr><th>{a}</th><td>{b}</td></tr>' for a, b in rows)


def hdr(no, kicker, title):
    return f'<div class="hdr"><span class="no">{no:02d}</span><div><div class="kk">{kicker}</div><h2>{title}</h2></div></div>'


def ftr(no):
    return f'<div class="ftr"><span>DHS86/40 1차 분쇄기 · 국제플라텍 300평 공장 설치 제안</span><span class="m">R02 · {no:02d} / 08</span></div>'


pages = []
# 1 cover
pages.append(f'''<section class="pg cover">
<img class="hero" src="{f('S1_front.png')}">
<div class="cv">
 <div class="kk mono">DHS86/40 · R02</div>
 <h1>1차 분쇄기<br>설치 제안</h1>
 <p class="lead">국제플라텍 300평 공장 배치 검토<br>3D 외형 · 일반 배치도 · 공장 조감도</p>
 <div class="kpis">
  <div><b>37<small> kW</small></b><span>주 구동모터 (50 HP · 4P)</span></div>
  <div><b>500<small> kg/h</small></b><span>분쇄 생산량</span></div>
  <div><b>Ø400</b><span>로터 · 회전날 18 / 고정날 6</span></div>
  <div><b>Ø10</b><span>스크린 홀</span></div>
 </div>
 <div class="sw"><i style="background:#DFCBA5"></i>RAL 1015 아이보리 <i style="background:#123D2D"></i>RAL 6005 녹색</div>
</div>
<div class="cvf">2026. 12. 03 · 제공 도면(DHS86/40) 기반 3D 검토 자료</div>
</section>''')
# 2 overview
pages.append(f'''<section class="pg">{hdr(2, 'PRODUCT OVERVIEW', '제품 개요 — 주요 사양과 구성')}
<div class="two">
 <div class="ph"><img src="{f('S2_rear.png')}"><span class="cap">후면 우측 — 투입구 · 주 구동모터 37 kW · 벨트 커버</span></div>
 <div class="side">
  <table class="spec">{spec_rows(SPEC)}</table>
  <div class="note">사양표는 제공 도면 표기값. 외형 치수 외 세부(판 두께·중량·블로워 사양)는 제작사 확인 필요.</div>
 </div>
</div>{ftr(2)}</section>''')
# 3 features / maintenance
feats = [('투입 호퍼 · 고무 커튼', '투입구 하단 2,190 mm, 컨베이어 투입 대응. 커튼으로 비산 억제.'),
         ('Ø400 로터 · 18 / 6 칼날', '회전날 18EA · 고정날 6EA, 500 rpm. Ø10 스크린 통과물만 배출.'),
         ('유압 틸팅 호퍼', '호퍼를 전방으로 개방해 칼날 교체 · 스크린 청소 접근 (개방각 45°는 검토치).'),
         ('공기 이송 · 집진', '하부 배출 → 블로워 이송 → 사이클론. 호퍼 상부 Ø150 집진덕트 연결.')]
pages.append(f'''<section class="pg">{hdr(3, 'MAINTENANCE & FEATURES', '구조 특징과 정비성')}
<div class="two r">
 <div class="side">{''.join(f'<div class="ft"><b>{i + 1}</b><div><h4>{a}</h4><p>{b}</p></div></div>' for i, (a, b) in enumerate(feats))}</div>
 <div class="ph"><img src="{f('S3_open.png')}"><span class="cap">정비 개방 상태 — 호퍼 틸팅 시 로터 · 칼날 노출</span></div>
</div>{ftr(3)}</section>''')
# 4 GA
pages.append(f'''<section class="pg">{hdr(4, 'GENERAL ARRANGEMENT', '일반 배치도 — 3면도 · 등각도 · 부품표 (A3, 1:25)')}
<div class="sheet"><img src="{f('GA.png')}"></div>{ftr(4)}</section>''')
# 5 aerial
pages.append(f'''<section class="pg full"><img src="{f('AERIAL1.png')}">{ftr(5)}</section>''')
# 6 close aerial
pages.append(f'''<section class="pg full"><img src="{f('AERIAL2.png')}">{ftr(6)}</section>''')
# 7 plan
pages.append(f'''<section class="pg">{hdr(7, 'PLANT LAYOUT', '공장 배치 평면도 — 22.0 × 45.0 m (A3, 1:150)')}
<div class="sheet"><img src="{f('PLAN.png')}"></div>{ftr(7)}</section>''')
# 8 checklist
chk = [('전원', '주모터 37 kW + 블로워 · 컨베이어 · 집진기 · 호이스트 합산 용량, 인입 위치 (제어반 ⑥ 인근)'),
       ('바닥 · 앵커', '설비 하중과 진동을 고려한 바닥 슬래브 확인, 레벨링 후 앵커 고정 여부 협의'),
       ('투입 원료', '원료 종류 · 베일 크기 · 이물(금속 등) 혼입 여부 — 칼날 · 스크린 선정에 반영'),
       ('집진 · 이송', '호퍼 Ø150 집진 풍량, 블로워 · 사이클론 사양과 배관 경로(높이 6~7 m) 확정'),
       ('반입 · 정비 공간', '셔터 5 × 5 m 반입 경로, 장비 주변 1 m · 호퍼 개방측 2 m 이상, 호이스트 위치'),
       ('소음 · 안전', '분쇄실 소음 대책(방음 커버 여부), 비상정지 · 인터록 · 바닥 안전선')]
steps = [('공장 실측 자료 수령', '기둥 · 출입구 · 전원 위치'), ('배치 확정', '평면도 R03 갱신'), ('사양 협의', '블로워 · 집진 · 컨베이어'), ('견적 · 일정', '제작 · 설치 · 시운전')]
pages.append(f'''<section class="pg">{hdr(8, 'BEFORE INSTALLATION', '설치 전 확인 사항과 진행 단계')}
<div class="chk">{''.join(f'<div class="ci"><h4>{a}</h4><p>{b}</p></div>' for a, b in chk)}</div>
<div class="steps">{''.join(f'<div class="st"><b>{i + 1}</b><h4>{a}</h4><p>{b}</p></div>' for i, (a, b) in enumerate(steps))}</div>
{ftr(8)}</section>''')

css = '''
@page { size: 1600px 900px; margin: 0 }
*{box-sizing:border-box}
html,body{margin:0;padding:0;background:#ddd}
body{font-family:Pretendard,sans-serif;color:#18201c;font-feature-settings:"tnum" 1}
.mono{font-family:'JetBrains Mono',monospace}
.pg{width:1600px;height:900px;position:relative;overflow:hidden;background:#f6f5f0;page-break-after:always;break-after:page}
.hdr{position:absolute;left:64px;top:48px;display:flex;gap:20px;align-items:center}
.hdr .no{font:800 44px 'JetBrains Mono',monospace;color:#0E5A3F}
.kk{font:700 14px 'JetBrains Mono',monospace;letter-spacing:2px;color:#0E5A3F}
.hdr h2{margin:4px 0 0;font-size:34px;font-weight:800;letter-spacing:-.6px}
.ftr{position:absolute;left:64px;right:64px;bottom:26px;display:flex;justify-content:space-between;font-size:13px;color:#7a838a;font-weight:600;border-top:1px solid #d5d6cf;padding-top:12px}
.ftr .m{font-family:'JetBrains Mono',monospace;color:#0E5A3F}
.full .ftr{background:rgba(255,255,255,.0);display:none}
.full img{width:1600px;height:900px;object-fit:cover;display:block}
.cover{background:#eeedE8}
.cover .hero{position:absolute;right:-120px;top:-10px;height:920px}
.cv{position:absolute;left:84px;top:110px;width:640px}
.cv h1{font-size:92px;line-height:1.02;font-weight:900;letter-spacing:-2.5px;margin:18px 0 22px}
.cv .lead{font-size:24px;font-weight:600;color:#3d4750;line-height:1.5;margin:0 0 40px}
.kpis{display:grid;grid-template-columns:1fr 1fr;gap:0;border-top:2px solid #18201c;width:560px}
.kpis div{padding:18px 0 16px;border-bottom:1px solid #cfd0c8}
.kpis b{display:block;font-size:42px;font-weight:800;letter-spacing:-1px}
.kpis small{font-size:20px;font-weight:700;color:#56606a}
.kpis span{font-size:15px;color:#56606a;font-weight:600}
.sw{margin-top:28px;font-size:15px;font-weight:600;color:#3d4750}
.sw i{display:inline-block;width:18px;height:18px;border-radius:4px;vertical-align:-3px;margin:0 6px 0 0}
.sw i+i,.sw i:nth-of-type(2){margin-left:18px}
.cvf{position:absolute;left:84px;bottom:44px;font-size:14px;color:#6b747b;font-weight:600}
.two{position:absolute;left:64px;right:64px;top:150px;bottom:80px;display:grid;grid-template-columns:1.25fr 1fr;gap:40px}
.two.r{grid-template-columns:1fr 1.25fr}
.ph{position:relative;border-radius:16px;overflow:hidden;background:#e9e9e6}
.ph img{width:100%;height:100%;object-fit:cover;display:block}
.ph .cap{position:absolute;left:18px;bottom:16px;background:rgba(255,255,255,.92);padding:8px 14px;border-radius:8px;font-size:15px;font-weight:700}
.spec{width:100%;border-collapse:collapse;font-size:17px}
.spec th{text-align:left;font-weight:600;color:#56606a;padding:11px 0;border-bottom:1px solid #d5d6cf;width:42%}
.spec td{font-weight:700;padding:11px 0;border-bottom:1px solid #d5d6cf}
.spec tr:nth-child(2) td{color:#0E5A3F;font-weight:800}
.note{margin-top:16px;font-size:14px;color:#6b747b;font-weight:600;line-height:1.5}
.ft{display:flex;gap:18px;padding:22px 0;border-bottom:1px solid #d5d6cf}
.ft b{flex:none;width:44px;height:44px;border-radius:50%;background:#0B3324;color:#fff;display:grid;place-items:center;font-size:20px}
.ft h4{margin:2px 0 6px;font-size:22px;font-weight:800}
.ft p{margin:0;font-size:16px;line-height:1.55;color:#3d4750;font-weight:500}
.sheet{position:absolute;left:64px;right:64px;top:140px;bottom:72px;display:grid;place-items:center}
.sheet img{max-width:100%;max-height:100%;box-shadow:0 8px 30px rgba(0,0,0,.14);background:#fff}
.chk{position:absolute;left:64px;right:64px;top:150px;display:grid;grid-template-columns:1fr 1fr 1fr;gap:18px}
.ci{background:#fff;border-radius:14px;padding:22px 24px;border-left:6px solid #0E5A3F}
.ci h4{margin:0 0 8px;font-size:21px;font-weight:800}
.ci p{margin:0;font-size:15.5px;line-height:1.55;color:#3d4750;font-weight:500}
.steps{position:absolute;left:64px;right:64px;top:560px;display:grid;grid-template-columns:repeat(4,1fr);gap:0;border-top:2px solid #18201c}
.st{padding:22px 22px 0 0}
.st b{font:800 30px 'JetBrains Mono',monospace;color:#0E5A3F}
.st h4{margin:8px 0 6px;font-size:22px;font-weight:800}
.st p{margin:0;font-size:15px;color:#56606a;font-weight:600}
'''
html = f'<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><style>{css}</style></head><body>{"".join(pages)}</body></html>'
open(f'{O}/BROCHURE.html', 'w').write(html)
print('ok')
