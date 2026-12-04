"""Build and render sample 3D lecture scenes with Blender (bpy module).
Usage: python scenes.py OUTDIR SCENE PCT SAMPLES
Writes OUTDIR/SCENE.png (transparent) and OUTDIR/SCENE.json (2D label anchors, 0..1).
"""
import bpy, math, json, sys, os
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

OUT, SCENE, PCT, SAMPLES = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
W, H = 1080, 1100

# palette from the approved EP1 style guide
ORANGE, HILITE, TEAL, SKY, GOLD = "#E07B39", "#F7A04B", "#2E7D6B", "#3FA9E0", "#F2C14E"
GREYBLUE, PAPER, INK, BROWN = "#B8C7D9", "#FFF7E6", "#0B1F35", "#8A5A2B"
RED, GREEN, STEEL = "#D9534F", "#5DBB63", "#D7DEE6"


def lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hexc(h):
    h = h.lstrip("#")
    return tuple(lin(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4))


_M = {}


def mat(color, rough=0.5, metal=0.0, alpha=1.0, emit=0.0):
    key = (color, rough, metal, alpha, emit)
    if key in _M:
        return _M[key]
    m = bpy.data.materials.new("m")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    c = hexc(color)
    b.inputs["Base Color"].default_value = (*c, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Alpha"].default_value = alpha
    if emit:
        b.inputs["Emission Color"].default_value = (*c, 1)
        b.inputs["Emission Strength"].default_value = emit
    _M[key] = m
    return m


def finish(o, m, bevel=0.0, smooth=True, parent=None):
    o.data.materials.append(m)
    if bevel:
        md = o.modifiers.new("b", "BEVEL")
        md.width, md.segments, md.limit_method = bevel, 3, "ANGLE"
    if smooth:
        bpy.context.view_layer.objects.active = o
        try:
            bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40))
        except Exception:
            bpy.ops.object.shade_smooth()
    if parent:
        o.parent = parent
    return o


def cube(loc, size, m, bevel=0.03, rot=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    o = bpy.context.active_object
    o.scale = (size[0] / 2, size[1] / 2, size[2] / 2)
    bpy.ops.object.transform_apply(scale=True)
    return finish(o, m, bevel, parent=parent)


def cyl(loc, r, d, m, bevel=0.02, rot=(0, 0, 0), verts=64, parent=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=d, location=loc, rotation=rot)
    return finish(bpy.context.active_object, m, bevel, parent=parent)


def cone(loc, r1, r2, d, m, rot=(0, 0, 0), verts=64, bevel=0.0, parent=None):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=d, location=loc, rotation=rot)
    return finish(bpy.context.active_object, m, bevel, parent=parent)


def sphere(loc, r, m, scale=(1, 1, 1), ico=None, parent=None):
    if ico is not None:
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=ico, radius=r, location=loc)
    else:
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=48, ring_count=24)
    o = bpy.context.active_object
    o.scale = scale
    o.data.materials.append(m)
    if ico is None:
        bpy.ops.object.shade_smooth()
    if parent:
        o.parent = parent
    return o


def torus(loc, R, r, m, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, location=loc, rotation=rot,
                                     major_segments=96, minor_segments=18)
    o = bpy.context.active_object
    o.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    return o


def point_at(o, target, track="-Z"):
    d = Vector(target) - o.location
    o.rotation_euler = d.to_track_quat(track, "Y").to_euler()


def setup():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = SAMPLES
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 6
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, H, PCT
    sc.render.film_transparent = True
    sc.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("W")
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (*hexc("#C9D6E8"), 1)
    bg.inputs[1].default_value = 0.75
    bpy.ops.mesh.primitive_plane_add(size=80)
    bpy.context.active_object.is_shadow_catcher = True
    return sc


def area(loc, target, energy, size, color="#FFFFFF"):
    L = bpy.data.lights.new("L", "AREA")
    L.energy, L.size, L.color = energy, size, hexc(color)
    o = bpy.data.objects.new("L", L)
    bpy.context.collection.objects.link(o)
    o.location = loc
    point_at(o, target)


def camera(loc, target, lens=50):
    c = bpy.data.cameras.new("C")
    c.lens = lens
    o = bpy.data.objects.new("C", c)
    bpy.context.collection.objects.link(o)
    o.location = loc
    point_at(o, target)
    bpy.context.scene.camera = o
    return o


