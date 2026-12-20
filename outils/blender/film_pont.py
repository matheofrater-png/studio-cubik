# Trend « Leaving my old self in 2026 » version Léo vs Sam (16/12) : rendu Blender/Cycles.
# python film_pont.py -- dossier_images n_debut n_fin      ou   -- dossier p:t1,t2 (aperçus)
import bpy, sys, os, math, time, random
if "--" in sys.argv: sys.argv = [sys.argv[0]] + sys.argv[sys.argv.index("--") + 1:]
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "format_test", "blender"))
bpy.ops.wm.read_factory_settings(use_empty=True)
import ville as V
from mathutils import Vector
OUTD = sys.argv[1]; os.makedirs(OUTD, exist_ok=True)
FPS = 24; RES = (int(os.environ.get("W", 576)), int(os.environ.get("H", 1024))); SPP = int(os.environ.get("SPP", 12))
END = 18.0
SCEN = os.environ.get('SCEN', 'scroll')   # scroll ou clope
CLOPE = SCEN == 'clope'; SODA = SCEN == 'soda'
sc = bpy.context.scene
def ease(x): x = max(0, min(1, x)); return x * x * (3 - 2 * x)
def lerp(a, b, u): return tuple(a[i] + (b[i] - a[i]) * u for i in range(len(a)))
FOG = (150, 160, 175)
def fogc(c, d): u = min(0.85, max(0, (d - 15) / 70)); return tuple(int(c[i] + (FOG[i] - c[i]) * u) for i in range(3))
def seg(p0, p1, r, m, v=6):
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0
    o = V.cyl((p0 + p1) / 2, r, d.length, m, v=v); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); return o
L = 30.0; BX = {"sam": -2.0, "leo": 2.0}
def zb(y): return -0.7 * math.sin(math.pi * max(0, min(L, y)) / L)
# ---- falaises, ravin, montagnes ----
mRock = V.mat("rock", (95, 90, 85), 0.95); mGrass = V.mat("grass", (70, 85, 60), 0.95)
V.box((0, -40, -30), (120, 80, 60), mRock); V.box((0, -40, 0.05), (120, 80, 0.1), mGrass)
V.box((0, L + 40, -30), (120, 80, 60), V.mat("rockf", fogc((95, 90, 85), 30), 0.95))
V.box((0, L + 40, 0.05), (120, 80, 0.1), V.mat("grassf", fogc((70, 85, 60), 30), 0.95))
V.box((0, L / 2, -45), (120, L, 2), V.mat("floor", (40, 45, 50), 1.0))
random.seed(4)
for k in range(40):   # rochers sur les parois du ravin
    for yy in (0.4, L - 0.4):
        V.box((random.uniform(-30, 30), yy + random.uniform(-0.3, 0.3), random.uniform(-40, -1)), (random.uniform(1, 4),) * 3, V.mat("rk", (80, 76, 72), 0.95))
def pine(x, y, s=1.0):
    d = abs(y + 9); c = fogc((35, 60, 45), d)
    V.cyl((x, y, 0.6 * s), 0.12 * s, 1.2 * s, V.mat("trunk", fogc((70, 50, 35), d), 0.9), v=6)
    for k in range(3):
        bpy.ops.mesh.primitive_cone_add(radius1=(1.1 - k * 0.3) * s, depth=1.6 * s, location=(x, y, (1.6 + k * 0.9) * s), vertices=8)
        bpy.context.object.data.materials.append(V.mat("pine", c, 0.9))
for k in range(26):
    x = random.choice([-1, 1]) * random.uniform(4.5, 28); pine(x, L + random.uniform(2, 25), random.uniform(1.0, 2.2))
for k in range(16):
    x = random.choice([-1, 1]) * random.uniform(5, 25); pine(x, random.uniform(-20, -4), random.uniform(1.0, 2.0))
