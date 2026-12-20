# Détecteur de formats viraux : python3 detecteur.py [dossier]
# Lit releves/*.json + signaux.json + contraintes.json, calcule ce qui surperforme,
# écrit recette.json et rapport.md dans le dossier.
import json, glob, os, sys, math, statistics
from datetime import datetime, timezone

D = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
AGE_MIN = 3  # jours : une vidéo plus jeune n'a pas fini de monter, on l'écarte

MECANIQUES = {"moque_revanche", "regle_absurde", "perso_recurrent", "feuilleton", "participatif", "combat", "poursuite", "competition", "interdit"}
FORME = {"public_large", "histoire", "plus_d_une_minute", "sans_visage", "son_original"}
NOMS = {
    "regle_absurde": "règle absurde en 1re phrase (« Dans cette ville… »)",
    "perso_recurrent": "personnage récurrent", "feuilleton": "feuilleton à épisodes + cliffhanger",
    "participatif": "le public répond / vote en commentaire", "combat": "duel", "poursuite": "course-poursuite",
    "geant": "créature ou objet GÉANT", "monde_impossible": "monde impossible", "pouvoir": "pouvoirs attribués par une règle",
    "danger": "danger absurde (lave, mort…)", "injustice": "injustice (riches/pauvres, gagnant/perdant)",
    "noel": "thème Noël", "doux": "mignon / doux", "malchance": "petite malchance du quotidien",
    "horreur": "frisson / horreur légère", "reference_pop": "référence jeu / film", "aventure": "aventure",
    "pub": "contenu sponsorisé", "interdit": "un interdit absurde (« il est interdit de… »)", "argent": "argent / richesse",
    "ecran": "écrans / réseaux", "corps": "le corps change (cou, nez, jambes…)", "fete": "la fête", "competition": "compétition à un seul gagnant",
    "destin_enfance": "destin fixé dans l'enfance (« à 12 ans… »)", "jeu_video": "clin d'œil jeu vidéo", "mystere_ecole": "mystère collectif au lycée (tous les téléphones sonnent…)", "moque_revanche": "héros moqué → revanche", "public_large": "sujet vécu par presque tout le monde (TAM large)", "histoire": "narration (storytelling)", "plus_d_une_minute": "plus d'1 minute",
    "sans_visage": "sans visage", "son_original": "son original", "fruits_ia": "drames de fruits en IA",
    "ia_100": "animation 100 % IA",
}

def num(s):
    s = str(s).strip().replace(",", ".").replace(" ", "").replace("\u202f", "")
    m = 1
    if s[-1:] in "KkMm": m = 1e3 if s[-1] in "Kk" else 1e6; s = s[:-1]
    return float(s) * m

def date_id(vid):
    try: return datetime.fromtimestamp(int(vid) >> 32, tz=timezone.utc)
    except Exception: return None

# ---- 1. relevés. Deux formes acceptées :
#  releves/AAAA-MM-JJ.json (ancienne forme, tags à la main) et releves/AAAA-MM-JJ/<compte>.txt (une ligne : MM-JJ|vues|titre[|epingle])
#  Pour un compte, seul le relevé le plus récent compte (les vues ont été remises à jour).
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import tagger
CJ = json.load(open(os.path.join(D, "comptes.json")))["comptes"]
par_compte = {}; notes = []
for f in sorted(glob.glob(os.path.join(D, "releves", "*"))):
    if f.endswith(".json"):
        R = json.load(open(f)); dr = datetime.fromisoformat(R["date"]).replace(tzinfo=timezone.utc)
        notes.append(f"{R['date']} : {R.get('source', '')}")
        for c, info in R["comptes"].items():
            L = []
            for v in info["videos"]:
                vid, vues, titre, tg = v[:4]; dv = date_id(vid)
                L.append(dict(titre=titre, vues=num(vues), tags=set(tg) | tagger.tags(titre), date=dv,
                              age=(dr - dv).days if dv else None, epingle=len(v) > 4 and v[4] == "epingle"))
            par_compte[c] = (info, L)
    elif os.path.isdir(f):
        dr = datetime.fromisoformat(os.path.basename(f)).replace(tzinfo=timezone.utc)
        notes.append(f"{os.path.basename(f)} : {', '.join(os.path.basename(x)[:-4] for x in sorted(glob.glob(f + '/*.txt')))}")
        for t in sorted(glob.glob(f + "/*.txt")):
            c = os.path.basename(t)[:-4]; L = []
            for ln in open(t):
                p = ln.rstrip("\n").split("|")
                if len(p) < 3: continue
                m, j = map(int, p[0].split("-")); an = dr.year - (1 if m > dr.month else 0)
                dv = datetime(an, m, j, tzinfo=timezone.utc)
                L.append(dict(titre=p[2], vues=num(p[1]), tags=tagger.tags(p[2]), date=dv, age=(dr - dv).days,
                              epingle=len(p) > 3 and p[3].strip() == "epingle"))
            par_compte[c] = (CJ.get(c, {"style": "?"}), L)
