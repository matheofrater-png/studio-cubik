#!/usr/bin/env python3
"""Analyse des stats TikTok / YouTube « 20 ans après ». Plateforme déduite du nom du fichier (releves_youtube.csv → YouTube).

Usage :  python3 analyse.py releves.csv [dossier_sortie]
Produit : rapport.html (tableau de bord), rapport.md (texte court), et affiche le résumé.

releves.csv : une ligne par vidéo et par relevé (on garde le relevé le plus récent de chaque vidéo).
Colonnes : date_releve, slug, date_publication, heure, duree_video_s, vues, likes, commentaires,
partages, enregistrements, duree_moy_s, taux_complet_pct, abonnes_gagnes, pct_pour_toi, voix (facultatif), format
"""
import csv, json, sys, os, html, statistics as st
from datetime import date

ICI = os.path.dirname(os.path.abspath(__file__))
CAT = json.load(open(os.path.join(ICI, "catalogue.json"), encoding="utf-8"))
COMPTE = "20 ans après"  # remplacé par config.json du dossier de données s'il existe
NAV = "<p class='note'><a href='index.html'>TikTok 20 ans après</a> · <a href='youtube.html'>YouTube 20 ans après</a> · <a href='histoires.html'>TikTok Histoires Animées</a></p>"


def config_dossier(dossier):
    """Un autre compte = un dossier avec ses propres releves.csv, compte.csv, catalogue.json et config.json ({"nom": ...})."""
    global CAT, COMPTE
    c = os.path.join(dossier, "config.json")
    if os.path.exists(c):
        COMPTE = json.load(open(c, encoding="utf-8")).get("nom", COMPTE)
    k = os.path.join(dossier, "catalogue.json")
    if os.path.exists(k):
        CAT = json.load(open(k, encoding="utf-8"))
JOURS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]

# Repères indicatifs pour des vidéos courtes (< 30 s) de petits comptes. Ce ne sont pas des chiffres officiels.
REP = {"taux_complet": 30.0, "retention": 60.0, "engagement": 6.0, "partages_1000": 5.0, "abonnes_1000": 5.0}
AGE_MIN = 2  # une vidéo de moins de 2 jours n'a pas fini sa diffusion : exclue des comparaisons


def num(x, typ=float):
    x = (x or "").strip().replace(",", ".").replace("%", "").replace(" ", "").replace(" ", "")
    if not x:
        return None
    m = 1
    if x[-1] in "kK":
        m, x = 1000, x[:-1]
    elif x[-1] in "mM":
        m, x = 1_000_000, x[:-1]
    return typ(float(x) * m)


def charger(chemin):
    lignes = list(csv.DictReader(open(chemin, encoding="utf-8-sig")))
    # Fusion : pour chaque vidéo, on garde la valeur la plus récente NON VIDE de chaque colonne
    # (un relevé Metricool incomplet n'efface pas une rétention lue dans TikTok Studio).
    dernier = {}
    for l in sorted([l for l in lignes if l.get("slug")], key=lambda l: l["date_releve"]):
        d = dernier.setdefault(l["slug"], {})
        for k, val in l.items():
            if val is not None and str(val).strip():
                d[k] = val
    vids = []
    for slug, l in dernier.items():
        info = CAT["videos"].get(slug, {"titre": slug, "theme": "?"})
        v = {
            "slug": slug, "titre": info["titre"], "theme": (l.get("theme") or "").strip() or CAT["themes"].get(info["theme"], info["theme"]),
            "pub": date.fromisoformat(l["date_publication"]), "releve": date.fromisoformat(l["date_releve"]),
            "heure": (l.get("heure") or "").strip(), "voix": (l.get("voix") or "").strip().lower() or "?",
            "format": (l.get("format") or "").strip() or "standard",
        }
        for k in ["vues", "likes", "commentaires", "partages", "enregistrements", "abonnes_gagnes"]:
            v[k] = num(l.get(k), int) or 0
        for k in ["duree_video_s", "duree_moy_s", "taux_complet_pct", "pct_pour_toi"]:
            v[k] = num(l.get(k))
        v["manque"] = [k for k in ["taux_complet_pct", "duree_moy_s", "abonnes_gagnes", "partages", "enregistrements"] if not (l.get(k) or "").strip()]
        v["age"] = (v["releve"] - v["pub"]).days
        vu = max(v["vues"], 1)
        v["engagement"] = 100 * (v["likes"] + v["commentaires"] + v["partages"] + v["enregistrements"]) / vu
        v["partages_1000"] = 1000 * v["partages"] / vu
        v["abonnes_1000"] = 1000 * v["abonnes_gagnes"] / vu
        v["retention"] = (100 * v["duree_moy_s"] / v["duree_video_s"]) if v["duree_moy_s"] and v["duree_video_s"] else None
        v["jour"] = JOURS[v["pub"].weekday()]
        vids.append(v)
    vids.sort(key=lambda v: v["pub"])
    return vids


def score(vids):
    """Note sur 100 : moyenne des classements sur 4 critères (vues, visionnage complet, engagement, abonnés)."""
    crit = {"vues": .35, "abonnes_1000": .35, "taux_complet_pct": .15, "engagement": .15}
    n = len(vids)
    for v in vids:
        v["score"] = 0
    if n == 1:
        vids[0]["score"] = 50
        return
    for c in crit:
        tri = sorted(vids, key=lambda v: v[c] or 0)
        for i, v in enumerate(tri):
            v["score"] += 100 * i / (n - 1) * crit[c]
    for v in vids:
        v["score"] = round(v["score"])


