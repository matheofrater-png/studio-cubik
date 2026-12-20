# Ville 3D détaillée (Blender / Cycles) pour « 20 ans après » : décor, personnages, lumières.
import bpy, math, random
from mathutils import Vector, Euler
R = random.Random(7)
MATS = {}
def mat(name, col, rough=0.6, emit=0.0, ecol=None, metal=0.0, alpha=1.0):
    key = (name, col, rough, emit)
    if key in MATS: return MATS[key]
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*srgb(col), 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit > 0:
        b.inputs["Emission Color"].default_value = (*srgb(ecol or col), 1); b.inputs["Emission Strength"].default_value = emit
    MATS[key] = m; return m
def srgb(c):
    def f(x):
        x = x / 255.0; return x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4
    return tuple(f(v) for v in c)
COL = bpy.data.collections
def box(loc, size, m, bevel=0.0, parent=None, name="b", rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot); o = bpy.context.object; o.name = name
    o.scale = size; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel > 0:
        md = o.modifiers.new("bv", "BEVEL"); md.width = bevel; md.segments = 3; md.limit_method = 'NONE'
        o.data.shade_smooth() if hasattr(o.data, "shade_smooth") else None
    o.data.materials.append(m)
    if parent: bpy.context.view_layer.update(); o.parent = parent; o.matrix_parent_inverse = parent.matrix_world.inverted()
    return o
def sphere(loc, r, m, parent=None, seg=12):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=seg, ring_count=seg // 2); o = bpy.context.object
    bpy.ops.object.shade_smooth(); o.data.materials.append(m)
    if parent: bpy.context.view_layer.update(); o.parent = parent; o.matrix_parent_inverse = parent.matrix_world.inverted()
    return o
def cyl(loc, r, h, m, parent=None, rot=(0, 0, 0), v=16):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=loc, rotation=rot, vertices=v); o = bpy.context.object
    o.data.materials.append(m)
    if parent: bpy.context.view_layer.update(); o.parent = parent; o.matrix_parent_inverse = parent.matrix_world.inverted()
    return o
def empty(loc, parent=None, name="e"):
    o = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(o); o.location = loc
    if parent:
        bpy.context.view_layer.update(); o.parent = parent; o.matrix_parent_inverse = parent.matrix_world.inverted()
    bpy.context.view_layer.update()
    return o

