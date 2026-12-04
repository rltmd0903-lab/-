"""DHS86/40 1st-stage granulator, modelled from the supplied GA drawing.
Axes: X = machine width (front view, +X right), Y = depth (-Y front / operator side, +Y rear / intake),
Z = up. Origin = centre of base footprint at floor.  Units metres.
Key drawing dims: width 1,584 (body incl. side covers) / depth 1,670 / height 2,907
(lower 1,461 + upper 1,439) / intake lip 2,190 / dust duct Ø150 / rotor Ø400.
"""
import math
from mathutils import Vector
from lib import *

IVORY = '#DFCBA5'      # RAL 1015 light ivory
GREEN = '#0B3324'      # RAL 6005 moss green


def materials():
    return dict(
        ivory=mat('Paint_RAL1015_Ivory', IVORY, rough=0.32, noise=0.05, coat=0.25),
        green=mat('Paint_RAL6005_Green', GREEN, rough=0.30, noise=0.05, coat=0.3),
        motor=mat('Motor_Gray', '#7C868C', rough=0.38, noise=0.04, coat=0.2),
        steel=mat('Steel_Machined', '#C9CDD0', rough=0.22, metal=1.0),
        dark=mat('Steel_Dark', '#3A3D40', rough=0.35, metal=0.9),
        galv=mat('Galvanized', '#B9BEC2', rough=0.32, metal=1.0, noise=0.06),
        chrome=mat('Chrome', '#E8EAEC', rough=0.06, metal=1.0),
        rubber=mat('Rubber', '#141414', rough=0.7),
        inner=mat('Chamber_Inner', '#55524C', rough=0.45, metal=0.6, noise=0.08),
        knife=mat('Knife_Steel', '#D8DCDF', rough=0.15, metal=1.0),
        yellow=mat('Safety_Yellow', '#F2B705', rough=0.35),
        black=mat('Label_Black', '#151515', rough=0.4),
        plate=mat('Nameplate_Alu', '#D4D7D9', rough=0.25, metal=1.0),
        white=mat('Label_White', '#F4F4F2', rough=0.4),
        red=mat('Safety_Red', '#C8102E', rough=0.35),
    )