comptes = {c: i for c, (i, L) in par_compte.items()}
vids = {}
for c, (info, L) in par_compte.items():
    for k, v in enumerate(L): v.update(compte=c, style=info["style"]); vids[(c, k)] = v

# ---- 2. surperformance = vues / vues habituelles du compte AU MÊME MOMENT
# (médiane des 10 vidéos les plus proches dans le temps : un compte qui décolle ne fausse pas le calcul).
# Date inconnue : médiane de tout le compte, et la vidéo compte pour moitié.
ok = [v for v in vids.values() if v["age"] is None or v["age"] >= AGE_MIN]
jeunes = [v for v in vids.values() if v not in ok]
for v in ok:
    autres = [w for w in ok if w["compte"] == v["compte"] and w is not v]
    if v["date"] is not None and all(w["date"] is not None for w in autres):
        autres = sorted(autres, key=lambda w: abs((w["date"] - v["date"]).total_seconds()))[:10]
        v["w"] = 1.0
    else:
        v["w"] = 0.5
    ref = statistics.median([w["vues"] for w in autres])
    v["ratio"] = v["vues"] / ref
    v["l2"] = max(-3, min(3, math.log2(v["ratio"])))  # plafond x8 : un seul carton ne fait pas la loi

# ---- 3. score par élément : moyenne des log2(ratio) « rétrécie » vers 0 quand il y a peu d'exemples
stats = {}
for v in ok:
    for t in v["tags"]: stats.setdefault(t, []).append(v)
sig = json.load(open(os.path.join(D, "signaux.json")))["signaux"]
poids = {}
for s in sorted(sig, key=lambda s: s["date"]):
    poids[s["tag"]] = s  # dernier signal en date par tag
C = json.load(open(os.path.join(D, "contraintes.json")))
# un élément présent dans TOUTES les vidéos de chaque compte où il apparaît ne peut pas être comparé : on le note « de base »
constants = {t for t, L in stats.items() if not t.startswith("style:") and all(
    all(t in v["tags"] for v in ok if v["compte"] == c) for c in {v["compte"] for v in L})}
lignes = []
for t in set(stats) | set(poids):
    L = [] if t in constants else stats.get(t, [])
    sd = sum(v["w"] * v["l2"] for v in L) / (sum(v["w"] for v in L) + 2) if L else 0.0
    sw = poids[t]["poids"] if t in poids else 0.0
    mr = statistics.median([v["ratio"] for v in L]) if L else None
    if t in constants: L = stats[t]
    lignes.append(dict(tag=t, n=len(L), constant=t in constants, ratio_median=mr, score_donnees=round(sd, 2), signal=sw, score=round(sd + sw, 2)))
lignes.sort(key=lambda x: -x["score"])

def pick(cat, k, interdits=set(C["tags_interdits"])):
    return [l for l in lignes if cat(l["tag"]) and l["tag"] not in interdits and l["score"] > 0 and not l["constant"] and (l["n"] >= 2 or l["n"] == 0)
            and not (l["n"] >= 3 and l["score_donnees"] < 0)][:k]  # les données contredisent le web : on ne retient pas
mec = pick(lambda t: t in MECANIQUES, 2)
themes = pick(lambda t: t not in MECANIQUES and t not in FORME and not t.startswith("style:"), 2)
forme = pick(lambda t: t in FORME, 4)
eviter = [l for l in lignes if l["score"] < -0.3 and not l["tag"].startswith("style:")]
pistes = [l for l in lignes if l["n"] == 1 and l["score"] > 0.3 and l["tag"] not in C["tags_interdits"]]
styles = [l for l in lignes if l["tag"].startswith("style:")]
lignes = [l for l in lignes if not l["tag"].startswith("style:")]  # un style = un compte ici : pas comparable
top = sorted(ok, key=lambda v: -v["ratio"])[:5]

recette = {
    "date": datetime.now().strftime("%Y-%m-%d"),
    "style_visuel": C["style_par_defaut"] + " : " + C["styles_faisables"][C["style_par_defaut"]],
    "base_des_comptes_qui_marchent": [NOMS.get(t, t) for t in sorted(constants)],
    "mecaniques": [NOMS.get(l["tag"], l["tag"]) for l in mec],
    "themes": [NOMS.get(l["tag"], l["tag"]) for l in themes],
    "forme": [NOMS.get(l["tag"], l["tag"]) for l in forme],
    "pistes_a_tester": [NOMS.get(l["tag"], l["tag"]) + " (1 seul exemple)" for l in pistes],
    "a_eviter": [NOMS.get(l["tag"], l["tag"]) for l in eviter],
    "duree_cible_s": [65, 90],
    "structure": ["Sujet noté TAM 3 (vécu par presque tous les 13-17 ans), voir references/2026-12-15_marc_vgt_TAM.md",
                  "0-2 s : la règle absurde + le visuel spectaculaire, en texte ET en voix",
                  "Héros à la 1re personne + un rival qui a un prénom",
                  "Un problème, un plan du héros, un rebondissement toutes les 10 s",
                  "Chute ironique (le rival gagne quand même)",
                  "Question au public pour les commentaires + « Partie 2 ? »"],
    "exemples_qui_surperforment": [f"{v['titre']} ({v['compte']}, x{v['ratio']:.1f} la médiane)" for v in top],
}
json.dump(recette, open(os.path.join(D, "recette.json"), "w"), ensure_ascii=False, indent=1)

