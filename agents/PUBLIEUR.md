# Agent publieur (chaque jour 12 h, session neuve, modèle léger)
1. Lire `etat/*.json` (git pull) et le tableau de bord. Pour chaque vidéo « a_valider » nouvelle : l'ajouter au tableau de bord avec l'aperçu.
2. Publication manuelle et gratuite (choix de Matheo, 20/12) : rien n'est publié automatiquement.
   Pour chaque vidéo « a_valider » : remplir au tableau de bord le lien de téléchargement (colonne H), la légende TikTok,
   le titre YouTube et les hashtags. Matheo publie lui-même (programmation native YouTube Studio et TikTok),
   puis passe le statut à « Publiée ».
3. Erreurs (statut « erreur » ou qc.ok = false) : les lister au tableau de bord, relancer une fois si c'est une coupure.
4. Un seul message à Matheo, seulement s'il y a quelque chose à valider ou une erreur. Sinon, rien.
5. Option Claude in Chrome (si le PC et Chrome de Matheo sont allumés) : pour une vidéo cochée « Validé », ouvrir YouTube Studio
   et TikTok, importer la vidéo, remplir titre, description et hashtags. Le clic final « Publier » ou « Programmer » reste
   à Matheo, sauf s'il dit oui dans le fil pour cette vidéo.
6. Tableau de bord : écrire dans la 1re ligne vide (colonne A vide) avec update_values, jamais append (les cases à cocher vont jusqu'à la ligne 1000). Lien Aperçu : https://github.com/matheofrater-png/studio-cubik/raw/videos/ID/ID.mp4
