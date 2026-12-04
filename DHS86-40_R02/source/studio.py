import sys, math, json, bpy
sys.path.insert(0, '/tmp/claude-0/-home-user--/660b7770-ac40-517c-8faa-2285644f0a82/scratchpad/work')
from lib import *
import machine

def studio(floor_hex='#D6D7D5', az=0.0):
    world('#C9CCCF', 0.35)
    fm = mat('Studio_Floor', floor_hex, rough=0.28)
    # cyclorama: floor + curved back wall
    pts = [(-30, -0.02)]
    R = 4.0
    for i in range(17):
        a = math.radians(-90 + 90 * i / 16)
        pts.append((8 + R * math.cos(a) - 0, R + R * math.sin(a)))
    pts += [(8 + R, 14), (-30, 14)]
    # build as surface (open profile extruded along X)
    import bmesh
    bm = bmesh.new()
    prof = [(-30, 0)] + [(8 + R * math.cos(math.radians(-90 + 90 * i / 16)), R + R * math.sin(math.radians(-90 + 90 * i / 16))) for i in range(17)] + [(8 + R, 16)]
    a = [bm.verts.new((-30, y, z)) for y, z in prof]
    b = [bm.verts.new((30, y, z)) for y, z in prof]
    for i in range(len(prof) - 1):
        bm.faces.new((a[i], b[i], b[i + 1], a[i + 1]))
    me = bpy.data.meshes.new('cyc'); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new('cyc', me); bpy.context.scene.collection.objects.link(ob)
    me.materials.append(fm); me.shade_smooth()
    ob.rotation_euler = (0, 0, az)
    return ob

def lights(rot=0.0):
    import mathutils
    def R(p):
        x, y, z = p
        c, s = math.cos(rot), math.sin(rot)
        return (c * x - s * y, s * x + c * y, z)
    area_light('key', R((-4.5, -5.5, 5.5)), (0, 0, 1.2), 4.0, 2600, (1.0, 0.97, 0.92))
    area_light('fill', R((5.5, -3.5, 2.8)), (0, 0, 1.2), 5.0, 900, (0.92, 0.96, 1.0))
    area_light('rim', R((2.5, 6.0, 5.0)), (0, 0, 1.6), 3.0, 1800, (1, 1, 1))
    area_light('top', (0, 0, 7.5), (0, 0, 0), 4.0, 1200, (1, 1, 1))

if __name__ == '__main__':
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    cfg = json.loads(argv[0]) if argv else {}
    reset()
    info = machine.build()
    cam = cfg.get('cam', (-4.2, -5.6, 2.6))
    studio(az=math.atan2(cam[1], cam[0]) + math.pi / 2)
    lights(cfg.get('light_rot', 0.0))
    if cfg.get('fill'):
        area_light('chamber_fill', (1.2, 1.4, 3.6), (0, -0.4, 1.0), 1.0, 220, (1, 0.98, 0.95))
    if cfg.get('open'):
        info['hopper'].rotation_euler.x = math.radians(cfg['open'])
    camera('cam', cfg.get('cam', (-4.2, -5.6, 2.6)), cfg.get('tgt', (0, 0, 1.25)), lens=cfg.get('lens', 50), ortho=cfg.get('ortho'), shift=cfg.get('shift', (0, 0)))
    setup_render(cfg.get('w', 960), cfg.get('h', 600), cfg.get('samples', 32), exposure=cfg.get('exp', 0.0))
    bpy.context.scene.render.filepath = cfg.get('out', '/tmp/claude-0/-home-user--/660b7770-ac40-517c-8faa-2285644f0a82/scratchpad/work/test.png')
    bpy.context.scene.render.threads_mode = 'AUTO'
    if cfg.get('blend'):
        bpy.ops.wm.save_as_mainfile(filepath=cfg['blend'])
    bpy.ops.render.render(write_still=True)