# ---------- personnages (style avatar arrondi) ----------
class Perso:
    def __init__(self, name, shirt, pants=(45, 50, 75), hair=(60, 40, 28), skin=(238, 190, 150), belly=0.0, grey=0.0, glasses=False, jacket=None):
        self.root = empty((0, 0, 0), name=name); s = self.root
        h = tuple(int(hair[i] + (200 - hair[i]) * grey) for i in range(3))
        mS, mP, mH, mK = mat(name + "s", shirt, 0.7), mat(name + "p", pants, 0.8), mat(name + "h", h, 0.5), mat(name + "k", skin, 0.45)
        self.hip = empty((0, 0, 0.95), s, "hip")
        self.legL = empty((-0.17, 0, 0.95), s); box((-0.17, 0, 0.5), (0.26, 0.28, 0.9), mP, 0.06, self.legL)
        self.legR = empty((0.17, 0, 0.95), s); box((0.17, 0, 0.5), (0.26, 0.28, 0.9), mP, 0.06, self.legR)
        box((-0.17, -0.04, 0.06), (0.28, 0.38, 0.14), mat("shoe", (240, 240, 245), 0.4), 0.05, self.legL)
        box((0.17, -0.04, 0.06), (0.28, 0.38, 0.14), mat("shoe", (240, 240, 245), 0.4), 0.05, self.legR)
        self.body = empty((0, 0, 0.95), s, "body")
        box((0, 0, 1.33), (0.66, 0.36 + belly * 0.25, 0.8), mS, 0.1, self.body)
        self.bellyo = sphere((0, -0.12 - belly * 0.12, 1.22), 0.3 + belly * 0.1, mS, self.body) if belly > 0 else None
        self.hair0, self.mHm, self.mKm, self.skin0 = hair, mH, mK, skin
        if jacket: box((0, 0.0, 1.35), (0.7, 0.4 + belly * 0.25, 0.7), mat(name + "j", jacket, 0.8), 0.1, self.body)
        self.armL = empty((-0.43, 0, 1.66), self.body); box((-0.43, 0, 1.33), (0.2, 0.22, 0.72), mS, 0.08, self.armL)
        sphere((-0.43, 0, 0.95), 0.11, mK, self.armL)
        self.armR = empty((0.43, 0, 1.66), self.body); box((0.43, 0, 1.33), (0.2, 0.22, 0.72), mS, 0.08, self.armR)
        sphere((0.43, 0, 0.95), 0.11, mK, self.armR)
        self.head = empty((0, 0, 1.78), self.body, "head")
        # tête façon avatar Roblox : cylindre aux bords bien arrondis + visage simple (yeux ovales, sourire en arc)
        hd = cyl((0, 0, 2.04), 0.3, 0.5, mK, self.head, v=32)
        bv = hd.modifiers.new("bv", "BEVEL"); bv.width = 0.12; bv.segments = 6; bv.limit_method = 'NONE'
        bpy.ops.object.shade_smooth()
        cyl((0, 0, 1.76), 0.12, 0.08, mK, self.head, v=16)   # cou
        cap = sphere((0, 0.05, 2.25), 0.35, mH, self.head, 24); cap.scale = (1.02, 1.0, 0.42)
        box((0, 0.2, 2.1), (0.56, 0.18, 0.34), mH, 0.08, self.head)
        mE = mat("eye", (15, 15, 20), 0.25)
        self.eyes = []
        for x in (-0.1, 0.1):
            e = sphere((x, -0.27, 2.09), 0.045, mE, self.head, 12); e.scale = (0.8, 0.5, 1.45); self.eyes.append(e)
            sphere((x + 0.012, -0.292, 2.115), 0.012, mat("eyeh", (255, 255, 255), 0.2, 2.0), self.head, 8)
        self.brows = [box((x, -0.28, 2.19), (0.1, 0.02, 0.022), mH, 0, self.head) for x in (-0.1, 0.1)]
        mM = mat("mouth", (35, 25, 25), 0.5)
        self.smile = box((0, -0.288, 1.935), (0.07, 0.02, 0.032), mM, 0, self.head)
        self.corners = []
        for k, x in enumerate((-0.035, 0.035)):
            e = empty((x, -0.286, 1.935), self.head); box((x + (-0.045 if k == 0 else 0.045), -0.286, 1.935), (0.09, 0.02, 0.032), mM, 0, e); self.corners.append(e)
        self.cheek = [sphere((x, -0.26, 1.99), 0.035, mat("cheek", (240, 140, 130), 0.6), self.head, 8) for x in (-0.18, 0.18)]
        self.glasses = []
        if glasses:
            mG = mat("glassf", (30, 30, 35), 0.3)
            for x in (-0.1, 0.1):
                self.glasses += [box((x, -0.30, 2.15), (0.15, 0.02, 0.02), mG, 0, self.head), box((x, -0.30, 2.03), (0.15, 0.02, 0.02), mG, 0, self.head),
                                 box((x - 0.065, -0.30, 2.09), (0.02, 0.02, 0.12), mG, 0, self.head), box((x + 0.065, -0.30, 2.09), (0.02, 0.02, 0.12), mG, 0, self.head)]
        self.phone = box((0.43, -0.15, 0.95), (0.12, 0.03, 0.22), mat("ph", (25, 25, 30), 0.3), 0.02, self.armR)
        self.screen = box((0.43, -0.168, 0.95), (0.1, 0.005, 0.19), mat("phs", (150, 210, 255), 0.3, 6.0), 0, self.armR)
        self.show_phone(False)
    def set_age(self, a):
        """a de 0 (20 ans) à 1 (vieilli) : cheveux gris, ventre, lunettes, teint plus terne."""
        a = max(0.0, min(1.0, a))
        h = tuple(self.hair0[i] + (205 - self.hair0[i]) * a for i in range(3))
        self.mHm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*srgb(h), 1)
        k = tuple(self.skin0[i] * (1 - 0.15 * a) + 160 * 0.15 * a for i in range(3))
        self.mKm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*srgb(k), 1)
        if self.bellyo: self.bellyo.scale = (max(0.01, a),) * 3
        for g in self.glasses: g.hide_render = a < 0.6
    def show_phone(self, on):
        for o in (self.phone, self.screen): o.hide_render = not on
    def pose(self, x, y, z=0, yaw=0.0, walk=0.0, t=0.0, arms_up=0.0, slump=0.0, mood=1.0, phone=False, look=0.0, sit=False, carry=0.0, bounce=0.0):
        self.root.location = (x, y, z + (abs(math.sin(t * 8)) * 0.04 * walk) + abs(math.sin(t * 7)) * 0.12 * bounce)
        self.root.rotation_euler = (0, 0, yaw)
        sw = math.sin(t * 8) * 0.6 * walk
        if sit:
            self.legL.rotation_euler = (-1.45, 0, 0); self.legR.rotation_euler = (-1.45, 0, 0)
        else:
            self.legL.rotation_euler = (sw, 0, 0); self.legR.rotation_euler = (-sw, 0, 0)
        self.body.rotation_euler = (slump * 0.3, 0, 0)
        up = arms_up * 2.7 + carry * 1.4
        self.armL.rotation_euler = (-sw - up, -0.25 * arms_up, 0)
        self.armR.rotation_euler = ((-1.25 if phone else sw - up), 0.25 * arms_up, 0)
        self.show_phone(phone)
        self.head.rotation_euler = (-0.35 * phone + 0.25 * slump - 0.4 * look, 0, 0)
        # visage : sourire / triste
        self.smile.scale = (1.0 if mood > 0 else 0.7, 1, 1.0 if mood > 0 else 0.8)
        for k, c in enumerate(self.corners): c.rotation_euler = (0, (0.5 if k == 0 else -0.5) * (1 if mood > 0 else -1), 0)
        for k, b in enumerate(self.brows): b.rotation_euler = (0, (0.35 if k == 0 else -0.35) * (-mood if mood < 0 else 0), 0)
        for c in self.cheek: c.hide_render = mood < 0

