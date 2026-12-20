# Rendu « Dans mon lycée » : python3 render.py script.json voixdir sortie.mp4
import json, sys, math, random, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
F = "/usr/share/fonts/opentype/inter/"
def fnt(name, s): return ImageFont.truetype(F + name, s)
FB = lambda s: fnt("InterDisplay-Black.otf", s)
FBo = lambda s: fnt("InterDisplay-Bold.otf", s)

S = json.load(open(sys.argv[1])); VD = sys.argv[2]; OUT = sys.argv[3]
L = S["lines"]
GAP = float(__import__("os").environ.get("GAP", "0.3"))
# ---- timeline
starts, durs = [], []
t = 0.3
for i in range(len(L)):
    w = wave.open(f"{VD}/v{i}.wav"); d = w.getnframes() / w.getframerate(); w.close()
    starts.append(t); durs.append(d); t += d + GAP
END = t + 2.2
NF = int(END * FPS)

# word timings (proportional to letters, trimmed of trailing silence)
words = []
for i, l in enumerate(L):
    ws = l["t"].split(); tot = sum(len(x) + 2 for x in ws)
    a = starts[i]; span = durs[i] * 0.9; tt = a
    for x in ws:
        d = span * (len(x) + 2) / tot; words.append((x, tt, tt + d, i)); tt += d

def line_at(t):
    k = 0
    for i, s in enumerate(starts):
        if t >= s - 0.05: k = i
    return k

# ---- palette / characters
SKIN = (255, 214, 170)
CH = {
 "nolan": dict(shirt=(60, 120, 230), pants=(40, 50, 80), hair=(110, 70, 40), hairstyle="tuft", name="Nolan"),
 "kenzo": dict(shirt=(230, 60, 60), pants=(30, 30, 35), hair=(25, 25, 25), hairstyle="cap", cap=(20, 20, 20), name="Kenzo"),
 "proviseur": dict(shirt=(110, 115, 125), pants=(60, 62, 70), hair=None, hairstyle="bald", stache=True, tie=(170, 30, 40), name="Proviseur"),
 "prof": dict(shirt=(150, 90, 170), pants=(60, 50, 70), hair=(200, 170, 80), hairstyle="bun", glasses=True, name="Mme Dubois"),
 "eleve1": dict(shirt=(70, 190, 120), pants=(50, 60, 70), hair=(240, 200, 90), hairstyle="tuft", name=""),
}
def rr(d, box, r, fill, outline=None, w=0):
    d.rounded_rectangle(box, r, fill=fill, outline=outline, width=w)

