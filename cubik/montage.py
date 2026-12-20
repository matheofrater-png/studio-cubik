"""Montage final 1080x1920 : images + voix + bruitages + musique + sous-titres + texte d'accroche, loudnorm -17 LUFS.

python -m cubik.montage scenarios/ID.json rendus/ID   (lit rendus/ID/images, rendus/ID/timing.json) -> rendus/ID/ID.mp4
"""
import glob, json, os, subprocess, sys

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SFX = os.path.join(RACINE, "outils", "audio", "sfx")
FONTS = os.path.join(RACINE, "assets", "fonts")
SONS = {"whoosh": "whoosh-medium-medium.wav", "boom": "boom-hit-medium.wav", "drop": "boom-drop-medium.wav",
        "pop": "pop-medium-in.wav", "tick": "data-tick.wav", "notif": "notification-message-in-clear.wav",
        "reveal": "reverse-whoosh-medium-strong.wav", "sting": "sting-warm-short.wav"}


def ts(t):
    h, r = divmod(max(0.0, t), 3600); m, s = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def ass(scn, tim, path):
    """Sous-titres façon TikTok (2-3 mots, gros, contour noir) + texte d'écran en haut."""
    st = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "",
          "[V4+ Styles]",
          "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
          "Style: Sub,Inter Display Black,86,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,7,2,2,60,60,560,1",
          "Style: Hook,Inter Display Black,110,&H0000E5FF,&H0000E5FF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,9,3,8,50,50,230,1",
          "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    W = tim.get("sous_titres", [])
    for k in range(0, len(W), 3):
        g = W[k:k + 3]; fin = W[k + 3]["debut"] if k + 3 < len(W) else g[-1]["fin"] + 0.3
        txt = " ".join(w["mot"] for w in g).upper()
        st.append(f"Dialogue: 0,{ts(g[0]['debut'])},{ts(min(fin, g[-1]['fin'] + 0.4))},Sub,,0,0,0,,{{\\fscx115\\fscy115\\t(0,90,\\fscx100\\fscy100)}}{txt}")
    for p, T in zip(scn["plans"], tim["plans"]):
        if p.get("ecran"):
            st.append(f"Dialogue: 1,{ts(T['debut'])},{ts(T['fin'])},Hook,,0,0,0,,{{\\fad(60,0)}}{p['ecran'].upper()}")
    open(path, "w", encoding="utf-8").write("\n".join(st) + "\n")


def main(scn_path, dossier):
    scn = json.load(open(scn_path)); tim = json.load(open(os.path.join(dossier, "timing.json")))
    imgs = sorted(glob.glob(os.path.join(dossier, "images", "f*.png")))
    if not imgs:
        sys.exit("aucune image rendue")
    sub = os.path.join(dossier, "sous_titres.ass"); ass(scn, tim, sub)
    out = os.path.join(dossier, scn["id"] + ".mp4")
    inputs = ["-framerate", "24", "-i", os.path.join(dossier, "images", "f%05d.png")]
    mix, k = [], 1
    for T in tim["plans"]:  # voix
        if T.get("voix"):
            inputs += ["-i", T["voix"]]; ms = int(T["debut"] * 1000)
            mix.append(f"[{k}:a]aresample=44100,adelay={ms}|{ms}[a{k}]"); k += 1
    for p, T in zip(scn["plans"], tim["plans"]):  # bruitages
        if p.get("sfx") in SONS:
            inputs += ["-i", os.path.join(SFX, SONS[p["sfx"]])]; ms = int(T["debut"] * 1000)
            mix.append(f"[{k}:a]aresample=44100,volume=0.6,adelay={ms}|{ms}[a{k}]"); k += 1
    mus = scn.get("musique")
    if mus and os.path.exists(os.path.join(RACINE, "assets", "musique", mus)):
        inputs += ["-stream_loop", "-1", "-i", os.path.join(RACINE, "assets", "musique", mus)]
        mix.append(f"[{k}:a]aresample=44100,volume=0.12[a{k}]"); k += 1
    total = tim["total"]
    vf = (f"[0:v]scale=1080:1920:flags=lanczos,ass={sub}:fontsdir={FONTS},format=yuv420p[v]")
    if k > 1:
        lab = "".join(f"[a{i}]" for i in range(1, k))
        af = ";".join(mix) + f";{lab}amix=inputs={k - 1}:normalize=0:duration=longest,apad,atrim=0:{total:.3f},loudnorm=I=-17:TP=-1.5:LRA=11[a]"
    else:
        af = f"anullsrc=r=44100:cl=stereo,atrim=0:{total:.3f}[a]"
    cmd = ["ffmpeg", "-y", "-v", "error"] + inputs + ["-filter_complex", vf + ";" + af, "-map", "[v]", "-map", "[a]",
           "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-r", "24", "-c:a", "aac", "-b:a", "192k",
           "-t", f"{total:.3f}", "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)
    print(json.dumps({"video": out}))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
