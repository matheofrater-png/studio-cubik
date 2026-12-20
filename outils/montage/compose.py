# Ajoute les textes sur les images rendues et assemble la vidéo 1080x1920.
# python3 compose.py dossier_images textes.json sortie.mp4 [t_apercu]
import sys, json, os, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
F = "/usr/share/fonts/opentype/inter/"
def font(s, bold=False): return ImageFont.truetype(F + ("InterDisplay-Bold.otf" if bold else "InterDisplay-Black.otf"), s)
COLS = {"w": (255, 255, 255), "o": (255, 150, 55), "b": (110, 160, 255), "y": (255, 215, 90)}
IN, TX, OUT = sys.argv[1], json.load(open(sys.argv[2])), sys.argv[3]
FPS = TX.get("fps", 24); W, H = 1080, 1920
def fit(d, s, f, maxw):
    w = d.textlength(s, font=f)
    return f if w <= maxw else ImageFont.truetype(f.path, max(10, int(f.size * maxw / w)))
def draw(img, t):
    for ov in TX["dim"]:
        if ov[0] <= t < ov[1]:
            a = min(1, (t - ov[0]) / 0.4) * ov[2]
            img = ImageEnhance.Brightness(img).enhance(1 - a)
    d = ImageDraw.Draw(img)
    for it in TX["texts"]:
        t0, t1 = it["t"]
        if not (t0 <= t < t1): continue
        k = min(1, (t - t0) / 0.18)
        f = fit(d, it["s"], font(it.get("size", 80), it.get("bold", False)), it.get("maxw", 980))
        y = it["y"] + (1 - k) * 25
        d.text((W // 2, y), it["s"], font=f, fill=COLS[it.get("c", "w")], anchor="mm", stroke_width=it.get("stroke", 10), stroke_fill=(0, 0, 0))
    return img
frames = sorted(x for x in os.listdir(IN) if x.startswith("f") and x.endswith(".png"))
if len(sys.argv) > 4:
    for tt in sys.argv[4].split(","):
        n = int(float(tt) * FPS); img = Image.open(f"{IN}/f{n:05d}.png").convert("RGB").resize((W, H), Image.LANCZOS)
        draw(img, float(tt)).save(f"{OUT}_{tt}.png")
    sys.exit()
p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                      "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-shortest",
                      "-c:v", "libx264", "-crf", "17", "-preset", "slow", "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
for k, fn in enumerate(frames):
    img = Image.open(f"{IN}/{fn}").convert("RGB").resize((W, H), Image.LANCZOS)
    p.stdin.write(draw(img, k / FPS).tobytes())
p.stdin.close(); p.wait()