def draw_char(d, key, x, gy, expr, t, s=1.0):
    c = CH[key]; ol = (25, 20, 30)
    bob = math.sin(t * 6 + x) * 6
    talk = 0
    # legs
    for dx in (-48, 12):
        rr(d, (x + dx * s, gy - 230 * s, x + (dx + 36) * s, gy), 8, c["pants"], ol, 5)
        rr(d, (x + (dx - 6) * s, gy - 30 * s, x + (dx + 44) * s, gy + 6 * s), 8, (240, 240, 240), ol, 5)
    ty = gy - 230 * s + bob * 0.3
    # arms
    wave_a = expr == "wave"
    for side in (-1, 1):
        ax = x + side * 95 * s
        if wave_a and side == 1:
            ang = math.sin(t * 10) * 0.4
            x2 = ax + 40 * s + math.sin(ang) * 80 * s; y2 = ty - 300 * s
            d.line([(ax, ty - 250 * s), (x2, y2)], fill=ol, width=int(56 * s))
            d.line([(ax, ty - 250 * s), (x2, y2)], fill=c["shirt"], width=int(44 * s))
            d.ellipse((x2 - 26 * s, y2 - 26 * s, x2 + 26 * s, y2 + 26 * s), fill=SKIN, outline=ol, width=5)
        elif expr in ("proud", "choc") and side == 1 or expr == "choc":
            y2 = ty - 330 * s
            d.line([(ax, ty - 250 * s), (ax + side * 30 * s, y2)], fill=ol, width=int(56 * s))
            d.line([(ax, ty - 250 * s), (ax + side * 30 * s, y2)], fill=c["shirt"], width=int(44 * s))
            d.ellipse((ax + side * 30 * s - 26 * s, y2 - 26 * s, ax + side * 30 * s + 26 * s, y2 + 26 * s), fill=SKIN, outline=ol, width=5)
        else:
            rr(d, (ax - 24 * s, ty - 270 * s, ax + 24 * s, ty - 20 * s), 10, c["shirt"], ol, 5)
            d.ellipse((ax - 26 * s, ty - 40 * s, ax + 26 * s, ty + 10 * s), fill=SKIN, outline=ol, width=5)
    # torso
    rr(d, (x - 80 * s, ty - 290 * s, x + 80 * s, ty), 18, c["shirt"], ol, 6)
    if c.get("tie"):
        d.polygon([(x, ty - 280 * s), (x - 16 * s, ty - 120 * s), (x, ty - 90 * s), (x + 16 * s, ty - 120 * s)], fill=c["tie"])
    # head
    hy = ty - 290 * s + bob * 0.6; hs = 210 * s
    hx0, hy0 = x - hs / 2, hy - hs
    rr(d, (hx0, hy0, hx0 + hs, hy0 + hs), 26, SKIN, ol, 6)
    hs_ = c["hairstyle"]
    if hs_ == "tuft":
        rr(d, (hx0 - 4, hy0 - 10, hx0 + hs + 4, hy0 + 50 * s), 18, c["hair"], ol, 6)
        d.polygon([(hx0 + 40 * s, hy0 - 8), (hx0 + 90 * s, hy0 - 50 * s), (hx0 + 120 * s, hy0 - 6)], fill=c["hair"], outline=ol)
    elif hs_ == "cap":
        rr(d, (hx0 - 6, hy0 - 30 * s, hx0 + hs + 6, hy0 + 50 * s), 22, c["cap"], ol, 6)
        rr(d, (hx0 + hs - 20, hy0 + 20 * s, hx0 + hs + 70 * s, hy0 + 50 * s), 10, c["cap"], ol, 6)
    elif hs_ == "bun":
        d.ellipse((x - 45 * s, hy0 - 70 * s, x + 45 * s, hy0 + 10 * s), fill=c["hair"], outline=ol, width=5)
        rr(d, (hx0 - 4, hy0 - 10, hx0 + hs + 4, hy0 + 45 * s), 18, c["hair"], ol, 6)
    # eyes
    ey = hy0 + 95 * s; ex = 45 * s
    blink = (t * 1.3 + x / 300) % 3.2 < 0.12
    for sd in (-1, 1):
        cx = x + sd * ex
        if expr == "choc":
            d.ellipse((cx - 24 * s, ey - 28 * s, cx + 24 * s, ey + 28 * s), fill=(255, 255, 255), outline=ol, width=4)
            d.ellipse((cx - 9 * s, ey - 9 * s, cx + 9 * s, ey + 9 * s), fill=ol)
        elif blink:
            d.line([(cx - 16 * s, ey), (cx + 16 * s, ey)], fill=ol, width=6)
        elif expr in ("smirk", "serious"):
            rr(d, (cx - 14 * s, ey - 8 * s, cx + 14 * s, ey + 14 * s), 4, ol)
            d.line([(cx - 22 * s, ey - 22 * s - sd * (6 if expr == "smirk" else 0)), (cx + 22 * s, ey - 22 * s + sd * 6)], fill=ol, width=7)
        else:
            rr(d, (cx - 12 * s, ey - 20 * s, cx + 12 * s, ey + 20 * s), 6, ol)
    if c.get("glasses"):
        for sd in (-1, 1):
            d.ellipse((x + sd * ex - 34 * s, ey - 32 * s, x + sd * ex + 34 * s, ey + 32 * s), outline=ol, width=6)
    if c.get("stache"):
        rr(d, (x - 50 * s, hy0 + 132 * s, x + 50 * s, hy0 + 152 * s), 8, (60, 45, 35))
    # mouth
    my = hy0 + 160 * s
    if expr == "choc":
        d.ellipse((x - 22 * s, my - 14 * s, x + 22 * s, my + 30 * s), fill=(120, 30, 40), outline=ol, width=4)
    elif expr == "sad":
        d.arc((x - 34 * s, my, x + 34 * s, my + 40 * s), 200, 340, fill=ol, width=7)
    elif expr == "smirk":
        d.line([(x - 30 * s, my + 10 * s), (x + 34 * s, my - 4 * s)], fill=ol, width=7)
    elif expr == "serious":
        d.line([(x - 28 * s, my + 8 * s), (x + 28 * s, my + 8 * s)], fill=ol, width=7)
    else:
        d.arc((x - 38 * s, my - 30 * s, x + 38 * s, my + 22 * s), 20, 160, fill=ol, width=8)
    if expr in ("smile", "proud", "wave"):
        for sd in (-1, 1):
            d.ellipse((x + sd * 70 * s - 16 * s, my - 18 * s, x + sd * 70 * s + 16 * s, my - 2 * s), fill=(255, 160, 150))