# ---------- décor ----------
WINDOWS = []   # (objet, maison) pour allumer / éteindre
def building(x, y, w, d, floors, col, face=1, name="bat", lit=0.6, shop=None):
    fh = 3.2; h = floors * fh + 1.0
    m = mat(name, col, 0.85)
    box((x, y, h / 2), (w, d, h), m, 0.05, name=name)
    box((x, y, h + 0.15), (w + 0.3, d + 0.3, 0.3), mat("corn", (90, 85, 95), 0.7), 0.04)
    fy = y - face * d / 2
    for f in range(1, floors):
        for i in range(int(w // 2.6)):
            wx = x - w / 2 + 1.5 + i * 2.6
            on = R.random() < lit
            wm = mat("win_on", (255, 200, 120), 0.3, 3.0) if on else mat("win_off", (40, 50, 70), 0.15, 0, metal=0.3)
            o = box((wx, fy - face * 0.03, 1 + f * fh + 0.9), (1.3, 0.1, 1.7), wm, 0.0); WINDOWS.append((o, on))
            box((wx, fy - face * 0.07, 1 + f * fh + 0.02), (1.6, 0.18, 0.12), mat("sill", (220, 215, 205), 0.6), 0.02)
            if R.random() < 0.3: box((wx, fy - face * 0.35, 1 + f * fh - 0.05), (1.7, 0.7, 0.08), mat("balc", (60, 60, 70), 0.4, metal=0.5), 0.02)
    if shop:
        box((x, fy - face * 0.06, 1.6), (w * 0.8, 0.1, 2.2), mat("shopw", (255, 220, 160), 0.2, 2.5), 0.02)
        box((x, fy - face * 0.6, 3.1), (w * 0.85, 1.2, 0.12), mat("awn" + str(shop), shop, 0.7), 0.03, rot=(face * 0.25, 0, 0))
    return h
def lamp(x, y, face=1):
    mM = mat("metal", (40, 42, 50), 0.35, metal=0.8)
    cyl((x, y, 2.4), 0.07, 4.8, mM); box((x, y - face * 0.5, 4.8), (0.12, 1.0, 0.1), mM, 0.02)
    sphere((x, y - face * 0.95, 4.7), 0.18, mat("lampb", (255, 225, 170), 0.2, 12.0))
    bpy.ops.object.light_add(type='POINT', location=(x, y - face * 0.95, 4.4)); L = bpy.context.object.data; L.energy = 250; L.color = srgb((255, 200, 140)); L.shadow_soft_size = 0.3
    LAMPS.append(L)
LAMPS = []
def tree(x, y, s=1.0, col=(80, 150, 70)):
    cyl((x, y, 1.3 * s), 0.15 * s, 2.6 * s, mat("trunk", (100, 70, 45), 0.9), v=8)
    o = []
    for k, (dx, dy, dz, r) in enumerate([(0, 0, 3.0, 1.2), (0.6, 0.2, 2.6, 0.8), (-0.5, -0.3, 2.7, 0.85), (0.1, 0.1, 3.7, 0.8)]):
        o.append(sphere((x + dx * s, y + dy * s, dz * s), r * s, mat("leaf" + str(col), col, 0.8), seg=10))
    TREES.append(o); return o
TREES = []
def car(x, y, col, yaw=0):
    root = empty((x, y, 0), name="car"); root.rotation_euler = (0, 0, yaw)
    mC = mat("car" + str(col), col, 0.25, metal=0.4)
    box((0, 0, 0.6), (1.8, 4.2, 0.7), mC, 0.2, root); box((0, 0.2, 1.15), (1.6, 2.2, 0.6), mat("carw", (40, 55, 75), 0.1, metal=0.5), 0.2, root)
    for dx in (-0.85, 0.85):
        for dy in (-1.4, 1.4): cyl((dx, dy, 0.35), 0.35, 0.25, mat("tire", (20, 20, 22), 0.9), root, rot=(0, math.pi / 2, 0), v=14)
    box((-0.6, -2.1, 0.7), (0.3, 0.05, 0.15), mat("hl", (255, 250, 230), 0.2, 8), 0, root); box((0.6, -2.1, 0.7), (0.3, 0.05, 0.15), mat("hl", (255, 250, 230), 0.2, 8), 0, root)
    return root
def string_lights(p0, p1, n, z0, sag=0.6):
    cols = [(255, 200, 90), (255, 120, 160), (120, 220, 255), (255, 240, 180)]
    for k in range(n):
        u = k / (n - 1); p = Vector(p0).lerp(Vector(p1), u); p.z = z0 - sag * math.sin(math.pi * u)
        sphere(tuple(p), 0.09, mat("bulb" + str(k % 4), cols[k % 4], 0.3, 15.0), seg=8)

def city():
    # sol, route, trottoirs, passages piétons
    box((0, 0, -0.05), (400, 400, 0.1), mat("ground", (55, 58, 62), 0.9))
    box((0, 0, 0.0), (400, 8, 0.02), mat("road", (38, 40, 45), 0.7))
    for k in range(-30, 31): box((k * 6, 0, 0.02), (2.6, 0.18, 0.01), mat("line", (230, 230, 220), 0.6))
    for s in (1, -1): box((0, s * 6, 0.1), (400, 4, 0.2), mat("side", (150, 148, 145), 0.8), 0.02)
    for k in range(8): box((4 + k * 0.0, -3 + k * 0.85, 0.02), (3.0, 0.45, 0.01), mat("zebra", (235, 235, 235), 0.6))
    # immeubles côté nord (Sam) et sud (Léo)
    xs = [-46, -33, -20, -7, 7, 21, 34, 47]
    pal = [(190, 110, 80), (230, 200, 160), (120, 140, 170), (200, 170, 120), (170, 90, 90), (220, 220, 210), (110, 150, 130), (210, 160, 140)]
    H = {}
    for k, x in enumerate(xs):
        fl = [5, 6, 4, 5, 6, 5, 7, 4][k]
        H[("N", x)] = building(x, 14, 12.6, 12, fl, pal[k], face=1, name=f"N{k}", shop=[(200, 60, 60), None, (60, 120, 200), None, (230, 160, 40), None, (60, 160, 90), None][k])
        fl2 = [4, 5, 6, 5, 4, 6, 5, 6][k]
        H[("S", x)] = building(x, -14, 12.6, 12, fl2, pal[(k + 3) % 8], face=-1, name=f"S{k}", shop=[None, (120, 60, 160), None, (200, 60, 60), None, (40, 140, 160), None, (230, 160, 40)][k])
    for x in range(-50, 51, 12): lamp(x, 7.6, 1); lamp(x + 6, -7.6, -1)
    for x in range(-48, 49, 12): tree(x + 3, 6.2); tree(x - 3, -6.2)
    car(-12, -2, (200, 40, 40), 0); car(9, 2, (40, 90, 200), math.pi); car(26, -2, (240, 240, 240), 0); car(-30, 2, (40, 40, 45), math.pi)
    # fond lointain : silhouettes d'immeubles
    for k in range(40):
        x = -120 + k * 6; h = R.uniform(15, 55)
        box((x, 70 + R.uniform(-5, 5), h / 2), (5, 5, h), mat("far", (60, 65, 85), 0.9), 0)
        box((x, -70, h / 2), (5, 5, h), mat("far", (60, 65, 85), 0.9), 0)
    return H

def gpu(sc):
    """GPU NVIDIA (CUDA) si disponible, sinon CPU."""
    sc.cycles.device = 'CPU'
    try:
        pr = bpy.context.preferences.addons['cycles'].preferences
        for kind in ('OPTIX', 'CUDA'):
            try:
                pr.compute_device_type = kind; pr.get_devices()
                devs = [d for d in pr.devices if d.type == kind]
                if devs:
                    for d in pr.devices: d.use = d.type == kind
                    sc.cycles.device = 'GPU'; print("GPU", kind, [d.name for d in devs], flush=True); return
            except Exception as e: print("pas de", kind, e)
    except Exception as e: print("GPU indisponible", e)
