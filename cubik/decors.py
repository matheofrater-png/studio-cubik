# Décors cubiques. Chaque décor renvoie des « places » nommées (x, y) utilisables dans les scénarios.
import bpy, math, random
from .lib import mat, box, sphere, cyl, srgb

R = random.Random(7)


def _monde(ciel, force=1.0, soleil=3.0, angle=(0.9, 0.2, 0.6), couleur_soleil=(255, 245, 230)):
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (*srgb(ciel), 1); bg.inputs[1].default_value = force
    bpy.ops.object.light_add(type='SUN', rotation=angle)
    L = bpy.context.object.data; L.energy = soleil; L.color = srgb(couleur_soleil); L.angle = 0.2


def _arbre(x, y, s=1.0, col=(80, 160, 70)):
    box((x, y, 1.2 * s), (0.4 * s, 0.4 * s, 2.4 * s), mat("tronc", (110, 75, 45), 0.9), 0.02)
    box((x, y, 3.0 * s), (2.0 * s, 2.0 * s, 1.6 * s), mat("feuille" + str(col), col, 0.8), 0.08)
    box((x, y, 4.0 * s), (1.2 * s, 1.2 * s, 0.8 * s), mat("feuille" + str(col), col, 0.8), 0.08)


# --- Accessoires réutilisables (détails de décor) ---
def _livres(x, y, z, n=5, axe="x"):
    pal = [(200, 60, 60), (60, 120, 200), (240, 190, 60), (80, 160, 90), (150, 90, 180), (230, 230, 220)]
    for k in range(n):
        h = R.uniform(0.28, 0.4); c = pal[R.randrange(6)]
        off = k * 0.09 - n * 0.045
        loc = (x + off, y, z + h / 2) if axe == "x" else (x, y + off, z + h / 2)
        box(loc, (0.08, 0.24, h) if axe == "x" else (0.24, 0.08, h), mat("livre" + str(c), c, 0.7), 0.005)


def _etagere(x, y, rotz=False, w=2.0, niveaux=3):
    b = mat("etagere", (140, 95, 60), 0.7)
    for k in range(niveaux):
        z = 0.6 + k * 0.7
        box((x, y, z), (0.35, w, 0.06) if rotz else (w, 0.35, 0.06), b, 0.01)
        if rotz:
            for j in range(3): _livres(x, y - w / 3 + j * w / 3, z + 0.03, R.randint(3, 6), "y")
        else:
            for j in range(3): _livres(x - w / 3 + j * w / 3, y, z + 0.03, R.randint(3, 6), "x")


def _plante(x, y, s=1.0):
    box((x, y, 0.25 * s), (0.4 * s, 0.4 * s, 0.5 * s), mat("pot", (190, 100, 70), 0.6), 0.03)
    for k in range(5):
        a = k * 1.25
        box((x + 0.15 * s * math.cos(a), y + 0.15 * s * math.sin(a), (0.7 + 0.12 * (k % 2)) * s), (0.18 * s, 0.18 * s, 0.5 * s),
            mat("feuillage", (70, 150, 70), 0.7), 0.04, rot=(0.25 * math.sin(a), 0.25 * math.cos(a), a))


def _horloge(x, y, z):
    cyl((x, y, z), 0.35, 0.06, mat("horloge", (245, 245, 240), 0.4), rot=(math.pi / 2, 0, 0), v=24)
    for a, l in ((0.5, 0.2), (2.2, 0.27)):
        box((x + l / 2 * math.sin(a), y - 0.05, z + l / 2 * math.cos(a)), (0.03, 0.01, l), mat("aiguille", (20, 20, 25), 0.4), 0, rot=(0, a, 0))


def _affiche(x, y, z, c, rotz=0.0, w=0.9, h=1.2):
    box((x, y, z), (w, 0.03, h), mat("affiche" + str(c), c, 0.6), 0, rot=(0, 0, rotz))
    box((x, y - 0.02 if rotz == 0 else y, z + h * 0.25), (w * 0.7, 0.02, h * 0.2), mat("afftxt", (250, 250, 250), 0.6), 0, rot=(0, 0, rotz))


def _plafonnier(x, y, z):
    box((x, y, z), (1.6, 0.5, 0.06), mat("neon", (255, 250, 235), 0.3, 3.0), 0.01)


def _chaise(x, y, col=(220, 90, 70)):
    m = mat("chaise" + str(col), col, 0.5); pied = mat("piedch", (70, 70, 80), 0.4, metal=0.6)
    box((x, y, 0.5), (0.5, 0.5, 0.06), m, 0.02); box((x, y + 0.24, 0.8), (0.5, 0.05, 0.55), m, 0.02)
    for dx in (-0.2, 0.2):
        for dy in (-0.2, 0.2): box((x + dx, y + dy, 0.25), (0.05, 0.05, 0.5), pied)


