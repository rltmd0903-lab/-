"""Orthographic hidden-line views (Freestyle) of the machine for the GA drawing."""
import sys, math, json, bpy
sys.path.insert(0, '/tmp/claude-0/-home-user--/660b7770-ac40-517c-8faa-2285644f0a82/scratchpad/work')
from lib import *
import machine
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

argv = sys.argv[sys.argv.index('--') + 1:]
cfg = json.loads(argv[0])
reset()
info = machine.build()
w = world('#FFFFFF', 1.0)
sc = bpy.context.scene
# white clay override
om = bpy.data.materials.new('clay'); om.use_nodes = True
b = om.node_tree.nodes['Principled BSDF']
b.inputs['Base Color'].default_value = (1, 1, 1, 1); b.inputs['Roughness'].default_value = 1.0
sc.view_layers[0].material_override = om
setup_render(cfg['w'], cfg['h'], cfg.get('samples', 16))
sc.view_settings.view_transform = 'Standard'
sc.view_settings.look = 'None'
sc.view_settings.exposure = cfg.get('exp', 0.35)
sc.render.use_freestyle = True
sc.render.line_thickness_mode = 'ABSOLUTE'
sc.render.line_thickness = cfg.get('lt', 1.6)
vl = sc.view_layers[0]
vl.use_freestyle = True
fs = vl.freestyle_settings
fs.crease_angle = math.radians(140)
ls = fs.linesets[0] if len(fs.linesets) else fs.linesets.new('L')
ls.select_by_visibility = True; ls.visibility = 'VISIBLE'
ls.select_by_edge_types = True
ls.select_silhouette = True; ls.select_border = True; ls.select_crease = True; ls.select_external_contour = True
if ls.linestyle is None:
    ls.linestyle = bpy.data.linestyles.new('LS')
ls.linestyle.color = (0.08, 0.1, 0.12)
ls.linestyle.thickness = cfg.get('lt', 1.6)
views = {
  'front': ((0, -20, 1.5), (0, 0, 1.5)),
  'right': ((20, 0, 1.5), (0, 0, 1.5)),
  'top':   ((0, 0, 20), (0, 0.0001, 0)),
  'iso':   None,
}
v = cfg['view']
if v == 'iso':
    cam = camera('cam', cfg['cam'], cfg['tgt'], ortho=cfg['ortho'])
else:
    loc, tgt = views[v]
    c = Vector(cfg.get('center', (0, 0, 0)))
    cam = camera('cam', Vector(loc) + c, Vector(tgt) + c, ortho=cfg['ortho'])
    if v == 'top':
        cam.rotation_euler = (0, 0, 0)
sc.render.filepath = cfg['out']
bpy.context.view_layer.update()
# dimension anchor projection
pts = cfg.get('pts', {})
res = {}
for k, p in pts.items():
    q = world_to_camera_view(sc, cam, Vector(p))
    res[k] = [q.x * cfg['w'], (1 - q.y) * cfg['h']]
json.dump(res, open(cfg['out'].replace('.png', '.json'), 'w'), indent=1)
if not cfg.get('norender'):
    bpy.ops.render.render(write_still=True)