# ---- 4. rapport
liste_comptes = ', '.join(c + ' : ' + comptes[c]['style'] for c in comptes)
def fr(x): return "–" if x is None else f"x{x:.1f}"
R = [f"# Détecteur de formats : rapport du {recette['date']}", "",
     f"Échantillon : {len(ok)} vidéos analysées sur {len(comptes)} comptes animés ({liste_comptes}). "
     f"{len(jeunes)} vidéo(s) de moins de {AGE_MIN} jours écartée(s), elles n'ont pas fini de monter.",
     "Mesure : vues d'une vidéo divisées par les vues habituelles du même créateur à la même période (x2 = deux fois mieux que d'habitude). "
     "On compare les vidéos d'un même créateur entre elles, donc la taille du compte ne fausse pas le résultat.", "",
     "## La recette de la semaine",
     f"- **Style** : {recette['style_visuel']}",
     f"- **Base commune des comptes étudiés** : {' ; '.join(recette['base_des_comptes_qui_marchent'])}",
     f"- **Mécaniques** : {' ; '.join(recette['mecaniques'])}",
     f"- **Thèmes** : {' ; '.join(recette['themes'])}",
     f"- **Forme** : {' ; '.join(recette['forme'])}, {recette['duree_cible_s'][0]} à {recette['duree_cible_s'][1]} s",
     f"- **Pistes à confirmer** : {' ; '.join(recette['pistes_a_tester']) or 'aucune'}",
     f"- **À éviter** : {' ; '.join(recette['a_eviter'])}", "",
     "## Classement des éléments",
     "| Élément | Vidéos | Ratio médian | Score données | Signal web | Score |", "|---|---|---|---|---|---|"]
for l in lignes:
    R.append(f"| {NOMS.get(l['tag'], l['tag'])}{' (dans toutes les vidéos du compte, non comparable)' if l['constant'] else ''} | {l['n']} | {fr(l['ratio_median'])} | {l['score_donnees']:+.2f} | {l['signal']:+.1f} | **{l['score']:+.2f}** |")
csi = sorted(glob.glob(os.path.join(D, "csi", "*.txt")))
if csi:
    R += ["", f"## Sujets que les gens cherchent (Creator Search Insights, {os.path.basename(csi[-1])[:-4]})"]
    lig = [l.strip().split("|") for l in open(csi[-1]) if l.count("|") >= 3 and not l.startswith("#")]
    def hausse(x):
        try: return float(x[3].replace("%", "").replace("+", "").replace(",", ".").strip())
        except Exception: return 0
    for x in sorted(lig, key=lambda x: (x[1].strip() != "gap", -hausse(x))):
        R.append(f"- {x[0].strip()} ({x[1].strip()}, {x[2].strip()}, {x[3].strip()})" + (" ← peu de vidéos pour y répondre : occasion" if x[1].strip() == "gap" else ""))
else:
    R += ["", "## Sujets que les gens cherchent", "- Pas encore de captures Creator Search Insights (voir csi/LISEZ_MOI.md)."]
R += ["", "## Les 5 vidéos qui surperforment le plus"] + [f"- {e}" for e in recette["exemples_qui_surperforment"]]
R += ["", "## Sources web retenues"] + [f"- {s['note']} ([source]({s['source']}))" if s['source'].startswith("http") else f"- {s['note']} ({s['source']})" for s in poids.values()]
R += ["", "## Limites (à lire)",
      "- Ce n'est pas « tout TikTok » : TikTok ne donne pas accès à ses données sans compte développeur validé, et la recherche demande d'être connecté. "
      "L'outil lit quelques profils publics par semaine, plus des études publiées.",
      "- Sans connexion, TikTok refuse souvent d'afficher la grille de vidéos. Les comptes refusés sont notés dans le relevé et relus la semaine suivante.",
      "- Les vues d'un profil s'accumulent avec le temps : une vieille vidéo a un avantage. Quand la date est connue (identifiant de la vidéo), les vidéos de moins de 3 jours sont écartées.",
      "- Les thèmes sont étiquetés à la main à partir des titres. Avec moins de 5 vidéos par élément, le score reste une piste, pas une preuve.",
      "", "Relevés : " + " | ".join(notes)]
open(os.path.join(D, "rapport.md"), "w").write("\n".join(R) + "\n")
print("\n".join(R[:14]))