def dashes(a, b, m, r=0.018, step=0.14, frac=0.55):
    a, b = Vector(a), Vector(b)
    n = max(1, int((b - a).length / step))
    for i in range(n):
        p0 = a + (b - a) * (i / n)
        p1 = a + (b - a) * ((i + frac) / n)
        mid, d = (p0 + p1) / 2, p1 - p0
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=r, depth=d.length, location=mid)
        o = bpy.context.active_object
        o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
        o.data.materials.append(m)


# --------------------------------------------------------------------------- scenes
def kettle():
    """Design for disassembly: exploded electric kettle."""
    steel = mat(STEEL, 0.25, 0.9)
    navy = mat("#8FA6C4", 0.45)
    copper = mat("#C8743A", 0.3, 0.9)
    teal, orange, gold = mat(TEAL, 0.4), mat(ORANGE, 0.4), mat(GOLD, 0.35, 0.5)
    rubber, window = mat("#2B2F36", 0.7), mat(SKY, 0.1, 0, 0.55)
    guide = mat(GREYBLUE, 0.6, 0, 1.0, 0.6)

    cyl((0, 0, 0.15), 1.15, 0.3, navy, 0.06)                     # power base
    cyl((0, 0, 0.36), 0.28, 0.12, gold, 0.02)                    # connector
    cyl((0, 0, 1.12), 0.9, 0.08, steel, 0.02)                    # heating plate
    torus((0, 0, 1.24), 0.58, 0.055, copper)                     # element
    torus((0, 0, 1.24), 0.36, 0.055, copper)
    cone((0, 0, 2.65), 0.98, 0.78, 1.9, steel)                   # body
    ang = math.atan2(-9.0, 5.5)                                  # face camera
    cube((0.9 * math.cos(ang), 0.9 * math.sin(ang), 2.6), (0.06, 0.34, 1.15), window, 0.02,
         rot=(0, math.radians(-5), ang))                          # water window
    cone((-0.98, 0, 3.32), 0.28, 0.11, 0.55, steel, rot=(0, math.radians(-68), 0))  # spout
    torus((0, 0, 3.92), 0.74, 0.04, rubber)                      # seal
    cyl((0, 0, 4.25), 0.78, 0.14, teal, 0.04)                    # lid
    sphere((0, 0, 4.4), 0.15, navy)                              # knob
    cube((1.98, 0, 2.72), (0.24, 0.3, 1.55), teal, 0.1)          # handle
    cube((1.62, 0, 3.42), (0.6, 0.26, 0.22), teal, 0.07)
    cube((1.62, 0, 2.04), (0.6, 0.26, 0.22), teal, 0.07)
    cube((2.32, 0, 1.6), (0.26, 0.22, 0.3), orange, 0.06)        # switch

    for a, b in [((0, 0, 0.45), (0, 0, 1.05)), ((0, 0, 1.32), (0, 0, 1.68)),
                 ((0, 0, 3.62), (0, 0, 3.85)), ((0, 0, 3.98), (0, 0, 4.16)),
                 ((0.86, 0, 3.42), (1.3, 0, 3.42)), ((0.92, 0, 2.04), (1.3, 0, 2.04)),
                 ((2.05, 0, 1.92), (2.25, 0, 1.78))]:
        dashes(a, b, guide)

    area((-4, -5, 8), (0, 0, 2), 1400, 6)
    area((6, -2, 3), (0, 0, 2), 500, 4, "#FFE2C4")
    area((0, 6, 6), (0, 0, 2), 600, 5, "#BFD9FF")
    cam = camera((5.8, -9.6, 4.6), (0.5, 0, 2.2), 66)
    pts = {"lid": (-0.6, 0, 4.3), "seal": (-0.74, 0, 3.92), "body": (-0.9, 0, 2.3),
           "element": (-0.58, 0, 1.24), "base": (0.9, -0.6, 0.2), "handle": (2.08, 0, 2.95),
           "switch": (2.38, -0.1, 1.6)}
    return cam, pts


