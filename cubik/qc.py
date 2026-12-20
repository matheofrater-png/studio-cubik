"""Contrôle qualité automatique d'une vidéo finie -> rendus/ID/qc.json (ok + liste des problèmes)."""
import json, os, subprocess, sys
from PIL import Image


def sonde(f):
    d = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", f]))
    v = next(s for s in d["streams"] if s["codec_type"] == "video"); a = [s for s in d["streams"] if s["codec_type"] == "audio"]
    return float(d["format"]["duration"]), int(v["width"]), int(v["height"]), bool(a)


def volume(f):
    r = subprocess.run(["ffmpeg", "-i", f, "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True).stderr
    m = [l for l in r.splitlines() if "mean_volume" in l]
    return float(m[0].split(":")[1].split()[0]) if m else -99.0


def main(scn_path, dossier):
    scn = json.load(open(scn_path)); tim = json.load(open(os.path.join(dossier, "timing.json")))
    f = os.path.join(dossier, scn["id"] + ".mp4"); pb = []
    dur, w, h, son = sonde(f)
    if (w, h) != (1080, 1920): pb.append(f"format {w}x{h} au lieu de 1080x1920")
    if not 18 <= dur <= 45: pb.append(f"durée {dur:.1f} s hors de 18-45 s (cible 30 s)")
    mv = volume(f) if son else -99
    if tim.get("mode") == "voix" and mv < -40: pb.append(f"son trop faible ({mv} dB)")
    if tim.get("mode") != "voix": pb.append("mode muet : pas de voix (clé ElevenLabs absente)")
    if tim.get("erreurs"): pb.append("erreurs voix : " + "; ".join(tim["erreurs"]))
    p0 = os.path.join(dossier, "frame0.jpg")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", f, "-frames:v", "1", p0], check=True)
    lum = sum(Image.open(p0).convert("L").resize((54, 96)).get_flattened_data()) / (54 * 96)
    if lum < 35: pb.append(f"image 0 trop sombre ({lum:.0f}/255)")
    if not scn["plans"][0].get("ecran"): pb.append("pas de texte d'accroche sur le 1er plan")
    if not tim.get("sous_titres"): pb.append("pas de sous-titres")
    res = {"ok": not [p for p in pb if not p.startswith("mode muet")], "duree": round(dur, 1), "volume_moyen_db": mv,
           "luminosite_frame0": round(lum), "problemes": pb}
    json.dump(res, open(os.path.join(dossier, "qc.json"), "w"), ensure_ascii=False, indent=1)
    print(json.dumps(res, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
