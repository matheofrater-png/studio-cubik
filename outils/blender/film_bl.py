# « La prochaine fois » : rendu Blender/Cycles image par image (reprenable).
# python3 film_bl.py timings.json dossier_images n_debut n_fin [aperçu:t1,t2,...]
import bpy, sys, os, math, json, time, random
if "--" in sys.argv: sys.argv = [sys.argv[0]] + sys.argv[sys.argv.index("--") + 1:]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.read_factory_settings(use_empty=True)
import ville as V
from mathutils import Vector
TIM = json.load(open(sys.argv[1])); OUTD = sys.argv[2]; os.makedirs(OUTD, exist_ok=True)
FPS = 24; RES = (TIM.get("w", 576), TIM.get("h", 1024)); SPP = TIM.get("spp", 10)
starts, durs = TIM["starts"], TIM["durs"]; END = TIM["end"]
sc = bpy.context.scene
H = V.city(); ROOF = H[("N", -7)]          # toit de Sam : immeuble N3 (x = -7)
LX, LY, LZ = 6.4, -7.2, 1 + 3 * 3.2       # balcon de Léo : immeuble S4 (x = 7), 3e étage
def ease(x): x = max(0, min(1, x)); return x * x * (3 - 2 * x)
# ---- balcon de Léo ----
mR = V.mat("rail", (230, 230, 235), 0.4, metal=0.3)
V.box((7, -7.0, LZ - 0.1), (4.4, 2.0, 0.2), V.mat("slab", (200, 200, 200), 0.7), 0.03)
for dx in range(-4, 5): V.cyl((7 + dx * 0.5, -6.05, LZ + 0.5), 0.025, 1.0, mR, v=6)
V.box((7, -6.05, LZ + 1.0), (4.4, 0.06, 0.06), mR)
V.box((7, -7.96, LZ + 1.2), (2.2, 0.05, 2.2), V.mat("tvglow", (90, 140, 255), 0.3, 1.5), 0)   # fenêtre bleutée derrière Léo
# ---- toit de Sam ----
for dx in range(-6, 7): V.cyl((-7 + dx, 8.3, ROOF + 0.6), 0.04, 1.2, mR, v=6)
V.box((-7, 8.3, ROOF + 1.2), (12.6, 0.08, 0.08), mR)
V.string_lights((-13, 8.5, 0), (-1, 8.5, 0), 20, ROOF + 3.2, 0.6)
V.string_lights((-13, 19.5, 0), (-1, 8.8, 0), 20, ROOF + 3.5, 0.6)
V.string_lights((-1, 19.5, 0), (-13, 8.8, 0), 20, ROOF + 3.5, 0.6)
V.box((-7, 13.5, ROOF + 0.45), (3, 1.2, 0.9), V.mat("table", (245, 245, 245), 0.6), 0.03)
V.cyl((-7, 13.5, ROOF + 1.05), 0.4, 0.3, V.mat("cake", (250, 225, 235), 0.5))
for k in range(4): V.cyl((-7 + (k - 1.5) * 0.15, 13.5, ROOF + 1.32), 0.02, 0.2, V.mat("candle", (255, 220, 120), 0.4, 8.0), v=6)
for k, c in enumerate([(255, 90, 120), (90, 180, 255), (255, 210, 80), (140, 230, 140)]):
    V.sphere((-12 + k * 0.5, 17 + (k % 2) * 0.4, ROOF + 2.2 + k * 0.2), 0.35, V.mat("bal" + str(k), c, 0.25))
    V.cyl((-12 + k * 0.5, 17 + (k % 2) * 0.4, ROOF + 1.0 + k * 0.1), 0.01, 2.2, V.mat("str", (240, 240, 240), 0.5), v=4)
