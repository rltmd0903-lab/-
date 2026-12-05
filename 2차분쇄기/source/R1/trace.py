import numpy as np, json, time
from PIL import Image, ImageDraw
import potrace
SRC='/root/.claude/uploads/660b7770-ac40-517c-8faa-2285644f0a82/f435e58a-image.png'
im=Image.open(SRC).convert('L')
PXMM=2858/420.0
# regions in orig px: (x0,y0,x1,y1), masks (whiteout rects)
R={
 'plan':((392,128,1004,741),[]),
 'front':((396,826,1001,1554),[]),
 'side':((1383,826,2002,1554),[(1383,1208,1690,1218),(1383,826,1813,836),(1996,826,2002,1554),(1383,1540,1388,1554)]),
}
UP=3
out={}
for k,((x0,y0,x1,y1),masks) in R.items():
    c=im.crop((x0,y0,x1,y1)).copy()
    d=ImageDraw.Draw(c)
    for (a,b,cc,dd) in masks: d.rectangle((a-x0,b-y0,cc-x0,dd-y0),fill=255)
    c.save(f'trace_in_{k}.png')
    c=c.resize((c.width*UP,c.height*UP),Image.LANCZOS)
    a=np.array(c)>=150
    t=time.time()
    bm=potrace.Bitmap(a)
    pl=bm.trace(turdsize=6,alphamax=0.8,opticurve=True,opttolerance=0.15)
    def P(p): return (round((x0+p.x/UP)/PXMM,3), round((y0+p.y/UP)/PXMM,3))
    ds=[]
    for curve in pl:
        s=P(curve.start_point); seg=[f'M{s[0]} {s[1]}']
        for sg in curve.segments:
            if sg.is_corner:
                c1=P(sg.c); e=P(sg.end_point); seg.append(f'L{c1[0]} {c1[1]}L{e[0]} {e[1]}')
            else:
                c1=P(sg.c1);c2=P(sg.c2);e=P(sg.end_point); seg.append(f'C{c1[0]} {c1[1]} {c2[0]} {c2[1]} {e[0]} {e[1]}')
        seg.append('Z'); ds.append(''.join(seg))
    out[k]=' '.join(ds)
    print(k,len(pl),'curves',round(time.time()-t,1),'s')
json.dump(out,open('traced.json','w'))
