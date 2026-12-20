"""Voix : une voix ElevenLabs par personnage, avec horodatage des caractères -> timing.json (plans, bouche, sous-titres).

python -m cubik.audio scenarios/ID.json rendus/ID
Sans ELEVENLABS_API_KEY : mode « muet » (durées estimées, pas de voix), clairement signalé dans timing.json.
Cache : rendus/cache_voix/<hash>.json, pour ne jamais payer deux fois la même réplique.
"""
import base64, hashlib, json, os, subprocess, sys, urllib.request
import numpy as np

FPS = 24
RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
API = "https://api.elevenlabs.io/v1/text-to-speech/{}/with-timestamps?output_format=mp3_44100_128"
MODELE = os.environ.get("ELEVEN_MODEL", "eleven_multilingual_v2")
PAUSE = 0.18  # silence entre deux répliques


def voix_de(perso):
    if perso == "narrateur":
        return json.load(open(os.path.join(RACINE, "personnages", "_narrateur.json")))["voix"]
    return json.load(open(os.path.join(RACINE, "personnages", perso + ".json")))["voix"]


def tts(texte, voix, cache_dir):
    os.makedirs(cache_dir, exist_ok=True)
    h = hashlib.sha1(f"{MODELE}|{voix}|{texte}".encode()).hexdigest()[:16]
    meta, mp3 = os.path.join(cache_dir, h + ".json"), os.path.join(cache_dir, h + ".mp3")
    if os.path.exists(meta) and os.path.exists(mp3):
        return mp3, json.load(open(meta)), True
    body = json.dumps({"text": texte, "model_id": MODELE,
                       "voice_settings": {"stability": 0.5, "similarity_boost": 0.75}}).encode()
    req = urllib.request.Request(API.format(voix), data=body, method="POST", headers={
        "xi-api-key": os.environ["ELEVENLABS_API_KEY"], "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        d = json.load(r)
    open(mp3, "wb").write(base64.b64decode(d["audio_base64"]))
    al = d.get("alignment") or {}
    json.dump(al, open(meta, "w"))
    return mp3, al, False


def duree(f):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]).strip())


def enveloppe(mp3, n):
    """Ouverture de bouche 0..1 par image, d'après le volume de la voix."""
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", mp3, "-ac", "1", "-ar", "24000", "-f", "s16le", "-"])
    a = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    hop = 24000 // FPS
    rms = np.array([np.sqrt(np.mean(a[i * hop:(i + 1) * hop] ** 2)) if a[i * hop:(i + 1) * hop].size else 0 for i in range(n)])
    if rms.max() > 0:
        rms = np.clip(rms / (np.percentile(rms, 95) + 1e-6), 0, 1)
    return [round(float(v), 2) for v in rms]


def mots(al, t0):
    """Regroupe les caractères en mots horodatés (pour les sous-titres)."""
    out, cur, deb = [], "", None
    for c, s, e in zip(al.get("characters", []), al.get("character_start_times_seconds", []), al.get("character_end_times_seconds", [])):
        if c.isspace():
            if cur:
                out.append({"mot": cur, "debut": round(t0 + deb, 3), "fin": round(t0 + fin, 3)}); cur = ""
            continue
        if not cur:
            deb = s
        cur += c; fin = e
    if cur:
        out.append({"mot": cur, "debut": round(t0 + deb, 3), "fin": round(t0 + fin, 3)})
    return out


def main(scn_path, dossier):
    scn = json.load(open(scn_path)); os.makedirs(dossier, exist_ok=True)
    cle = bool(os.environ.get("ELEVENLABS_API_KEY"))
    cache = os.path.join(os.path.dirname(dossier.rstrip("/")), "cache_voix")
    t, plans, sous_titres, credits, erreurs = 0.0, [], [], 0, []
    for i, p in enumerate(scn["plans"]):
        texte = p.get("texte", "").strip()
        if texte and cle:
            try:
                mp3, al, en_cache = tts(texte, voix_de(p.get("perso", "narrateur")), cache)
                credits += 0 if en_cache else len(texte)
                d = duree(mp3); n = int(d * FPS) + 1
                plans.append({"debut": round(t, 3), "fin": round(t + d + PAUSE, 3), "voix": mp3, "bouche": enveloppe(mp3, n)})
                sous_titres += mots(al, t)
                t += d + PAUSE; continue
            except Exception as e:  # on continue en mode muet pour ce plan, l'erreur est signalée
                erreurs.append(f"plan {i}: {e}")
        d = p.get("duree") or max(1.6, len(texte.split()) / 2.7 + 0.4)
        plans.append({"debut": round(t, 3), "fin": round(t + d, 3), "voix": None, "bouche": []})
        if texte:
            w = texte.split(); step = d / max(1, len(w))
            sous_titres += [{"mot": m, "debut": round(t + k * step, 3), "fin": round(t + (k + 1) * step, 3)} for k, m in enumerate(w)]
        t += d
    res = {"total": round(t, 3), "plans": plans, "sous_titres": sous_titres, "mode": "voix" if cle else "muet",
           "credits_utilises": credits, "erreurs": erreurs}
    json.dump(res, open(os.path.join(dossier, "timing.json"), "w"), ensure_ascii=False)
    print(json.dumps({k: res[k] for k in ("total", "mode", "credits_utilises", "erreurs")}, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