def lifecycle():
    """Life cycle loop with impact bars."""
    plat = mat(PAPER, 0.6)
    ink = mat(INK, 0.5)
    R = 3.0
    angles = [90, 18, -54, -126, -198]
    impact = [0.16, 0.18, 0.05, 0.56, 0.05]       # illustrative shares
    pts = {}
    for i, (a, v) in enumerate(zip(angles, impact)):
        t = math.radians(a)
        cx, cy = R * math.cos(t), R * math.sin(t)
        cyl((cx, cy, 0.12), 1.0, 0.24, plat, 0.05, verts=6)
        z = 0.24
        if i == 0:   # raw materials: rocks + tree
            for dx, dy, s in [(-0.3, 0.1, 0.32), (0.05, -0.25, 0.24), (-0.05, 0.35, 0.18)]:
                sphere((cx + dx, cy + dy, z + s * 0.6), s, mat(BROWN, 0.8), scale=(1, 1, 0.75), ico=1)
            cyl((cx + 0.4, cy + 0.15, z + 0.2), 0.06, 0.4, mat(BROWN, 0.8), 0)
            cone((cx + 0.4, cy + 0.15, z + 0.62), 0.32, 0.0, 0.6, mat(TEAL, 0.6), verts=8)
            cone((cx + 0.4, cy + 0.15, z + 0.92), 0.24, 0.0, 0.45, mat(TEAL, 0.6), verts=8)
        elif i == 1:  # factory
            cube((cx - 0.1, cy, z + 0.28), (0.95, 0.7, 0.56), mat(SKY, 0.5), 0.03)
            for k in range(3):
                cube((cx - 0.4 + k * 0.3, cy, z + 0.64), (0.22, 0.7, 0.18), mat("#2C6FA8", 0.5), 0.02,
                     rot=(0, math.radians(30), 0))
            cyl((cx + 0.45, cy + 0.15, z + 0.55), 0.1, 1.1, mat(ORANGE, 0.5), 0.01)
            for k, s in enumerate([0.16, 0.2, 0.25]):
                sphere((cx + 0.48 + k * 0.12, cy + 0.15, z + 1.25 + k * 0.28), s, mat("#9AA8B8", 0.9))
        elif i == 2:  # truck
            cube((cx - 0.15, cy, z + 0.38), (0.85, 0.5, 0.5), mat(HILITE, 0.5), 0.04)
            cube((cx + 0.45, cy, z + 0.3), (0.33, 0.5, 0.36), mat("#1B3A63", 0.5), 0.04)
            for wx in (-0.4, 0.0, 0.45):
                for wy in (-0.27, 0.27):
                    cyl((cx + wx, cy + wy, z + 0.12), 0.12, 0.08, mat("#2B2F36", 0.7), 0.01,
                        rot=(math.radians(90), 0, 0))
        elif i == 3:  # use phase: house
            cube((cx, cy, z + 0.3), (0.8, 0.75, 0.6), mat(PAPER, 0.6), 0.02)
            cone((cx, cy, z + 0.82), 0.68, 0.0, 0.45, mat(ORANGE, 0.5), rot=(0, 0, math.radians(45)), verts=4)
            cube((cx, cy - 0.38, z + 0.2), (0.2, 0.02, 0.36), mat(INK, 0.5), 0)
            sphere((cx + 0.55, cy - 0.3, z + 0.35), 0.13, mat(GOLD, 0.3, 0, 1, 3.0))  # glowing bulb
        else:         # end of life: recycle bin + landfill
            cyl((cx - 0.3, cy, z + 0.32), 0.26, 0.64, mat(TEAL, 0.5), 0.02)
            cyl((cx - 0.3, cy, z + 0.67), 0.3, 0.07, mat("#25685A", 0.5), 0.02)
            for dx, dy, s in [(0.3, 0.1, 0.22), (0.45, -0.2, 0.16), (0.15, -0.25, 0.14)]:
                sphere((cx + dx, cy + dy, z + s * 0.5), s, mat("#7C8794", 0.9), scale=(1, 1, 0.7), ico=1)
        # impact bar on the outer side of the platform
        h = 0.15 + v * 1.7
        col = RED if v > 0.4 else (HILITE if v > 0.1 else GREEN)
        bx, by = cx + 0.66, cy + 0.12
        cube((bx, by, 0.24 + h / 2), (0.26, 0.26, h), mat(col, 0.45), 0.03)
        pts[f"s{i}"] = (cx, cy - 1.0, 0.1)
        pts[f"b{i}"] = (bx, by, 0.24 + h + 0.05)

    for i, a in enumerate(angles):                       # curved arrows (clockwise)
        a0, a1 = math.radians(a - 24), math.radians(angles[(i + 1) % 5] + 24 if i < 4 else 90 + 24)
        if a1 > a0:
            a1 -= 2 * math.pi
        cu = bpy.data.curves.new("arc", "CURVE")
        cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", 0.055, 4
        sp = cu.splines.new("POLY")
        n = 24
        sp.points.add(n - 1)
        for k in range(n):
            t = a0 + (a1 - a0) * k / (n - 1)
            sp.points[k].co = (R * math.cos(t), R * math.sin(t), 0.2, 1)
        o = bpy.data.objects.new("arc", cu)
        bpy.context.collection.objects.link(o)
        o.data.materials.append(ink)
        tip = Vector((R * math.cos(a1), R * math.sin(a1), 0.2))
        tan = Vector((math.sin(a1), -math.cos(a1), 0))
        bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.17, radius2=0, depth=0.36,
                                        location=tip + tan * 0.12)
        hd = bpy.context.active_object
        hd.rotation_euler = tan.to_track_quat("Z", "Y").to_euler()
        hd.data.materials.append(ink)
    cyl((0, 0, 0.03), 1.25, 0.06, mat("#24507F", 0.6), 0.02)   # centre disc
    pts["centre"] = (0, 0, 0.06)

    area((-5, -6, 10), (0, 0, 0), 2200, 8)
    area((6, -4, 5), (0, 0, 0), 600, 5, "#FFE2C4")
    cam = camera((0, -9.0, 9.0), (0, 0.25, 0.4), 50)
    return cam, pts


