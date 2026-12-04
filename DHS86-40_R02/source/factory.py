"""국제플라텍 300평 공장 배치 조감도 scene.
Building 22.0 m (X) x 45.0 m (Y) = 990 m² (≈ 299.5 평), eave 8.0 m.
Granulator placed at (9.0, 24.5) rotated 180° so its intake faces the raw-material zone (-Y).
"""
import sys, math, json, bpy, random
sys.path.insert(0, '/tmp/claude-0/-home-user--/660b7770-ac40-517c-8faa-2285644f0a82/scratchpad/work')
from lib import *
import machine

BW, BL, EAVE, RIDGE = 22.0, 45.0, 8.0, 9.1
MX, MY = 9.0, 24.5                          # granulator root
random.seed(7)
ANCH = {}                                   # callout anchors (world)


def F():
    return dict(
        floor=mat('Epoxy_Floor', '#9EA4A3', rough=0.22, noise=0.05),
        ground=mat('Asphalt', '#7C7F7E', rough=0.85, noise=0.08),
        concrete=mat('Concrete', '#B7B5AF', rough=0.8, noise=0.1),
        grass=mat('Grass', '#4F6B3A', rough=0.9, noise=0.1),
        steel=mat('Struct_Steel', '#7D8890', rough=0.4, metal=0.3),
        panel=mat('Sandwich_Panel', '#E4E6E4', rough=0.45),
        panel_cut=mat('Wall_Cut', '#B9452F', rough=0.6),
        glass=mat('Glass_Window', '#8FB3C7', rough=0.05, metal=0.4),
        shutter=mat('Shutter', '#A8AEB2', rough=0.35, metal=0.6),
        yellow=mat('Floor_Yellow', '#E8B800', rough=0.35),
        white=mat('Floor_White', '#F2F2EE', rough=0.4),
        green_line=mat('Floor_Green', '#2E8B57', rough=0.4),
        mcc=mat('Panel_RAL7035', '#CDD0CC', rough=0.35, coat=0.2),
        orange=mat('Hoist_Orange', '#E0761B', rough=0.35),
        bag=mat('Tonbag_PP', '#EDEBE3', rough=0.75, noise=0.1),
        wood=mat('Pallet_Wood', '#B08A5A', rough=0.7, noise=0.1),
        fork_y=mat('Forklift_Yellow', '#F0B400', rough=0.35, coat=0.3),
        tyre=mat('Tyre', '#1A1A1A', rough=0.8),
        navy=mat('Workwear', '#24344F', rough=0.8),
        vest=mat('Vest', '#C8F000', rough=0.6),
        skin=mat('Skin', '#C99A78', rough=0.6),
        helmet=mat('Helmet', '#F4F4F4', rough=0.3),
        redx=mat('Extinguisher', '#C8102E', rough=0.3),
        office=mat('Office_Panel', '#F0F0EC', rough=0.5),
        lamp=mat('Lamp', '#FFFFFF', emit=6.0),
    )