def draw_pigeon(d, x, gy, expr, t, s=1.0, badge=False):
    ol = (25, 20, 30); bob = abs(math.sin(t * 5 + x)) * 10
    peck = 18 * max(0, math.sin(t * 3.1 + x)) ** 8
    by = gy - 60 * s - bob
    for dx in (-30, 30):
        d.line([(x + dx * s, by + 40 * s), (x + dx * s, gy)], fill=(230, 120, 90), width=int(12 * s))
        d.line([(x + dx * s - 25 * s, gy), (x + dx * s + 25 * s, gy)], fill=(230, 120, 90), width=int(10 * s))
    d.ellipse((x - 150 * s, by - 190 * s, x + 130 * s, by + 50 * s), fill=(150, 155, 175), outline=ol, width=6)
    d.pieslice((x - 200 * s, by - 150 * s, x + 20 * s, by + 10 * s), 120, 250, fill=(110, 115, 135), outline=ol, width=5)
    d.ellipse((x - 70 * s, by - 150 * s, x + 110 * s, by - 40 * s), fill=(120, 170, 150))
    hx, hy = x + 70 * s, by - 230 * s + peck * s
    d.ellipse((hx - 80 * s, hy - 80 * s, hx + 80 * s, hy + 80 * s), fill=(150, 155, 175), outline=ol, width=6)
    d.polygon([(hx + 70 * s, hy - 5 * s), (hx + 140 * s, hy + 12 * s), (hx + 70 * s, hy + 30 * s)], fill=(240, 170, 60), outline=ol)
    er = 26 if expr == "choc" else 20
    d.ellipse((hx + 5 * s, hy - 40 * s, hx + (5 + 2 * er) * s, hy + (2 * er - 40) * s), fill=(255, 140, 40), outline=ol, width=4)
    d.ellipse((hx + (er - 3) * s, hy + (er - 52) * s, hx + (er + 17) * s, hy + (er - 32) * s), fill=ol)
    if expr == "proud" or badge:
        d.ellipse((x - 40 * s, by - 110 * s, x + 20 * s, by - 50 * s), fill=(255, 210, 50), outline=ol, width=4)
        d.text((x - 10 * s, by - 80 * s), "D", font=FB(int(36 * s)), fill=ol, anchor="mm")

def draw_desk(d):
    rr(d, (520, 1290, 1000, 1360), 8, (150, 100, 60), (60, 40, 30), 6)
    rr(d, (560, 1360, 960, GY), 6, (130, 85, 50), (60, 40, 30), 6)

# ---- backgrounds
GY = 1660
def bg_classe(board):
    im = Image.new("RGB", (W, H), (236, 222, 190)); d = ImageDraw.Draw(im)
    d.rectangle((0, GY - 40, W, H), fill=(170, 120, 80))
    for k in range(0, W, 120): d.line([(k, GY - 40), (k - 60, H)], fill=(150, 104, 68), width=4)
    d.rectangle((0, GY - 60, W, GY - 40), fill=(120, 85, 55))
    # window
    rr(d, (40, 230, 230, 560), 10, (150, 210, 250), (90, 70, 50), 12); d.line([(135, 230), (135, 560)], fill=(90, 70, 50), width=8)
    # board
    rr(d, (270, 200, 1040, 720), 14, (40, 80, 60), (120, 85, 55), 20)
    if board:
        f = FB(78)
        for k, s in enumerate(board):
            fs = f; w = d.textlength(s, font=fs)
            if w > 700: fs = FB(int(78 * 700 / w))
            d.text((655, 300 + k * 110), s, font=fs, fill=(245, 245, 235), anchor="mt")
    # clock
    d.ellipse((90, 620, 200, 730), fill=(255, 255, 255), outline=(40, 40, 40), width=8)
    d.line([(145, 675), (145, 635)], fill=(40, 40, 40), width=6); d.line([(145, 675), (175, 690)], fill=(40, 40, 40), width=6)
    return im