for k in range(14):   # montagnes au loin, noyées dans le brouillard
    h = random.uniform(25, 60); V.box((-120 + k * 18, 130 + random.uniform(-10, 10), h / 2 - 5), (22, 20, h), V.mat("mtn", fogc((80, 85, 95), 95), 1.0), rot=(0, 0, random.uniform(-0.4, 0.4)))
# nappes de brouillard dans le ravin
def fogmat(name, a):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); mix = nt.nodes.new("ShaderNodeMixShader"); tr = nt.nodes.new("ShaderNodeBsdfTransparent"); em = nt.nodes.new("ShaderNodeEmission")
    em.inputs[0].default_value = (*V.srgb(FOG), 1); em.inputs[1].default_value = 0.9; mix.inputs[0].default_value = a
    nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], out.inputs[0]); return m
for k, z in enumerate((-2.5, -5, -9, -15, -24)): V.box((0, L / 2, z), (120, L - 0.5, 0.02), fogmat(f"fog{k}", 0.35 + 0.1 * k))
for k, y in enumerate((60, 85, 110)): V.box((0, y, 15), (300, 0.02, 60), fogmat(f"fogv{k}", 0.35))
# ---- les deux ponts ----
mPlank = V.mat("plank", (125, 90, 60), 0.85); mBurnt = V.mat("burnt", (25, 18, 14), 0.9, 0.6, (255, 80, 20))
mRope = V.mat("rope", (150, 125, 90), 0.9); mPost = V.mat("post", (90, 65, 45), 0.85)
PL = {"sam": [], "leo": []}; ROPES = {"sam": [], "leo": []}
for who, x in BX.items():
    ys = [0.2 + 0.34 * k for k in range(int((L - 0.4) / 0.34) + 1)]
    for y in ys: PL[who].append((V.box((x, y, zb(y)), (1.4, 0.26, 0.07), mPlank, 0.0), y))
    for e in (0.0, L):
        for dx in (-0.8, 0.8):
            V.cyl((x + dx, e, 0.6), 0.07, 1.4, mPost, v=8)
    for dx in (-0.8, 0.8):
        pts = [(x + dx, L * i / 20, zb(L * i / 20) + 1.1 - 0.25 * math.sin(math.pi * i / 20)) for i in range(21)]
        for i in range(20): ROPES[who].append(seg(pts[i], pts[i + 1], 0.03, mRope))
        for i in range(1, 20, 2): ROPES[who].append(seg((pts[i][0], pts[i][1], zb(pts[i][1])), pts[i], 0.015, mRope, 4))
# cordes brûlées qui pendent (1 an après)
HANG = [seg((BX["sam"] + dx, e, 1.2), (BX["sam"] + dx, e + (0.3 if e == 0 else -0.3), -6), 0.03, mBurnt) for e in (0.0, L) for dx in (-0.8, 0.8)]
# ---- feu ----
def emat(name, col, k):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission")
    em.inputs[0].default_value = (*V.srgb(col), 1); em.inputs[1].default_value = k; nt.links.new(em.outputs[0], out.inputs[0]); return m
FK = float(os.environ.get("FK", 4.0))
mF1 = emat("fire1", (255, 30, 0), FK); mF2 = emat("fire2", (255, 90, 0), FK * 1.4); mF3 = emat("fire3", (255, 190, 40), FK * 2)
FL = []
random.seed(9)
for o, y in PL["sam"][::2]:
    grp = []
    for k, (m, r, h, dx) in enumerate(((mF1, 0.34, 2.2, -0.35), (mF1, 0.3, 1.8, 0.4), (mF2, 0.26, 1.5, 0.0), (mF2, 0.2, 1.1, -0.5), (mF3, 0.16, 0.8, 0.15))):
        c = V.sphere((BX["sam"] + dx + random.uniform(-0.1, 0.1), y + random.uniform(-0.1, 0.1), zb(y) + h / 2), 1.0, m, seg=10)
        c.scale = (r, r, h / 2); c.visible_shadow = False; grp.append((c, h, r))
    FL.append((y, grp))
