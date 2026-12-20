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
    if kind == "gros":
        tz = 2.05 * (persos[noms[0]].t if noms and noms[0] in persos else 1.0)
        dist, h, z = 1.9 * push, tz + 0.05, tz - 0.05
    elif kind == "moyen":
        dist, h, z = (3.6 + span * 1.6) * push, 1.9, 1.5
    elif kind == "plongee":
        dist, h, z = 6.5 * push, 6.0, 1.0
    else:  # large
        dist, h, z = (6.5 + span * 1.5) * push, 2.6, 1.3
    cam.location = (c.x, c.y - dist, h)
    d = Vector((c.x, c.y, z)) - cam.location
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()


def construire(scn):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    pl = decors.DECORS[scn["decor"]]()
    persos = {a: Perso(json.load(open(os.path.join(RACINE, "personnages", a + ".json")))) for a in scn["personnages"]}
    bpy.ops.object.camera_add(); cam = bpy.context.object; cam.data.lens = 26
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
    t0 = time.time()
    for f in frames:
        out = os.path.join(a.sortie, f"f{f:05d}.png")
        if os.path.exists(out) and not a.apercu:
            continue  # reprise possible après une coupure
        poser(scn, tim, et, persos, cam, f)
        sc.render.filepath = out; bpy.ops.render.render(write_still=True)
    print(json.dumps({"images": len(frames), "secondes": round(time.time() - t0, 1), "total_images": n}), flush=True)


if __name__ == "__main__":
    main()