def med(vals):
    vals = [x for x in vals if x is not None]
    return st.median(vals) if vals else None


def groupes(vids, cle):
    g = {}
    for v in vids:
        g.setdefault(v[cle], []).append(v)
    return {k: {"n": len(l), "vues": med([v["vues"] for v in l]), "taux_complet": med([v["taux_complet_pct"] for v in l]),
                "engagement": med([v["engagement"] for v in l]), "abonnes": sum(v["abonnes_gagnes"] for v in l)}
            for k, l in g.items()}


def f(x, d=0):
    if x is None:
        return "–"
    s = f"{x:,.{d}f}".replace(",", " ").replace(".", ",")
    return s


PLATEFORMES = {
    "tiktok": {"nom": "TikTok", "abo": 10_000, "vues": 100_000, "col": "vues_30j", "periode": "30 jours",
               "prog": "programme de rémunération TikTok (Creator Rewards) : 18 ans ou plus, 10 000 abonnés, 100 000 vues sur 30 jours, vidéos de plus d'1 minute",
               "rappel_long": True},
    "youtube": {"nom": "YouTube", "abo": 1_000, "vues": 10_000_000, "col": "vues_90j", "periode": "90 jours",
                "prog": "Programme Partenaire YouTube (Shorts) : 1 000 abonnés et 10 millions de vues de Shorts sur 90 jours (20 millions annoncés pour 2027)",
                "rappel_long": False},
}
CFG = PLATEFORMES["tiktok"]
SEUIL_DUREE = 60


def charger_compte(chemin):
    """compte.csv : date_releve, abonnes_total, vues_30j (relevés du compte entier)."""
    if not chemin or not os.path.exists(chemin):
        return []
    L = [l for l in csv.DictReader(open(chemin, encoding="utf-8-sig")) if l.get("date_releve")]
    return sorted([{"d": date.fromisoformat(l["date_releve"]), "abo": num(l.get("abonnes_total"), int) or 0,
                    "v30": num(l.get(CFG["col"]), int) or 0} for l in L], key=lambda x: x["d"])


def objectif(compte, vids):
    """Progression vers la rémunération TikTok (Creator Rewards) : 10 000 abonnés, 100 000 vues sur 30 jours, vidéos de plus d'1 min."""
    o = {"concl": [], "reco": []}
    SEUIL_ABO, SEUIL_VUES = CFG["abo"], CFG["vues"]
    longues = [v for v in vids if (v["duree_video_s"] or 0) > SEUIL_DUREE]
    o["longues"], o["n"] = len(longues), len(vids)
    if not compte:
        return o
    der = compte[-1]
    o["abo"], o["v30"], o["d"] = der["abo"], der["v30"], der["d"]
    if len(compte) >= 2 and (compte[-1]["d"] - compte[0]["d"]).days >= 3:
        pre = compte[0]
        jours = max((der["d"] - pre["d"]).days, 1)
        rythme = (der["abo"] - pre["abo"]) / jours * 7
        o["rythme"] = rythme
        if rythme > 0 and der["abo"] < SEUIL_ABO:
            sem = (SEUIL_ABO - der["abo"]) / rythme
            o["eta"] = sem
            o["concl"].append(f"Au rythme actuel ({f(rythme)} abonnés par semaine), les {f(SEUIL_ABO)} abonnés seraient atteints dans environ {f(sem)} semaines.")
            if sem > 52:
                o["reco"].append("À ce rythme, il faudrait plus d'un an pour être rémunéré. La priorité : les vidéos qui font gagner le plus d'abonnés pour 1 000 vues (voir le classement), et un appel à s'abonner à la fin.")
    proche = der["abo"] >= 0.8 * SEUIL_ABO or der["v30"] >= 0.8 * SEUIL_VUES
    o["proche"] = proche
    if proche and not longues and CFG["rappel_long"]:
        o["reco"].insert(0, "Tu approches des seuils de rémunération : c'est le moment de préparer les vidéos de plus d'1 minute (les seules payées), pour basculer dès que la monétisation est active.")
    o["concl"].insert(0, f"Rémunération {CFG['nom']} : {f(der['abo'])} abonnés sur {f(SEUIL_ABO)} ({f(100*der['abo']/SEUIL_ABO, 0 if der['abo'] >= 100 else 2)} %) et {f(der['v30'])} vues sur {CFG['periode']} sur {f(SEUIL_VUES)} ({f(min(100, 100*der['v30']/SEUIL_VUES), 0 if der['v30'] >= SEUIL_VUES/100 else 2)} %).")
    return o