FLIGHTS = []
for k in range(5):
    bpy.ops.object.light_add(type='POINT', location=(0, 0, -80)); l = bpy.context.object; l.data.color = V.srgb((255, 140, 50)); l.data.shadow_soft_size = 0.8; FLIGHTS.append(l)
LIGHTER = V.box((0, 0, -80), (0.06, 0.03, 0.12), V.mat("lighter", (220, 40, 40), 0.4))
LFLAME = V.sphere((0, 0, -80), 0.035, mF2)
# livres de Sam (1 an après)
BOOKS = []
bc = [(200, 60, 60), (60, 120, 200), (240, 190, 60), (80, 170, 110), (150, 90, 200), (240, 240, 235)]
for k in range(24): BOOKS.append(V.box((-3.3 + random.uniform(-0.03, 0.03), -2.0, 0.12 + k * 0.075), (0.55, 0.4, 0.07), V.mat("bk" + str(k % 6), bc[k % 6], 0.6), 0.01, rot=(0, 0, random.uniform(-0.15, 0.15))))
def fire_front(t): return -1 if t < 6.3 else (0.3 + (t - 6.3) * 5.0)
def set_fire(t, state):
    """state : none / live / gone"""
    if state == "gone":
        for o, y in PL["sam"]: o.hide_render = True
        for o in ROPES["sam"]: o.hide_render = True
        for h in HANG: h.hide_render = False
        for y, g in FL:
            for c, hh, r in g: c.hide_render = True
        for l in FLIGHTS: l.location = (0, 0, -80)
        return
    for h in HANG: h.hide_render = True
    for o in ROPES["sam"]: o.hide_render = False
    fy = 99 if state == "full" else (fire_front(t) if state == "live" else -1)
    for o, y in PL["sam"]:
        o.hide_render = False; o.data.materials[0] = mBurnt if y < fy - 2.5 else mPlank
    lit = []
    for y, g in FL:
        on = y <= fy; grow = ease((fy - y) / 1.5) if on else 0
        for k, (c, hh, r) in enumerate(g):
            c.hide_render = not on
            if on:
                fl = 0.8 + 0.25 * math.sin(t * 17 + y * 3.1 + k * 2) * math.sin(t * 7.3 + y + k)
                c.scale = (r * (0.6 + 0.4 * grow), r * (0.6 + 0.4 * grow), max(0.03, hh / 2 * grow * fl)); c.location.z = zb(y) + hh * grow * fl / 2 - 0.1
        if on: lit.append(y)
    for k, l in enumerate(FLIGHTS):
        if lit:
            y = lit[min(len(lit) - 1, int(len(lit) * (k + 0.5) / len(FLIGHTS)))]
            l.location = (BX["sam"], y, zb(y) + 1.2); l.data.energy = 700 * (0.85 + 0.15 * math.sin(t * 13 + k))
        else: l.location = (0, 0, -80)
# ---- personnages ----
sam = V.Perso("sam", (255, 140, 40)); leo = V.Perso("leo", (70, 110, 230))
BEIGE = (205, 190, 160)
oldS = V.Perso("oldS", BEIGE, pants=(110, 110, 115)); oldL = V.Perso("oldL", BEIGE, pants=(110, 110, 115), hair=(60, 40, 28))
def away(*ps):
    for p in ps: p.root.location = (0, 0, -60)
mCig = V.mat("cig", (245, 245, 240), 0.5); mTip = V.mat("tip", (255, 90, 20), 0.5, 6.0)
def smokemat():
    m = bpy.data.materials.new("smoke"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); mix = nt.nodes.new("ShaderNodeMixShader"); tr = nt.nodes.new("ShaderNodeBsdfTransparent"); df = nt.nodes.new("ShaderNodeBsdfDiffuse")
    df.inputs[0].default_value = (*V.srgb((190, 190, 195)), 1); mix.inputs[0].default_value = 0.55
    nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(df.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], out.inputs[0]); return m