def build(root_loc=(0, 0, 0), root_rot=0.0, coll=None, blower_outlet_len=0.55, M=None):
    M = M or materials()
    R = empty('DHS_root', coll=coll)
    R.location = root_loc
    R.rotation_euler = (0, 0, root_rot)
    P = dict(parent=R, coll=coll)

    def B(n, mn, mx, m, bev=0.003, parent=R):
        return box(n, mn, mx, m, bevel=bev, parent=parent, coll=coll)

    def C(n, p0, p1, r, m, parent=R, **k):
        return cyl(n, p0, p1, r, m, parent=parent, coll=coll, **k)

    # ------------------------------------------------------------ levelling feet
    W2, D2 = 0.60, 0.785             # leg centre lines (frame 1,300 x 1,670 outer)
    legs_y = (-D2, 0.0, D2)
    for sx in (-1, 1):
        for y in legs_y:
            x = sx * W2
            C('foot_pad', (x, y, 0.0), (x, y, 0.022), 0.065, M['rubber'], verts=32)
            C('foot_plate', (x, y, 0.022), (x, y, 0.035), 0.060, M['steel'], verts=32)
            C('foot_rod', (x, y, 0.035), (x, y, 0.10), 0.014, M['steel'], verts=16)
            C('foot_nut', (x, y, 0.07), (x, y, 0.088), 0.026, M['steel'], verts=6)

    # ------------------------------------------------------------ base frame (SHS 100x100)
    t = 0.05
    ZB0, ZB1 = 0.10, 0.20
    ZT0, ZT1 = 0.60, 0.70
    for sx in (-1, 1):
        x = sx * W2
        for y in legs_y:
            B('leg', (x - t, y - t, ZB0), (x + t, y + t, ZT1), M['green'])
            B('foot_flange', (x - 0.07, y - 0.07, 0.10), (x + 0.07, y + 0.07, 0.115), M['green'])
        u = t - 0.003
        B('rail_top_y', (x - u, -D2, ZT0 + 0.003), (x + u, D2, ZT1 - 0.003), M['green'])
        B('rail_bot_y', (x - u, -D2, ZB0 + 0.003), (x + u, D2, ZB1 - 0.003), M['green'])
    for y in (-D2, D2):
        u = t - 0.003
        B('rail_top_x', (-W2, y - u, ZT0 + 0.003), (W2, y + u, ZT1 - 0.003), M['green'])
        B('rail_bot_x', (-W2, y - u, ZB0 + 0.003), (W2, y + u, ZB1 - 0.003), M['green'])
    for y in (-0.72, -0.08, 0.20, 0.62):      # cross beams under chamber / motor base
        B('cross', (-W2 + t, y - 0.04, ZT0 + 0.02), (W2 - t, y + 0.04, ZT1 - 0.004), M['green'])
    # mid-leg tie on y=0
    B('tie_mid', (-W2 + t, -0.04, ZB0), (W2 - t, 0.04, ZB0 + 0.08), M['green'])
    # lifting lugs
    for sx in (-1, 1):
        for y in (-D2, D2):
            B('lug', (sx * (W2 + t) - 0.008, y - 0.04, ZT0 - 0.07), (sx * (W2 + t) + 0.008 * sx, y + 0.04, ZT0), M['green'])

    # ------------------------------------------------------------ discharge funnel + screen box
    zf0, zf1 = 0.38, 0.72
    ring_top = [(-0.44, -0.71, zf1), (0.44, -0.71, zf1), (0.44, -0.09, zf1), (-0.44, -0.09, zf1)]
    ring_bot = [(-0.09, -0.49, zf0), (0.09, -0.49, zf0), (0.09, -0.31, zf0), (-0.09, -0.31, zf0)]
    loft('discharge_funnel', ring_top, ring_bot, M['ivory'], parent=R, bevel=0.004, coll=coll)
    B('funnel_flange', (-0.47, -0.74, 0.70), (0.47, -0.06, 0.725), M['ivory'])
    C('funnel_outlet', (0, -0.40, zf0 + 0.01), (0, -0.40, 0.33), 0.085, M['ivory'])
    C('outlet_flange', (0, -0.40, 0.335), (0, -0.40, 0.355), 0.115, M['ivory'])

    # ------------------------------------------------------------ lower chamber (fixed)
    RY, RZ = -0.40, 1.00         # rotor axis
    CH = 0.43                    # half inner width (860 => "86")
    # front / rear walls
    B('ch_front', (-CH + 0.001, -0.719, 0.72), (CH - 0.001, -0.64, RZ - 0.002), M['ivory'], 0.004)
    B('ch_rear', (-CH + 0.001, -0.16, 0.72), (CH - 0.001, -0.081, RZ - 0.002), M['ivory'], 0.004)
    # side plates (bearing walls)
    for sx in (-1, 1):
        x0, x1 = sorted((sx * CH, sx * (CH + 0.12)))
        prism('ch_side', [(-0.72, 0.72), (-0.08, 0.72), (-0.08, 0.998), (-0.72, 0.998)], x0, x1, M['ivory'], 'X', 0.005, parent=R, coll=coll)
        # pillow-block bearing
        xb = sx * (CH + 0.12)
        B('bearing_base', tuple(sorted((xb, xb + sx * 0.10)))[:1] + (RY - 0.17, RZ - 0.13),
          tuple(sorted((xb, xb + sx * 0.10)))[1:] + (RY + 0.17, RZ - 0.06), M['dark'])
        C('bearing', (xb, RY, RZ), (xb + sx * 0.10, RY, RZ), 0.095, M['dark'], verts=40)
        C('grease', (xb + sx * 0.05, RY, RZ + 0.09), (xb + sx * 0.05, RY, RZ + 0.13), 0.008, M['yellow'], verts=12)
    # front access panel with latches + nameplate
    B('front_panel', (-0.40, -0.735, 0.76), (0.40, -0.72, 0.97), M['ivory'], 0.003)
    for i in range(5):
        x = -0.32 + i * 0.16
        B('latch', (x - 0.028, -0.765, 0.905), (x + 0.028, -0.735, 0.945), M['steel'], 0.003)
        C('latch_pin', (x - 0.03, -0.75, 0.925), (x + 0.03, -0.75, 0.925), 0.006, M['dark'], verts=12)
    B('nameplate', (-0.16, -0.742, 0.79), (0.16, -0.735, 0.865), M['plate'], 0.001)
    text('np_model', 'DHS86/40', (0, -0.7435, 0.840), 0.032, M['black'], rot=(math.radians(90), 0, 0), weight='Black', parent=R, coll=coll)
    text('np_sub', 'GRANULATOR  37kW · Ø400 · 500 kg/h', (0, -0.7435, 0.808), 0.0115, M['black'], rot=(math.radians(90), 0, 0), weight='SemiBold', parent=R, coll=coll)
    # screen (perforated cradle) + bed knives
    arc_shell('screen', (RY, RZ), 0.222, 0.232, 200, 340, -CH, CH, M['inner'], parent=R)
    for y0, y1 in ((-0.64, -0.60), (-0.20, -0.16)):
        for k in range(3):
            xa = -CH + 0.01 + k * (2 * CH / 3)
            B('bed_knife', (xa, y0, RZ - 0.03), (xa + 2 * CH / 3 - 0.02, y1, RZ + 0.01), M['knife'], 0.002)

    # ------------------------------------------------------------ rotor (open 3-blade, 6 rows = 18 knives)
    rotor = empty('rotor', (0, RY, RZ), parent=R, coll=coll)
    C('shaft', (-0.80, 0, 0), (0.80, 0, 0), 0.05, M['steel'], parent=rotor, verts=32)
    C('hub', (-CH + 0.01, 0, 0), (CH - 0.01, 0, 0), 0.10, M['dark'], parent=rotor, verts=48)
    rows = 6
    for r in range(rows):
        xr0 = -CH + 0.015 + r * (2 * CH - 0.03) / rows
        xr1 = xr0 + (2 * CH - 0.03) / rows - 0.01
        for k in range(3):
            a = math.radians(k * 120 + r * 20)
            ob = prism('holder', [(0.08, -0.035), (0.175, -0.03), (0.19, 0.0), (0.175, 0.025), (0.08, 0.035)], xr0, xr1, M['dark'], 'X', 0.002, parent=rotor, coll=coll)
            ob.rotation_euler = (a, 0, 0)
            kn = prism('knife', [(0.168, 0.004), (0.200, 0.010), (0.198, 0.024), (0.165, 0.026)], xr0 + 0.004, xr1 - 0.004, M['knife'], 'X', 0.001, parent=rotor, coll=coll)
            kn.rotation_euler = (a, 0, 0)
            for bx in (0.25, 0.75):
                bc = cyl('knife_bolt', (xr0 + (xr1 - xr0) * bx, 0.13, 0.035), (xr0 + (xr1 - xr0) * bx, 0.13, 0.043), 0.009, M['steel'], verts=6, parent=rotor, coll=coll)
                bc.rotation_euler = (0, 0, 0)
                # bolts are children of a rotated empty so they follow the holder
                bc.parent = ob
                bc.location = (0, 0, 0)

    # ------------------------------------------------------------ flywheel cover (-X) and belt guard (+X)
    XC0, XC1 = CH + 0.13, 0.792      # side covers out to 1,584 overall width
    prism('flywheel_cover', octagon((RY, RZ), 0.33), -XC1, -XC0, M['green'], 'X', 0.006, parent=R, coll=coll)
    C('fly_insp', (-XC1 - 0.006, RY, RZ), (-XC1 + 0.002, RY, RZ), 0.20, M['green'], verts=48)
    C('fly_insp_ring', (-XC1 - 0.012, RY, RZ), (-XC1 - 0.004, RY, RZ), 0.21, M['dark'], verts=48, r2=0.205)
    C('fly_hub', (-XC1 - 0.02, RY, RZ), (-XC1 - 0.004, RY, RZ), 0.07, M['steel'], verts=32)
    for i in range(8):
        a = math.radians(22.5 + i * 45)
        C('fly_bolt', (-XC1 - 0.014, RY + 0.25 * math.cos(a), RZ + 0.25 * math.sin(a)), (-XC1, RY + 0.25 * math.cos(a), RZ + 0.25 * math.sin(a)), 0.012, M['steel'], verts=6)
    MY, MZ = 0.43, 0.95          # motor shaft (belt drive centre distance ~ 830)
    g = hull(circle_pts((RY, RZ), 0.33, 40) + circle_pts((MY, MZ), 0.19, 32))
    prism('belt_guard', g, XC0, XC1, M['green'], 'X', 0.006, parent=R, coll=coll)
    for (cy_, r_) in ((RY, 0.20), (MY, 0.11)):
        C('guard_insp', (XC1 - 0.002, cy_, RZ if cy_ == RY else MZ), (XC1 + 0.006, cy_, RZ if cy_ == RY else MZ), r_, M['green'], verts=48)
        C('guard_insp_ring', (XC1 + 0.004, cy_, RZ if cy_ == RY else MZ), (XC1 + 0.012, cy_, RZ if cy_ == RY else MZ), r_ + 0.01, M['dark'], verts=48, r2=r_ + 0.005)
    for k in range(6):            # vent slots
        y = -0.05 + k * 0.05
        B('vent', (XC1 - 0.001, y - 0.012, 0.86), (XC1 + 0.004, y + 0.012, 1.08), M['dark'], 0)
    # warning label
    tri = [(0.0, 0.08), (-0.07, -0.04), (0.07, -0.04)]
    prism('warn', [(RY - 0.0 + p[0], 1.16 + p[1]) for p in tri], XC1 + 0.012, XC1 + 0.014, M['yellow'], 'X', 0, parent=R, coll=coll)
    text('warn_mark', '!', (XC1 + 0.0145, RY, 1.165), 0.07, M['black'], rot=(math.radians(90), 0, math.radians(90)), weight='Black', parent=R, coll=coll)
    text('rot_arrow', '⟳  ROTATION', (XC1 + 0.0145, RY, 0.73), 0.025, M['white'], rot=(math.radians(90), 0, math.radians(90)), weight='Bold', parent=R, coll=coll)

    # ------------------------------------------------------------ main motor 37 kW 4P (IEC 225S/M)
    B('motor_base', (-0.36, 0.22, ZT1), (0.54, 0.66, ZT1 + 0.025), M['green'])
    for y in (0.27, 0.59):
        B('slide_rail', (-0.34, y - 0.03, ZT1 + 0.025), (0.52, y + 0.03, ZT1 + 0.05), M['dark'])
        C('tension_bolt', (0.52, y, ZT1 + 0.04), (0.60, y, ZT1 + 0.04), 0.008, M['steel'], verts=12)
    mx0, mx1 = -0.12, 0.50
    mr = 0.205
    for xf in (mx0 + 0.06, mx1 - 0.08):
        B('motor_foot', (xf - 0.05, MY - 0.17, ZT1 + 0.05), (xf + 0.05, MY + 0.17, MZ - 0.12), M['motor'])
    C('motor_body', (mx0, MY, MZ), (mx1, MY, MZ), mr, M['motor'], verts=64)
    for i in range(28):            # cooling fins
        a = 2 * math.pi * i / 28
        if math.sin(a) < -0.75:
            continue
        ob = box('fin', (mx0 + 0.04, -0.006, mr - 0.005), (mx1 - 0.05, 0.006, mr + 0.03), M['motor'], bevel=0, parent=R, coll=coll)
        ob.location = (0, MY, MZ)
        ob.rotation_euler = (a, 0, 0)
    C('motor_endbell_d', (mx1, MY, MZ), (mx1 + 0.04, MY, MZ), mr + 0.02, M['motor'], verts=64, r2=0.12)
    C('motor_endbell_n', (mx0 - 0.03, MY, MZ), (mx0, MY, MZ), mr + 0.025, M['motor'], verts=64)
    C('fan_cover', (mx0 - 0.20, MY, MZ), (mx0 - 0.03, MY, MZ), mr + 0.03, M['motor'], verts=64, r2=mr + 0.03)
    C('fan_cover_end', (mx0 - 0.215, MY, MZ), (mx0 - 0.20, MY, MZ), mr + 0.005, M['dark'], verts=64, r2=mr + 0.03)
    for i in range(7):
        rr = 0.03 + i * 0.026
        C('fan_grill', (mx0 - 0.22, MY, MZ), (mx0 - 0.214, MY, MZ), rr + 0.006, M['motor'], verts=48, r2=rr + 0.006)
    C('motor_shaft', (mx1 + 0.04, MY, MZ), (XC0, MY, MZ), 0.035, M['steel'], verts=24)
    B('terminal_box', (0.12, MY - 0.13, MZ + mr - 0.01), (0.36, MY + 0.13, MZ + mr + 0.13), M['motor'], 0.008)
    B('terminal_lid', (0.11, MY - 0.14, MZ + mr + 0.13), (0.37, MY + 0.14, MZ + mr + 0.145), M['motor'], 0.004)
    C('cable_gland', (0.24, MY - 0.13, MZ + mr + 0.05), (0.24, MY - 0.17, MZ + mr + 0.05), 0.022, M['dark'], verts=16)
    B('motor_plate', (-0.02, MY - 0.06, MZ + mr + 0.028), (0.08, MY + 0.06, MZ + mr + 0.031), M['plate'], 0)
    C('eyebolt', (0.05, MY + 0.15, MZ + mr), (0.05, MY + 0.15, MZ + mr + 0.06), 0.012, M['steel'], verts=12)

    # ------------------------------------------------------------ tilting hopper group (hinge at front, rotor height)
    H = empty('hopper_pivot', (0, -0.72, RZ), parent=R, coll=coll)

    def HB(n, mn, mx, m, bev=0.003):
        ob = box(n, mn, mx, m, bevel=bev, coll=coll)
        ob.parent = H
        ob.location = (0, 0.72, -RZ)
        return ob

    def Hpar(ob):
        ob.parent = H
        ob.location = (ob.location[0], ob.location[1] + 0.72, ob.location[2] - RZ)
        return ob

    # upper chamber hood z 1.00..1.40 with chamfered top edges
    hood = [(-0.72, 1.0), (-0.08, 1.0), (-0.08, 1.28), (-0.16, 1.40), (-0.64, 1.40), (-0.72, 1.28)]
    # hollow: build as two side plates + front/rear/top plates
    for sx in (-1, 1):
        x0, x1 = sorted((sx * CH, sx * (CH + 0.05)))
        Hpar(prism('hood_side', hood, x0, x1, M['ivory'], 'X', 0.004, coll=coll))
    Hpar(prism('hood_front', [(-0.72, 1.0), (-0.64, 1.0), (-0.64, 1.30), (-0.58, 1.40), (-0.64, 1.40), (-0.72, 1.28)], -CH, CH, M['ivory'], 'X', 0.004, coll=coll))
    Hpar(prism('hood_rear', [(-0.16, 1.0), (-0.08, 1.0), (-0.08, 1.28), (-0.16, 1.40), (-0.22, 1.40), (-0.16, 1.30)], -CH, CH, M['ivory'], 'X', 0.004, coll=coll))
    # rubber curtain inside throat (seen when open)
    for k in range(10):
        x = -0.40 + k * 0.08 + 0.04
        HB('curtain', (x - 0.036, -0.30, 1.42), (x + 0.036, -0.29, 1.62), M['rubber'], 0)
    # hinge knuckles
    for sx in (-1, 1):
        c = cyl('hinge', (sx * 0.36, -0.75, RZ), (sx * 0.44, -0.75, RZ), 0.035, M['dark'], verts=24, parent=R, coll=coll)
        HB('hinge_ear', (sx * 0.30 - 0.03, -0.77, RZ - 0.03), (sx * 0.30 + 0.03, -0.72, RZ + 0.08), M['ivory'])
        c2 = cyl('hinge_pin', (sx * 0.28, -0.75, RZ), (sx * 0.46, -0.75, RZ), 0.015, M['steel'], verts=16, parent=R, coll=coll)
    # throat z 1.40..1.75
    zt0, zt1 = 1.40, 1.75
    HB('throat_front', (-0.47, -0.73, zt0), (0.47, -0.70, zt1), M['ivory'])
    HB('throat_rear', (-0.47, -0.10, zt0), (0.47, -0.07, zt1), M['ivory'])
    HB('throat_l', (-0.47, -0.73, zt0), (-0.44, -0.07, zt1), M['ivory'])
    HB('throat_r', (0.44, -0.73, zt0), (0.47, -0.07, zt1), M['ivory'])
    HB('throat_flange', (-0.50, -0.76, zt0), (0.50, -0.04, zt0 + 0.025), M['ivory'])
    for i in range(7):
        x = -0.45 + i * 0.15
        for y in (-0.745, -0.055):
            c = cyl('flbolt', (x, y, zt0 + 0.025), (x, y, zt0 + 0.04), 0.011, M['steel'], verts=6, coll=coll)
            Hpar(c)
    # upper hopper body
    XH = 0.525
    side = [(-0.76, zt1), (-0.07, zt1), (0.45, 2.10), (0.45, 2.907), (-0.76, 2.907)]
    for sx in (-1, 1):
        x0, x1 = sorted((sx * (XH - 0.006), sx * XH))
        Hpar(prism('hop_side', side, x0, x1, M['ivory'], 'X', 0.002, coll=coll))
        # vertical stiffener ribs (channel) on side faces
        for y in (-0.62, -0.36, -0.10, 0.16, 0.40):
            zb = zt1 if y <= -0.07 else zt1 + (y + 0.07) / 0.52 * (2.10 - zt1)
            zb = max(zb, zt1)
            xa, xb = sorted((sx * XH, sx * (XH + 0.035)))
            HB('rib', (xa, y - 0.025, zb + 0.01), (xb, y + 0.025, 2.886), M['ivory'], 0.004)
        xa, xb = sorted((sx * XH, sx * (XH + 0.03)))
        HB('rib_h', (xa, -0.76, 2.30), (xb, 0.45, 2.34), M['ivory'], 0.004)
    HB('hop_front', (-XH, -0.766, zt1), (XH, -0.76, 2.907), M['ivory'], 0.002)
    for z in (2.10, 2.50):
        HB('front_rib', (-XH - 0.035, -0.80, z - 0.022), (XH + 0.035, -0.766, z + 0.022), M['ivory'], 0.004)
    HB('hop_top', (-XH - 0.035, -0.80, 2.885), (XH + 0.035, 0.47, 2.907), M['ivory'], 0.004)
    Hpar(prism('hop_bottom', [(-0.07, zt1), (0.45, 2.10), (0.45, 2.108), (-0.07, zt1 + 0.008)], -XH, XH, M['ivory'], 'X', 0, coll=coll))
    # rear face with intake opening 2,190 .. 2,850
    HB('rear_sill', (-XH, 0.45, 2.10), (XH, 0.456, 2.19), M['ivory'], 0.002)
    HB('rear_head', (-XH, 0.45, 2.85), (XH, 0.456, 2.907), M['ivory'], 0.002)
    HB('rear_jamb_l', (-XH, 0.45, 2.19), (-0.44, 0.456, 2.85), M['ivory'], 0.002)
    HB('rear_jamb_r', (0.44, 0.45, 2.19), (XH, 0.456, 2.85), M['ivory'], 0.002)
    # intake frame + chute lip
    for (mn, mx) in (((-0.47, 0.456, 2.17), (0.47, 0.50, 2.19)), ((-0.47, 0.456, 2.85), (0.47, 0.50, 2.87)),
                     ((-0.47, 0.456, 2.17), (-0.44, 0.50, 2.87)), ((0.44, 0.456, 2.17), (0.47, 0.50, 2.87))):
        HB('intake_frame', mn, mx, M['green'], 0.003)
    Hpar(prism('chute_lip', [(0.45, 2.19), (0.66, 2.24), (0.66, 2.25), (0.45, 2.205)], -0.44, 0.44, M['green'], 'X', 0, coll=coll))
    for sx in (-1, 1):
        x0, x1 = sorted((sx * 0.44, sx * 0.452))
        Hpar(prism('chute_cheek', [(0.45, 2.19), (0.66, 2.24), (0.66, 2.36), (0.45, 2.36)], x0, x1, M['green'], 'X', 0, coll=coll))
    # interior: dark lining + hanging curtain visible through the intake
    HB('hop_inner_back', (-XH + 0.01, -0.755, 1.76), (XH - 0.01, -0.745, 2.88), M['inner'], 0)
    for k in range(11):
        x = -0.42 + k * 0.084
        HB('intake_curtain', (x - 0.039, 0.40, 2.40), (x + 0.039, 0.41, 2.84), M['rubber'], 0)
    HB('curtain_bar', (-0.46, 0.39, 2.83), (0.46, 0.42, 2.86), M['dark'], 0)
    # dust-extraction duct Ø150 on top
    Hpar(cyl('dust_duct', (0, -0.20, 2.907), (0, -0.20, 2.997), 0.075, M['galv'], verts=40, coll=coll))
    Hpar(cyl('dust_duct_flange', (0, -0.20, 2.907), (0, -0.20, 2.925), 0.11, M['galv'], verts=40, coll=coll))
    Hpar(cyl('dust_duct_lip', (0, -0.20, 2.985), (0, -0.20, 2.997), 0.085, M['galv'], verts=40, coll=coll))
    # lifting lugs on hopper top
    for sx in (-1, 1):
        HB('top_lug', (sx * 0.38 - 0.01, -0.50, 2.907), (sx * 0.38 + 0.01, -0.40, 2.96), M['ivory'], 0.003)
    # cylinder upper bracket on throat side (-X)
    HB('cyl_bracket_u', (-0.50, -0.26, 1.54), (-0.47, -0.14, 1.66), M['ivory'], 0.003)

    # ------------------------------------------------------------ hydraulic tilt cylinder (-X side)
    xc = -0.505
    lower = Vector((xc, 0.30, 0.80))
    upper_local = Vector((xc, -0.20 + 0.72, 1.60 - RZ))
    B('cyl_bracket_l', (xc - 0.025, 0.24, ZT1), (xc + 0.025, 0.36, 0.84), M['green'])
    e_low = empty('cyl_low', lower, parent=R, coll=coll)
    e_up = empty('cyl_up', (0, 0, 0), parent=H, coll=coll)
    e_up.location = upper_local
    body = empty('cyl_body', lower, parent=R, coll=coll)
    rod = empty('cyl_rod', (0, 0, 0), parent=H, coll=coll)
    rod.location = upper_local
    cyl('cyl_tube', (0, 0.04, 0), (0, 0.62, 0), 0.042, M['dark'], verts=32, parent=body, coll=coll)
    cyl('cyl_cap', (0, 0.0, 0), (0, 0.05, 0), 0.048, M['green'], verts=32, parent=body, coll=coll)
    cyl('cyl_gland', (0, 0.60, 0), (0, 0.66, 0), 0.048, M['green'], verts=32, parent=body, coll=coll)
    cyl('cyl_eye_l', (-0.03, 0, 0), (0.03, 0, 0), 0.03, M['steel'], verts=24, parent=body, coll=coll)
    cyl('hose', (0.045, 0.08, 0), (0.045, 0.58, 0), 0.008, M['rubber'], verts=12, parent=body, coll=coll)
    cyl('cyl_rod_m', (0, 0.03, 0), (0, 0.80, 0), 0.022, M['chrome'], verts=32, parent=rod, coll=coll)
    cyl('cyl_eye_u', (-0.03, 0, 0), (0.03, 0, 0), 0.028, M['steel'], verts=24, parent=rod, coll=coll)
    for ob, tgt in ((body, e_up), (rod, e_low)):
        c = ob.constraints.new('DAMPED_TRACK')
        c.target = tgt
        c.track_axis = 'TRACK_Y'

    # ------------------------------------------------------------ pneumatic conveying blower (-X side)
    BX = -1.18
    BY, BZ = -0.40, 0.47
    B('blower_skid', (-1.70, -0.66, 0.0), (-0.98, -0.14, 0.10), M['green'], 0.004)
    B('blower_ped', (BX - 0.12, BY - 0.14, 0.10), (BX + 0.12, BY + 0.14, BZ - 0.18), M['green'], 0.004)
    vol = []
    for i in range(64):
        th = math.radians(-100 + i * 345 / 63)
        rr = 0.20 + 0.075 * i / 63
        vol.append((BY + rr * math.cos(th), BZ + rr * math.sin(th)))
    prism('blower_volute', vol, BX - 0.11, BX + 0.11, M['ivory'], 'X', 0.006, parent=R, coll=coll, smooth=25)
    prism('blower_neck', [(BY - 0.275, BZ), (BY - 0.275 + 0.20, BZ), (BY - 0.075, BZ + 0.55), (BY - 0.275, BZ + 0.55)], BX - 0.11, BX + 0.11, M['ivory'], 'X', 0.006, parent=R, coll=coll)
    C('blower_inlet', (BX + 0.11, BY, BZ), (BX + 0.17, BY, BZ), 0.10, M['ivory'], verts=40)
    C('blower_inlet_fl', (BX + 0.17, BY, BZ), (BX + 0.185, BY, BZ), 0.125, M['ivory'], verts=40)
    oy, oz = BY - 0.175, BZ + 0.55
    B('blower_outlet_fl', (BX - 0.13, oy - 0.11, oz), (BX + 0.13, oy + 0.11, oz + 0.02), M['ivory'], 0.003)
    C('blower_out_pipe', (BX, oy, oz + 0.02), (BX, oy, oz + blower_outlet_len), 0.075, M['galv'], verts=40)
    C('bm_body', (BX - 0.13, BY, BZ), (BX - 0.42, BY, BZ), 0.115, M['motor'], verts=48)
    C('bm_fan', (BX - 0.42, BY, BZ), (BX - 0.50, BY, BZ), 0.12, M['motor'], verts=48)
    C('bm_grill', (BX - 0.50, BY, BZ), (BX - 0.505, BY, BZ), 0.10, M['dark'], verts=48)
    for i in range(18):
        a = 2 * math.pi * i / 18
        ob = box('bm_fin', (BX - 0.40, -0.004, 0.11), (BX - 0.15, 0.004, 0.128), M['motor'], bevel=0, parent=R, coll=coll)
        ob.location = (0, BY, BZ)
        ob.rotation_euler = (a, 0, 0)
    B('bm_foot', (BX - 0.45, BY - 0.12, 0.10), (BX - 0.15, BY + 0.12, BZ - 0.10), M['motor'], 0.004)
    B('bm_tbox', (BX - 0.34, BY - 0.06, BZ + 0.11), (BX - 0.22, BY + 0.06, BZ + 0.18), M['motor'], 0.005)
    # discharge pipe: funnel outlet -> blower inlet
    pipe('discharge_pipe', [(0, -0.40, 0.335), (0, -0.40, BZ - 0.0), (0, -0.40, BZ), (BX + 0.185, BY, BZ)][::1] if False else
         [(0, -0.40, 0.335), (0, -0.40, 0.29), (-0.30, -0.40, 0.29), (-0.72, -0.40, 0.29), (-0.86, -0.40, BZ), (BX + 0.185, BY, BZ)],
         0.075, M['galv'], bend=0.16, parent=R, coll=coll)
    return dict(root=R, hopper=H, rotor=rotor, mats=M, outlet=(BX, oy, oz + blower_outlet_len), duct=(0, -0.20, 2.997))