def bg_noir(_):
    im = Image.new("RGB", (W, H), (18, 16, 28))
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).ellipse((140, 700, 940, 1800), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(120))
    im.paste((70, 60, 110), (0, 0), m)
    return im
def bg_res(res):
    im = Image.new("RGB", (W, H), (200, 205, 215)); d = ImageDraw.Draw(im)
    d.rectangle((0, GY - 40, W, H), fill=(120, 125, 140))
    for k in range(6): rr(d, (40 + k * 170, 380, 190 + k * 170, 1500), 8, (90, 120, 170), (50, 60, 80), 6)
    rr(d, (150, 160, 930, 760), 10, (196, 150, 100), (120, 85, 55), 16)
    rr(d, (210, 210, 870, 720), 4, (255, 255, 250))
    d.text((540, 240), "RÉSULTATS", font=FB(70), fill=(200, 30, 40), anchor="mt")
    for k, s in enumerate(res): d.text((540, 380 + k * 110), s, font=FBo(64), fill=(30, 30, 40), anchor="mt")
    if not res: d.text((540, 430), "? ? ?", font=FB(110), fill=(30, 30, 40), anchor="mt")
    return im
def bg_bureau(_):
    im = Image.new("RGB", (W, H), (120, 90, 70)); d = ImageDraw.Draw(im)
    for k in range(0, W, 90): d.rectangle((k, 0, k + 44, GY), fill=(130, 98, 76))
    d.rectangle((0, GY - 40, W, H), fill=(80, 30, 40))
    rr(d, (320, 230, 760, 560), 8, (230, 200, 120), (60, 40, 30), 14)
    d.text((540, 330), "PROVISEUR", font=FB(64), fill=(60, 40, 30), anchor="mt")
    d.text((540, 420), "bureau 001", font=FBo(44), fill=(60, 40, 30), anchor="mt")
    rr(d, (880, 1300, 1000, 1640), 10, (60, 140, 70)); d.ellipse((840, 1150, 1040, 1350), fill=(60, 160, 80))
    return im
BG = {"classe": lambda l: bg_classe(l.get("board")), "noir": lambda l: bg_noir(None), "resultats": lambda l: bg_res(l.get("res", [])), "bureau": lambda l: bg_bureau(None)}
cache = {}
def bg_for(i):
    if i not in cache: cache[i] = BG[L[i]["bg"]](L[i])
    return cache[i]

def ease(t): t = max(0, min(1, t)); return t * t * (3 - 2 * t)

