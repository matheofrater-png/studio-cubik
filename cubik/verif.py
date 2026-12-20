"""Vérifie un scénario avant de le pousser : python -m cubik.verif scenarios/X.json"""
import json, os, sys
from .decors import DECORS
from .lib import EMOTIONS
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLACES = {"ecole": "centre tableau prof rang1 rang2 fond", "ville": "centre gauche droite trottoir loin",
          "maison": "centre canape tv porte cuisine", "mystere": "centre gauche droite chemin manoir"}
def verif(s):
    e = []
    if s.get("decor") not in DECORS: e.append(f"décor inconnu {s.get('decor')}")
    for p in s.get("personnages", []):
        if not os.path.exists(f"{R}/personnages/{p}.json"): e.append(f"personnage inconnu {p}")
    if not s.get("plans"): e.append("aucun plan")
    elif not s["plans"][0].get("ecran"): e.append("plan 1 sans texte d'accroche")
    mots = 0
    for i, p in enumerate(s.get("plans", [])):
        mots += len(p.get("texte", "").split())
        if p.get("perso") not in s.get("personnages", []) + ["narrateur", None]: e.append(f"plan {i}: perso {p.get('perso')} absent")
        for a, d in p.get("acteurs", {}).items():
            if a not in s.get("personnages", []): e.append(f"plan {i}: acteur {a} absent")
            if d.get("emotion") and d["emotion"] not in EMOTIONS: e.append(f"plan {i}: émotion {d['emotion']}")
            for k in ("place", "vers"):
                v = d.get(k)
                if isinstance(v, str) and v not in PLACES.get(s.get("decor"), "").split(): e.append(f"plan {i}: place {v}")
        if len(p.get("ecran", "").split()) > 6: e.append(f"plan {i}: texte écran > 6 mots")
    if not 55 <= mots <= 110: e.append(f"{mots} mots : viser 60-95 pour ~30 s")
    if len(s.get("publication", {}).get("hashtags", [])) > 5: e.append("plus de 5 hashtags")
    return e
if __name__ == "__main__":
    import bpy  # noqa: vérifie aussi que bpy est installé
    err = verif(json.load(open(sys.argv[1]))); print(json.dumps({"ok": not err, "erreurs": err}, ensure_ascii=False)); sys.exit(1 if err else 0)