mSmoke = smokemat()
SMOKERS = {}
def add_cig(p):
    c = V.box((0.43, -0.2, 0.86), (0.03, 0.03, 0.16), mCig, 0, p.armR); tip = V.sphere((0.43, -0.2, 0.775), 0.02, mTip, p.armR, 8)
    puffs = [V.sphere((0, 0, -80), 1.0, mSmoke, seg=10) for k in range(8)]
    SMOKERS[p] = (c, tip, puffs)
def cig(p, on, t=0.0):
    if p not in SMOKERS: return
    c, tip, puffs = SMOKERS[p]; c.hide_render = tip.hide_render = not on
    if on:
        p.show_phone(False); bpy.context.view_layer.update(); h = tip.matrix_world.translation
        for k, o in enumerate(puffs):
            u = ((t * 0.45 + k / len(puffs)) % 1.0)
            o.location = (h.x + 0.25 * math.sin(u * 5 + k), h.y + 0.1 * math.cos(u * 4 + k), h.z + 0.1 + u * 1.6); s_ = 0.03 + 0.11 * u; o.scale = (s_, s_, s_)
    else:
        for o in puffs: o.location = (0, 0, -80)
CANS = {}
mCan = V.mat("can", (215, 25, 35), 0.3, metal=0.6); mCanTop = V.mat("cantop", (200, 200, 205), 0.3, metal=0.8)
def add_can(p):
    c = V.cyl((0.43, -0.2, 0.86), 0.06, 0.2, mCan, p.armR, v=16); t2 = V.cyl((0.43, -0.2, 0.965), 0.055, 0.012, mCanTop, p.armR, v=16)
    CANS[p] = (c, t2)
def can(p, on):
    if p in CANS:
        for o in CANS[p]: o.hide_render = not on
        if on: p.show_phone(False)
leoB = V.Perso("leoB", (70, 110, 230), belly=0.7)
oldLB = V.Perso("oldLB", BEIGE, pants=(110, 110, 115), belly=0.7)
leoB.set_age(0.25); oldLB.set_age(0.25); away(leoB, oldLB)
for _p in (leoB, oldLB): _p.bellyo.scale = (1.15, 1.15, 1.15)
if CLOPE:
    for pp in (leo, oldS, oldL): add_cig(pp)
if SODA:
    for pp in (leo, oldS, oldL, leoB, oldLB): add_can(pp)
def prop(p, on, t=0.0):
    if CLOPE: cig(p, on, t)
    elif SODA: can(p, on)
