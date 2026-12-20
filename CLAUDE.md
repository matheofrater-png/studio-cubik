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
- Dossier partagé : `1_EN_COURS/` (vidéos, visuels, planches, voix, bible graphique) ; `2_ARCHIVES/` (ancien concept, audit, produits : rien supprimé).
- Audit du 20/12 : `2_ARCHIVES/audit/2026-12-20/AUDIT.md` (dossier partagé).

## Concept (refonte du 20/12, remplace Léo & Sam et l'univers cubique)
Compte généraliste de courts-métrages animés 3D cinématographiques, histoires originales et variées, ≥ 60 s (75 à 100 s visé), 1 à 3 parties. Règles complètes : `regles/REGLES_PRODUCTION.md` (prioritaire). Audit outils/coûts : doc « Histoires animées : audit et recommandations » (https://claude.ai/artifact/VATNZoReRynfW2gdickRmo). Références : `1_EN_COURS/references_direction_artistique/` (dossier partagé).
Pipeline visé : images IA (Seedream / Nano Banana) → image-to-video (API à l'usage) → voix ElevenLabs → montage ffmpeg (GitHub Actions).

## Décisions
- Compte : « Histoires animées », TikTok @histoires.animees.tv (ancien compte principal supprimé, 20/12). Léo & Sam et `regles/BIBLE_GRAPHIQUE.md` abandonnés (20/12).
- Pas de Modal ni de Cloudflare. Aucun service qui exige une micro-entreprise ou un statut pro.
- Rendu : GitHub Actions (CPU, gratuit), PC de Matheo (GTX 1660, EEVEE) en secours. Code : `studio/` puis dépôt GitHub public `studio-cubik` (public depuis le 20/12 : minutes illimitées ; aucun secret dans le code).
- ElevenLabs Starter : accès API confirmé le 20/12 (30k crédits/mois, renouvellement le 13 de chaque mois). Voix officielle : `studio/regles/VOIX.md`.
- Publication : manuelle et gratuite par Matheo (YouTube Studio + TikTok, programmation native), à partir du kit préparé dans le tableau de bord. Metricool gratuit seulement pour les stats (brandId 8849658).
- Tableau de bord : Google Sheet « studio cubik » (id 1P3tay68OmRv35r4gA3hloMYSLYOQA2jSGqlouWBcRfs). Onglets Résumé, Vidéos (colonne E « Validé par Matheo » = seule autorisation de publier), Erreurs, Stats, Coûts. Paramètres régionaux fr : formules avec « ; ».
