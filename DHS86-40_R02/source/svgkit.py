"""Tiny SVG drafting kit (units = mm on an A3 sheet)."""
import math

INK = '#1b2228'
DIM = '#1b2228'
GREEN = '#0B3324'
ACC = '#0E5A3F'


class S:
    def __init__(self):
        self.o = []

    def add(self, s):
        self.o.append(s)

    def line(self, x1, y1, x2, y2, w=0.18, c=INK, dash=None, op=1):
        d = f' stroke-dasharray="{dash}"' if dash else ''
        self.add(f'<line x1="{x1:.3f}" y1="{y1:.3f}" x2="{x2:.3f}" y2="{y2:.3f}" stroke="{c}" stroke-width="{w}"{d} opacity="{op}"/>')

    def rect(self, x, y, w, h, sw=0.25, c=INK, fill='none', rx=0):
        self.add(f'<rect x="{x:.3f}" y="{y:.3f}" width="{w:.3f}" height="{h:.3f}" rx="{rx}" stroke="{c}" stroke-width="{sw}" fill="{fill}"/>')

    def text(self, x, y, s, size=2.5, anchor='start', weight=500, c=INK, rot=0, family='Pretendard', ls=0, op=1):
        r = f' transform="rotate({rot} {x:.3f} {y:.3f})"' if rot else ''
        self.add(f'<text x="{x:.3f}" y="{y:.3f}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" fill="{c}" font-family="{family}" letter-spacing="{ls}" opacity="{op}"{r}>{s}</text>')

    def circle(self, x, y, r, sw=0.2, c=INK, fill='#fff'):
        self.add(f'<circle cx="{x:.3f}" cy="{y:.3f}" r="{r}" stroke="{c}" stroke-width="{sw}" fill="{fill}"/>')

    def image(self, x, y, w, h, href, blend=True, op=1):
        st = 'mix-blend-mode:multiply;' if blend else ''
        self.add(f'<image x="{x:.3f}" y="{y:.3f}" width="{w:.3f}" height="{h:.3f}" href="{href}" style="{st}" opacity="{op}" preserveAspectRatio="none"/>')

    def arrow(self, x, y, ang, L=2.6, W=0.85, c=DIM):
        a = math.radians(ang)
        bx, by = x - L * math.cos(a), y - L * math.sin(a)
        px, py = -math.sin(a) * W / 2, math.cos(a) * W / 2
        self.add(f'<path d="M{x:.3f},{y:.3f} L{bx + px:.3f},{by + py:.3f} L{bx - px:.3f},{by - py:.3f} Z" fill="{c}"/>')

    # ---- dimensions --------------------------------------------------------
    def dim_h(self, x1, x2, yf1, yf2, yd, label, size=2.8, gap=1.0, over=1.6, sub=None):
        """horizontal dimension between x1,x2; features at yf1,yf2; dimension line at yd"""
        for x, yf in ((x1, yf1), (x2, yf2)):
            s = 1 if yd > yf else -1
            self.line(x, yf + s * gap, x, yd + s * over, 0.13)
        self.line(x1, yd, x2, yd, 0.16)
        self.arrow(x1, yd, 180); self.arrow(x2, yd, 0)
        self.text((x1 + x2) / 2, yd - 0.9, label, size, 'middle', 600, family='Pretendard')
        if sub:
            self.text((x1 + x2) / 2, yd + size + 0.4, sub, size * 0.72, 'middle', 500, c='#56606a')

    def dim_v(self, y1, y2, xf1, xf2, xd, label, size=2.8, gap=1.0, over=1.6, side=-1, sub=None):
        for y, xf in ((y1, xf1), (y2, xf2)):
            s = 1 if xd > xf else -1
            self.line(xf + s * gap, y, xd + s * over, y, 0.13)
        self.line(xd, y1, xd, y2, 0.16)
        a1 = 90 if y1 > y2 else -90
        self.arrow(xd, y1, a1); self.arrow(xd, y2, -a1)
        tx = xd - 0.9 if side < 0 else xd + 0.9 + size * 0.8
        self.text(tx, (y1 + y2) / 2, label, size, 'middle', 600, rot=-90)
        if sub:
            self.text(tx + (size * 0.95 if side < 0 else size * 0.95), (y1 + y2) / 2, sub, size * 0.72, 'middle', 500, c='#56606a', rot=-90)

    def centerline(self, x1, y1, x2, y2, c='#2a6f9e'):
        self.line(x1, y1, x2, y2, 0.13, c, dash='6 1.2 0.8 1.2')

    def leader(self, x1, y1, x2, y2, label, size=2.4, anchor='start', c=INK, dot=True):
        self.line(x1, y1, x2, y2, 0.14, c)
        if dot:
            self.circle(x1, y1, 0.45, 0, c, c)
        self.line(x2, y2, x2 + (12 if anchor == 'start' else -12), y2, 0.14, c)
        self.text(x2 + (0.8 if anchor == 'start' else -0.8), y2 - 0.8, label, size, anchor, 600, c=c)

    def svg(self, w=420, h=297):
        return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}mm" height="{h}mm">' + '\n'.join(self.o) + '</svg>'


def page(svg, w='420mm', h='297mm', extra_css=''):
    return f'''<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8">
<style>
@page {{ size: {w} {h}; margin: 0 }}
html,body {{ margin:0; padding:0; background:#fff }}
svg {{ display:block }}
text {{ font-family: Pretendard, sans-serif; font-feature-settings: "tnum" 1; }}
{extra_css}
</style></head><body>{svg}</body></html>'''