def signaux(mures):
    """Signes précoces qu'un compte va marcher. Seuils indicatifs (pratiques courantes des petits comptes), pas des chiffres officiels."""
    S = []
    if not mures:
        return S, None
    def st3(x, bon, moyen):
        return None if x is None else ("bon" if x >= bon else "moyen" if x >= moyen else "faible")
    tc = med([v["taux_complet_pct"] for v in mures])
    S.append(("Vidéos regardées jusqu'au bout", f"{f(tc,1)} %" if tc is not None else "–", st3(tc, 30, 20),
              "Le signal n° 1 pour l'algorithme : il pousse les vidéos que les gens finissent."))
    rr = med([v["retention"] for v in mures])
    if rr is not None:
        S.append(("Part de la vidéo regardée en moyenne", f"{f(rr)} %", st3(rr, 60, 40), "Durée moyenne vue ÷ durée de la vidéo : les gens restent-ils ?"))
    vt = sum(v["vues"] for v in mures) or 1
    if not all("enregistrements" in v["manque"] for v in mures):
        en = 1000 * sum(v["enregistrements"] for v in mures) / vt
        S.append(("Enregistrements pour 1 000 vues", f(en, 1), st3(en, 5, 2), "Les gens gardent la vidéo pour la revoir : contenu jugé utile."))
    if not all("partages" in v["manque"] for v in mures):
        pa = 1000 * sum(v["partages"] for v in mures) / vt
        S.append(("Partages pour 1 000 vues", f(pa, 1), st3(pa, 5, 2), "Un partage fait sortir la vidéo de ton public : c'est ce qui crée les vagues."))
    co = 1000 * sum(v["commentaires"] for v in mures) / vt
    S.append(("Commentaires pour 1 000 vues", f(co, 1), st3(co, 3, 1), "Les gens réagissent à la question finale : la communauté se forme."))
    if not all("abonnes_gagnes" in v["manque"] for v in mures):
        ab = 1000 * sum(v["abonnes_gagnes"] for v in mures) / vt
        S.append(("Abonnés gagnés pour 1 000 vues", f(ab, 1), st3(ab, 5, 2), "Les gens veulent la suite : le concept donne envie de s'abonner."))
    pt = med([v["pct_pour_toi"] for v in mures])
    if pt is not None:
        S.append(("Vues venant du flux Shorts" if CFG["nom"] == "YouTube" else "Vues venant de « Pour toi »", f"{f(pt)} %", st3(pt, 70, 50), "L'algorithme montre tes vidéos à des inconnus."))
    if len(mures) >= 6:
        k = min(5, len(mures) // 2)
        a, b = med([v["vues"] for v in mures[:k]]), med([v["vues"] for v in mures[-k:]])
        r = b / max(a, 1)
        S.append(("Évolution des vues (dernières vs premières vidéos)", f"× {f(r,1)}", st3(r, 1.2, 0.8), "Le « plancher » de vues monte : chaque vidéo part de plus haut."))
        m = med([v["vues"] for v in mures])
        pics = sum(1 for v in mures if v["vues"] >= 3 * m)
        S.append(("Vidéos qui décollent (3 × la médiane)", str(pics), "bon" if pics >= 1 else "moyen", "Une vidéo qui explose montre que le concept peut toucher large."))
        bas = sum(1 for v in mures[-k:] if v["vues"] < 0.3 * m)
        S.append(("Vidéos récentes bloquées (sous 30 % de la médiane)", str(bas), "bon" if bas == 0 else "moyen" if bas == 1 else "faible", "Plusieurs vidéos bloquées d'affilée : l'algorithme hésite sur le compte."))
    notes = [x[2] for x in S if x[2]]
    if not notes or len(mures) < 3:
        return S, None
    pts = sum({"bon": 2, "moyen": 1, "faible": 0}[n] for n in notes) / (2 * len(notes))
    verdict = "ça décolle" if pts >= 0.8 else "à surveiller" if pts >= 0.45 else "à changer"
    return S, verdict


def analyser(vids):
    mures = [v for v in vids if v["age"] >= AGE_MIN]
    jeunes = [v for v in vids if v["age"] < AGE_MIN]
    if not mures and jeunes:
        # Toutes les vidéos sont récentes : on les analyse quand même, à titre provisoire.
        mures, jeunes = jeunes, []
        for v in mures:
            v["age"] = AGE_MIN
        concl_debut = "Premiers chiffres, provisoires : la ou les vidéos ont moins de 2 jours et continuent d'être diffusées."
    else:
        concl_debut = None
    score(mures)
    concl, reco = [], []
    if concl_debut:
        concl.append(concl_debut)
    elif len(mures) < 3:
        concl.append(f"Seulement {len(mures)} vidéo(s) ont plus de {AGE_MIN} jours : trop tôt pour tirer des conclusions solides. Les chiffres ci-dessous sont un premier aperçu.")
    if not mures:
        return mures, jeunes, concl, reco, {}

    tot = {k: sum(v[k] for v in mures) for k in ["vues", "likes", "commentaires", "partages", "abonnes_gagnes"]}
    tot["taux_complet"] = med([v["taux_complet_pct"] for v in mures])
    tot["retention"] = med([v["retention"] for v in mures])
    tot["engagement"] = med([v["engagement"] for v in mures])
    tot["vues_med"] = med([v["vues"] for v in mures])
    tot["pour_toi"] = med([v["pct_pour_toi"] for v in mures])

    NOMS = {"taux_complet_pct": "% regardé jusqu'au bout", "duree_moy_s": "durée moyenne de visionnage", "abonnes_gagnes": "abonnés gagnés par vidéo",
            "partages": "partages", "enregistrements": "enregistrements"}
    manquants = [NOMS[k] for k in NOMS if all(k in v["manque"] for v in mures)]
    if manquants:
        concl.append("Données pas encore disponibles : " + ", ".join(manquants) + ".")
    sig, verdict = signaux(mures)
    if verdict:
        bons = [x[0].lower() for x in sig if x[2] == "bon"]
        faibles = [x[0].lower() for x in sig if x[2] == "faible"]
        txt = f"Verdict du compte : {verdict}"
        if len(mures) < 6:
            txt += " (à confirmer, encore peu de vidéos)"
        txt += "." + (f" Points forts : {', '.join(bons)}." if bons else "") + (f" Points faibles : {', '.join(faibles)}." if faibles else "")
        concl.insert(1 if concl_debut else 0, txt)
    tri = sorted(mures, key=lambda v: -v["score"])
    best, worst = tri[0], tri[-1]
    if len(tri) == 1:
        concl.append(f"« {best['titre']} » : {f(best['vues'])} vues, {f(best['taux_complet_pct'],1)} % regardée jusqu'au bout, {f(best['abonnes_gagnes'])} abonnés gagnés, {f(best['partages'])} partages, {f(best['commentaires'])} commentaires.")
    else:
        concl.append(f"Meilleure vidéo : « {best['titre']} » ({f(best['vues'])} vues, {f(best['taux_complet_pct'],1)} % regardée jusqu'au bout, note {best['score']}/100).")
    if len(tri) > 1:
        concl.append(f"Moins bonne : « {worst['titre']} » ({f(worst['vues'])} vues, {f(worst['taux_complet_pct'],1)} % jusqu'au bout, note {worst['score']}/100).")

    # Thèmes
    gt = groupes(mures, "theme")
    gt_ok = {k: g for k, g in gt.items() if g["n"] >= 2}
    if len(gt_ok) >= 2:
        o = sorted(gt_ok.items(), key=lambda kv: -kv[1]["vues"])
        haut, bas = o[0], o[-1]
        ratio = haut[1]["vues"] / max(bas[1]["vues"], 1)
        concl.append(f"Thème qui marche le mieux : {haut[0]} ({f(haut[1]['vues'])} vues en médiane, sur {haut[1]['n']} vidéos), contre {f(bas[1]['vues'])} pour {bas[0]}.")
        if ratio >= 1.5:
            reco.append(f"Fais plus de vidéos « {haut[0]} » : elles font environ {f(ratio,1)} fois plus de vues que « {bas[0]} ».")

    # Visionnage
    if tot["taux_complet"] is not None:
        if tot["taux_complet"] < REP["taux_complet"]:
            reco.append(f"Seulement {f(tot['taux_complet'],1)} % des gens regardent jusqu'au bout (repère : {f(REP['taux_complet'])} %). Rends le milieu plus rythmé et annonce dès le début qu'un chiffre choc arrive à la fin.")
        else:
            concl.append(f"Bonne rétention : {f(tot['taux_complet'],1)} % regardent jusqu'au bout en médiane (repère : {f(REP['taux_complet'])} %).")
    for v in mures:
        if v["retention"] is not None and v["retention"] < 35:
            reco.append(f"« {v['titre']} » : les gens partent vite (ils regardent {f(v['retention'])} % de la vidéo en moyenne). L'accroche des 2 premières secondes est à revoir.")

    # Vues hautes mais pas d'abonnés
    for v in mures:
        if "abonnes_gagnes" not in v["manque"] and v["vues"] >= 1.5 * tot["vues_med"] and v["abonnes_1000"] < REP["abonnes_1000"] / 2:
            reco.append(f"« {v['titre']} » a fait beaucoup de vues mais peu d'abonnés. Ajoute à la fin un appel du type « Abonne-toi pour voir la suite de Léo et Sam ».")
    # Partages
    top_part = max(mures, key=lambda v: v["partages_1000"])
    if top_part["partages_1000"] >= REP["partages_1000"]:
        concl.append(f"La vidéo la plus partagée (en proportion) : « {top_part['titre']} » ({f(top_part['partages_1000'],1)} partages pour 1 000 vues). Le partage est le meilleur signal pour l'algorithme.")
        reco.append(f"Refais une vidéo dans l'esprit de « {top_part['titre']} » : c'est celle que les gens envoient à leurs proches.")
    # Commentaires
    top_com = max(mures, key=lambda v: v["commentaires"])
    if top_com["commentaires"] > 0 and len(mures) > 1:
        concl.append(f"La question finale qui fait le plus réagir : « {top_com['titre']} » ({f(top_com['commentaires'])} commentaires).")
    # Pour toi
    if tot["pour_toi"] is not None and tot["pour_toi"] < 50:
        reco.append(f"Seulement {f(tot['pour_toi'])} % des vues viennent de la page « Pour toi » : l'algorithme ne pousse pas encore les vidéos. Mise tout sur les 2 premières secondes et l'intérêt de partager.")

    # Durée de la vidéo
    MIXTE = any((v["duree_video_s"] or 0) >= 60 for v in mures) and any((v["duree_video_s"] or 0) < 60 for v in mures)
    for v in mures:
        d = v["duree_video_s"] or 0
        v["tranche"] = ("moins d'1 min" if d < 60 else "1 min et plus") if MIXTE else ("moins de 36 s" if d < 36 else "36 s et plus")
    gd = groupes(mures, "tranche")
    if len(gd) == 2 and all(x["n"] >= 3 for x in gd.values()):
        (_, c), (_, l) = sorted(gd.items(), key=lambda kv: kv[0].startswith("1 min") or kv[0].startswith("36"))
        lc, ll = ("courtes (moins d'1 min)", "longues (1 min et plus)") if MIXTE else ("courtes (moins de 36 s)", "longues (36 s et plus)")
        gagnant = lc if c["taux_complet"] > l["taux_complet"] * 1.1 else (ll if l["taux_complet"] > c["taux_complet"] * 1.1 else None)
        if gagnant:
            concl.append(f"Les vidéos {gagnant} sont mieux regardées jusqu'au bout ({f(c['taux_complet'],1)} % pour les courtes, {f(l['taux_complet'],1)} % pour les longues).")
            if MIXTE and gagnant == ll:
                reco.append("Les vidéos de plus d'1 minute retiennent bien : passe toute la série au-delà d'1 minute.")
            elif MIXTE:
                reco.append("Les vidéos de plus d'1 minute retiennent moins bien : rends-les plus rythmées plutôt que de les raccourcir, car ce sont les seules payées.")

    # Heure / jour
    gh = groupes(mures, "heure")
    if len(gh) == 1 and len(mures) >= 7:
        reco.append(f"Toutes les vidéos sortent à {list(gh)[0]}. Pour savoir si une autre heure marche mieux, teste 12 h ou 21 h sur 3 ou 4 vidéos.")
    gj = groupes(mures, "jour")

    # Tendance dans le temps
    if len(mures) >= 6:
        m = len(mures) // 2
        avant, apres = med([v["vues"] for v in mures[:m]]), med([v["vues"] for v in mures[m:]])
        if apres > avant * 1.2:
            concl.append(f"Le compte décolle : les vidéos récentes font {f(apres)} vues en médiane, contre {f(avant)} au début.")
        elif apres < avant * 0.8:
            concl.append(f"Les vues baissent : {f(apres)} en médiane pour les vidéos récentes, contre {f(avant)} au début.")
            reco.append("Les vues baissent : change un élément fort (nouvelle accroche, nouveau thème ou format tendance) sur les prochaines vidéos.")
        else:
            concl.append(f"Les vues sont stables ({f(avant)} puis {f(apres)} en médiane).")

    if not reco:
        reco.append("Rien d'alarmant : continue le rythme d'une vidéo par jour et refais des vidéos proches des meilleures.")
    # dédoublonner et limiter
    vu, r2 = set(), []
    for r in reco:
        if r not in vu:
            vu.add(r); r2.append(r)
    return mures, jeunes, concl, r2[:6], {"tot": tot, "theme": gt, "jour": gj, "heure": gh, "duree": groupes(mures, "tranche"), "sig": sig, "verdict": verdict}


# ---------- Rendu HTML ----------

CSS = """
:root{--bg:#f7f7f5;--card:#fff;--t1:#191919;--t2:#666;--grid:#e6e6e6;--s1:#257de0;--s1b:#9dc8f7;--good:#0a7d22;--warn:#b25e00}
@media (prefers-color-scheme:dark){:root:where(:not([data-theme=light])){--bg:#121212;--card:#1e1e1e;--t1:#efefef;--t2:#9c9c9c;--grid:#333;--s1:#338ced;--s1b:#1757ac;--good:#3fbf5a;--warn:#e89a3c}}
:root[data-theme=dark]{--bg:#121212;--card:#1e1e1e;--t1:#efefef;--t2:#9c9c9c;--grid:#333;--s1:#338ced;--s1b:#1757ac;--good:#3fbf5a;--warn:#e89a3c}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--t1);font:15px/1.5 system-ui,-apple-system,Segoe UI,Roboto,sans-serif}
main{max-width:960px;margin:0 auto;padding:24px 16px 60px}
h1{font-size:24px;margin:0 0 4px}h2{font-size:17px;margin:0 0 12px}.sub{color:var(--t2);margin:0 0 20px}
.card{background:var(--card);border-radius:12px;padding:18px 20px;margin:0 0 16px;box-shadow:0 1px 2px rgba(0,0,0,.06)}
.exemple{background:#fff3cd;color:#664d03;border:2px dashed #d4a72c;border-radius:12px;padding:12px 16px;margin:0 0 16px;font-weight:600}
@media (prefers-color-scheme:dark){.exemple{background:#3a2f0b;color:#f3d77a}}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:12px;margin:0 0 16px}
.tile{background:var(--card);border-radius:12px;padding:14px 16px;box-shadow:0 1px 2px rgba(0,0,0,.06)}
.tile .v{font-size:26px;font-weight:700;font-variant-numeric:tabular-nums}.tile .l{color:var(--t2);font-size:13px}
ul.c{margin:0;padding-left:20px}ul.c li{margin:0 0 8px}
.reco li::marker{content:"→  "}
table{width:100%;border-collapse:collapse;font-size:13px;font-variant-numeric:tabular-nums}
th,td{padding:6px 8px;border-bottom:1px solid var(--grid);text-align:right;white-space:nowrap}th{color:var(--t2);font-weight:600}
td:first-child,th:first-child,td:nth-child(2),th:nth-child(2){text-align:left}td:first-child{white-space:normal}
.tw{overflow-x:auto}.note{color:var(--t2);font-size:13px}
.bar{fill:var(--s1)}.bar:hover{opacity:.8}.lab{fill:var(--t1);font-size:12px}.val{fill:var(--t2);font-size:12px;font-variant-numeric:tabular-nums}
.ref{stroke:var(--t2);stroke-dasharray:3 3}
.pill{display:inline-block;padding:1px 8px;border-radius:10px;font-size:12px;font-weight:600}
.ok{color:var(--good)}.ko{color:var(--warn)}
"""


def barres(items, unite="", ref=None, ref_lab="", d=0):
    """Barres horizontales, une seule série. items = [(libellé, valeur, info-bulle)]."""
    items = [(a, b or 0, c) for a, b, c in items]
    if not items:
        return "<p class='note'>Pas encore de données.</p>"
    lw, w, h, gap = 150, 640, 18, 8
    vmax = max([b for _, b, _ in items] + [ref or 0]) or 1
    plot = w - lw - 70
    H = len(items) * (h + gap) + 6
    out = [f"<svg viewBox='0 0 {w} {H}' width='100%' role='img' style='max-width:{w}px'>"]
    for i, (lab, val, tip) in enumerate(items):
        y = i * (h + gap) + 3
        bw = max(2, plot * val / vmax)
        out.append(f"<text class='lab' x='{lw-8}' y='{y+h-5}' text-anchor='end'>{html.escape(lab)}</text>")
        out.append(f"<path class='bar' d='M{lw},{y} h{bw-4} a4,4 0 0 1 4,4 v{h-8} a4,4 0 0 1 -4,4 h-{bw-4} z'><title>{html.escape(tip)}</title></path>")
        out.append(f"<text class='val' x='{lw+bw+6}' y='{y+h-5}'>{f(val,d)}{unite}</text>")
    if ref:
        x = lw + plot * ref / vmax
        out.append(f"<line class='ref' x1='{x}' x2='{x}' y1='0' y2='{H}'/><text class='val' x='{x+4}' y='{H-2}'>{html.escape(ref_lab)}</text>")
    out.append("</svg>")
    return "".join(out)


def jauge(lab, val, seuil, unite=""):
    pc = min(100, 100 * val / seuil) if seuil else 0
    return (f"<div style='margin:0 0 14px'><div style='display:flex;justify-content:space-between;gap:8px;flex-wrap:wrap'><b>{html.escape(lab)}</b>"
            f"<span style='font-variant-numeric:tabular-nums'><b>{f(val)}</b> / {f(seuil)}{unite} · {f(pc)} %</span></div>"
            f"<div style='background:var(--grid);border-radius:6px;height:14px;margin-top:6px'><div style='width:{max(pc,1):.1f}%;height:100%;background:var(--s1);border-radius:6px'></div></div></div>")


def html_rapport(vids, mures, jeunes, concl, reco, g, exemple):
    t = g.get("tot", {})
    e = html.escape
    p = []
    p.append(f"<!DOCTYPE html><html lang='fr'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>Stats {CFG['nom']} – {COMPTE}</title><meta name='claude:search' content=\"Tableau de bord des statistiques TikTok d'un compte de vidéos courtes. On y lit les vues, le taux de visionnage complet, l'engagement et les abonnés gagnés par vidéo, un classement noté sur 100 et des comparaisons par thème. Des conclusions et conseils en français ouvrent la page, au-dessus de barres horizontales et d'un tableau complet.\"><style>{CSS}</style></head><body><main>")
    if exemple:
        p.append("<div class='exemple'>⚠️ DONNÉES D'EXEMPLE, inventées pour tester l'outil. Ce ne sont pas tes vraies statistiques.</div>")
    dr = max(v["releve"] for v in vids) if vids else date.today()
    p.append(f"{NAV}<h1>Stats {CFG['nom']} · {COMPTE}</h1><p class='sub'>Relevé du {dr.strftime('%d/%m/%Y')} · {len(vids)} vidéo(s) publiée(s)"
             + (f" · {len(jeunes)} trop récente(s) pour être comparée(s)" if jeunes else "") + "</p>")
    o = g.get("obj", {})
    if o:
        bloc = f"<div class='card'><h2>Objectif : être rémunéré par {CFG['nom']}</h2>"
        if "abo" in o:
            bloc += jauge("Abonnés", o["abo"], CFG["abo"]) + jauge(f"Vues sur les {CFG['periode'].replace(' jours', '')} derniers jours", o["v30"], CFG["vues"])
        else:
            bloc += "<p class='note'>Pas encore de relevé du compte (abonnés, vues sur la période).</p>"
        ok = o.get("longues", 0)
        if not CFG["rappel_long"]:
            pass
        elif o.get("proche") and not ok:
            bloc += "<p><b class='ko'>Seuils en vue : prépare les vidéos de plus d'1 minute</b> (les seules payées), pour basculer dès l'activation.</p>"
        else:
            bloc += "<p class='note'>Format court jusqu'à 10 000 abonnés, puis passage à des vidéos de plus d'1 minute (les seules payées). Je te le rappellerai quand tu approcheras des seuils.</p>"
        if o.get("eta"):
            bloc += f"<p class='note'>Rythme : {f(o['rythme'])} abonnés par semaine, soit environ {f(o['eta'])} semaines pour atteindre {f(CFG['abo'])}.</p>"
        bloc += f"<p class='note'>Seuils du {CFG['prog']}.</p></div>"
        p.append(bloc)
    if g.get("sig"):
        lab = {"bon": "✔ bon", "moyen": "~ moyen", "faible": "✘ faible", None: "–"}
        cl = {"bon": "ok", "moyen": "", "faible": "ko", None: ""}
        rows = "".join(f"<tr><td>{html.escape(n)}<br><span class='note'>{html.escape(ex)}</span></td><td>{html.escape(val)}</td><td class='{cl[st_]}'><b>{lab[st_]}</b></td></tr>" for n, val, st_, ex in g["sig"])
        p.append(f"<div class='card'><h2>Le compte va-t-il marcher ? Verdict : {html.escape(g.get('verdict') or 'trop tôt (il faut au moins 3 vidéos)')}</h2>"
                 f"<div class='tw'><table><tr><th>Signal</th><th>Valeur</th><th>Niveau</th></tr>{rows}</table></div>"
                 "<p class='note'>Repères indicatifs pour un petit compte, pas des chiffres officiels. Ils deviennent fiables à partir d'une dizaine de vidéos.</p></div>")
    if t:
        tiles = [("Vues au total", f(t["vues"])), ("Abonnés gagnés", f(t["abonnes_gagnes"])),
                 ("Regardée jusqu'au bout", f(t["taux_complet"], 1) + " %"), ("Engagement", f(t["engagement"], 1) + " %"),
                 ("Partages", f(t["partages"])), ("Commentaires", f(t["commentaires"]))]
        p.append("<div class='tiles'>" + "".join(f"<div class='tile'><div class='v'>{v}</div><div class='l'>{l}</div></div>" for l, v in tiles) + "</div>")
        p.append("<p class='note' style='margin:-8px 0 16px'>Pourcentages = médiane des vidéos. Engagement = (j'aime + commentaires + partages + enregistrements) ÷ vues.</p>")
    p.append("<div class='card'><h2>Ce qu'il faut retenir</h2><ul class='c'>" + "".join(f"<li>{e(c)}</li>" for c in concl) + "</ul></div>")
    if reco:
        p.append("<div class='card'><h2>Ce que je te conseille</h2><ul class='c reco'>" + "".join(f"<li>{e(r)}</li>" for r in reco) + "</ul></div>")
    if mures:
        tri = sorted(mures, key=lambda v: -v["score"])
        p.append("<div class='card'><h2>Classement des vidéos (note sur 100)</h2>"
                 + barres([(v["titre"], v["score"], f"{v['titre']} : {f(v['vues'])} vues, {f(v['taux_complet_pct'],1)} % jusqu'au bout") for v in tri], d=0)
                 + "<p class='note'>La note compte surtout ce qui mène à la rémunération : vues (35 %) et abonnés gagnés pour 1 000 vues (35 %), puis % regardé jusqu'au bout (15 %) et engagement (15 %). 100 = la meilleure du lot.</p></div>")
        p.append("<div class='card'><h2>Vues par vidéo</h2>"
                 + barres([(v["titre"], v["vues"], f"{v['titre']} ({v['pub'].strftime('%d/%m')}) : {f(v['vues'])} vues") for v in mures]) + "</div>")
        p.append("<div class='card'><h2>% regardé jusqu'au bout</h2>"
                 + barres([(v["titre"], v["taux_complet_pct"], f"{v['titre']} : {f(v['taux_complet_pct'],1)} %") for v in mures if v["taux_complet_pct"] is not None], " %", REP["taux_complet"], f"repère {f(REP['taux_complet'])} %", 1) + "</div>")
        gt = g["theme"]
        p.append("<div class='card'><h2>Par thème (vues, médiane)</h2>"
                 + barres([(f"{k} ({x['n']})", x["vues"], f"{k} : {x['n']} vidéos, {f(x['vues'])} vues en médiane, {f(x['taux_complet'],1)} % jusqu'au bout") for k, x in sorted(gt.items(), key=lambda kv: -kv[1]["vues"])])
                 + "<p class='note'>Entre parenthèses : nombre de vidéos. Un thème avec 1 seule vidéo n'est pas encore fiable.</p></div>")
        gd = g.get("duree", {})
        if len(gd) == 2:
            p.append("<div class='card'><h2>Par durée de vidéo (% regardé jusqu'au bout, médiane)</h2>"
                     + barres([(f"{k} ({x['n']})", x["taux_complet"], f"{k} : {x['n']} vidéos, {f(x['vues'])} vues en médiane") for k, x in sorted(gd.items(), key=lambda kv: kv[0].startswith("1 min") or kv[0].startswith("36"))], " %", d=1) + "</div>")
        gj = g["jour"]
        if len(gj) >= 3:
            p.append("<div class='card'><h2>Par jour de la semaine (vues, médiane)</h2>"
                     + barres([(f"{k} ({gj[k]['n']})", gj[k]["vues"], f"{k} : {gj[k]['n']} vidéos") for k in JOURS if k in gj]) + "</div>")
    # Tableau complet
    cols = ["Vidéo", "Thème", "Publiée", "Vues", "J'aime", "Comm.", "Partages", "Enreg.", "Durée moy.", "Jusqu'au bout", "Abonnés", "Pour toi", "Durée", "Note"]
    p.append("<div class='card'><h2>Tous les chiffres</h2><div class='tw'><table><tr>" + "".join(f"<th>{c}</th>" for c in cols) + "</tr>")
    for v in vids:
        tc = v["taux_complet_pct"]
        cls = "" if tc is None else ("ok" if tc >= REP["taux_complet"] else "ko")
        row = [e(v["titre"]) + (" <span class='note'>(récente)</span>" if v["age"] < AGE_MIN else ""), e(v["theme"]), v["pub"].strftime("%d/%m") + " " + e(v["heure"]),
               f(v["vues"]), f(v["likes"]), f(v["commentaires"]), f(v["partages"]), f(v["enregistrements"]),
               (f(v["duree_moy_s"], 1) + " s") if v["duree_moy_s"] else "–", f"<span class='{cls}'>{f(tc,1)} %</span>",
               f(v["abonnes_gagnes"]), (f(v["pct_pour_toi"]) + " %") if v["pct_pour_toi"] is not None else "–", (f(v["duree_video_s"]) + " s") if v["duree_video_s"] else "–",
               str(v.get("score", "–")) if v["age"] >= AGE_MIN else "–"]
        p.append("<tr>" + "".join(f"<td>{c}</td>" for c in row) + "</tr>")
    p.append("</table></div><p class='note'>Vert = au-dessus du repère de 30 % regardé jusqu'au bout, orange = en dessous. Les repères sont indicatifs, pas des chiffres officiels.</p></div>")
    p.append("</main></body></html>")
    return "".join(p)


def md_rapport(vids, mures, jeunes, concl, reco, g, exemple):
    t = g.get("tot", {})
    L = []
    if exemple:
        L.append("> ⚠️ DONNÉES D'EXEMPLE, inventées pour tester l'outil.\n")
    L.append(f"# Bilan {CFG['nom']} {COMPTE} — {max(v['releve'] for v in vids).strftime('%d/%m/%Y')}\n")
    if t:
        L.append(f"**{f(t['vues'])} vues · {f(t['abonnes_gagnes'])} abonnés gagnés · {f(t['taux_complet'],1)} % regardent jusqu'au bout · {f(t['partages'])} partages**\n")
    o = g.get("obj", {})
    if o.get("abo") is not None:
        L.append(f"**Objectif rémunération :** {f(o['abo'])} / {f(CFG['abo'])} abonnés · {f(o['v30'])} / {f(CFG['vues'])} vues sur {CFG['periode']}\n")
    L.append("## Ce qu'il faut retenir")
    L += [f"- {c}" for c in concl]
    L.append("\n## Ce que je te conseille")
    L += [f"- {r}" for r in reco]
    if g.get("sig"):
        L.append(f"\n## Le compte va-t-il marcher ? Verdict : {g.get('verdict') or 'trop tôt (il faut au moins 3 vidéos)'}")
        L += [f"- {n} : {val} ({st_ or '–'})" for n, val, st_, _ in g["sig"]]
    if mures:
        L.append("\n## Classement")
        for i, v in enumerate(sorted(mures, key=lambda v: -v["score"]), 1):
            L.append(f"{i}. {v['titre']} — {v['score']}/100 · {f(v['vues'])} vues · {f(v['taux_complet_pct'],1)} % jusqu'au bout · {f(v['abonnes_gagnes'])} abonnés")
    return "\n".join(L) + "\n"


def main():
    src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ICI, "releves.csv")
    out = sys.argv[2] if len(sys.argv) > 2 else ICI
    os.makedirs(out, exist_ok=True)
    global CFG
    config_dossier(os.path.dirname(os.path.abspath(src)))
    CFG = PLATEFORMES["youtube" if "youtube" in os.path.basename(src).lower() else "tiktok"]
    suf = "_youtube" if CFG["nom"] == "YouTube" else ""
    vids = charger(src)
    if not vids:
        open(os.path.join(out, f"rapport{suf}.html"), "w", encoding="utf-8").write(
            f"<!DOCTYPE html><html lang='fr'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>Stats {CFG['nom']} – {COMPTE}</title><style>{CSS}</style></head><body><main>"
            f"{NAV}<h1>Stats {CFG['nom']} · {COMPTE}</h1><div class='card'><p>Pas encore de données : elles arriveront au prochain bilan.</p></div></main></body></html>")
        print("Aucune vidéo dans", src); return
    exemple = "exemple" in os.path.basename(src).lower()
    mures, jeunes, concl, reco, g = analyser(vids)
    nom_compte = os.path.basename(src).replace("releves", "compte")
    o = objectif(charger_compte(os.path.join(os.path.dirname(os.path.abspath(src)), nom_compte)), vids)
    g["obj"] = o
    concl = o["concl"] + concl
    reco = (o["reco"] + reco)[:7]
    open(os.path.join(out, f"rapport{suf}.html"), "w", encoding="utf-8").write(html_rapport(vids, mures, jeunes, concl, reco, g, exemple))
    md = md_rapport(vids, mures, jeunes, concl, reco, g, exemple)
    open(os.path.join(out, f"rapport{suf}.md"), "w", encoding="utf-8").write(md)
    print(md)


if __name__ == "__main__":
    main()
