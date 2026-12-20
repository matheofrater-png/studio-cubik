# Voix officielle des comptes (celle de 0_lancement.mp4)

- Outil : ElevenLabs, sur le compte de Matheo (offre Starter, usage commercial OK), via Claude in Chrome : https://elevenlabs.io/app/speech-synthesis/text-to-speech
- Voix : **François Louis - Deep, Warm and Poised**
- Modèle : **Eleven v4**. Réglages par défaut : stabilité 50, similarité 75, langue Auto. Sortie MP3 44,1 kHz 128 kbps. Le fichier téléchargé finit par `_pvc_s50_sim75_v4.mp3`.
- Il n'y a pas d'API ni de commande : on colle le texte dans la page, on clique sur « Générer un discours », puis sur « Télécharger ». Le MP3 arrive dans `C:\Users\mathe\Downloads`. On le récupère ensuite avec device_stage_files (dossier Downloads approuvé en lecture).
- Astuce : générer tout le script en une seule fois, en séparant les phrases par « ... », pour une intonation naturelle. Le coût est d'environ 1 crédit par caractère.
- Découpage phrase par phrase : `tiktok/brainrot/machine/seg_asr.py voix.wav dossier_sortie`. Il coupe aux silences puis cale chaque morceau sur le script grâce à une transcription Whisper.
- Ne pas utiliser les voix Piper (siwis, tom, upmc) : Matheo les trouve trop « IA ».
- Mixage : garder la voix en 44,1 kHz, sans gain ajouté, la musique très basse, puis loudnorm à -17 LUFS avec un pic à -1,5 dBFS (voir render.py). Réglage validé par Matheo le 13/12 : -14 LUFS, c'était trop fort.