def chair(cx, rotz, mono):
    e = bpy.data.objects.new("chair", None)
    bpy.context.collection.objects.link(e)
    e.location, e.rotation_euler = (cx, 0, 0), (0, 0, math.radians(rotz))
    if mono:
        frame = seat = back = mat(GREEN, 0.45)
        for x in (-0.36, 0.36):
            for y in (-0.36, 0.36):
                cyl((x, y, 0.42), 0.045, 0.84, frame, 0.01, parent=e)
        cube((0, 0, 0.88), (0.9, 0.9, 0.08), seat, 0.03, parent=e)
        cube((0, 0.41, 1.36), (0.9, 0.08, 0.84), back, 0.03, parent=e)
        for x in (-0.36, 0.36):                                # bolts
            for y in (-0.36, 0.36):
                cyl((x, y, 0.93), 0.05, 0.03, mat(INK, 0.4), 0.005, parent=e)
            for z in (1.1, 1.6):
                cyl((x, 0.36, z), 0.05, 0.03, mat(INK, 0.4), 0.005, rot=(math.radians(90), 0, 0), parent=e)
    else:
        frame, foam, fabric = mat(RED, 0.3, 0.5), mat(ORANGE, 0.6), mat(HILITE, 0.7)
        for x in (-0.36, 0.36):
            for y in (-0.36, 0.36):
                cyl((x, y, 0.42), 0.045, 0.84, frame, 0.01, parent=e)
        cube((0, 0, 0.86), (0.9, 0.9, 0.06), frame, 0.02, parent=e)
        cube((0, -0.02, 0.97), (0.86, 0.84, 0.16), foam, 0.07, parent=e)
        cube((0, 0.41, 1.36), (0.9, 0.08, 0.84), frame, 0.02, parent=e)
        cube((0, 0.35, 1.36), (0.84, 0.1, 0.74), fabric, 0.05, parent=e)
        for x, y in [(-0.25, -0.2), (0.2, 0.15), (0.0, -0.1)]:  # glue blobs
            sphere((x, y, 0.89), 0.05, mat("#F5E6A8", 0.2), scale=(1.6, 1.6, 0.6), parent=e)
    return e


def chairs():
    chair(-0.95, 30, False)
    chair(0.95, -30, True)
    area((-4, -5, 7), (0, 0, 0.8), 1000, 6)
    area((5, -3, 3), (0, 0, 0.8), 350, 4, "#FFE2C4")
    area((0, 5, 5), (0, 0, 0.8), 350, 4, "#BFD9FF")
    cam = camera((0, -5.6, 3.0), (0, 0, 0.85), 54)
    pts = {"A": (-0.95, 0, 1.95), "B": (0.95, 0, 1.95), "Afoam": (-1.3, -0.35, 1.0),
           "Aframe": (-1.32, -0.3, 0.3), "Bbolt": (1.33, -0.2, 0.93), "Bmono": (1.3, -0.3, 0.3)}
    return cam, pts