# ---- lumière, ciel, caméra ----
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; BG = w.node_tree.nodes["Background"]
BG.inputs[0].default_value = (*V.srgb(FOG), 1); BG.inputs[1].default_value = 0.9
bpy.ops.object.light_add(type='SUN', rotation=(0.95, 0.2, 2.6)); SUNO = bpy.context.object; SUNL = SUNO.data; SUNL.energy = 1.6; SUNL.angle = 0.5
sc.render.engine = 'CYCLES'; V.gpu(sc); sc.cycles.samples = SPP; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 1; sc.cycles.transmission_bounces = 1; sc.cycles.transparent_max_bounces = 8
sc.render.resolution_x, sc.render.resolution_y = RES; sc.render.use_persistent_data = True
sc.view_settings.view_transform = os.environ.get('VT', 'Standard'); sc.view_settings.look = os.environ.get('LOOK', 'Medium High Contrast')
bpy.ops.object.camera_add(); CAM = bpy.context.object; sc.camera = CAM
bpy.ops.object.light_add(type='AREA'); FILL = bpy.context.object; FILL.data.energy = 250; FILL.data.size = 5; FILL.data.color = V.srgb((235, 235, 255))
def cam(pos, tgt, lens=28):
    FILL.location = Vector(pos) + Vector((0, 0, 1.5)); FILL.rotation_euler = (Vector(tgt) - FILL.location).to_track_quat('-Z', 'Y').to_euler()
    CAM.location = pos; CAM.rotation_euler = (Vector(tgt) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler(); CAM.data.lens = lens
def light(kind):
    if kind == "morning":
        BG.inputs[0].default_value = (*V.srgb((235, 200, 160)), 1); BG.inputs[1].default_value = 1.0
        SUNL.energy = 3.5; SUNL.color = V.srgb((255, 200, 140)); SUNO.rotation_euler = (1.2, 0.1, 2.9)
    else:
        BG.inputs[0].default_value = (*V.srgb(FOG), 1); BG.inputs[1].default_value = 0.9
        SUNL.energy = 1.6; SUNL.color = V.srgb((220, 225, 240)); SUNO.rotation_euler = (0.95, 0.2, 2.6)
    for b in BOOKS: b.hide_render = kind != "morning" or CLOPE or SODA
def olds(t, wave=1.0):
    for p, x in ((oldS, BX["sam"]), (oldL, BX["leo"])):
        p.pose(x, L + 1.3, 0.1, yaw=0, arms_up=(0.55 + 0.12 * math.sin(t * 9)) * wave, phone=True, mood=1); prop(p, CLOPE or SODA, t)
def onbridge(y): return zb(y) + 0.04 if 0 <= y <= L else 0.1
def frame(n):
    t = n / FPS
    if SODA: away(leoB, oldLB)
    if t < 2.5 or t >= 14.0:                      # S0 / S5 : état final (boucle)
        light("fog"); set_fire(t, "full"); olds(t)
        u = (t / 2.5) if t < 2.5 else ((t - 14.0) / 4.0)
        ys = -1.0 - 1.6 * u if t < 2.5 else 0.6 - 1.6 * u
        sam.pose(BX["sam"], ys, 0.1, yaw=0, walk=1, t=t, mood=1)
        yl = 9 + 1.2 * (t if t < 2.5 else t - 14.0) / 2.5
        leo.pose(BX["leo"], yl, onbridge(yl), yaw=math.pi, walk=0.6, t=t, slump=0.6, phone=True, mood=-1)
        prop(leo, CLOPE or SODA, t)
        k = u if t < 2.5 else 1 - u
        cam((-0.9, ys - 4.8, 1.45), (-0.7, ys + 8, 1.05), 26)
    elif t < 5.0:                                  # S1 : les anciens moi saluent
        light("fog"); set_fire(t, "none"); olds(t)
        lt = t - 2.5
        sam.pose(BX["sam"], -0.6, 0.1, yaw=math.pi, mood=1); leo.pose(BX["leo"], 7.0, onbridge(7.0), yaw=math.pi, slump=0.3, mood=-1)
        prop(leo, False)
        cam((0.0, 23.0 + 0.8 * lt / 2.5, 2.2), (0, L + 1.3, 1.3), 24)
    elif t < 8.0:                                  # S2 : Sam lâche le briquet
        light("fog"); set_fire(t, "live"); olds(t)
        lt = t - 5.0
        turn = ease((lt - 2.2) / 0.6)
        sam.pose(BX["sam"], -0.4 - 0.6 * ease((lt - 2.3) / 0.7), 0.1, yaw=math.pi * (1 - turn), arms_up=0.25 * (1 - ease((lt - 1.3) / 0.2)), walk=turn * 0.6, t=t, mood=1)
        leo.pose(BX["leo"], 6.5, onbridge(6.5), yaw=math.pi, slump=0.3, mood=-1, look=0)
        prop(leo, False)
        if lt < 1.3: LIGHTER.location = (BX["sam"] - 0.25, -0.05, 1.05); LFLAME.location = (BX["sam"] - 0.25, -0.05, 1.15)
        elif lt < 1.6:
            z = 1.05 - (1.05 - zb(0.3)) * ease((lt - 1.3) / 0.3); LIGHTER.location = (BX["sam"] - 0.2, 0.3 * (lt - 1.3) / 0.3, z); LFLAME.location = (BX["sam"] - 0.2, 0.3 * (lt - 1.3) / 0.3, z + 0.1)
        else: LIGHTER.location = (0, 0, -80); LFLAME.location = (0, 0, -80)
        cam((-7.8 + 0.6 * lt / 3, -5.5, 1.5), (-1.6, 1.6, 0.6), 26)
    elif t < 10.5:                                 # S3 : Léo fait demi-tour
        LIGHTER.location = (0, 0, -80); LFLAME.location = (0, 0, -80)
        light("fog"); set_fire(t, "live"); olds(t)
        lt = t - 8.0
        if CLOPE or SODA:
            yl = 6.5; leo.pose(BX["leo"], yl, onbridge(yl), yaw=0.35, t=t, slump=0.2 + 0.4 * ease(lt - 1.2), phone=lt > 0.7, mood=-1); prop(leo, lt > 0.7, t)
            sam.pose(BX["sam"], -1.5, 0.1, yaw=0, mood=1)
            cam((3.6, yl - 3.2, onbridge(yl) + 1.6), (BX["leo"], yl, onbridge(yl) + 1.4), 32)
        else:
            yl = 6.5 + 1.3 * lt
            leo.pose(BX["leo"], yl, onbridge(yl), yaw=math.pi, walk=1, t=t, slump=0.5, phone=lt > 1.0, mood=-1)
            sam.pose(BX["sam"], -1.5, 0.1, yaw=0, mood=1)
            cam((3.4, yl - 4.2, onbridge(yl) + 1.9), (1.2, yl + 8, 0.6), 30)
    else:                                          # S4 : 1 an après
        LIGHTER.location = (0, 0, -80); LFLAME.location = (0, 0, -80)
        set_fire(t, "gone")
        lt = t - 10.5
        if lt < 1.75:
            light("morning"); away(leo, oldL, oldS)
            if CLOPE or SODA: sam.pose(BX["sam"] - 0.3, -0.6 - 1.2 * lt, 0.1, yaw=-0.25, walk=1.8, t=t * 1.5, mood=1)
            else: sam.pose(BX["sam"], -2.0, 0.1, yaw=-0.3, mood=1, arms_up=0.15)
            cam((-0.6 + 0.3 * lt, -6.2 + 0.4 * lt, 1.7), (-2.6, -2.0, 1.15), 34)
        else:
            light("fog"); away(sam)
            if SODA: away(leo, oldL)
            pair = ((oldLB, BX["leo"] - 0.55), (leoB, BX["leo"] + 0.55)) if SODA else ((oldL, BX["leo"] - 0.55), (leo, BX["leo"] + 0.55))
            for p, x in pair:
                p.pose(x, L + 1.3, 0.1, yaw=0, slump=0.8, phone=True, mood=-1); prop(p, CLOPE or SODA, t + (0.7 if p in (leo, leoB) else 0))
            cam((3.3 - 0.2 * (lt - 1.75), L - 4.8 + 0.4 * (lt - 1.75), 1.6), (BX["leo"], L + 1.3, 1.25), 34)
args = sys.argv[2:]
if args and args[0].startswith("p:"):
    for tt in map(float, args[0][2:].split(",")):
        frame(int(tt * FPS)); sc.render.filepath = f"{OUTD}/prev_{tt}.png"; t0 = time.time(); bpy.ops.render.render(write_still=True); print("prev", tt, round(time.time() - t0, 1), flush=True)
else:
    n0, n1 = int(args[0]), min(int(args[1]), int(END * FPS))
    for n in range(n0, n1):
        fn = f"{OUTD}/f{n:05d}.png"
        if os.path.exists(fn): continue
        frame(n); sc.render.filepath = fn; t0 = time.time(); bpy.ops.render.render(write_still=True); print("frame", n, round(time.time() - t0, 1), flush=True)
