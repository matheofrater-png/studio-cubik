# Primitives Blender + personnage cubique (style « avatar en blocs », sans aucun élément officiel Roblox).
import bpy, random, math
from mathutils import Matrix

MATS = {}


def srgb(c):
    f = lambda x: x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4
    return tuple(f(v / 255.0) for v in c)


def mat(name, col, rough=0.6, emit=0.0, metal=0.0):
    key = (name, tuple(col), rough, emit, metal)
    if key in MATS:
        return MATS[key]
    m = bpy.data.materials.new(name)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*srgb(col), 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*srgb(col), 1)
        b.inputs["Emission Strength"].default_value = emit
    MATS[key] = m
    return m


def _link(o, m, parent, bevel=0.0):
    o.data.materials.append(m)
    if bevel:
        bv = o.modifiers.new("bv", "BEVEL"); bv.width = bevel; bv.segments = 2
    if parent:
        _parent(o, parent)
    return o


def _wloc(p):
    # À la construction, chaque objet est posé en coordonnées monde : sa location est sa position monde.
    return tuple(p.location)


def _parent(o, parent):
    # Les objets sont créés en coordonnées monde : on compense la position du parent (pas de rotation à la construction).
    o.parent = parent
    wx, wy, wz = _wloc(parent)
    o.matrix_parent_inverse = Matrix.Translation((-wx, -wy, -wz))