def bale_material():
    m = bpy.data.materials.new('Bale_Mixed')
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = 0.55
    tc = nt.nodes.new('ShaderNodeTexCoord')
    nz = nt.nodes.new('ShaderNodeTexVoronoi')
    nz.inputs['Scale'].default_value = 6.0
    cr = nt.nodes.new('ShaderNodeValToRGB')
    el = cr.color_ramp.elements
    cols = ['#E9EAE6', '#2B5FA8', '#DCDDD6', '#F2F2EE', '#3C8B4A', '#CFD3D2', '#E8E6DF', '#C43B2E', '#EEEFEA', '#1D3E73', '#D9D6C8', '#F0C419', '#E4E6E2']
    el[0].color = hexcol(cols[0]); el[1].position = 1.0; el[1].color = hexcol(cols[-1])
    for i, c in enumerate(cols[1:-1]):
        e = el.new((i + 1) / (len(cols) - 1)); e.color = hexcol(c)
    cr.color_ramp.interpolation = 'CONSTANT'
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    nt.links.new(nz.outputs['Color'], cr.inputs['Fac'])
    nt.links.new(cr.outputs['Color'], b.inputs['Base Color'])
    bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.5
    nt.links.new(nz.outputs['Distance'], bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    return m


def hbeam(n, p0, p1, h, b, m, tw=0.012, tf=0.018):
    """I/H section between two points; web vertical (h along local Z)."""
    from mathutils import Vector, Matrix
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    L = d.length
    obs = []
    for (mn, mx) in (((-b / 2, 0, h / 2 - tf), (b / 2, L, h / 2)), ((-b / 2, 0, -h / 2), (b / 2, L, -h / 2 + tf)), ((-tw / 2, 0, -h / 2), (tw / 2, L, h / 2))):
        obs.append(box(n, mn, mx, m, bevel=0))
    e = empty(n + '_e', p0)
    q = d.to_track_quat('Y', 'Z')
    e.rotation_euler = q.to_euler()
    for o in obs:
        o.parent = e
    return e


def column(x, y, m, rot=0):
    e = hbeam('col', (x, y, 0), (x, y, EAVE + 0.2), 0.40, 0.20, m)
    # rotate so flanges face along X walls
    box('base_pl', (x - 0.3, y - 0.3, 0), (x + 0.3, y + 0.3, 0.03), m, bevel=0)
    return e


def building(Fm):
    # ground + slab
    box('ground', (-60, -60, -0.25), (90, 110, -0.2), Fm['ground'], bevel=0)
    box('apron', (-3, -3, -0.2), (BW + 9, BL + 3, -0.05), Fm['concrete'], bevel=0)
    box('slab', (0, 0, -0.05), (BW, BL, 0.0), Fm['floor'], bevel=0)
    # grass strips outside
    box('grass1', (-14, -10, -0.2), (-4, BL + 8, -0.17), Fm['grass'], bevel=0)
    # columns + rafters
    ys = [0.2 + i * 7.5 for i in range(7)]
    ys[-1] = BL - 0.2
    for y in ys:
        for x in (0.2, BW - 0.2):
            column(x, y, Fm['steel'])
        hbeam('rafter', (0.2, y, EAVE), (BW / 2, y, RIDGE), 0.45, 0.2, Fm['steel'])
        hbeam('rafter', (BW - 0.2, y, EAVE), (BW / 2, y, RIDGE), 0.45, 0.2, Fm['steel'])
    # eave beams + ridge
    for x in (0.2, BW - 0.2):
        hbeam('eave', (x, 0.2, EAVE + 0.1), (x, BL - 0.2, EAVE + 0.1), 0.25, 0.15, Fm['steel'])
    hbeam('ridge', (BW / 2, 0.2, RIDGE + 0.1), (BW / 2, BL - 0.2, RIDGE + 0.1), 0.25, 0.15, Fm['steel'])
    # purlins on far two bays only (suggest roof without hiding layout)
    for k in range(1, 7):
        f = k / 7
        z = EAVE + (RIDGE - EAVE) * f + 0.28
        for x in (0.2 + (BW / 2 - 0.2) * f, BW - 0.2 - (BW / 2 - 0.2) * f):
            box('purlin', (x - 0.04, 30.0, z), (x + 0.04, BL - 0.2, z + 0.15), Fm['steel'], bevel=0)
    # roof sheeting on last bay (cut edge visible)
    for side in (0, 1):
        x0, x1 = (0.0, BW / 2) if side == 0 else (BW / 2, BW)
        za, zb = (EAVE + 0.45, RIDGE + 0.45) if side == 0 else (RIDGE + 0.45, EAVE + 0.45)
        loft('roof', [(x0, 37.5, za), (x1, 37.5, zb), (x1, BL, zb), (x0, BL, za)],
             [(x0, 37.5, za + 0.08), (x1, 37.5, zb + 0.08), (x1, BL, zb + 0.08), (x0, BL, za + 0.08)], Fm['panel'])
    # far long wall x = BW with two shutters and window band
    T = 0.12
    shutters = [(3.5, 8.5), (33.0, 38.0)]
    yprev = 0.0
    for (a, b) in shutters + [(BL, BL)]:
        if a > yprev:
            box('wall_e', (BW - T, yprev, 0), (BW, a, EAVE), Fm['panel'], bevel=0)
        if a < BL:
            box('wall_e_head', (BW - T, a, 5.0), (BW, b, EAVE), Fm['panel'], bevel=0)
            box('shutter_box', (BW - T - 0.45, a - 0.1, 5.0), (BW - T, b + 0.1, 5.5), Fm['shutter'], bevel=0.01)
            box('shutter_curtain', (BW - T - 0.05, a, 3.6), (BW - T, b, 5.0), Fm['shutter'], bevel=0)
            for zz in [3.62 + 0.09 * i for i in range(15)]:
                box('slat', (BW - T - 0.06, a, zz), (BW - T - 0.05, b, zz + 0.012), Fm['steel'], bevel=0)
            for yy in (a - 0.12, b):
                box('rail', (BW - T - 0.12, yy, 0), (BW - T, yy + 0.12, 5.0), Fm['shutter'], bevel=0)
            box('bollard_line', (BW - 1.0, a, 0.0), (BW - 0.9, b, 0.003), Fm['yellow'], bevel=0)
        yprev = b
    # window band on far walls
    for y0 in range(2, 44, 6):
        if any(a - 0.5 < y0 + 4 and y0 < b + 0.5 for a, b in shutters):
            continue
        box('win_e', (BW - T - 0.01, y0, 5.6), (BW + 0.01, y0 + 4.0, 6.8), Fm['glass'], bevel=0)
    # far short wall y = BL
    box('wall_n', (0, BL - T, 0), (BW, BL, EAVE), Fm['panel'], bevel=0)
    loft('gable_n', [(0, BL - T, EAVE), (BW / 2, BL - T, RIDGE), (BW, BL - T, EAVE)], [(0, BL, EAVE), (BW / 2, BL, RIDGE), (BW, BL, EAVE)], Fm['panel'])
    for x0 in (2.0, 7.0, 12.0, 17.0):
        box('win_n', (x0, BL - T - 0.01, 5.6), (x0 + 3.0, BL + 0.01, 6.8), Fm['glass'], bevel=0)
    # near walls cut at 1.2 m (cut face highlighted)
    HC = 1.2
    box('wall_w', (0, 0, 0), (T, BL, HC), Fm['panel'], bevel=0)
    box('wall_w_cut', (-0.002, 0, HC), (T + 0.002, BL, HC + 0.01), Fm['panel_cut'], bevel=0)
    box('wall_s_a', (0, 0, 0), (13.0, T, HC), Fm['panel'], bevel=0)
    box('wall_s_cut_a', (0, -0.002, HC), (13.0, T + 0.002, HC + 0.01), Fm['panel_cut'], bevel=0)
    box('wall_s_b', (18.0, 0, 0), (BW, T, HC), Fm['panel'], bevel=0)
    box('wall_s_cut_b', (18.0, -0.002, HC), (BW, T + 0.002, HC + 0.01), Fm['panel_cut'], bevel=0)
    box('door_frame', (13.0, -0.02, 0), (13.15, T + 0.02, HC), Fm['shutter'], bevel=0)
    box('door_frame', (17.85, -0.02, 0), (18.0, T + 0.02, HC), Fm['shutter'], bevel=0)
    ANCH['shutter'] = (BW - 0.2, 6.0, 4.0)
    ANCH['door_s'] = (15.5, 0.0, 0.8)


def lines(Fm):
    Y = Fm['yellow']; W = Fm['white']

    def rect(x0, y0, x1, y1, m, w=0.10, z=0.002):
        box('ln', (x0, y0, 0), (x1, y0 + w, z), m, bevel=0)
        box('ln', (x0, y1 - w, 0), (x1, y1, z), m, bevel=0)
        box('ln', (x0, y0, 0), (x0 + w, y1, z), m, bevel=0)
        box('ln', (x1 - w, y0, 0), (x1, y1, z), m, bevel=0)

    def hatch(x0, y0, x1, y1, m, step=0.35, w=0.08):
        # diagonal strips clipped to rectangle (approx: segments)
        L = (x1 - x0) + (y1 - y0)
        k = 0
        t = 0.0
        while t < L:
            # line x - y = c  -> endpoints within rect
            c = x0 - y1 + t
            pts = []
            for (xa, ya) in ((x0, x0 - c), (x1, x1 - c), (y0 + c, y0), (y1 + c, y1)):
                if x0 - 1e-6 <= xa <= x1 + 1e-6 and y0 - 1e-6 <= ya <= y1 + 1e-6:
                    pts.append((xa, ya))
            if len(pts) >= 2:
                (xa, ya), (xb, yb) = pts[0], pts[-1]
                from mathutils import Vector
                d = Vector((xb - xa, yb - ya, 0))
                if d.length > 0.05:
                    o = box('hatch', (0, -w / 2, 0), (d.length, w / 2, 0.0015), m, bevel=0)
                    o.location = (xa, ya, 0)
                    o.rotation_euler = (0, 0, math.atan2(d.y, d.x))
            t += step
    # forklift main aisle along shutters (x 16.5..20.5)
    for x in (16.3, 20.6):
        box('aisle', (x, 0.5, 0), (x + 0.12, BL - 4.6, 0.002), Y, bevel=0)
    # dashed centre line
    y = 1.0
    while y < BL - 5:
        box('dash', (18.42, y, 0), (18.52, y + 1.0, 0.002), W, bevel=0)
        y += 2.0
    # raw material bay
    rect(1.0, 1.0, 15.5, 13.6, Y)
    # feed / granulator zone (maintenance clearance hatched)
    rect(1.0, 14.4, 15.5, 30.6, Y)
    hatch(MX - 1.85, MY - 1.85, MX + 1.85, MY + 1.75, Y)
    # product zone
    rect(1.0, 31.4, 15.5, 40.4, Y)
    # pedestrian walkway (green) along west wall
    for x in (0.35, 0.95):
        box('walk', (x, 1.0, 0), (x + 0.08, 40.4, 0.002), Fm['green_line'], bevel=0)
    # floor lettering
    rz = (0, 0, 0)
    text('fl1', '원료 적치장  RAW MATERIAL', (8.25, 1.7, 0.003), 0.55, W, rot=rz, weight='Bold')
    text('fl2', '분쇄 구역  GRANULATING', (12.6, 15.1, 0.003), 0.45, W, rot=rz, weight='Bold')
    text('fl3', '제품 적치장  PRODUCT', (8.25, 39.6, 0.003), 0.55, W, rot=rz, weight='Bold')
    text('fl4', '지게차 통로  FORKLIFT', (18.47, 22.0, 0.003), 0.42, W, rot=(0, 0, math.radians(90)), weight='Bold')
    for y in (6.0, 28.0):
        text('arrow', '▲', (18.47, y, 0.003), 0.8, W, rot=(0, 0, 0), weight='Bold')


def bales(Fm):
    bm = bale_material()
    strap = mat('Strap', '#2C2C2C', rough=0.4, metal=0.6)
    idx = 0
    for r in range(4):
        for c in range(8):
            x0 = 2.0 + c * 1.55
            y0 = 2.6 + r * 2.65
            if r == 3 and c > 5:
                continue
            nz = 2 if (r + c) % 3 else 1
            for k in range(nz):
                jit = random.uniform(-0.06, 0.06)
                ob = box('bale', (x0 + jit, y0, k * 0.82), (x0 + 1.2 + jit, y0 + 1.1, k * 0.82 + 0.8), bm, bevel=0.03)
                ob.modifiers['bev'].segments = 3
                for s in (0.25, 0.55, 0.85):
                    box('strap', (x0 + jit + 1.2 * s - 0.01, y0 - 0.006, k * 0.82 - 0.004), (x0 + jit + 1.2 * s + 0.01, y0 + 1.106, k * 0.82 + 0.804), strap, bevel=0)
                idx += 1
    ANCH['bales'] = (7.5, 7.5, 1.7)


def conveyor(Fm, M):
    """Inclined cleated belt conveyor feeding the granulator intake (-Y side of machine)."""
    from mathutils import Vector
    y0, z0 = 15.2, 0.75        # tail pulley
    y1, z1 = MY - 0.62, 2.58   # head pulley, discharging over intake lip (2,190 ~ 2,850)
    W = 0.50
    ang = math.atan2(z1 - z0, y1 - y0)
    L = math.hypot(y1 - y0, z1 - z0)
    e = empty('conv', (MX, y0, z0))
    e.rotation_euler = (ang, 0, 0)

    def CB(n, mn, mx, m, bev=0.003):
        o = box(n, mn, mx, m, bevel=bev); o.parent = e; return o
    CB('belt', (-W + 0.02, 0, -0.03), (W - 0.02, L, 0.0), M['rubber'], 0.01)
    for sx in (-1, 1):
        CB('side_ch', (sx * W - 0.03 if sx > 0 else -W - 0.03, -0.15, -0.22), (sx * W + 0.03 if sx > 0 else -W + 0.03, L + 0.15, 0.02), M['green'])
        CB('skirt', (sx * (W - 0.02) - 0.006, 0, 0.0), (sx * (W - 0.02) + 0.006, L, 0.35), M['ivory'], 0.002)
    i = 0.2
    while i < L - 0.1:
        CB('cleat', (-W + 0.05, i, 0.0), (W - 0.05, i + 0.012, 0.06), M['rubber'], 0)
        i += 0.45
    cyl('tail_pulley', (-W, 0, 0), (W, 0, 0), 0.15, M['dark'], parent=e)
    cyl('head_pulley', (-W, L, -0.02), (W, L, -0.02), 0.16, M['dark'], parent=e)
    # feed hopper at tail
    loft('tail_hopper', [(-0.9, -0.4, 0.9), (0.9, -0.4, 0.9), (0.9, 1.6, 0.9), (-0.9, 1.6, 0.9)],
         [(-W + 0.02, -0.1, 0.25), (W - 0.02, -0.1, 0.25), (W - 0.02, 1.3, 0.25), (-W + 0.02, 1.3, 0.25)], M['ivory'], bevel=0.003).parent = e
    # drive (head)
    cyl('conv_gearmotor', (W + 0.03, L, -0.02), (W + 0.45, L, -0.02), 0.11, M['motor'], parent=e)
    box('conv_gearbox', (W + 0.03, L - 0.15, -0.18), (W + 0.25, L + 0.15, 0.12), M['motor'], bevel=0.01).parent = e
    # legs (vertical, in world)
    for t in (0.15, 0.45, 0.75, 0.97):
        yy = y0 + (y1 - y0) * t
        zz = z0 + (z1 - z0) * t - 0.25
        for sx in (-1, 1):
            box('conv_leg', (MX + sx * W - 0.04, yy - 0.04, 0), (MX + sx * W + 0.04, yy + 0.04, zz), M['green'], bevel=0.003)
        box('conv_tie', (MX - W, yy - 0.03, 0.3), (MX + W, yy + 0.03, 0.36), M['green'], bevel=0.003)
    # bale on belt
    bm = bpy.data.materials.get('Bale_Mixed')
    for t in (0.35, 0.68):
        o = box('bale_on_belt', (-0.42, L * t, 0.06), (0.42, L * t + 0.8, 0.66), bm, bevel=0.025); o.parent = e
    # operator push-button station
    box('pb_post', (MX - 1.6, 17.0, 0), (MX - 1.52, 17.08, 1.1), M['steel'], bevel=0)
    box('pb_box', (MX - 1.68, 16.94, 1.1), (MX - 1.44, 17.14, 1.4), Fm['mcc'], bevel=0.01)
    cyl('estop', (MX - 1.56, 16.94, 1.32), (MX - 1.56, 16.90, 1.32), 0.03, M['red'])
    ANCH['conveyor'] = (MX, 19.0, 1.9)


def cyclone_and_collector(Fm, M, out, duct):
    # world coordinates of blower outlet / hopper dust duct (machine rotated 180°)
    ox, oy, oz = MX - out[0], MY - out[1], out[2]
    dx, dy, dz = MX - duct[0], MY - duct[1], duct[2]
    CX, CY = 13.6, 28.2
    # cyclone body
    cyl('cyc_body', (CX, CY, 4.3), (CX, CY, 5.7), 0.55, M['ivory'], verts=64)
    cyl('cyc_cone', (CX, CY, 2.75), (CX, CY, 4.3), 0.10, M['ivory'], verts=64, r2=0.55)
    cyl('cyc_top', (CX, CY, 5.7), (CX, CY, 5.76), 0.60, M['ivory'], verts=64)
    cyl('cyc_vortex', (CX, CY, 5.76), (CX, CY, 6.3), 0.16, M['galv'], verts=40)
    box('cyc_inlet', (CX - 0.75, CY - 0.55, 5.05), (CX - 0.05, CY - 0.35, 5.6), M['ivory'], bevel=0.004)
    cyl('rotary_valve', (CX, CY, 2.45), (CX, CY, 2.75), 0.16, M['motor'], verts=40)
    box('rv_motor', (CX + 0.16, CY - 0.1, 2.48), (CX + 0.45, CY + 0.1, 2.68), M['motor'], bevel=0.01)
    cyl('rv_spout', (CX, CY, 2.2), (CX, CY, 2.45), 0.10, M['galv'], verts=40)
    # support structure + platform ring
    for sx in (-1, 1):
        for sy in (-1, 1):
            box('cyc_leg', (CX + sx * 0.75 - 0.05, CY + sy * 0.75 - 0.05, 0), (CX + sx * 0.75 + 0.05, CY + sy * 0.75 + 0.05, 4.4), M['green'], bevel=0.003)
    for z in (2.0, 4.3):
        for sy in (-1, 1):
            box('cyc_beam', (CX - 0.8, CY + sy * 0.75 - 0.04, z), (CX + 0.8, CY + sy * 0.75 + 0.04, z + 0.08), M['green'], bevel=0.003)
            box('cyc_beam', (CX + sy * 0.75 - 0.04, CY - 0.8, z), (CX + sy * 0.75 + 0.04, CY + 0.8, z + 0.08), M['green'], bevel=0.003)
    # ton-bag under valve
    tonbag(CX, CY, 0.0, Fm, hang=True)
    # pipes: blower -> cyclone inlet ; cyclone vortex -> collector ; hopper dust duct -> collector
    pipe('conv_pipe', [(ox, oy, oz), (ox, oy, 6.2), (ox, CY - 0.45, 6.2), (CX - 1.6, CY - 0.45, 6.2), (CX - 1.6, CY - 0.45, 5.33), (CX - 0.75, CY - 0.45, 5.33)], 0.075, M['galv'], bend=0.35)
    KX, KY = 2.6, 29.0
    pipe('cyc_exhaust', [(CX, CY, 6.3), (CX, CY, 6.9), (KX + 0.4, CY, 6.9), (KX + 0.4, KY, 6.9), (KX + 0.4, KY, 5.4)], 0.10, M['galv'], bend=0.4)
    pipe('dust_duct', [(dx, dy, dz), (dx, dy, 3.6), (dx, dy, 6.5), (KX - 0.3, dy, 6.5), (KX - 0.3, KY, 6.5), (KX - 0.3, KY, 5.4)], 0.075, M['galv'], bend=0.3)
    # bag-filter dust collector
    box('dc_body', (KX - 0.8, KY - 0.8, 2.2), (KX + 0.8, KY + 0.8, 5.2), M['ivory'], bevel=0.01)
    box('dc_top', (KX - 0.85, KY - 0.85, 5.2), (KX + 0.85, KY + 0.85, 5.4), M['ivory'], bevel=0.01)
    loft('dc_hopper', [(KX - 0.8, KY - 0.8, 2.2), (KX + 0.8, KY - 0.8, 2.2), (KX + 0.8, KY + 0.8, 2.2), (KX - 0.8, KY + 0.8, 2.2)],
         [(KX - 0.15, KY - 0.15, 1.1), (KX + 0.15, KY - 0.15, 1.1), (KX + 0.15, KY + 0.15, 1.1), (KX - 0.15, KY + 0.15, 1.1)], M['ivory'], bevel=0.004)
    cyl('dc_valve', (KX, KY, 0.8), (KX, KY, 1.1), 0.12, M['motor'])
    box('dc_drum', (KX - 0.3, KY - 0.3, 0), (KX + 0.3, KY + 0.3, 0.7), M['dark'], bevel=0.02)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box('dc_leg', (KX + sx * 0.75 - 0.05, KY + sy * 0.75 - 0.05, 0), (KX + sx * 0.75 + 0.05, KY + sy * 0.75 + 0.05, 2.25), M['green'], bevel=0.003)
    for z in (3.0, 3.9, 4.8):
        box('dc_door', (KX + 0.8, KY - 0.5, z - 0.35), (KX + 0.83, KY + 0.5, z + 0.35), M['ivory'], bevel=0.006)
        box('dc_handle', (KX + 0.83, KY + 0.3, z - 0.05), (KX + 0.86, KY + 0.36, z + 0.05), M['dark'], bevel=0)
    # exhaust fan on top
    cyl('dc_fan', (KX, KY, 5.4), (KX, KY, 5.75), 0.35, M['green'])
    cyl('dc_fan_motor', (KX, KY, 5.75), (KX, KY, 6.2), 0.15, M['motor'])
    # ladder
    for sx in (-1, 1):
        box('ladder_rail', (KX - 0.82 - 0.06, KY + sx * 0.22 - 0.02, 0), (KX - 0.82 - 0.02, KY + sx * 0.22 + 0.02, 5.4), M['steel'], bevel=0)
    for z in [0.3 * i for i in range(1, 18)]:
        box('ladder_rung', (KX - 0.88, KY - 0.22, z), (KX - 0.84, KY + 0.22, z + 0.025), M['steel'], bevel=0)
    ANCH['cyclone'] = (CX, CY, 5.0)
    ANCH['collector'] = (KX, KY, 4.0)
    ANCH['blower'] = (ox, oy, 0.8)


def tonbag(x, y, z, Fm, hang=False, h=1.05):
    box('pallet', (x - 0.55, y - 0.55, z), (x + 0.55, y + 0.55, z + 0.14), Fm['wood'], bevel=0.004)
    ob = box('bag', (x - 0.47, y - 0.47, z + 0.14), (x + 0.47, y + 0.47, z + 0.14 + h), Fm['bag'], bevel=0.09)
    ob.modifiers['bev'].segments = 4
    for sx in (-1, 1):
        for sy in (-1, 1):
            cyl('loop', (x + sx * 0.40, y + sy * 0.40, z + 0.14 + h - 0.05), (x + sx * 0.40, y + sy * 0.40, z + 0.14 + h + (0.95 if hang else 0.12)), 0.018, Fm['bag'], verts=8)
    if hang:
        for sx in (-1, 1):
            for sy in (-1, 1):
                box('bag_frame', (x + sx * 0.62 - 0.04, y + sy * 0.62 - 0.04, 0), (x + sx * 0.62 + 0.04, y + sy * 0.62 + 0.04, 2.15), Fm['steel'], bevel=0)
        for sy in (-1, 1):
            box('bag_frame_t', (x - 0.66, y + sy * 0.62 - 0.03, 2.1), (x + 0.66, y + sy * 0.62 + 0.03, 2.16), Fm['steel'], bevel=0)


def products(Fm):
    for r in range(3):
        for c in range(7):
            if r == 0 and c in (5, 6):
                continue
            tonbag(5.2 + c * 1.35, 32.6 + r * 1.35 + (0.0 if r < 2 else 0.6), 0, Fm, h=random.choice([0.95, 1.05, 1.1]))
    ANCH['product'] = (9.0, 34.5, 1.4)


def mcc(Fm, M):
    x, y = 3.2, 22.0
    box('mcc', (x, y, 0.1), (x + 0.6, y + 2.4, 2.2), Fm['mcc'], bevel=0.01)
    box('mcc_base', (x, y, 0), (x + 0.6, y + 2.4, 0.1), M['dark'], bevel=0)
    for k in range(3):
        y0 = y + 0.02 + k * 0.8
        box('mcc_door', (x + 0.6, y0, 0.15), (x + 0.615, y0 + 0.76, 2.15), Fm['mcc'], bevel=0.004)
        box('mcc_handle', (x + 0.615, y0 + 0.66, 1.0), (x + 0.64, y0 + 0.7, 1.25), M['dark'], bevel=0)
        for j, cm in enumerate((M['red'], Fm['green_line'], M['yellow'])):
            cyl('pilot', (x + 0.615, y0 + 0.2 + j * 0.12, 1.75), (x + 0.64, y0 + 0.2 + j * 0.12, 1.75), 0.022, cm, verts=16)
        box('meter', (x + 0.615, y0 + 0.18, 1.45), (x + 0.62, y0 + 0.4, 1.62), mat('Meter', '#1d2a33', rough=0.1), bevel=0)
    # cable tray to machine
    pipe('cable_tray', [(x + 0.3, y + 1.2, 2.2), (x + 0.3, y + 1.2, 3.4), (MX - 0.2, y + 1.2, 3.4), (MX - 0.2, MY - 0.43, 3.4), (MX - 0.2, MY - 0.43, 1.4)], 0.035, M['galv'], bend=0.2)
    ANCH['mcc'] = (x + 0.3, y + 1.2, 2.0)


def hoist(Fm, M):
    # monorail along Y over the rotor, hung from rafters at 22.7 and 30.2
    z = 6.3
    hbeam('monorail', (MX, 21.0, z), (MX, 31.2, z), 0.30, 0.15, Fm['steel'])
    for y in (22.7, 30.2):
        zr = EAVE + (RIDGE - EAVE) * (MX - 0.2) / (BW / 2 - 0.2) - 0.22
        box('hanger', (MX - 0.02, y - 0.02, z + 0.15), (MX + 0.02, y + 0.02, zr), M['steel'], bevel=0)
    yr = MY + 0.40
    box('trolley', (MX - 0.18, yr - 0.2, z - 0.32), (MX + 0.18, yr + 0.2, z - 0.15), Fm['orange'], bevel=0.01)
    box('hoist_body', (MX - 0.17, yr - 0.15, z - 0.75), (MX + 0.17, yr + 0.15, z - 0.32), Fm['orange'], bevel=0.02)
    cyl('chain', (MX, yr, z - 0.75), (MX, yr, 3.6), 0.012, M['dark'], verts=8)
    cyl('hook', (MX, yr, 3.6), (MX, yr, 3.45), 0.045, M['yellow'], verts=16)
    text('swl', 'SWL 2t', (MX, yr - 0.205, z - 0.24), 0.08, Fm['white'], rot=(math.radians(90), 0, 0), weight='Bold')
    ANCH['hoist'] = (MX, yr, z - 0.5)


def office(Fm, M):
    x0, y0, x1, y1, h = 0.3, 41.3, 9.0, BL - 0.15, 3.0
    T = 0.1
    box('off_w1', (x0, y0, 0), (x1, y0 + T, 0.9), Fm['office'], bevel=0)
    box('off_w1t', (x0, y0, 2.2), (x1, y0 + T, h), Fm['office'], bevel=0)
    for k in range(6):
        xa = x0 + 0.2 + k * 1.4
        if k == 4:
            box('door', (xa, y0 - 0.01, 0), (xa + 1.0, y0 + T + 0.01, 2.2), mat('Door', '#6E7B85', rough=0.4), bevel=0.003)
            continue
        box('win', (xa, y0 + 0.03, 0.9), (xa + 1.2, y0 + 0.07, 2.2), Fm['glass'], bevel=0)
        box('mull', (xa + 1.2, y0, 0.9), (xa + 1.4, y0 + T, 2.2), Fm['office'], bevel=0)
    box('off_w2', (x1 - T, y0, 0), (x1, y1, h), Fm['office'], bevel=0)
    box('off_roof', (x0, y0, h), (x1, y1, h + 0.12), Fm['office'], bevel=0.01)
    box('off_rail', (x0, y0, h + 0.12), (x1, y0 + 0.05, h + 1.1), M['steel'], bevel=0)
    ANCH['office'] = ((x0 + x1) / 2, (y0 + y1) / 2, h)


def forklift(Fm, M, x, y, rot):
    e = empty('forklift', (x, y, 0))
    e.rotation_euler = (0, 0, rot)

    def FB(n, mn, mx, m, bev=0.02):
        o = box(n, mn, mx, m, bevel=bev); o.parent = e; return o

    def FC(n, p0, p1, r, m, **k):
        o = cyl(n, p0, p1, r, m, **k); o.parent = e; return o
    FB('fl_body', (-0.55, -0.9, 0.25), (0.55, 0.95, 1.05), Fm['fork_y'], 0.06)
    FB('fl_cw', (-0.56, 0.75, 0.25), (0.56, 1.25, 1.15), M['dark'], 0.08)
    FB('fl_seat', (-0.25, 0.1, 1.05), (0.25, 0.55, 1.25), M['rubber'], 0.04)
    FB('fl_seatb', (-0.25, 0.45, 1.05), (0.25, 0.55, 1.65), M['rubber'], 0.04)
    for sx in (-1, 1):
        FB('fl_post', (sx * 0.5 - 0.04, -0.55, 1.05), (sx * 0.5 + 0.04, -0.47, 2.15), M['dark'], 0.01)
        FB('fl_post', (sx * 0.5 - 0.04, 0.7, 1.05), (sx * 0.5 + 0.04, 0.78, 2.15), M['dark'], 0.01)
        FB('fl_roof', (sx * 0.5 - 0.04, -0.55, 2.12), (sx * 0.5 + 0.04, 0.78, 2.2), M['dark'], 0.01)
        FB('mast', (sx * 0.38 - 0.05, -1.05, 0.1), (sx * 0.38 + 0.05, -0.95, 2.3), M['dark'], 0.01)
        FB('fork', (sx * 0.3 - 0.06, -2.2, 0.32), (sx * 0.3 + 0.06, -1.05, 0.37), M['dark'], 0.005)
        FC('wheel_f', (sx * 0.62, -0.6, 0.32), (sx * 0.42, -0.6, 0.32), 0.32, Fm['tyre'])
        FC('wheel_r', (sx * 0.6, 0.75, 0.26), (sx * 0.42, 0.75, 0.26), 0.26, Fm['tyre'])
    for k in range(6):
        FB('roof_bar', (-0.5, -0.5 + k * 0.22, 2.15), (0.5, -0.46 + k * 0.22, 2.19), M['dark'], 0.005)
    FB('carriage', (-0.5, -1.1, 0.3), (0.5, -1.05, 1.1), M['dark'], 0.01)
    FB('steer', (-0.03, -0.35, 1.05), (0.03, -0.29, 1.5), M['dark'], 0.005)
    o = box('fl_bale', (-0.6, -2.15, 0.38), (0.6, -1.12, 1.18), bpy.data.materials['Bale_Mixed'], bevel=0.03); o.parent = e
    FC('beacon', (0, 0.7, 2.2), (0, 0.7, 2.3), 0.05, mat('Beacon', '#FF8A00', emit=3.0))
    person(Fm, 0, 0.3, 0.9, 0, parent=e, sit=True)
    ANCH['forklift'] = (x, y, 2.3)


def person(Fm, x, y, z, rot, parent=None, sit=False):
    e = empty('person', (x, y, z), parent=parent)
    e.rotation_euler = (0, 0, rot)
    h = 0.55 if sit else 0.0
    if not sit:
        for sx in (-1, 1):
            o = cyl('leg', (sx * 0.09, 0, 0), (sx * 0.09, 0, 0.85), 0.065, Fm['navy'], verts=16); o.parent = e
    o = cyl('torso', (0, 0, 0.85 - h + 0.1 if sit else 0.85), (0, 0, 1.45 - h + 0.25 if sit else 1.45), 0.17, Fm['vest'], verts=20, r2=0.19); o.parent = e
    zt = (1.45 - h + 0.25) if sit else 1.45
    o = cyl('head', (0, 0, zt + 0.04), (0, 0, zt + 0.26), 0.095, Fm['skin'], verts=20); o.parent = e
    o = cyl('helmet', (0, 0, zt + 0.2), (0, 0, zt + 0.32), 0.125, Fm['helmet'], verts=24, r2=0.08); o.parent = e
    for sx in (-1, 1):
        o = cyl('arm', (sx * 0.22, 0, zt - 0.02), (sx * 0.24, -0.08, zt - 0.6), 0.05, Fm['navy'], verts=12); o.parent = e
    return e


def extinguishers(Fm, M):
    for (x, y) in ((0.55, 15.2), (0.55, 30.2), (BW - 0.55, 22.6), (BW - 0.55, 40.0)):
        cyl('ext', (x, y, 0), (x, y, 0.6), 0.09, Fm['redx'], verts=20)
        cyl('ext_top', (x, y, 0.6), (x, y, 0.7), 0.03, M['dark'], verts=12)


def lights_and_sky(Fm):
    world(sky=True, strength=0.18)
    sd = bpy.data.lights.new('sun', 'SUN')
    sd.energy = 4.2
    sd.angle = math.radians(2.0)
    sd.color = (1.0, 0.96, 0.9)
    so = bpy.data.objects.new('sun', sd)
    bpy.context.scene.collection.objects.link(so)
    so.rotation_euler = (math.radians(42), math.radians(8), math.radians(-35))
    # high-bay lamps (visible fixtures) under rafters
    for y in (3.75, 11.25, 18.75, 26.25, 33.75, 41.25):
        for x in (5.5, 16.5):
            zr = EAVE + (RIDGE - EAVE) * (min(x, BW - x) - 0.2) / (BW / 2 - 0.2) - 0.6
            cyl('lamp_can', (x, y, zr), (x, y, zr + 0.25), 0.25, Fm['steel'], verts=24, r2=0.12)
            cyl('lamp', (x, y, zr - 0.01), (x, y, zr), 0.23, Fm['lamp'], verts=24)


def build_all(machine_open=0.0, people=True):
    reset()
    Fm = F()
    M = machine.materials()
    building(Fm)
    lines(Fm)
    bales(Fm)
    info = machine.build(root_loc=(MX, MY, 0), root_rot=math.pi, blower_outlet_len=0.25, M=M)
    if machine_open:
        info['hopper'].rotation_euler.x = math.radians(machine_open)
    ANCH['granulator'] = (MX, MY, 2.9)
    conveyor(Fm, M)
    cyclone_and_collector(Fm, M, info['outlet'], info['duct'])
    products(Fm)
    mcc(Fm, M)
    hoist(Fm, M)
    office(Fm, M)
    forklift(Fm, M, 18.4, 9.5, math.radians(180))
    extinguishers(Fm, M)
    if people:
        person(Fm, 4.2, 23.0, 0, math.radians(-90))
        person(Fm, MX - 1.2, 16.6, 0, math.radians(200))
        person(Fm, 7.0, 35.6, 0, math.radians(30))
    lights_and_sky(Fm)
    ANCH['aisle'] = (18.47, 26.0, 0.0)
    return info


def project(cam, pts):
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene
    out = {}
    W, H = sc.render.resolution_x, sc.render.resolution_y
    from mathutils import Vector
    for k, p in pts.items():
        v = world_to_camera_view(sc, cam, Vector(p))
        out[k] = (v.x * W, (1 - v.y) * H)
    return out


if __name__ == '__main__':
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    cfg = json.loads(argv[0]) if argv else {}
    info = build_all(cfg.get('open', 0.0), people=not cfg.get('ortho'))
    if cfg.get('plan'):
        for o in bpy.data.objects:
            if o.name.split('.')[0].split('_')[0] in ('rafter', 'eave', 'ridge', 'purlin', 'roof', 'lamp', 'gable', 'monorail', 'hanger') or o.name.startswith(('lamp', 'roof', 'gable')):
                o.hide_render = True
                for c in o.children_recursive:
                    c.hide_render = True
    if cfg.get('ortho'):
        cam = camera('cam', (BW / 2, BL / 2, 60), (BW / 2, BL / 2 + 0.0001, 0), ortho=cfg['ortho'])
        cam.rotation_euler = (0, 0, math.radians(cfg.get('orot', 0)))
    else:
        cam = camera('cam', cfg.get('cam', (-17, -14, 26)), cfg.get('tgt', (11.5, 21.5, 0)), lens=cfg.get('lens', 30), shift=cfg.get('shift', (0, 0)))
    setup_render(cfg.get('w', 1280), cfg.get('h', 800), cfg.get('samples', 32), exposure=cfg.get('exp', 0.0))
    sc = bpy.context.scene
    sc.render.filepath = cfg.get('out', '/tmp/claude-0/-home-user--/660b7770-ac40-517c-8faa-2285644f0a82/scratchpad/work/f.png')
    bpy.context.view_layer.update()
    if cfg.get('anchors'):
        json.dump(project(cam, ANCH), open(cfg['anchors'], 'w'), ensure_ascii=False, indent=1)
    if cfg.get('blend'):
        bpy.ops.wm.save_as_mainfile(filepath=cfg['blend'])
    if not cfg.get('norender'):
        bpy.ops.render.render(write_still=True)