bpy.ops.object.light_add(type='POINT', location=(-7, 13, ROOF + 3)); PL = bpy.context.object.data; PL.energy = 900; PL.color = V.srgb((255, 190, 130)); PL.shadow_soft_size = 1.5
# ---- décors de la séquence « 480 soirées » (au sol, rue côté ouest) ----
props = []
def P(o): props.append(o); return o
# anniversaire (x = -40)
P(V.box((-40, 5.5, 0.6), (3, 1.2, 0.08), V.mat("table", (245, 245, 245), 0.6), 0.03))
for dx in (-1.3, 1.3): P(V.box((-40 + dx, 5.5, 0.3), (0.08, 1.0, 0.6), V.mat("tleg", (80, 70, 60), 0.6)))
P(V.cyl((-40, 5.5, 0.85), 0.35, 0.4, V.mat("cake2", (120, 70, 50), 0.6)))
# mariage (x = -26) : arche de fleurs
for k in range(17):
    a = math.pi * k / 16; P(V.sphere((-26 + 1.8 * math.cos(a), 6.0, 0.2 + 3.0 * math.sin(a)), 0.28, V.mat("fl" + str(k % 3), [(255, 255, 255), (255, 170, 200), (250, 230, 120)][k % 3], 0.6), seg=8))
# déménagement (x = 30) : camion + canapé
P(V.box((33, 2.2, 1.6), (2.6, 6, 3.0), V.mat("truck", (240, 240, 245), 0.5), 0.1))
SOFA = V.empty((30, 4.5, 0), name="sofa")
V.box((30, 4.5, 0.55), (2.4, 0.9, 0.5), V.mat("sofa", (60, 120, 160), 0.8), 0.12, SOFA); V.box((30, 4.9, 0.95), (2.4, 0.25, 0.6), V.mat("sofa", (60, 120, 160), 0.8), 0.12, SOFA)
# ---- pluie ----
random.seed(3); RAIN = []
mRain = V.mat("rain", (200, 220, 255), 0.1, 1.2)
for k in range(260): o = V.cyl((0, 0, -50), 0.012, 0.6, mRain, v=4); RAIN.append((o, random.uniform(-6, 6), random.uniform(-4, 10), random.uniform(0, 8)))
# ---- personnages ----
leo20 = V.Perso("leo20", (70, 110, 230)); sam20 = V.Perso("sam20", (255, 140, 40))
leo40 = V.Perso("leo40", (110, 115, 135), belly=0.55, grey=0.75, glasses=True)
sam40 = V.Perso("sam40", (255, 140, 40), grey=0.35, jacket=(40, 50, 70))
random.seed(11)
crowd = [V.Perso(f"c{k}", c, pants=(random.randint(25, 90),) * 3, hair=random.choice([(40, 30, 20), (150, 100, 50), (20, 20, 20), (220, 190, 120), (170, 60, 40)]),
                 skin=random.choice([(238, 190, 150), (200, 150, 110), (150, 100, 70), (245, 210, 180)]))
         for k, c in enumerate([(220, 60, 80), (60, 180, 120), (240, 200, 60), (150, 90, 220), (60, 160, 220), (240, 120, 180), (120, 200, 200), (230, 230, 230), (90, 90, 200)])]
ALL = [leo20, sam20, leo40, sam40] + crowd
# ---- lumière, ciel, caméra ----
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; BG = w.node_tree.nodes["Background"]
bpy.ops.object.light_add(type='SUN', rotation=(0.9, 0.3, -0.8)); SUNO = bpy.context.object; SUNL = SUNO.data
def mood(kind):
    for L in V.LAMPS: L.energy = 0 if kind == "day" else 260
    PL.energy = 900 if kind == "party" else 0
    if kind == "day":
        BG.inputs[0].default_value = (*V.srgb((150, 190, 240)), 1); BG.inputs[1].default_value = 1.0
        SUNO.rotation_euler = (1.05, 0.25, -0.9); SUNL.energy = 4.5; SUNL.color = V.srgb((255, 220, 180)); sc.view_settings.exposure = 0.0
    elif kind == "dusk":
        BG.inputs[0].default_value = (*V.srgb((230, 140, 120)), 1); BG.inputs[1].default_value = 0.8
        SUNO.rotation_euler = (1.35, 0.1, -1.2); SUNL.energy = 3.0; SUNL.color = V.srgb((255, 160, 100)); sc.view_settings.exposure = 0.2
    else:
        BG.inputs[0].default_value = (*V.srgb((25, 35, 75)), 1); BG.inputs[1].default_value = 1.0
        SUNO.rotation_euler = (0.9, 0.3, -0.8); SUNL.energy = 0.35; SUNL.color = V.srgb((150, 170, 255)); sc.view_settings.exposure = 0.9
