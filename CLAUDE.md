# Contexte central du projet (à lire en premier, à garder court)

## Règle prioritaire : optimisation maximale des tokens (Matheo, 20/12/2026)
Consommer le moins de tokens possible sans sacrifier la qualité.
- Claude Code plutôt que Cowork.
- Pas de longues explications ni de répétitions. Comptes rendus synthétiques.
- Ne pas relire un fichier déjà analysé ; ne pas recharger tout le contexte à chaque opération.
- Scripts Python, commandes et automatisations pour tout ce qui est répétitif.
- Étapes courtes. Un seul agent si un seul suffit ; pas de sous-agents ni de recherches redondantes.
- Pas de documentation excessive : ce fichier central + des fichiers spécialisés lus seulement si nécessaire.
- Prévenir Matheo avant une opération coûteuse en tokens.
- Ne pas relancer une opération qui fonctionne déjà sans raison valable.
Priorité : système performant, fiable, automatisé, consommation minimale, minimum d'interventions humaines.

## Objectif
1 000 abonnés YouTube et 10 000 abonnés TikTok d'ici début janvier 2027. Le produit passe après.

## Fichiers spécialisés
- Dossier partagé : `NOUVEAU_histoires_animees/` (vidéos, visuels, planches, voix : tout ce qui est nouveau) ; `ARCHIVES_ancien_concept/` (ancien concept 20 ans après, rien supprimé).
- Audit du 20/12 : `audit/2026-12-20/AUDIT.md` ; sauvegarde des configs : `audit/2026-12-20/sauvegarde_configs/`.

## Nouveau concept validé (20/12)
Histoires immersives en animation 3D cubique inspirée de Roblox (sans nom, logo ni personnage officiel). Personnages récurrents, univers variés (ville, école, maison, mystère, aventure, rivalité, humour), 9:16, ~30 s, accroche forte, rebondissement, fin marquante. ~1 vidéo/jour TikTok + YouTube Shorts.
Architecture validée : doc « Architecture technique : chaîne d'histoires 3D cubiques » (https://claude.ai/artifact/3hHPYaXPMvoomQZuS6VAGH).

## Décisions
- Compte : « Histoires animées », TikTok @histoires.animees.tv (ancien compte principal supprimé, 20/12). Héros : Léo (sweat rouge) et Sam (sweat noir), couronne blanche : bible graphique `regles/BIBLE_GRAPHIQUE.md`, prioritaire. Histoires toujours différentes, en 2 parties (2 vidéos).
- Pas de Modal ni de Cloudflare. Aucun service qui exige une micro-entreprise ou un statut pro.
- Rendu : GitHub Actions (CPU, gratuit), PC de Matheo (GTX 1660, EEVEE) en secours. Code : `studio/` puis dépôt GitHub public `studio-cubik` (public depuis le 20/12 : minutes illimitées ; aucun secret dans le code).
- ElevenLabs Starter : accès API confirmé le 20/12 (30k crédits/mois, renouvellement le 13 de chaque mois). Voix officielle : `studio/regles/VOIX.md`.
- Publication : manuelle et gratuite par Matheo (YouTube Studio + TikTok, programmation native), à partir du kit préparé dans le tableau de bord. Metricool gratuit seulement pour les stats (brandId 8849658).
- Tableau de bord : Google Sheet « studio cubik » (id 1P3tay68OmRv35r4gA3hloMYSLYOQA2jSGqlouWBcRfs). Onglets Résumé, Vidéos (colonne E « Validé par Matheo » = seule autorisation de publier), Erreurs, Stats, Coûts. Paramètres régionaux fr : formules avec « ; ».
