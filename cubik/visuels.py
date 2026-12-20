# Photo de profil (1000x1000) et bannière YouTube (2560x1440) : Léo triste/gris vs Sam joyeux/orange.
# Usage : python -m cubik.visuels sortie_dir
import bpy, json, math, os, sys
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from . import lib
from .lib import Perso
RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = os.path.join(RACINE, "assets", "fonts", "InterDisplay-Black.otf")


def scene(w, h, cam_loc, cible, lens, out):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; lib.MATS.clear()
    wd = bpy.data.worlds.new("w"); sc.world = wd; bg = wd.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0, 0, 0, 1); bg.inputs[1].default_value = 0
    sc.render.film_transparent = True
    P = {k: Perso(json.load(open(os.path.join(RACINE, "personnages", k + ".json")))) for k in ("leo", "sam")}
    P["leo"].pose(-0.55, 0, yaw=0.25, emotion="joie"); P["sam"].pose(0.55, 0, yaw=-0.25, emotion="malin")
    for loc, e, col in (((-3, -4, 4), 500, (0.8, 0.85, 1)), ((3, -4, 4), 600, (1, 0.9, 0.8)), ((0, 3, 4), 700, (1, 1, 1))):
        bpy.ops.object.light_add(type='AREA', location=loc); L = bpy.context.object
        L.data.energy = e; L.data.size = 3; L.data.color = col
        L.rotation_euler = (Vector((0, 0, 1.8)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    bpy.ops.object.camera_add(location=cam_loc); cam = bpy.context.object; cam.data.lens = lens; sc.camera = cam
    cam.rotation_euler = (Vector(cible) - Vector(cam_loc)).to_track_quat('-Z', 'Y').to_euler()
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 64; sc.cycles.use_denoising = True
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy"; sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"
    sc.render.filepath = out; bpy.ops.render.render(write_still=True)
    return Image.open(out).convert("RGBA")


def fond(w, h):
    """Gauche bleu nuit (fait ressortir le rouge de Léo), droite doré (fait ressortir le noir de Sam), coupure en diagonale."""
    im = Image.new("RGB", (w, h), (28, 40, 95)); d = ImageDraw.Draw(im)
    d.polygon([(w * 0.56, 0), (w, 0), (w, h), (w * 0.44, h)], fill=(240, 150, 40))
    return im


def ombre(im, perso):
    sh = Image.new("RGBA", perso.size, (0, 0, 0, 0)); a = perso.split()[3].point(lambda v: v * 0.45)
    sh.putalpha(a); sh = sh.filter(ImageFilter.GaussianBlur(18))
    im.paste(sh, (14, 18), sh); im.paste(perso, (0, 0), perso)


def main(out):
    os.makedirs(out, exist_ok=True)
    # Photo de profil : têtes en gros plan, centrées pour le recadrage rond
    p = scene(1000, 1000, (0, -4.2, 2.15), (0, 0, 1.95), 50, "/tmp/v_profil.png")
    im = fond(1000, 1000).convert("RGBA"); ombre(im, p); im.convert("RGB").save(os.path.join(out, "photo_profil.png"))
    # Bannière : persos au centre (zone sûre 1546x423), texte de part et d'autre
    b = scene(2560, 1440, (0, -10, 1.95), (0, 0, 1.9), 50, "/tmp/v_banniere.png")
    im = fond(2560, 1440).convert("RGBA"); ombre(im, b); d = ImageDraw.Draw(im)
    f1, f2 = ImageFont.truetype(FONT, 120), ImageFont.truetype(FONT, 56)
    def txt(x, y, s, f, ancre):
        d.text((x + 5, y + 6), s, font=f, fill=(0, 0, 0, 120), anchor=ancre); d.text((x, y), s, font=f, fill="white", anchor=ancre)
    def fit(s, wmax, t0):  # taille de police qui tient dans la zone sûre
        t = t0
        while ImageFont.truetype(FONT, t).getlength(s) > wmax: t -= 2
        return ImageFont.truetype(FONT, t)
    fa = fit("HISTOIRES", 380, 140); fb = fit("ANIMÉES", 380, 140); fs = fit("@histoires.animees.tv", 380, 50)
    txt(900, 680, "HISTOIRES", fa, "rm"); txt(1660, 680, "ANIMÉES", fb, "lm")
    txt(900, 790, "LÉO & SAM", fs, "rm"); txt(1660, 790, "@histoires.animees.tv", fs, "lm")
    im.convert("RGB").save(os.path.join(out, "banniere_youtube.png"))
    print(out)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "/tmp/visuels")