sc.render.engine = 'CYCLES'; V.gpu(sc); sc.cycles.samples = SPP; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 1; sc.cycles.transmission_bounces = 1; sc.cycles.transparent_max_bounces = 2
sc.render.resolution_x, sc.render.resolution_y = RES; sc.render.use_persistent_data = True
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'
bpy.ops.object.camera_add(); CAM = bpy.context.object; sc.camera = CAM
def cam(pos, tgt, lens=24):
    CAM.location = pos; CAM.rotation_euler = (Vector(tgt) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler(); CAM.data.lens = lens
def away(*ps):
    for p in ps: p.root.location = (0, 0, -60)
def lerp(a, b, u): return tuple(a[i] + (b[i] - a[i]) * u for i in range(len(a)))
def party(t, n=9, dance=1.0):
    spots = [(-11, 10.5), (-9.5, 11.5), (-4, 10.5), (-2.5, 12), (-10.5, 15.5), (-3.5, 15.5), (-8.5, 17.5), (-5.5, 17.8), (-12, 13)]
    for k, c in enumerate(crowd[:n]):
        x, y = spots[k]; c.pose(x, y, ROOF, yaw=math.atan2(x + 7, -(y - 13.5)) + math.pi, arms_up=(0.9 if (k + int(t * 2)) % 3 == 0 else 0) * dance, t=t + k, bounce=dance)
    for c in crowd[n:]: away(c)
def shot(i, lt, f, t):
    for o, *_ in RAIN: o.location = (0, 0, -50)
    for p in ALL: away(p)
    SOFA.location = (0, 0, 0)
    if i == 0:      # 40 ans : d'abord la fête de Sam sur le toit, puis Léo seul sur son balcon en face
        mood("party"); party(t)
        if f < 0.5:
            sam40.pose(-7, 12.2, ROOF, yaw=math.pi, arms_up=1, t=t, bounce=1)
            a = -0.35 + 0.3 * f
            cam((-7 + 6.5 * math.sin(a), 13 - 6.5 * math.cos(a), ROOF + 2.2), (-7, 13, ROOF + 1.4), 24)
        else:
            leo40.pose(LX, LY, LZ, yaw=math.pi + 0.57, slump=0.6, mood=-1)
            g = (f - 0.5) * 2
            cam(lerp((4.6, -2.6, LZ + 2.3), (5.0, -3.4, LZ + 2.1), g), (LX - 0.2, LY, LZ + 1.5), 32)
    elif i == 1:    # 20 ans : les deux marchent dans la rue, en plein jour
        mood("day"); y = 5.2; x = -2 - lt * 1.4
        leo20.pose(x, y - 0.7, 0.2, yaw=-math.pi / 2, walk=1, t=t); sam20.pose(x - 0.2, y + 0.5, 0.2, yaw=-math.pi / 2, walk=1, t=t + 0.3)
        for k, c in enumerate(crowd[:2]): c.pose(x + 1.6 + k * 0.4, y + (k - 0.5) * 1.1, 0.2, yaw=-math.pi / 2, walk=1, t=t + k)
        cam((x - 5.5, y - 2.0, 1.6), (x, y, 1.5), 26)
    elif i in (2, 3):  # vendredi soir : téléphones, puis chacun son choix
        mood("dusk")
        if i == 2:
            leo20.pose(5.6, -6.6, 0.2, yaw=math.pi - 0.2, phone=True, t=t); sam20.pose(4.0, -6.6, 0.2, yaw=math.pi + 0.2, phone=True, t=t)
            cam((4.8, -1.8 + 0.6 * f, 1.8), (4.8, -6.6, 1.5), 26)
        else:
            u = ease(f * 1.2); sam20.pose(4.0 - 5 * u, -6.6 + 1.2 * u, 0.2, yaw=math.pi / 2 if u > 0.05 else math.pi + 0.2, walk=1 if u > 0.05 else 0, t=t, mood=1)
            leo20.pose(5.6 + 0.3 * u, -6.6 - 0.8 * u, 0.2, yaw=math.pi - 0.2 + math.pi * u, walk=0.6 if u > 0.05 else 0, phone=u < 0.3, t=t, mood=-1 if u > 0.4 else 0.3)
            cam((4.0, -1.0 + 0.4 * f, 1.9), (3.6, -6.6, 1.5), 24)
    elif i == 4:    # le temps passe : jour / nuit qui défilent, la fenêtre de Léo
        cyc = (lt * 1.6) % 1.0; mood("day" if cyc < 0.5 else "night")
        leo20.pose(LX, LY, LZ, yaw=math.pi, mood=-1, slump=0.3 + 0.4 * f)
        for k, c in enumerate(crowd[:4]): c.pose(-18 + (lt * 9 + k * 1.3) % 40, 5.2 + (k % 2) * 0.8, 0.2, yaw=-math.pi / 2 if k % 2 else math.pi / 2, walk=1, t=t + k)
        cam((3 + 2 * f, 1.5, 7.0), (6.6, -7.2, LZ + 1.2), 26)
    elif i == 5:    # 480 soirées : anniversaire, mariage, déménagement
        mood("dusk"); part = min(2, int(f * 3)); u = (f * 3) % 1.0
        if part == 0:
            sam20.pose(-40, 6.6, 0.2, yaw=math.pi, arms_up=1, t=t, bounce=1)
            for k, c in enumerate(crowd[:4]): c.pose(-41.6 + k * 1.1, 4.3 if k % 2 else 6.8, 0.2, yaw=0 if k % 2 else math.pi, arms_up=(k % 2) * 0.8, t=t + k, bounce=0.6)
            cam((-40 + 1.5 * u, 1.0, 2.0), (-40, 5.5, 1.1), 26)
        elif part == 1:
            sam20.pose(-25.0, 6.0, 0.2, yaw=math.pi, arms_up=0.6, t=t, bounce=0.6)
            crowd[3].pose(-26.4, 6.0, 0.2, yaw=math.pi + 0.3, t=t); crowd[5].pose(-27.2, 6.0, 0.2, yaw=math.pi - 0.3, t=t)
            for k, c in enumerate(crowd[:3]): c.pose(-28 + k * 2, 3.5, 0.2, yaw=0, arms_up=0.5, t=t + k, bounce=0.6)
            cam((-26 + 1.2 * u, -0.5, 2.0), (-26, 6.0, 1.6), 24)
        else:
            sx = 30 - 3 * u; SOFA.location = (-3 * u, 0, 1.1)
            for k, (dx, dy) in enumerate([(-1.0, -0.6), (1.0, -0.6), (-1.0, 1.5), (1.0, 1.5)]):
                p = [sam20, crowd[0], crowd[1], crowd[2]][k]; p.pose(sx + dx, 4.5 + dy, 0.2, yaw=math.pi / 2, walk=1, carry=1, t=t + k)
            cam((sx - 6, 0.0, 2.2), (sx, 4.5, 1.4), 24)
    elif i == 6:    # on arrête de l'inviter : la bande passe sous le balcon sans lever la tête
        mood("night"); x = 14 - lt * 1.5
        for k, c in enumerate(crowd[:5]): c.pose(x - k * 0.9, -6.6 + (k % 2) * 0.9, 0.2, yaw=math.pi / 2, walk=1, t=t + k, mood=1)
        sam20.pose(x + 1.0, -6.2, 0.2, yaw=math.pi / 2, walk=1, t=t)
        leo20.pose(LX, LY, LZ, yaw=math.pi, slump=0.6, mood=-1)
        cam((10 - 1.5 * f, -1.5, 1.2), (6.5, -7.2, LZ - 2.5 + 2.5 * f), 20)
    elif i == 7:    # sous la pluie, Sam répond quand même « j'arrive »
        mood("night"); x = 12 - lt * 2.4
        sam20.pose(x, 5.4, 0.2, yaw=math.pi / 2, walk=1.6, t=t * 1.5, mood=1)
        cx, cy = x - 4.5, 2.6
        for o, rx, ry, ph in RAIN: o.location = (cx + 4.5 + rx, cy + ry, 8 - ((t * 14 + ph) % 8))
        cam((cx, cy, 1.5), (x, 5.4, 1.3), 28)
    elif i == 8:    # 40 ans : le toit est plein
        mood("party"); party(t)
        sam40.pose(-7, 12.2, ROOF, yaw=math.pi, arms_up=1, t=t, bounce=1)
        a = -0.6 + 1.2 * f
        cam((-7 + 7 * math.sin(a), 13 - 7 * math.cos(a), ROOF + 2.4), (-7, 13, ROOF + 1.2), 22)
    elif i == 9:    # Léo reçoit le message
        mood("party"); party(t)
        leo40.pose(LX, LY, LZ, yaw=math.pi - 0.3, phone=True, slump=0.5, mood=-1)
        cam(lerp((5.9, -3.6, LZ + 2.0), (6.0, -4.2, LZ + 1.95), f), (LX, LY, LZ + 1.85), 40)
    else:           # « J'arrive » : Léo débarque sur le toit, Sam ouvre les bras
        mood("party"); party(t)
        if f < 0.35:
            leo40.pose(LX, LY, LZ, yaw=math.pi - 0.3, phone=True, mood=1)
            cam((6.0, -4.2, LZ + 1.95), (LX, LY, LZ + 1.85), 40)
        else:
            u = ease((f - 0.35) / 0.4)
            leo40.pose(-12 + 3.5 * u, 9.6 + 1.5 * u, ROOF, yaw=-0.9, walk=1 if u < 1 else 0, t=t, mood=1, arms_up=0.5 * (u >= 1))
            sam40.pose(-7.4, 11.6, ROOF, yaw=math.pi / 2 + 0.6, arms_up=0.9, t=t, mood=1)
            cam((-4.0, 6.8, ROOF + 2.6), (-8.0, 11.0, ROOF + 1.3), 22)
def frame(n):
    t = n / FPS; i = 0
    for k, s in enumerate(starts):
        if t >= s - 0.04: i = k
    lt = t - starts[i]; f = min(1.0, lt / max(0.1, durs[i] + 0.15))
    shot(i, lt, f, t)
args = sys.argv[3:]
if args and args[0].startswith("p:"):
    for tt in map(float, args[0][2:].split(",")):
        frame(int(tt * FPS)); sc.render.filepath = f"{OUTD}/prev_{tt}.png"; t0 = time.time(); bpy.ops.render.render(write_still=True); print("prev", tt, round(time.time() - t0, 1), flush=True)
else:
    n0, n1 = int(args[0]), min(int(args[1]), int(END * FPS))
    for n in range(n0, n1):
        fn = f"{OUTD}/f{n:05d}.png"
        if os.path.exists(fn): continue
        frame(n); sc.render.filepath = fn; t0 = time.time(); bpy.ops.render.render(write_still=True); print("frame", n, round(time.time() - t0, 1), flush=True)
