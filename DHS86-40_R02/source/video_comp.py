"""Compose R02 video: crossfades, Korean overlays, end card -> H.264 1920x1080 24fps."""
import os, sys, math, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W = '/tmp/claude-0/-home-user--/660b7770-ac40-517c-8faa-2285644f0a82/scratchpad/work'
FR = os.environ.get('FR', W + '/frames')
OUTF = sys.argv[1] if len(sys.argv) > 1 else W + '/out/DHS86-40_R02.mp4'
PREVIEW = os.environ.get('PREVIEW')          # "frame numbers" comma list -> write pngs only
FD = '/root/.fonts/Pretendard-'
MONO = '/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Bold.ttf'
if not os.path.exists(MONO):
    import glob
    MONO = (glob.glob('/usr/share/fonts/truetype/jetbrains-mono/*Bold*.ttf') or [FD + 'Bold.otf'])[0]
_f = {}


def font(w, s):
    k = (w, s)
    if k not in _f:
        _f[k] = ImageFont.truetype(MONO if w == 'mono' else f'{FD}{w}.otf', s)
    return _f[k]


GREEN = (11, 51, 36)
ACC = (20, 110, 75)
IVORY = (227, 211, 180)
INK = (24, 30, 34)
XF = 12
SEGS = [('A', 120), ('B', 96), ('C', 240), ('D', 120), ('E', 84)]
starts = []
t = 0
for i, (k, n) in enumerate(SEGS):
    starts.append(t)
    t += n - (XF if i < len(SEGS) - 1 else 0)
TOTAL = t
FPS = 24

_cache = {}


def src(seg, i):
    """frame i (0-based) of a segment as 1920x1080 RGB image"""
    if seg == 'E':
        if 'E' not in _cache:
            im = Image.open(W + '/out/S1_front.png').convert('RGB').resize((1620, 1080), Image.LANCZOS)
            cv = Image.new('RGB', (1920, 1080))
            cv.paste(im.crop((0, 0, 1, 1080)).resize((300, 1080)), (0, 0))
            cv.paste(im, (300, 0))
            _cache['E'] = cv
        im = _cache['E']
        z = 1.0 + 0.035 * (i / 84)
        cw, ch = 1920 / z, 1080 / z
        box = (1180 - cw * 0.6146, 560 - ch * 0.5185, 1180 + cw * 0.3854, 560 + ch * 0.4815)
        return im.crop(tuple(int(round(v)) for v in box)).resize((1920, 1080), Image.LANCZOS)
    p = f'{FR}/{seg}_{i + 1:04d}.png'
    im = Image.open(p).convert('RGB')
    if im.size != (1920, 1080):
        im = im.resize((1920, 1080), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.2, 40, 2))
    return im


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def rrect(d, box, r, fill, outline=None):
    d.rounded_rectangle(box, r, fill=fill, outline=outline)


def chrome(d, f):
    # brand tag top-left
    rrect(d, (48, 40, 62, 84), 2, ACC + (255,))
    d.text((76, 38), 'DHS86/40', font=font('mono', 22), fill=(255, 255, 255, 235))
    d.text((76, 62), '1차 분쇄기  ·  3D 설비 검토 영상', font=font('SemiBold', 19), fill=(255, 255, 255, 215))
    d.text((1872, 44), 'R02', font=font('mono', 24), fill=(255, 255, 255, 220), anchor='ra')
    # progress
    d.rectangle((0, 1074, 1920, 1080), fill=(0, 0, 0, 60))
    d.rectangle((0, 1074, int(1920 * f / (TOTAL - 1)), 1080), fill=ACC + (255,))


def shade_bars(ov, top=True, bottom=True):
    # gentle top/bottom gradients for legibility
    g = Image.new('L', (1, 256))
    for y in range(256):
        g.putpixel((0, y), int(150 * (1 - y / 255) ** 2))
    if top:
        ov.paste((8, 18, 14), (0, 0, 1920, 170), g.resize((1920, 170)))
    if bottom:
        ov.paste((8, 18, 14), (0, 760, 1920, 1080), g.transpose(Image.FLIP_TOP_BOTTOM).resize((1920, 320)))


def caption(d, kicker, title, sub, a=1.0, y=900):
    al = int(255 * a)
    x = 96
    d.rectangle((x, y, x + 6, y + 118), fill=ACC + (al,))
    d.text((x + 28, y - 2), kicker, font=font('Bold', 22), fill=(176, 226, 199, al))
    d.text((x + 26, y + 26), title, font=font('ExtraBold', 50), fill=(255, 255, 255, al))
    d.text((x + 28, y + 90), sub, font=font('Medium', 24), fill=(232, 238, 234, int(al * 0.92)))