def prop(d, s, a):
    if a <= 0: return
    sc = 0.4 + 0.6 * ease(a) + 0.08 * math.sin(a * math.pi)
    w, h = 420 * sc, 540 * sc; cx, cy = 540, 520
    im = Image.new("RGBA", (int(w) + 20, int(h) + 20), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
    rr(dd, (10, 10, w + 10, h + 10), 10, (255, 255, 250), (40, 40, 50), 6)
    for k in range(6): dd.line([(40, 120 * sc + k * 60 * sc), (w - 20, 120 * sc + k * 60 * sc)], fill=(170, 200, 230), width=3)
    dd.text((40, 30 * sc), "Contrôle", font=FBo(int(44 * sc)), fill=(40, 40, 60))
    if s != "vide":
        dd.ellipse((w * 0.12, h * 0.35, w * 0.95, h * 0.9), outline=(220, 30, 30), width=int(12 * sc))
        dd.text((w * 0.54, h * 0.62), s, font=FB(int(130 * sc)), fill=(220, 30, 30), anchor="mm")
    im = im.rotate(-6, expand=True, resample=Image.BICUBIC)
    return im, (int(cx - im.width / 2), int(cy - im.height / 2))

def caption(img, t):
    cur = None
    for wd in words:
        if wd[1] <= t < wd[2] + 0.05: cur = wd
    if not cur: return
    x, a, b, li = cur
    p = min(1, (t - a) / 0.08); sc = 0.85 + 0.15 * ease(p)
    f = FB(int(118 * sc)); d = ImageDraw.Draw(img)
    s = x
    w = d.textlength(s, font=f)
    if w > 980: f = FB(int(118 * sc * 980 / w))
    col = (255, 230, 60) if any(ch.isdigit() for ch in x) or x.strip(".,!?:").lower() in ("pigeon", "kenzo", "gérard", "rou", "absent", "présent", "frites", "plumes", "délégué", "graines", "vingt-sept", "douze", "trois") else (255, 255, 255)
    d.text((540, 1215), s, font=f, fill=col, anchor="mm", stroke_width=12, stroke_fill=(0, 0, 0))

def hook(img, t):
    if t > 3.2: return
    a = 1 - ease((t - 2.7) / 0.5)
    d = ImageDraw.Draw(img)
    rr(d, (60, 40, 1020, 230), 26, (255, 230, 60), (0, 0, 0), 8)
    d.text((540, 88), "Dans mon collège…", font=FBo(54), fill=(0, 0, 0), anchor="mm")
    d.text((540, 170), "on a élu un PIGEON délégué", font=FB(66), fill=(200, 20, 30), anchor="mm")

def badge(img, s, a):
    if a <= 0: return
    d = ImageDraw.Draw(img); sc = ease(a)
    f = FB(int(120 * (0.5 + 0.5 * sc)))
    d.text((540, 820), s, font=f, fill=(255, 200, 40), anchor="mm", stroke_width=10, stroke_fill=(120, 40, 0))

def endcard(img, a):
    if a <= 0: return
    d = ImageDraw.Draw(img)
    rr(d, (80, 1380, 1000, 1560), 24, (0, 0, 0), (255, 230, 60), 6)
    d.text((540, 1470), "Gérard président → PARTIE 2", font=FB(62), fill=(255, 230, 60), anchor="mm")

def frame(n):
    t = n / FPS; i = line_at(t); l = L[i]
    base = bg_for(i).copy(); d = ImageDraw.Draw(base)
    lt = t - starts[i]
    chars = l.get("chars", [])
    if l.get("desk"): draw_desk(d)
    for k, ch in enumerate(chars):
        key, x, expr = ch[:3]; extra = ch[3] if len(ch) > 3 else None
        gy = extra if isinstance(extra, (int, float)) else GY
        enter = ease(lt / 0.25) if (i == 0 or [c[0] for c in L[i - 1].get("chars", [])].count(key) == 0) else 1
        if key == "pigeon":
            draw_pigeon(d, x - 20, gy + (1 - enter) * 160, expr, t, 1.8 if gy == GY else 1.3)
        else:
            draw_char(d, key, x, gy + (1 - enter) * 160, expr, t, 1.3)
            if extra == "plumes":
                hy = gy - 520 * 1.3 - 210 * 1.3
                for k2, dx in enumerate((-60, -20, 20, 60)):
                    d.polygon([(x + dx * 1.3, hy + 10), (x + dx * 1.3 - 25 + k2 * 8, hy - 110), (x + dx * 1.3 + 22, hy + 5)], fill=(160, 165, 185), outline=(25, 20, 30))
    if l.get("prop"):
        r = prop(d, l["prop"], lt / 0.35)
        if r: base.paste(r[0], r[1], r[0])
    if l.get("badge"): badge(base, l["badge"], lt / 0.3)
    # camera
    z = l.get("zoom", 1.0); z = 1 + (z - 1) * ease(lt / 0.6)
    z *= 1 + 0.012 * math.sin(t * 0.7)
    sx = sy = 0
    if l.get("shake") and lt < 0.5:
        k = (0.5 - lt) * 36; sx = random.uniform(-k, k); sy = random.uniform(-k, k)
    if z != 1 or sx or sy:
        ax, ay = 540, 1150
        box = (ax - ax / z + sx, ay - ay / z + sy, ax + (W - ax) / z + sx, ay + (H - ay) / z + sy)
        base = base.transform((W, H), Image.EXTENT, box, resample=Image.BILINEAR)
    caption(base, t)
    hook(base, t)
    if l.get("end"): endcard(base, (t - starts[i]) / 0.4)
    return base

random.seed(3)
if len(sys.argv) > 4:
    for tt in map(float, sys.argv[4].split(',')): frame(int(tt*FPS)).resize((540,960)).save(f'/tmp/prev_{tt}.png')
    sys.exit()
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                      "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "/tmp/lycee_v.mp4"], stdin=subprocess.PIPE)
for n in range(NF):
    p.stdin.write(frame(n).tobytes())
p.stdin.close(); p.wait()

# ---- audio : voix + musique procédurale + effets
SR = 44100; N = int(END * SR); mix = np.zeros(N)
def load(fn):
    w = wave.open(fn); a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(float) / 32768; sr = w.getframerate(); w.close()
    x = np.interp(np.arange(0, len(a) * SR / sr) * sr / SR, np.arange(len(a)), a); return x
for i in range(len(L)):
    v = load(f"{VD}/v{i}.wav") * 0.8; s = int(starts[i] * SR); mix[s:s + len(v)] += v[:N - s]
# musique : petite boucle pizzicato (do-sol-la-fa) 100 bpm
bpm = 104; beat = 60 / bpm; tt = np.arange(N) / SR
prog = [[60, 64, 67], [55, 59, 62], [57, 60, 64], [53, 57, 60]]
mus = np.zeros(N)
def pluck(f, dur, amp):
    n = int(dur * SR); x = np.arange(n) / SR
    return amp * np.sin(2 * np.pi * f * x) * np.exp(-x * 9) + amp * 0.3 * np.sin(4 * np.pi * f * x) * np.exp(-x * 14)
k = 0; t0 = 0.0
while t0 < END:
    ch = prog[(k // 8) % 4]; note = ch[[0, 1, 2, 1, 0, 2, 1, 2][k % 8]] + 12
    f = 440 * 2 ** ((note - 69) / 12); s = int(t0 * SR); pl = pluck(f, 0.5, 0.025)
    mus[s:s + len(pl)] += pl[:N - s]
    if k % 4 == 0:
        fb = 440 * 2 ** ((ch[0] - 24 - 69) / 12); bs = pluck(fb, 0.9, 0.03); mus[s:s + len(bs)] += bs[:N - s]
    if k % 2 == 0:
        nz = np.random.randn(int(0.04 * SR)) * np.exp(-np.arange(int(0.04 * SR)) / SR * 90) * 0.008; mus[s:s + len(nz)] += nz[:N - s]
    t0 += beat / 2; k += 1
mix += mus
# effets : « boum » sur les lignes à secousse, « swoosh » sur zooms
for i, l in enumerate(L):
    s = int(starts[i] * SR)
    if l.get("shake"):
        n = int(0.5 * SR); x = np.arange(n) / SR
        b = 0.18 * np.sin(2 * np.pi * (90 - 60 * x) * x) * np.exp(-x * 7); mix[s:s + n] += b[:N - s]
    elif l.get("zoom", 1) > 1:
        n = int(0.35 * SR); nz = np.random.randn(n) * np.hanning(n) * 0.05
        nz = np.convolve(nz, np.ones(12) / 12, "same"); mix[s:s + n] += nz[:N - s]
mix = mix / max(1e-6, np.abs(mix).max()) * 0.5
w = wave.open("/tmp/lycee_a.wav", "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes()); w.close()
r = subprocess.run(["ffmpeg", "-y", "-i", "/tmp/lycee_a.wav", "-af", "loudnorm=I=-17:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
m = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
ln = f"loudnorm=I=-17:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "/tmp/lycee_v.mp4", "-i", "/tmp/lycee_a.wav", "-af", ln + ",aresample=44100", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", OUT], check=True)
print("OK", OUT, round(END, 1), "s")
