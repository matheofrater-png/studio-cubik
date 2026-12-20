"""Construit prompts (image + mouvement) et storyboard lisible depuis histoires/<id>/histoire.json.
Usage : python outils/storyboard.py histoires/<id> [dossier_sortie_md]"""
import json, sys, pathlib
CADRAGE = {"très gros plan": "extreme close-up", "gros plan": "close-up", "plan moyen": "medium shot",
           "plan large": "wide shot", "plan très large": "extreme wide shot", "contre-plongée": "low angle",
           "plongée": "high angle", "macro": "macro insert shot", "insert": "insert shot"}
def en(cadrage):
    res, reste = [], cadrage
    for k in sorted(CADRAGE, key=len, reverse=True):
        if k in reste: res.append(CADRAGE[k]); reste = reste.replace(k, "")
    return ", ".join(res) or cadrage
def main(dossier, sortie=None):
    d = pathlib.Path(dossier); h = json.load(open(d / "histoire.json"))
    P, D = h["personnages"], h["decors"]
    cles = ["n", "duree", "visuel", "persos", "decor", "cadrage", "camera", "action", "emotion", "dialogue", "sfx", "transition"]
    plans = [dict(zip(cles, p)) for p in h["storyboard_p1"]]
    out = []
    for p in plans:
        persos = [x for x in p["persos"].split(",") if x]
        desc = "; ".join(f"{P[x]['nom']}: {P[x]['desc']}" for x in persos)
        p["prompt_image"] = f"{h['style']}. {en(p['cadrage'])}. Scene: {p['visuel']} (FR). Setting: {D[p['decor']]}. Characters: {desc or 'none'}. Mood: {p['emotion']}."
        p["prompt_video"] = f"{p['camera']}; {p['action']}; expression: {p['emotion']}; {p['duree']}s, smooth natural motion, keep character design identical to the reference image."
        p["refs"] = [f"refs/{x}.png" for x in persos] + [f"refs/decor_{p['decor']}.png"]
        out.append(p)
    json.dump(out, open(d / "plans_p1.json", "w"), ensure_ascii=False, indent=1)
    md = [f"# {h['titre']} : storyboard partie 1", "", f"{len(out)} plans, {sum(p['duree'] for p in out):.0f} s.", "",
          "| # | Durée | Visuel | Persos | Décor | Cadrage | Caméra | Action | Émotion | Dialogue | Sons | Transition |", "|" + "---|" * 12]
    for p in out:
        md.append("| " + " | ".join(str(p[k]).replace("|", "/") for k in cles) + " |")
    (pathlib.Path(sortie) if sortie else d).joinpath("storyboard_p1.md").write_text("\n".join(md) + "\n")
    print(len(out), "plans", sum(p["duree"] for p in out), "s")
if __name__ == "__main__":
    main(*sys.argv[1:])
