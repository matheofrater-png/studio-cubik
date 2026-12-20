# studio-cubik : outils génériques conservés (20/12)
Le projet Léo & Sam (rendu 3D cubique) est abandonné. Restent des outils réutilisables :
- `cubik/audio.py` : voix ElevenLabs par réplique + sous-titres au mot (secret ELEVENLABS_API_KEY).
- `cubik/montage.py` : montage ffmpeg 9:16 1080x1920, sous-titres ASS, effets sonores, musique, loudnorm -17 LUFS.
- `cubik/qc.py` : contrôle qualité automatique de la vidéo finale.
- `outils/audio/` : effets sonores CC0 et scripts audio. `assets/fonts/` : police Inter (OFL).
- `.github/workflows/voix.yml` : liste des voix ElevenLabs disponibles.
