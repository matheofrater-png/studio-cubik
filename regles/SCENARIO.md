# Écrire un scénario (format JSON lu par la chaîne)

Fichier `scenarios/AAAA-MM-JJ_mot-cle.json`. Le pousser sur `main` lance la production (GitHub Actions).
Les fichiers `scenarios/test_*.json` ne lancent rien.

```json
{"id": "2026-12-21_copie", "titre": "…", "decor": "ecole|ville|maison|mystere",
 "personnages": ["leo", "sam", "nox"], "tenues": {"leo": [{"type": "bonnet_noel"}]} (facultatif, Noël seulement), "musique": "fichier dans assets/musique (facultatif)",
 "plans": [
  {"perso": "grimm", "texte": "réplique (ou vide)", "cam": "gros:grimm | contre:sam | moyen:leo,sam | large | plongee",
   "ecran": "ACCROCHE 6 MOTS MAX (plan 1 obligatoire)", "sfx": "whoosh|boom|drop|pop|tick|notif|reveal|sting",
   "duree": 2.0,
   "acteurs": {"nox": {"place": "rang1" | [x, y], "vers": "tableau", "emotion": "neutre|joie|rire|triste|colere|peur|surpris|malin",
                        "geste": "saut|bras|peur", "cache": false}}}],
 "publication": {"titre_youtube": "…", "legende_tiktok": "…", "hashtags": ["#…", "… 5 max"]},
 "chaine": {"veille": "…", "espion": "…", "detecteur_tam": "TAM x/3 : …", "stats": "…", "checklist": "ok"}}
```
- `duree` seulement pour un plan sans réplique ; sinon la durée vient de la voix.
- Places par décor : ecole (centre, tableau, prof, rang1, rang2, fond), ville (centre, gauche, droite, trottoir, loin),
  maison (centre, canape, tv, porte, cuisine), mystere (centre, gauche, droite, chemin, manoir).
- Personnages : `personnages/*.json` (Nox le malin, Lila la courageuse, Bobby le gaffeur, Mme Grimm l'adulte sévère, narrateur).

## Règles de contenu (percer)
1. 25 à 35 s, 6 à 10 plans. Plan 1 = la situation la plus forte (état final ou menace), `ecran` de 6 mots max, pas d'intro.
2. Un rebondissement vers 60-70 %, une fin marquante qui donne envie de revoir ou de commenter (camp à choisir, « partie 2 »).
3. Répliques courtes (12 mots max), langage d'ado français naturel. Histoires originales : jamais la prémisse exacte d'une vidéo existante.
4. Rien de dangereux pour des 13-17 ans. Jamais le nom Roblox, un logo, un personnage ou un objet officiel.
5. Chaîne obligatoire avant d'écrire (règle permanente de Matheo) : veille tendances → espion concurrents → détecteur (note TAM 1-3,
   garder TAM 3) → leçons du dernier bilan stats → checklist virale (`GUIDE_VIRAL.md`). Résumer chaque étape dans `chaine`.
6. Légende : curiosité + 2-3 mots recherchés ; 5 hashtags max, de niche, jamais #fyp #pourtoi #viral. Label « contenu généré par IA ».

## Personnages (décision du 20/12)
Héros principaux : Léo (sweat rouge, prudent) et Sam (sweat noir, fonceur), voir BIBLE_GRAPHIQUE.md, présents dans chaque histoire,
contraste visible dès la 1re image. Secondaires récurrents : Nox, Lila, Bobby, Mme Grimm. Thèmes : issus de la veille tendances.

## Règles éditoriales (Matheo, 20/12)
- Chaque histoire est différente. Varier les décors : jamais le même décor deux histoires de suite, l'école au plus 1 histoire sur 4.
  Univers : ville, maison, mystère, aventure, rivalité, humour, et de nouveaux décors au besoin.
- Chaque histoire se fait en 2 parties, donc 2 vidéos : `ID_p1.json` et `ID_p2.json`, avec le champ "partie": 1 ou 2.
  La partie 1 finit sur un suspense (texte écran « PARTIE 2 SUR LE COMPTE »). La partie 2 commence par un rappel de 3 s.
  Les 2 parties sont publiées à quelques heures d'écart, le même jour.
