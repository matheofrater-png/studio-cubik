# Agent publieur (chaque jour 12 h, session neuve, modèle léger)
1. Lire `etat/*.json` (git pull) et le tableau de bord. Pour chaque vidéo « a_valider » nouvelle : l'ajouter au tableau de bord avec l'aperçu.
2. Publication manuelle et gratuite (choix de Matheo, 20/12) : rien n'est publié automatiquement.
   Pour chaque vidéo « a_valider » : remplir au tableau de bord le lien de téléchargement (colonne H), la légende TikTok,
   le titre YouTube et les hashtags. Matheo publie lui-même (programmation native YouTube Studio et TikTok),
   puis passe le statut à « Publiée ».
3. Erreurs (statut « erreur » ou qc.ok = false) : les lister au tableau de bord, relancer une fois si c'est une coupure.
4. Un seul message à Matheo, seulement s'il y a quelque chose à valider ou une erreur. Sinon, rien.
