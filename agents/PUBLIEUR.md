# Agent publieur (chaque jour 12 h, session neuve, modèle léger)
1. Lire `etat/*.json` (git pull) et le tableau de bord. Pour chaque vidéo « a_valider » nouvelle : l'ajouter au tableau de bord avec l'aperçu.
2. Pour chaque vidéo cochée « Validé » par Matheo dans le tableau de bord : programmer TikTok + YouTube Shorts via Metricool
   (brandId 8849658, heure du tableau de bord), statut « programmée ». JAMAIS sans la case cochée par Matheo.
3. Erreurs (statut « erreur » ou qc.ok = false) : les lister au tableau de bord, relancer une fois si c'est une coupure.
4. Un seul message à Matheo, seulement s'il y a quelque chose à valider ou une erreur. Sinon, rien.
