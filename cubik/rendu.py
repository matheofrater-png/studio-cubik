import math, shutil
"""Scénario JSON -> images PNG 9:16 (Blender/Cycles, sans écran).

python -m cubik.rendu scenarios/ID.json rendus/ID/images [--timing rendus/ID/timing.json] [--debut N --fin N] [--apercu]
Le timing (durée de chaque plan + ouverture de bouche par image) vient de l'étape voix ; sans lui, durée estimée.
"""
import argparse, json, math, os, sys, time
import bpy
from mathutils import Vector
from .lib import Perso
from . import decors

FPS = 24
RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def duree_estimee(p):
    return p.get("duree") or max(1.6, len(p.get("texte", "").split()) / 2.7 + 0.4)


def timing_par_defaut(scn):
    t, plans = 0.0, []
    for p in scn["plans"]:
        d = duree_estimee(p); plans.append({"debut": t, "fin": t + d, "bouche": []}); t += d
    return {"plans": plans, "total": t}


def place(pl, v):
    return tuple(v) if isinstance(v, (list, tuple)) else pl.get(v, (0, 0))


def etats(scn, pl):
    """Position de départ/arrivée et réglages de chaque acteur pour chaque plan (l'état persiste d'un plan à l'autre)."""
    cur = {a: {"pos": pl.get(["gauche", "centre", "droite", "fond"][k % 4], (k * 1.5 - 2, 0)), "emotion": "neutre"}
           for k, a in enumerate(scn["personnages"])}
    out = []
    for p in scn["plans"]:
        e = {}
        for a in scn["personnages"]:
            c = dict(cur[a]); d = p.get("acteurs", {}).get(a, {})
            if "place" in d:
                c["pos"] = place(pl, d["place"])
            dep = c["pos"]; arr = place(pl, d["vers"]) if "vers" in d else dep
            c["emotion"] = d.get("emotion", c["emotion"])
            e[a] = {"de": dep, "a": arr, "emotion": c["emotion"], "geste": d.get("geste"), "cache": d.get("cache", False)}
            c["pos"] = arr; cur[a] = c
        out.append(e)
    return out


def camera(cam, preset, acteurs, persos, u):
    """Plans de caméra simples ; u (0..1) = avancement dans le plan pour un léger travelling avant."""
    kind, _, cible = preset.partition(":")
    noms = [n for n in cible.split(",") if n] or list(acteurs)
    pts = [Vector((*persos[n].root.location[:2], 0)) for n in noms if n in persos]
    c = sum(pts, Vector((0, 0, 0))) / max(1, len(pts))
    span = max([(p - c).length for p in pts] + [0.5])
    push = 1 - 0.08 * u
    tz = 2.05 * (persos[noms[0]].t if noms and noms[0] in persos else 1.0)
    dx = 0.0
    if kind == "gros":  # gros plan visage, objectif long, fond flou
        lens, f, dist, h, z, dx = 50, 2.0, 3.0 * push, tz + 0.05, tz - 0.08, 0.35
    elif kind == "contre":  # contre-plongée héroïque
        lens, f, dist, h, z = 30, 2.8, 2.6 * push, 0.7, tz - 0.3
    elif kind == "moyen":
        lens, f, dist, h, z, dx = 35, 3.5, (4.4 + span * 2.0) * push, 1.35, 1.25, 0.3
    elif kind == "plongee":
        lens, f, dist, h, z = 28, 8.0, 6.5 * push, 6.0, 1.0
    else:  # large
        lens, f, dist, h, z = 26, 6.0, (6.5 + span * 1.5) * push, 2.6, 1.3
    cam.data.lens = lens
    ang = 0.0
    if kind == "moyen" and len(pts) > 1 and span > 0.8:  # plan en biais : les deux persos se rapprochent à l'image
        ang = math.acos(min(1.0, 0.8 / span)) * (1 if (pts[0].x - pts[-1].x) < 0 else -1)
        dist, dx = 5.2 * push, 0.0
    cam.location = (c.x + dx + math.sin(ang) * dist, c.y - math.cos(ang) * dist, h)
    cible_v = Vector((c.x, c.y, z)); d = cible_v - cam.location
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    cam.data.dof.use_dof = True; cam.data.dof.focus_distance = d.length; cam.data.dof.aperture_fstop = f
    cam.data.clip_start = max(0.1, d.length - 1.6) if kind in ("gros", "contre") else 0.1
    # Plans moyens : masquer les meubles du décor entre la caméra et les personnages (sol et murs gardés)
    vd = d.normalized()
    for o in bpy.data.objects:
        dm = sorted(o.dimensions)
        if o.type != 'MESH' or o.parent is not None or dm[1] > 6:  # sols et murs gardés
            continue
        r = o.location - cam.location; along = r.dot(vd); lat = (r - vd * along).length
        o.hide_render = -dm[2] / 2 < along < d.length - 1.0 and lat < 1.5 + dm[2] / 2
    rim = bpy.data.objects.get("rim")
    if rim:  # contre-jour qui détache les personnages du fond
        rim.location = (c.x - 1.0, c.y + 2.2, 3.2)
        rim.rotation_euler = (Vector((c.x, c.y, 1.2)) - rim.location).to_track_quat('-Z', 'Y').to_euler()


