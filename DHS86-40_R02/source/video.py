"""Render raw frame sequences for the R02 video.
usage: python video.py -- '{"shot":"A","w":1280,"h":720,"samples":16,"start":1,"end":120,"out":"dir"}'
"""
import sys, math, json, os, bpy
sys.path.insert(0, '/tmp/claude-0/-home-user--/660b7770-ac40-517c-8faa-2285644f0a82/scratchpad/work')
from lib import *
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
cfg = json.loads(argv[0])
shot = cfg['shot']
N = {'A': 120, 'B': 96, 'C': 240, 'D': 120}[shot]


def ease(t):
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return [a[i] + (b[i] - a[i]) * t for i in range(len(a))]


def bez(p0, p1, p2, t):
    return [(1 - t) ** 2 * p0[i] + 2 * (1 - t) * t * p1[i] + t * t * p2[i] for i in range(3)]


sc = None
if shot in ('A', 'B'):
    import factory
    factory.build_all()
    cam = camera('cam', (0, 0, 10), (1, 1, 0), lens=30)

    def pose(f):
        t = ease((f - 1) / (N - 1))
        if shot == 'A':
            loc = bez((-22, -20, 42), (-16, -2, 30), (-6.5, 7.5, 20), t)
            tgt = lerp((11, 22, 0), (10.0, 24.5, 1.0), t)
            return loc, tgt, 30 + 4 * t
        loc = bez((1.2, 13.0, 6.5), (2.2, 16.0, 6.0), (4.6, 18.8, 4.6), t)
        tgt = lerp((9.8, 25.5, 1.4), (9.6, 24.6, 1.7), t)
        return loc, tgt, 26
else:
    import machine, studio
    reset()
    info = machine.build()
    root, hop = info['root'], info['hopper']
    if shot == 'C':
        camloc = (-5.7, -7.3, 3.0)
        camtgt = (0.0, 0.0, 1.42)
    else:
        camloc = (3.8, 4.4, 5.2)
        camtgt = (0, -0.55, 1.3)
    studio.studio(az=math.atan2(camloc[1], camloc[0]) + math.pi / 2)
    studio.lights(0.0 if shot == 'C' else math.pi)
    if shot == 'D':
        area_light('chamber_fill', (1.2, 1.4, 3.6), (0, -0.4, 1.0), 1.0, 220, (1, 0.98, 0.95))
    cam = camera('cam', camloc, camtgt, lens=45)

    def pose(f):
        t = (f - 1) / N
        if shot == 'C':
            root.rotation_euler.z = -2 * math.pi * t           # full 360° turntable
            return camloc, camtgt, 45
        # D: hopper opens 0 -> 45 deg over frames 12..84, camera pushes in slightly
        u = ease(min(max((f - 12) / 72, 0), 1))
        hop.rotation_euler.x = math.radians(45 * u)
        v = ease((f - 1) / (N - 1))
        return lerp((4.6, 5.2, 5.6), (3.4, 3.9, 4.6), v), lerp((0, -0.45, 1.45), (0, -0.5, 1.15), v), 50

setup_render(cfg.get('w', 1280), cfg.get('h', 720), cfg.get('samples', 16), exposure=cfg.get('exp', -0.3 if shot in ('C', 'D') else 0.0))
sc = bpy.context.scene
sc.render.use_persistent_data = True
os.makedirs(cfg['out'], exist_ok=True)
for f in range(cfg.get('start', 1), cfg.get('end', N) + 1):
    fn = os.path.join(cfg['out'], f'{shot}_{f:04d}.png')
    if os.path.exists(fn) and not cfg.get('force'):
        continue
    loc, tgt, lens = pose(f)
    aim(cam, loc, tgt)
    cam.data.lens = lens
    bpy.context.view_layer.update()
    sc.render.filepath = fn
    bpy.ops.render.render(write_still=True)