def ville():
    _monde((150, 200, 255), 1.0, 3.5)
    box((0, 0, -0.05), (300, 300, 0.1), mat("herbe", (95, 170, 80), 0.9))
    box((0, 0, 0.0), (300, 8, 0.04), mat("route", (60, 62, 68), 0.8))
    for k in range(-25, 26):
        box((k * 6, 0, 0.03), (2.6, 0.2, 0.01), mat("ligne", (240, 240, 230), 0.6))
    for s in (1, -1):
        box((0, s * 5.5, 0.1), (300, 3, 0.2), mat("trottoir", (185, 185, 190), 0.8), 0.02)
    pal = [(230, 110, 90), (250, 210, 120), (110, 160, 230), (240, 240, 235), (160, 120, 220), (100, 200, 170)]
    for k, x in enumerate(range(-42, 43, 12)):
        for s in (1, -1):
            h = R.choice([6, 8, 10, 12]); c = pal[(k + (s > 0) * 3) % 6]
            box((x, s * 13, h / 2), (10, 10, h), mat("bat" + str(c), c, 0.85), 0.1)
            for f in range(int(h // 3)):
                for i in (-3, 0, 3):
                    box((x + i, s * 7.95, 1.8 + f * 3), (1.6, 0.1, 1.6), mat("vitre", (150, 200, 240), 0.1, metal=0.3), 0)
    for x in range(-40, 41, 10):
        _arbre(x + 5, 7.5, 0.8); _arbre(x, -7.5, 0.8)
    return {"centre": (0, 0), "gauche": (-3, -1), "droite": (3, -1), "trottoir": (0, -5.5), "loin": (0, 4)}


def ecole():
    _monde((200, 220, 255), 0.6, 2.0)
    sol = mat("parquet", (200, 160, 110), 0.7); mur = mat("mur", (235, 225, 200), 0.9)
    box((0, 0, -0.05), (16, 14, 0.1), sol)
    box((0, 7, 3), (16, 0.3, 6), mur); box((-8, 0, 3), (0.3, 14, 6), mur); box((8, 0, 3), (0.3, 14, 6), mur)
    box((0, 6.8, 3.0), (7, 0.1, 2.6), mat("tableau", (40, 80, 60), 0.8), 0.02)
    box((0, 6.75, 1.6), (7.2, 0.3, 0.12), mat("bois", (150, 100, 60), 0.7), 0.02)
    for x in (-5, 5):
        for z in (2.5,):
            box((7.85, x * 0.8, 3.2), (0.1, 2.5, 2.2), mat("fenetre", (190, 230, 255), 0.1, 1.5), 0)
    bpy.ops.object.light_add(type='AREA', location=(0, -2, 5.8)); L = bpy.context.object.data; L.energy = 900; L.size = 8
    bureau = mat("bureau", (120, 170, 220), 0.5); pied = mat("pied", (80, 80, 90), 0.4, metal=0.5)
    for i in (-4, 0, 4):
        for j in (-3.5, -1, 1.5):
            box((i, j, 0.8), (1.8, 1.0, 0.1), bureau, 0.02)
            for dx in (-0.8, 0.8):
                box((i + dx, j, 0.4), (0.08, 0.8, 0.8), pied)
    box((0, 5.2, 0.85), (2.6, 1.2, 0.12), mat("bureauprof", (150, 100, 60), 0.6), 0.03)
    box((0, 5.2, 0.42), (2.5, 1.1, 0.8), mat("bureauprof", (150, 100, 60), 0.6), 0.03)
    _livres(-0.8, 5.2, 0.91, 4); box((0.7, 5.0, 0.95), (0.5, 0.35, 0.08), mat("cahier", (240, 240, 235), 0.7), 0.01)
    sphere((1.0, 5.4, 1.0), 0.09, mat("pomme", (220, 40, 40), 0.4))
    for k in range(-6, 7):  # lattes de parquet
        box((k * 1.2, 0, 0.002), (0.02, 14, 0.004), mat("joint", (150, 115, 80), 0.8))
    box((0, 6.84, 0.1), (16, 0.04, 0.2), mat("plinthe", (120, 90, 60), 0.6)); box((-7.84, 0, 0.1), (0.04, 14, 0.2), mat("plinthe", (120, 90, 60), 0.6))
    craie = mat("craie", (245, 245, 245), 0.6, 0.4)
    for k in range(4): box((-2.6 + k * 0.5 + R.uniform(0, 0.2), 6.74, 3.6 - k * 0.35), (R.uniform(0.6, 1.4), 0.01, 0.06), craie)
    box((1.6, 6.74, 3.0), (1.2, 0.01, 0.06), craie); box((1.6, 6.74, 2.6), (0.9, 0.01, 0.06), craie)
    _horloge(-5.5, 6.82, 4.6)
    for i, c in enumerate([(240, 180, 60), (90, 170, 230), (230, 100, 120)]):
        _affiche(4.6 + i * 1.1, 6.83, 3.4, c, w=0.8, h=1.0)
    _etagere(-7.6, 3.5, True, 3.0); _etagere(-7.6, -1.0, True, 3.0); _plante(6.8, 5.8, 1.2); _plante(-6.8, -5.5, 1.1)
    for i in (-4, 0, 4):
        for j in (-3.5, -1, 1.5):
            _chaise(i - 0.45, j - 0.75); _chaise(i + 0.45, j - 0.75, (90, 140, 220))
            box((i + R.uniform(-0.6, 0.6), j + R.uniform(-0.2, 0.2), 0.87), (0.45, 0.32, 0.04), mat("cahierb", (R.choice([(240, 240, 235), (250, 220, 120), (170, 210, 250)])), 0.7), 0.005, rot=(0, 0, R.uniform(-0.4, 0.4)))
            box((i + R.uniform(-0.5, 0.5), j + 0.3, 0.87), (0.25, 0.03, 0.03), mat("crayon", (250, 200, 40), 0.5), 0, rot=(0, 0, R.uniform(0, 3)))
    for x in (-4, 0, 4):
        for y in (-3, 1.5): _plafonnier(x, y, 5.9)
    return {"centre": (0, 0.2), "tableau": (0, 5.8), "prof": (1.6, 5.0), "rang1": (-2, -0.2), "rang2": (2, -0.2), "fond": (0, -5)}


def maison():
    _monde((255, 230, 200), 0.5, 1.5)
    box((0, 0, -0.05), (14, 12, 0.1), mat("sol", (170, 130, 100), 0.7))
    mur = mat("murmaison", (250, 225, 210), 0.9)
    box((0, 6, 3), (14, 0.3, 6), mur); box((-7, 0, 3), (0.3, 12, 6), mur); box((7, 0, 3), (0.3, 12, 6), mur)
    box((0, 0, 0.02), (6, 4, 0.03), mat("tapis", (200, 80, 90), 0.9))
    c = mat("canape", (80, 110, 180), 0.8)
    box((0, 3.6, 0.5), (4.5, 1.2, 0.6), c, 0.1); box((0, 4.2, 1.1), (4.5, 0.4, 1.2), c, 0.1)
    box((-4.5, -0.5, 1.4), (0.3, 3.0, 1.8), mat("tv", (20, 20, 25), 0.2), 0.03)
    box((-4.38, -0.5, 1.4), (0.05, 2.7, 1.55), mat("ecran", (120, 190, 255), 0.2, 2.0), 0)
    box((5.5, 4.5, 1.2), (1.2, 1.2, 2.4), mat("frigo", (240, 240, 245), 0.3), 0.05)
    box((6.85, -1, 3.2), (0.1, 3, 2.2), mat("fenetremaison", (255, 220, 170), 0.1, 2.0), 0)
    bpy.ops.object.light_add(type='AREA', location=(0, 0, 5.6)); L = bpy.context.object.data; L.energy = 700; L.size = 6
    return {"centre": (0, 0), "canape": (0, 3.2), "tv": (-3.2, -0.5), "porte": (4, -4), "cuisine": (4.5, 3)}


def mystere():
    _monde((20, 25, 50), 0.25, 0.6, (1.1, 0.0, -0.8), (150, 170, 255))
    box((0, 0, -0.05), (200, 200, 0.1), mat("solnuit", (35, 45, 40), 0.95))
    for k in range(40):
        x, y = R.uniform(-30, 30), R.uniform(4, 40)
        if abs(x) > 3 or y > 10:
            _arbre(x, y, R.uniform(0.9, 1.6), (40, 70, 50))
    for x in (-12, 12):
        for y in (-6, 0):
            _arbre(x + R.uniform(-2, 2), y, 1.2, (40, 70, 50))
    m = mat("manoir", (70, 60, 75), 0.9)
    box((0, 22, 5), (12, 8, 10), m, 0.1); box((0, 22, 11), (8, 6, 2), m, 0.1)
    for x in (-3, 3):
        box((x, 17.95, 6), (1.4, 0.1, 2), mat("fenetrenuit", (255, 200, 90), 0.3, 6.0), 0)
    sphere((-15, 50, 30), 3, mat("lune", (240, 240, 255), 0.5, 4.0), seg=16)
    bpy.ops.object.light_add(type='POINT', location=(0, -2, 3)); L = bpy.context.object.data; L.energy = 400; L.color = srgb((180, 200, 255))
    return {"centre": (0, 0), "gauche": (-2.5, 0), "droite": (2.5, 0), "chemin": (0, 8), "manoir": (0, 15)}


DECORS = {"ville": ville, "ecole": ecole, "maison": maison, "mystere": mystere}