def construire(scn):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    pl = decors.DECORS[scn["decor"]]()
    if scn.get("noel"):  # habillage de saison : sapin + cadeau (place « cadeau »)
        n = scn["noel"] if isinstance(scn["noel"], dict) else {}
        decors.noel(*n.get("sapin", (-5.0, 3.5)), cadeau=tuple(n.get("cadeau", (-3.6, 2.6))))
        c = n.get("cadeau", (-3.6, 2.6)); pl["sapin"] = (c[0] + 1.0, c[1] - 1.0)
    def fiche(a):  # fiche fixe du personnage + tenue de scène éventuelle (ex. bonnet de Noël), jamais d'autre changement
        f = json.load(open(os.path.join(RACINE, "personnages", a + ".json")))
        f["accessoires"] = f.get("accessoires", []) + scn.get("tenues", {}).get(a, [])
        return f
    persos = {a: Perso(fiche(a)) for a in scn["personnages"]}
    bpy.ops.object.camera_add(); cam = bpy.context.object; cam.data.lens = 26
    bpy.ops.object.light_add(type='AREA'); r = bpy.context.object; r.name = "rim"
    r.data.energy = 350; r.data.size = 1.5; r.data.color = (1.0, 0.85, 0.7)
    sc = bpy.context.scene; sc.camera = cam
    return pl, persos, cam, sc


def regler(sc, apercu):
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"
    sc.cycles.samples = 4 if apercu else int(os.environ.get("SPP", 8))
    sc.cycles.use_denoising = True; sc.cycles.use_adaptive_sampling = True
    sc.cycles.max_bounces = 3; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 1; sc.cycles.transmission_bounces = 0
    sc.render.use_persistent_data = True
    w = 270 if apercu else int(os.environ.get("W", 540))
    sc.render.resolution_x, sc.render.resolution_y = w, w * 16 // 9
    sc.render.image_settings.file_format = "PNG"
    sc.view_settings.view_transform = "AgX"
    try: sc.view_settings.look = "AgX - Medium High Contrast"
    except TypeError: pass


def poser(scn, tim, et, persos, cam, f):
    t = f / FPS
    i = next((k for k, p in enumerate(tim["plans"]) if t < p["fin"]), len(tim["plans"]) - 1)
    P, T, E = scn["plans"][i], tim["plans"][i], et[i]
    d = max(0.01, T["fin"] - T["debut"]); u = min(1.0, (t - T["debut"]) / d)
    for a, pr in persos.items():
        s = E[a]
        if s["cache"]:
            pr.root.location = (0, 0, -50); continue
        de, ar = Vector((*s["de"], 0)), Vector((*s["a"], 0))
        bouge = (ar - de).length > 0.05
        m = min(1.0, u / 0.7) if bouge else 1.0
        pos = de.lerp(ar, m * m * (3 - 2 * m))
        yaw = math.atan2(-(ar - de).x, (ar - de).y) + math.pi if bouge and m < 1 else 0.0
        g = s["geste"]
        parle = 0.0
        if P.get("perso") == a:
            b = T.get("bouche") or []
            k = f - int(T["debut"] * FPS)
            parle = b[k] if 0 <= k < len(b) else (0.5 + 0.5 * math.sin(t * 22)) * (0.15 < u < 0.92)
        pr.pose(pos.x, pos.y, yaw, t=t, marche=1.0 if bouge and m < 1 else 0.0, emotion=s["emotion"], parle=parle,
                bras={"bras": 1, "peur": -1}.get(g, 0), saut=min(1.0, (t - T["debut"]) / 0.45) if g == "saut" and t - T["debut"] < 0.45 else 0.0,
                tremble=1.0 if g == "peur" else 0.0, regarde=0.0)
    camera(cam, P.get("cam", "large"), [a for a in persos if not E[a]["cache"]], persos, u)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("scenario"); ap.add_argument("sortie")
    ap.add_argument("--timing"); ap.add_argument("--debut", type=int, default=0); ap.add_argument("--fin", type=int, default=10 ** 6)
    ap.add_argument("--apercu", action="store_true", help="petites images, 1 image par plan (milieu)")
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])
    scn = json.load(open(a.scenario))
    tim = json.load(open(a.timing)) if a.timing and os.path.exists(a.timing) else timing_par_defaut(scn)
    pl, persos, cam, sc = construire(scn); regler(sc, a.apercu)
    et = etats(scn, pl)
    os.makedirs(a.sortie, exist_ok=True)
    n = int(math.ceil(tim["total"] * FPS))
    frames = [int((p["debut"] + p["fin"]) / 2 * FPS) for p in tim["plans"]] if a.apercu else range(max(0, a.debut), min(n, a.fin))
    pas = 1 if a.apercu else int(os.environ.get("PAS", 1))  # PAS=2 : animation à 12 i/s (style « on twos »), 2x moins de calcul
    t0 = time.time()
    for f in frames:
        out = os.path.join(a.sortie, f"f{f:05d}.png")
        if f % pas:
            continue
        if not (os.path.exists(out) and not a.apercu):  # reprise possible après une coupure
            poser(scn, tim, et, persos, cam, f)
            sc.render.filepath = out; bpy.ops.render.render(write_still=True)
        for k in range(1, pas):  # images intermédiaires = copie de l'image calculée
            if f + k < n and not os.path.exists(os.path.join(a.sortie, f"f{f + k:05d}.png")):
                shutil.copyfile(out, os.path.join(a.sortie, f"f{f + k:05d}.png"))
    print(json.dumps({"images": len(frames), "secondes": round(time.time() - t0, 1), "total_images": n}), flush=True)


if __name__ == "__main__":
    main()