def tangible():
    """1 kWh -> CO2 as a physical box, next to a person."""
    body = mat("#9FB3CC", 0.5)
    for x in (-0.1, 0.1):
        cyl((x, 0, 0.42), 0.075, 0.84, body, 0.03)
    sphere((0, 0, 0.9), 0.19, body, scale=(1, 0.65, 0.6))
    cyl((0, 0, 1.17), 0.19, 0.5, body, 0.06)
    sphere((0, 0, 1.42), 0.19, body, scale=(1, 0.65, 0.4))
    for x in (-0.255, 0.255):
        cyl((x, 0, 1.12), 0.05, 0.62, body, 0.03, rot=(0, math.radians(8 if x > 0 else -8), 0))
    cyl((0, 0, 1.5), 0.05, 0.1, body, 0)
    sphere((0, 0, 1.6), 0.12, body)
    # CO2 box: 0.6 kg / ~1.9 kg/m3 ≈ 0.31 m3 -> side ≈ 0.68 m
    s = 0.68
    cube((1.0, 0.1, s / 2), (s, s, s), mat("#C2CCDA", 0.3, 0, 0.7), 0.04)
    bpy.ops.mesh.primitive_cube_add(location=(1.0, 0.1, s / 2))
    o = bpy.context.active_object
    o.scale = (s / 2, s / 2, s / 2)
    bpy.ops.object.transform_apply(scale=True)
    md = o.modifiers.new("w", "WIREFRAME")
    md.thickness = 0.022
    o.data.materials.append(mat(PAPER, 0.4))
    for k, (dx, dz, r) in enumerate([(-0.15, 0.25, 0.07), (0.12, 0.45, 0.05), (0.05, 0.18, 0.04),
                                     (-0.1, 0.52, 0.045), (0.18, 0.2, 0.06)]):
        sphere((1.0 + dx, 0.1, dz), r, mat("#C5CEDB", 0.3, 0, 0.8))     # gas "molecules"
    # light bulb = 1 kWh
    sphere((-1.05, 0, 0.98), 0.24, mat(GOLD, 0.2, 0, 1, 4.0))
    cyl((-1.05, 0, 0.7), 0.1, 0.16, mat(STEEL, 0.3, 0.8), 0.01)
    cyl((-1.05, 0, 0.3), 0.04, 0.6, mat(GREYBLUE, 0.5), 0.0)
    cyl((-1.05, 0, 0.02), 0.22, 0.04, mat(GREYBLUE, 0.5), 0.01)
    # arrow bulb -> box (floor level)
    cu = bpy.data.curves.new("ar", "CURVE")
    cu.dimensions, cu.bevel_depth = "3D", 0.03
    sp = cu.splines.new("POLY")
    sp.points.add(1)
    sp.points[0].co, sp.points[1].co = (-0.75, -0.45, 0.05, 1), (0.5, -0.45, 0.05, 1)
    ob = bpy.data.objects.new("ar", cu)
    bpy.context.collection.objects.link(ob)
    ob.data.materials.append(mat(HILITE, 0.4))
    cone((0.58, -0.45, 0.05), 0.08, 0, 0.18, mat(HILITE, 0.4), rot=(0, math.radians(90), 0))

    area((-3, -4, 5), (0, 0, 0.8), 900, 5)
    area((4, -2, 2.5), (0, 0, 0.8), 300, 3, "#FFE2C4")
    area((0, 4, 4), (0, 0, 0.8), 300, 4, "#BFD9FF")
    cam = camera((0.35, -5.3, 1.6), (0.0, 0, 0.85), 52)
    pts = {"bulb": (-1.05, 0, 1.25), "box_top": (1.0, 0.1, s + 0.05), "box_side": (1.0 + s / 2, -s / 2 + 0.1, s / 2),
           "person": (0, 0, 1.75), "arrow": (-0.1, -0.45, 0.05)}
    return cam, pts


sc = setup()
cam, pts = {"kettle": kettle, "lifecycle": lifecycle, "chairs": chairs, "tangible": tangible}[SCENE]()
bpy.context.view_layer.update()
proj = {k: [world_to_camera_view(sc, cam, Vector(p)).x, 1 - world_to_camera_view(sc, cam, Vector(p)).y]
        for k, p in pts.items()}
os.makedirs(OUT, exist_ok=True)
json.dump(proj, open(os.path.join(OUT, SCENE + ".json"), "w"), indent=1)
sc.render.filepath = os.path.join(OUT, SCENE + ".png")
bpy.ops.render.render(write_still=True)
print("done", SCENE)