def flow_chips(d, active, a):
    steps = ['원료 베일', '투입 컨베이어', '1차 분쇄', '블로워 이송', '사이클론', '톤백 출하']
    x = 96
    y = 834
    for i, s in enumerate(steps):
        w = int(d.textlength(s, font=font('Bold', 22))) + 36
        on = i <= active
        rrect(d, (x, y, x + w, y + 42), 21, (ACC + (int(235 * a),)) if on else (255, 255, 255, int(40 * a)),
              outline=(255, 255, 255, int(120 * a)))
        d.text((x + w / 2, y + 21), s, font=font('Bold', 22), fill=(255, 255, 255, int(255 * a)), anchor='mm')
        x += w
        if i < len(steps) - 1:
            d.text((x + 16, y + 21), '›', font=font('Bold', 30), fill=(255, 255, 255, int(200 * a)), anchor='mm')
            x += 32


SPEC = [('주 구동모터', '37 kW · 50 HP · 4P'), ('로터 직경', 'Ø400 mm · 500 rpm'), ('칼날', '회전 18EA / 고정 6EA'),
        ('스크린', 'Ø10'), ('처리량', '500 kg/h'), ('본체 외형', '1,584 × 1,670 × 2,907')]


def spec_card(d, a, x=1380, y=250):
    al = int(255 * a)
    rrect(d, (x, y, x + 470, y + 560), 18, (255, 255, 255, int(236 * a)))
    d.rectangle((x, y + 30, x + 6, y + 92), fill=ACC + (al,))
    d.text((x + 34, y + 26), 'SPECIFICATION', font=font('Bold', 18), fill=ACC + (al,))
    d.text((x + 34, y + 50), 'DHS86/40 주요 사양', font=font('ExtraBold', 34), fill=INK + (al,))
    for i, (k, v) in enumerate(SPEC):
        yy = y + 120 + i * 68
        d.line((x + 34, yy, x + 436, yy), fill=(210, 214, 210, al), width=2)
        d.text((x + 34, yy + 14), k, font=font('SemiBold', 20), fill=(96, 106, 112, al))
        d.text((x + 34, yy + 38), v, font=font('Bold', 26), fill=INK + (al,))
    yy = y + 120 + 6 * 68
    d.text((x + 34, yy + 14), '색상  RAL 1015 아이보리 / RAL 6005 녹색', font=font('SemiBold', 18), fill=(96, 106, 112, al))


