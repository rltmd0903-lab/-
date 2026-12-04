"""Geometry / material helpers for the DHS86/40 scenes (Blender 5.x, units = metres)."""
import bpy, bmesh, math
from mathutils import Vector, Matrix

FONT_DIR = "/root/.fonts/"
_MATS = {}
_FONTS = {}


def lin(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hexcol(h):
    h = h.lstrip('#')
    return tuple(lin(int(h[i:i + 2], 16)) for i in (0, 2, 4)) + (1.0,)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _MATS.clear(); _FONTS.clear()


def font(weight="Bold"):
    if weight not in _FONTS:
        _FONTS[weight] = bpy.data.fonts.load(FONT_DIR + f"Pretendard-{weight}.otf")
    return _FONTS[weight]


def mat(name, hx, rough=0.4, metal=0.0, coat=0.0, noise=0.0, emit=0.0, alpha=1.0, flat=False):
    """Principled material.  noise>0 adds subtle roughness variation (painted steel look)."""
    if name in _MATS:
        return _MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    col = hexcol(hx)
    b.inputs["Base Color"].default_value = col
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if coat:
        b.inputs["Coat Weight"].default_value = coat
        b.inputs["Coat Roughness"].default_value = 0.15
    if emit:
        b.inputs["Emission Color"].default_value = col
        b.inputs["Emission Strength"].default_value = emit
    if alpha < 1.0:
        b.inputs["Alpha"].default_value = alpha
    if noise:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 18.0
        nz.inputs["Detail"].default_value = 6.0
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["To Min"].default_value = rough - noise
        mr.inputs["To Max"].default_value = rough + noise
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        nt.links.new(nz.outputs["Fac"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], b.inputs["Roughness"])
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.025
        nt.links.new(nz.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    _MATS[name] = m
    return m


# ---------------------------------------------------------------- objects
def _finish(name, bm, m, parent=None, bevel=0.0, smooth_angle=None, coll=None):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    (coll or bpy.context.scene.collection).objects.link(ob)
    if m is not None:
        me.materials.append(m)
    if smooth_angle is not None:
        me.shade_smooth()
        me.set_sharp_from_angle(angle=math.radians(smooth_angle))
    if bevel:
        md = ob.modifiers.new("bev", 'BEVEL')
        md.width = bevel
        md.segments = 2
        md.limit_method = 'ANGLE'
        md.angle_limit = math.radians(40)
        md.harden_normals = True
        if smooth_angle is None:
            me.shade_smooth()
            me.set_sharp_from_angle(angle=math.radians(40))
    if parent is not None:
        ob.parent = parent
    return ob


def box(name, mn, mx, m, bevel=0.003, parent=None, coll=None):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    sx, sy, sz = (mx[i] - mn[i] for i in range(3))
    cx, cy, cz = ((mx[i] + mn[i]) / 2 for i in range(3))
    bmesh.ops.transform(bm, matrix=Matrix.Translation((cx, cy, cz)) @ Matrix.Diagonal((sx, sy, sz, 1)), verts=bm.verts)
    return _finish(name, bm, m, parent, bevel=bevel if min(sx, sy, sz) > bevel * 2.5 else 0, coll=coll)


def cyl(name, p0, p1, r, m, verts=40, bevel=0.0, parent=None, r2=None, coll=None, cap=True):
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    L = d.length
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=cap, segments=verts, radius1=r, radius2=(r if r2 is None else r2), depth=L)
    rot = d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bmesh.ops.transform(bm, matrix=Matrix.Translation((p0 + p1) / 2) @ rot, verts=bm.verts)
    return _finish(name, bm, m, parent, bevel=bevel, smooth_angle=35, coll=coll)


def prism(name, pts, a0, a1, m, axis='X', bevel=0.003, parent=None, coll=None, smooth=None):
    """Extrude a 2-D polygon.  axis X: pts=(y,z); Y: (x,z); Z: (x,y)."""
    bm = bmesh.new()

    def P(u, v, w):
        if axis == 'X':
            return (w, u, v)
        if axis == 'Y':
            return (u, w, v)
        return (u, v, w)
    v0 = [bm.verts.new(P(u, v, a0)) for u, v in pts]
    v1 = [bm.verts.new(P(u, v, a1)) for u, v in pts]
    bm.faces.new(v0)
    bm.faces.new(v1)
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((v0[i], v0[j], v1[j], v1[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _finish(name, bm, m, parent, bevel=bevel, coll=coll, smooth_angle=smooth)


def loft(name, ring_a, ring_b, m, parent=None, bevel=0.0, coll=None, caps=True):
    """Skin two equal-length rings of 3-D points (e.g. square-to-square hopper)."""
    bm = bmesh.new()
    a = [bm.verts.new(p) for p in ring_a]
    b = [bm.verts.new(p) for p in ring_b]
    n = len(a)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((a[i], a[j], b[j], b[i]))
    if caps:
        bm.faces.new(a); bm.faces.new(b)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _finish(name, bm, m, parent, bevel=bevel, coll=coll)


def arc_shell(name, center_yz, r0, r1, a0, a1, x0, x1, m, segs=32, parent=None):
    """Thick cylindrical shell segment (axis X), angles in degrees measured from +Y toward +Z."""
    cy, cz = center_yz
    pts = []
    for i in range(segs + 1):
        t = math.radians(a0 + (a1 - a0) * i / segs)
        pts.append((cy + r1 * math.cos(t), cz + r1 * math.sin(t)))
    for i in range(segs, -1, -1):
        t = math.radians(a0 + (a1 - a0) * i / segs)
        pts.append((cy + r0 * math.cos(t), cz + r0 * math.sin(t)))
    return prism(name, pts, x0, x1, m, 'X', bevel=0, parent=parent, smooth=30)


def circle_pts(c, r, n=48, a0=0.0):
    return [(c[0] + r * math.cos(a0 + 2 * math.pi * i / n), c[1] + r * math.sin(a0 + 2 * math.pi * i / n)) for i in range(n)]


def hull(pts):
    pts = sorted(set(pts))
    if len(pts) <= 2:
        return pts

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def octagon(c, r):
    return [(c[0] + r * math.cos(math.radians(22.5 + 45 * i)), c[1] + r * math.sin(math.radians(22.5 + 45 * i))) for i in range(8)]


def pipe(name, pts, r, m, bend=None, parent=None, coll=None, res=12):
    """Round pipe through a polyline with filleted bends."""
    pts = [Vector(p) for p in pts]
    bend = bend if bend is not None else r * 2.2
    path = [pts[0]]
    for i in range(1, len(pts) - 1):
        a, b, c = pts[i - 1], pts[i], pts[i + 1]
        d1 = (b - a).normalized(); d2 = (c - b).normalized()
        ang = d1.angle(d2) if d1.dot(d2) < 0.9999 else 0
        if ang < 1e-3:
            path.append(b); continue
        t = bend * math.tan(ang / 2)
        t = min(t, (b - a).length * 0.49, (c - b).length * 0.49)
        p1 = b - d1 * t; p2 = b + d2 * t
        for k in range(res + 1):
            s = k / res
            q = (1 - s) ** 2 * p1 + 2 * (1 - s) * s * b + s ** 2 * p2   # quadratic approx of arc
            path.append(q)
    path.append(pts[-1])
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = r
    cu.bevel_resolution = 6
    cu.use_fill_caps = True
    sp = cu.splines.new('POLY')
    sp.points.add(len(path) - 1)
    for i, p in enumerate(path):
        sp.points[i].co = (p.x, p.y, p.z, 1)
    ob = bpy.data.objects.new(name, cu)
    (coll or bpy.context.scene.collection).objects.link(ob)
    cu.materials.append(m)
    if parent is not None:
        ob.parent = parent
    return ob


def text(name, s, loc, size, m, rot=(0, 0, 0), weight="Bold", align='CENTER', extrude=0.0005, parent=None, coll=None):
    cu = bpy.data.curves.new(name, 'FONT')
    cu.body = s
    cu.font = font(weight)
    cu.size = size
    cu.align_x = align
    cu.align_y = 'CENTER'
    cu.extrude = extrude
    ob = bpy.data.objects.new(name, cu)
    (coll or bpy.context.scene.collection).objects.link(ob)
    cu.materials.append(m)
    ob.location = loc
    ob.rotation_euler = rot
    if parent is not None:
        ob.parent = parent
    return ob


def empty(name, loc=(0, 0, 0), parent=None, coll=None):
    e = bpy.data.objects.new(name, None)
    (coll or bpy.context.scene.collection).objects.link(e)
    e.location = loc
    if parent is not None:
        e.parent = parent
    return e


def area_light(name, loc, target, size, power, color=(1, 1, 1), shape='RECTANGLE', size_y=None):
    ld = bpy.data.lights.new(name, 'AREA')
    ld.energy = power
    ld.shape = shape
    ld.size = size
    ld.size_y = size_y or size
    ld.color = color
    ob = bpy.data.objects.new(name, ld)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    d = Vector(target) - Vector(loc)
    ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return ob


def camera(name, loc, target, lens=50, ortho=None, shift=(0, 0)):
    cd = bpy.data.cameras.new(name)
    if ortho:
        cd.type = 'ORTHO'
        cd.ortho_scale = ortho
    else:
        cd.lens = lens
    cd.shift_x, cd.shift_y = shift
    cd.clip_start = 0.05
    cd.clip_end = 400
    ob = bpy.data.objects.new(name, cd)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    d = Vector(target) - Vector(loc)
    ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.camera = ob
    return ob


def aim(ob, loc, target):
    ob.location = loc
    d = Vector(target) - Vector(loc)
    ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()


def setup_render(w, h, samples=64, engine='CYCLES', look='AgX - Medium High Contrast', exposure=0.0):
    sc = bpy.context.scene
    sc.render.engine = engine
    sc.render.resolution_x = w
    sc.render.resolution_y = h
    sc.render.resolution_percentage = 100
    if engine == 'CYCLES':
        sc.cycles.device = 'CPU'
        sc.cycles.samples = samples
        sc.cycles.use_denoising = True
        sc.cycles.use_adaptive_sampling = True
        sc.cycles.adaptive_threshold = 0.02
        sc.cycles.max_bounces = 4
        sc.cycles.diffuse_bounces = 2
        sc.cycles.glossy_bounces = 2
        sc.cycles.transmission_bounces = 2
        sc.cycles.transparent_max_bounces = 4
        sc.cycles.caustics_reflective = False
        sc.cycles.caustics_refractive = False
        sc.cycles.blur_glossy = 1.0
        try:
            sc.cycles.denoiser = 'OPENIMAGEDENOISE'
        except Exception:
            pass
    sc.view_settings.view_transform = 'AgX'
    try:
        sc.view_settings.look = look
    except Exception:
        pass
    sc.view_settings.exposure = exposure
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGB'
    sc.render.film_transparent = False


def world(color='#d8dadc', strength=0.6, sky=False):
    w = bpy.data.worlds.new("World")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    if sky:
        st = nt.nodes.new("ShaderNodeTexSky")
        try:
            st.sky_type = 'NISHITA'
        except Exception:
            pass
        try:
            st.sun_disc = False
        except Exception:
            pass
        try:
            st.sun_elevation = math.radians(38)
            st.sun_rotation = math.radians(215)
        except Exception:
            pass
        nt.links.new(st.outputs["Color"], bg.inputs["Color"])
    else:
        bg.inputs["Color"].default_value = hexcol(color)
    bg.inputs["Strength"].default_value = strength
    return w