def box(loc, size, m, bevel=0.0, parent=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object; o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return _link(o, m, parent, bevel)


def sphere(loc, r, m, parent=None, seg=12):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=seg, ring_count=max(6, seg // 2))
    bpy.ops.object.shade_smooth()
    return _link(bpy.context.object, m, parent)


def cyl(loc, r, h, m, parent=None, rot=(0, 0, 0), v=16):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=loc, rotation=rot, vertices=v)
    return _link(bpy.context.object, m, parent)


def empty(loc, parent=None, name="e"):
    o = bpy.data.objects.new(name, None); o.location = loc
    bpy.context.collection.objects.link(o)
    if parent:
        _parent(o, parent)
    return o


# Émotions : (sourire 1/-1, sourcils, ouverture bouche, taille des yeux)
EMOTIONS = {
    "neutre": (0.3, 0.0, 0.0, 1.0), "joie": (1, 0.0, 0.2, 1.0), "rire": (1, 0.2, 0.8, 0.6),
    "triste": (-1, 0.5, 0.0, 0.9), "colere": (-0.6, -0.6, 0.15, 0.9), "peur": (-0.8, 0.7, 0.6, 1.4),
    "surpris": (0.0, 0.7, 0.9, 1.5), "malin": (0.8, -0.4, 0.0, 0.8),
}


class Perso:
    """Personnage cubique piloté par pose(). Fiche : voir personnages/*.json."""

    def __init__(self, f):
        n = f["id"]; self.f = f
        self.root = empty((0, 0, 0), name=n)
        mS, mP = mat(n + "s", f["haut"], 0.7), mat(n + "p", f["bas"], 0.8)
        mH, mK = mat(n + "h", f["cheveux"], 0.5), mat(n + "k", f["peau"], 0.45)
        sh = mat("shoe" + n, f.get("chaussures", (240, 240, 245)), 0.4)
        t = f.get("taille", 1.0); self.t = t
        self.legL = empty((-0.17, 0, 0.95), self.root); box((-0.17, 0, 0.5), (0.3, 0.32, 0.9), mP, 0.03, self.legL)
        self.legR = empty((0.17, 0, 0.95), self.root); box((0.17, 0, 0.5), (0.3, 0.32, 0.9), mP, 0.03, self.legR)
        for L, x in ((self.legL, -0.17), (self.legR, 0.17)):
            box((x, -0.03, 0.06), (0.32, 0.4, 0.13), sh, 0.03, L)
        self.body = empty((0, 0, 0.95), self.root, "body")
        box((0, 0, 1.36), (0.7, 0.36, 0.82), mS, 0.04, self.body)
        D = f.get("details", {})
        if D.get("semelle"):  # chaussures bicolores : semelle claire
            for L, x in ((self.legL, -0.17), (self.legR, 0.17)):
                box((x, -0.03, 0.015), (0.34, 0.42, 0.04), mat(n + "sem", D["semelle"], 0.6), 0.01, L)
        if D.get("ceinture"):
            box((0, 0, 0.97), (0.72, 0.38, 0.07), mat(n + "cein", D["ceinture"], 0.5), 0.01, self.body)
            box((0, -0.195, 0.97), (0.1, 0.01, 0.06), mat("boucle", (200, 200, 205), 0.3, metal=0.9), 0, self.body)
        if D.get("veste"):  # veste ouverte : deux pans + col
            mV = mat(n + "veste", D["veste"], 0.75)
            for x in (-0.24, 0.24):
                box((x, -0.005, 1.36), (0.24, 0.38, 0.84), mV, 0.03, self.body)
            box((0, 0.02, 1.79), (0.6, 0.36, 0.08), mV, 0.03, self.body)
        if D.get("sweat"):  # sweat à capuche : capuche, cordons, poche ventrale, emblème couronne
            mSw = mat(n + "sweatp", [max(0, c - 25) for c in f["haut"]], 0.85)
            box((0, 0.22, 1.86), (0.62, 0.2, 0.22), mS, 0.08, self.body)          # capuche repliée
            box((0, 0.0, 1.8), (0.5, 0.38, 0.1), mS, 0.05, self.body)             # col
            blanc = mat("blanc" + n, (245, 245, 245), 0.5)
            for x in (-0.08, 0.08):
                box((x, -0.19, 1.62), (0.025, 0.02, 0.26), blanc, 0, self.body)
                box((x, -0.19, 1.48), (0.04, 0.03, 0.04), mat("embout", (230, 230, 230), 0.3, metal=0.5), 0.005, self.body)
            box((0, -0.185, 1.12), (0.44, 0.02, 0.2), mSw, 0.02, self.body)       # poche kangourou
            box((0, 0, 0.98), (0.72, 0.38, 0.08), mSw, 0.02, self.body)           # bas côtelé
            e = D.get("embleme", (245, 245, 245)); mE2 = mat(n + "emb", e, 0.5)
            cx, cz = 0.22, 1.55
            box((cx, -0.19, cz), (0.13, 0.015, 0.04), mE2, 0, self.body)
            for dx, hgt in ((-0.05, 0.07), (0.0, 0.09), (0.05, 0.07)):
                box((cx + dx, -0.19, cz + 0.02 + hgt / 2), (0.035, 0.015, hgt), mE2, 0, self.body, rot=(0, 0.0, 0))
        if D.get("bande"):  # bande horizontale sur le t-shirt
            box((0, 0, 1.42), (0.71, 0.37, 0.1), mat(n + "bande", D["bande"], 0.6), 0.01, self.body)
        if D.get("poches"):
            for x in (-0.17, 0.17):
                box((x, -0.165, 0.82), (0.14, 0.01, 0.12), mat(n + "poche", D["poches"], 0.8), 0, self.body)
        if f.get("logo"):
            box((0, -0.185, 1.45), (0.22, 0.01, 0.22), mat(n + "logo", f["logo"], 0.5), 0, self.body)
        mA = mat(n + "veste", D["veste"], 0.75) if D.get("veste") else mS
        self.armL = empty((-0.47, 0, 1.7), self.body); box((-0.47, 0, 1.35), (0.24, 0.3, 0.74), mA, 0.03, self.armL)
        box((-0.47, 0, 0.95), (0.22, 0.26, 0.14), mK, 0.03, self.armL)
        self.armR = empty((0.47, 0, 1.7), self.body); box((0.47, 0, 1.35), (0.24, 0.3, 0.74), mA, 0.03, self.armR)
        box((0.47, 0, 0.95), (0.22, 0.26, 0.14), mK, 0.03, self.armR)
        self.head = empty((0, 0, 1.78), self.body, "head")
        if f.get("tete") == "cube":  # tête cubique (bible graphique Léo & Sam)
            hd = box((0, 0, 2.08), (0.64, 0.6, 0.58), mK, 0, self.head)
            bv = hd.modifiers.new("bv", "BEVEL"); bv.width = 0.07; bv.segments = 4; bv.limit_method = 'NONE'
        else:
            hd = cyl((0, 0, 2.06), 0.32, 0.52, mK, self.head, v=32)
            bv = hd.modifiers.new("bv", "BEVEL"); bv.width = 0.12; bv.segments = 5; bv.limit_method = 'NONE'
        bpy.ops.object.shade_smooth()
        self._coiffure(f.get("coiffure", "court"), mH)
        mE = mat("eye", (15, 15, 20), 0.25)
        self.eyes = []
        for x in (-0.11, 0.11):
            e = sphere((x, -0.29, 2.1), 0.05, mE, self.head, 12); e.scale = (0.8, 0.5, 1.45); self.eyes.append(e)
            sphere((x + 0.014, -0.315, 2.125), 0.013, mat("eyeh", (255, 255, 255), 0.2, 2.0), self.head, 8)
        self.brows = [box((x, -0.325, 2.21), (0.11, 0.02, 0.025), mH, 0, self.head) for x in (-0.11, 0.11)]
        mM = mat("mouth", (40, 20, 25), 0.5)
        self.mouth = box((0, -0.33, 1.95), (0.09, 0.02, 0.035), mM, 0, self.head)
        self.corners = []
        for k, x in enumerate((-0.045, 0.045)):
            e = empty((x, -0.33, 1.95), self.head)
            box((x + (-0.04 if k == 0 else 0.04), -0.33, 1.95), (0.08, 0.02, 0.03), mM, 0, e); self.corners.append(e)
        self.grin = empty((0, -0.33, 1.96), self.head)  # grand sourire ouvert (joie, rire)
        box((0, -0.33, 1.96), (0.2, 0.02, 0.1), mat("grin", (60, 15, 25), 0.5), 0.01, self.grin)
        box((0, -0.335, 1.995), (0.17, 0.02, 0.025), mat("dents", (250, 250, 250), 0.4), 0, self.grin)
        box((0, -0.335, 1.93), (0.11, 0.02, 0.035), mat("langue", (235, 95, 100), 0.5), 0.01, self.grin)
        self.grin.scale = (1, 1, 0.01)
        if f.get("brosses"):  # sourcils épais
            for b in self.brows: b.scale = (1.3, 1, 1.8)
        self.acc = [self._accessoire(a) for a in f.get("accessoires", [])]
        self.root.scale = (t, t, t)

    def _coiffure(self, c, m):
        h = self.head
        if c == "chauve":
            return
        cap = sphere((0, 0.04, 2.28), 0.36, m, h, 24); cap.scale = (1.02, 1.0, 0.42)
        if c in ("long", "queue"):
            box((0, 0.22, 2.0), (0.62, 0.16, 0.62 if c == "long" else 0.3), m, 0.05, h)
        if c == "queue":
            box((0, 0.36, 1.9), (0.14, 0.14, 0.4), m, 0.04, h)
        if c == "pique":
            for k in range(5):
                box((-0.24 + k * 0.12, 0.0, 2.42), (0.1, 0.3, 0.2), m, 0.02, h, rot=(0.3, 0, 0))
        if c == "bataille":  # cheveux bruns en bataille : calotte + mèches inclinées
            rr = random.Random(self.f["id"])
            box((0, 0.03, 2.36), (0.68, 0.66, 0.12), m, 0.04, h)
            box((0, 0.28, 2.15), (0.68, 0.12, 0.42), m, 0.03, h)
            for k in range(22):
                a = rr.uniform(0, 2 * math.pi); r = rr.uniform(0.05, 0.3)
                x, y = r * math.cos(a), r * math.sin(a) * 0.9
                box((x, y, 2.4 + rr.uniform(0, 0.04)), (rr.uniform(0.12, 0.2), rr.uniform(0.1, 0.18), rr.uniform(0.08, 0.14)), m, 0.02, h,
                    rot=(rr.uniform(-0.6, 0.6), rr.uniform(-0.6, 0.6), rr.uniform(0, 3)))
            for k in range(7):  # frange sur le front
                x = -0.27 + k * 0.09
                box((x, -0.28, 2.31 - rr.uniform(0, 0.05)), (0.11, 0.1, 0.16), m, 0.02, h, rot=(0.3, rr.uniform(-0.4, 0.4), rr.uniform(-0.3, 0.3)))
            for sx in (-1, 1):  # côtés
                for k in range(3):
                    box((sx * 0.33, -0.12 + k * 0.15, 2.22), (0.08, 0.14, 0.22), m, 0.02, h, rot=(0, sx * 0.2, rr.uniform(-0.3, 0.3)))
            return
        if c == "court":  # coque arrière qui épouse la tête (pas de panneau plat)
            cyl((0, 0.06, 2.13), 0.335, 0.34, m, h, v=32)

    def _accessoire(self, a):
        h, n = self.head, self.f["id"]
        col = a.get("couleur", (30, 30, 35)); m = mat(n + a["type"], col, 0.5)
        if a["type"] == "bonnet_noel":  # réservé aux scènes de Noël
            rouge = mat("bonnetr", (210, 20, 30), 0.8); blanc = mat("bonnetb", (250, 250, 250), 0.95)
            box((0, 0, 2.42), (0.72, 0.68, 0.14), blanc, 0.06, h)
            box((0, 0.02, 2.6), (0.6, 0.56, 0.26), rouge, 0.08, h)
            box((0.12, 0.08, 2.78), (0.36, 0.34, 0.2), rouge, 0.06, h, rot=(0, 0.5, 0))
            return sphere((0.32, 0.1, 2.8), 0.1, blanc, h, 12)
        if a["type"] == "casquette":
            box((0, 0, 2.38), (0.68, 0.66, 0.14), m, 0.04, h)
            if a.get("logo"): box((0, -0.335, 2.38), (0.16, 0.01, 0.09), mat(n + "clogo", a["logo"], 0.5), 0, h)
            return box((0, -0.38, 2.32), (0.6, 0.3, 0.04), m, 0.01, h)
        if a["type"] == "lunettes":
            for x in (-0.11, 0.11):
                box((x, -0.33, 2.1), (0.17, 0.02, 0.14), mat("verre", (200, 230, 255), 0.1), 0, h)
            return box((0, -0.33, 2.14), (0.42, 0.02, 0.03), m, 0, h)
        if a["type"] == "sac":
            return box((0, 0.3, 1.35), (0.5, 0.25, 0.6), m, 0.04, self.body)
        if a["type"] == "capuche":
            return box((0, 0.25, 1.82), (0.6, 0.25, 0.25), m, 0.06, self.body)
        if a["type"] == "couronne":
            return box((0, 0, 2.45), (0.5, 0.5, 0.16), mat("or", (255, 200, 40), 0.3, metal=0.8), 0.02, h)

    def pose(self, x, y, yaw=0.0, t=0.0, marche=0.0, emotion="neutre", parle=0.0, bras=0.0, saut=0.0,
             regarde=0.0, assis=False, tremble=0.0, z=0.0):
        """parle : ouverture de bouche 0..1 (synchronisée sur la voix). bras : 0 repos, 1 levés, -1 mains devant (peur)."""
        sm, br, mo, ey = EMOTIONS.get(emotion, EMOTIONS["neutre"])
        jz = max(0.0, math.sin(min(1.0, saut) * math.pi)) * 1.0
        self.root.location = (x + math.sin(t * 40) * 0.02 * tremble, y, z + jz + abs(math.sin(t * 8)) * 0.05 * marche)
        self.root.rotation_euler = (0, 0, yaw)
        sw = math.sin(t * 8) * 0.6 * marche
        if assis:
            self.legL.rotation_euler = self.legR.rotation_euler = (-1.45, 0, 0)
        else:
            self.legL.rotation_euler = (sw, 0, 0); self.legR.rotation_euler = (-sw, 0, 0)
        up = 2.7 * max(0, bras) + (1.3 if bras < 0 else 0)
        wave = math.sin(t * 6) * 0.15 * (abs(bras) > 0)
        self.armL.rotation_euler = (-sw - up + wave, -0.3 * max(0, bras), 0)
        self.armR.rotation_euler = (sw - up - wave, 0.3 * max(0, bras), 0)
        self.head.rotation_euler = (-0.4 * regarde, 0, math.sin(t * 2.3) * 0.05)
        open_ = max(mo, parle)
        g = sm >= 0.9  # joie / rire : grand sourire
        self.grin.scale = (1, 1, (0.75 + 0.5 * open_) if g else 0.01)
        self.mouth.scale = (1.0, 1, 0.01 if g else 0.6 + open_ * 3.0)
        for k, c in enumerate(self.corners):
            c.rotation_euler = (0, (0.5 if k == 0 else -0.5) * sm, 0)
            c.scale = (1, 1, 1 if open_ < 0.3 and not g else 0.01)
        for k, b in enumerate(self.brows):
            b.rotation_euler = (0, (0.4 if k == 0 else -0.4) * br, 0)
        for e in self.eyes:
            e.scale = (0.8 * ey, 0.5, 1.45 * ey)