def dial(d, deg, a, x=1380, y=850):
    al = int(255 * a)
    rrect(d, (x, y, x + 470, y + 120), 18, (255, 255, 255, int(236 * a)))
    cx, cy, r = x + 70, y + 60, 36
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(150, 160, 160, al), width=3)
    ang = math.radians(deg - 90)
    d.line((cx, cy, cx + r * 0.85 * math.cos(ang), cy + r * 0.85 * math.sin(ang)), fill=ACC + (al,), width=5)
    d.ellipse((cx - 5, cy - 5, cx + 5, cy + 5), fill=ACC + (al,))
    d.text((x + 132, y + 22), '관찰 방향', font=font('SemiBold', 20), fill=(96, 106, 112, al))
    names = ['정면', '정면 우측', '우측면', '후면 우측', '후면 (투입구)', '후면 좌측', '좌측면', '정면 좌측']
    nm = names[int(((deg + 22.5) % 360) // 45)]
    d.text((x + 132, y + 50), f'{int(deg) % 360:03d}°  {nm}', font=font('Bold', 34), fill=INK + (al,))


def overlay(seg, i, n, f):
    ov = Image.new('RGBA', (1920, 1080), (0, 0, 0, 0))
    shade_bars(ov, top=True, bottom=seg in ('A', 'B', 'D'))
    d = ImageDraw.Draw(ov)
    fin = ease(i / 14) * ease((n - 1 - i) / 10) if seg != 'E' else 1
    if seg == 'A':
        # intro title (first ~3 s)
        a = ease(i / 18) * ease((80 - i) / 16)
        if a > 0:
            al = int(255 * a)
            sc = Image.new('RGBA', (1920, 1080), (6, 16, 12, int(120 * a)))
            ov.alpha_composite(sc)
            d = ImageDraw.Draw(ov)
            d.text((960, 470), '국제플라텍 300평 공장', font=font('Bold', 38), fill=(220, 240, 230, al), anchor='mm')
            d.text((960, 540), 'DHS86/40  1차 분쇄기 설치 제안', font=font('ExtraBold', 74), fill=(255, 255, 255, al), anchor='mm')
            d.line((800, 600, 1120, 600), fill=ACC + (al,), width=4)
            d.text((960, 630), '3D 설비 검토  ·  공장 배치 조감도', font=font('Medium', 26), fill=(230, 236, 232, al), anchor='mm')
        b = ease((i - 70) / 16)
        if b > 0:
            caption(d, '공장 배치 조감도', '22.0 × 45.0 m  ·  990 ㎡ (약 300평)', '원료 적치 → 분쇄 → 제품 적치, 일방향 흐름 배치', b * fin)
    elif seg == 'B':
        a = ease(i / 12) * ease((n - 1 - i) / 10)
        flow_chips(d, min(5, int(i / 12)), a)
        caption(d, '분쇄 라인 구성', '투입 컨베이어 → 1차 분쇄기 → 공기 이송', '사이클론 분리 후 톤백 배출 · 호퍼 Ø150 집진덕트 연결', a, y=900)
    elif seg == 'C':
        a = ease(i / 14) * ease((n - 1 - i) / 12)
        spec_card(d, a)
        dial(d, (360 * i / n - 38) % 360, a)
        b = ease((i - 6) / 14) * ease((n - 1 - i) / 12)
        d.text((96, 930), '360° 외형 검토', font=font('ExtraBold', 50), fill=(30, 40, 36, int(255 * b)))
        d.text((98, 994), '본체 RAL 1015 아이보리 · 프레임/커버 RAL 6005 녹색', font=font('Medium', 24), fill=(60, 70, 66, int(230 * b)))
    elif seg == 'D':
        a = ease(i / 12) * ease((n - 1 - i) / 10)
        caption(d, '정비성', '유압 틸팅 호퍼 — 45° 개방', '로터 Ø400 · 회전날 18EA / 고정날 6EA 교체, 스크린 청소 접근', a)
        u = ease((i - 11) / 72)
        al = int(255 * a)
        rrect(d, (1560, 880, 1830, 980), 16, (255, 255, 255, int(230 * a)))
        d.text((1590, 896), '호퍼 개방 각도', font=font('SemiBold', 20), fill=(96, 106, 112, al))
        d.text((1590, 922), f'{45 * u:4.1f}°', font=font('mono', 40), fill=INK + (al,))
    elif seg == 'E':
        a = ease(i / 16)
        al = int(255 * a)
        g = Image.new('RGBA', (1920, 1080), (0, 0, 0, 0))
        gd = ImageDraw.Draw(g)
        for x in range(0, 1100):
            gd.line((x, 0, x, 1080), fill=(247, 246, 241, int(min(255, 255 * (1 - max(0, x - 620) / 480)) * a)))
        ov.alpha_composite(g)
        d = ImageDraw.Draw(ov)
        d.text((120, 236), 'DHS86/40', font=font('mono', 30), fill=ACC + (al,))
        d.text((116, 276), '1차 분쇄기', font=font('Black', 96), fill=INK + (al,))
        d.text((120, 400), '국제플라텍 300평 공장 설치 제안', font=font('SemiBold', 32), fill=(70, 80, 76, al))
        for k, (a1, b1) in enumerate(SPEC):
            yy = 480 + k * 62
            d.line((120, yy, 640, yy), fill=(210, 212, 206, al), width=2)
            d.text((120, yy + 16), a1, font=font('SemiBold', 24), fill=(100, 108, 112, al))
            d.text((320, yy + 12), b1, font=font('Bold', 30), fill=INK + (al,))
        d.text((120, 880), '제공 도면 기반 3D 검토  ·  세부 사양은 제작사 확인 필요', font=font('Medium', 21), fill=(110, 118, 120, al))
        fo = ease((n - 1 - i) / 14)
        if fo < 1:
            ov.alpha_composite(Image.new('RGBA', (1920, 1080), (0, 0, 0, int(255 * (1 - fo)))))
        return ov
    chrome(d, f)
    return ov


def frame(f):
    layers = []
    for s, ((seg, n), st) in enumerate(zip(SEGS, starts)):
        i = f - st
        if 0 <= i < n:
            w = 1.0
            if s > 0 and i < XF:
                w = ease((i + 0.5) / XF)
            layers.append((seg, i, n, w))
    base = None
    for seg, i, n, w in layers:
        im = src(seg, i).convert('RGBA')
        im.alpha_composite(overlay(seg, i, n, f))
        base = im if base is None else Image.blend(base, im, w)
    return base.convert('RGB')


if PREVIEW:
    for f in [int(x) for x in PREVIEW.split(',')]:
        frame(f).save(f'{W}/prev_{f:04d}.jpg', quality=90)
    sys.exit()

cmd = ['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', str(FPS), '-i', '-',
       '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', OUTF]
p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
for f in range(TOTAL):
    p.stdin.write(frame(f).tobytes())
    if f % 50 == 0:
        print(f, '/', TOTAL, flush=True)
p.stdin.close(); p.wait()
print('done', OUTF, TOTAL / FPS, 's')
