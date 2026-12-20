# Planche de référence (turnaround) d'un personnage : 8 vues, même caméra, fond uni.
# Usage : python -m cubik.planche leo [sortie.png]
import bpy, json, math, os, sys
from PIL import Image, ImageDraw, ImageFont
from .lib import Perso, box, mat
RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VUES = [("FACE", 0), ("TROIS-QUARTS AVANT DROIT", 45), ("PROFIL DROIT", 90), ("TROIS-QUARTS ARRIÈRE DROIT", 135),
        ("DOS", 180), ("TROIS-QUARTS ARRIÈRE GAUCHE", 225), ("PROFIL GAUCHE", 270), ("TROIS-QUARTS AVANT GAUCHE", 315)]


def main(pid, out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    w = bpy.data.worlds.new("w"); sc.world = w; w.node_tree.nodes["Background"].inputs[0].default_value = (0.8, 0.8, 0.82, 1)
    fiche = json.load(open(os.path.join(RACINE, "personnages", pid + ".json")))
    p = Perso(fiche); h = 2.75 * p.t
    for loc, e in (((-3, -4, 5), 450), ((3, -3, 3), 180), ((0, 4, 4), 300)):
        bpy.ops.object.light_add(type='AREA', location=loc); L = bpy.context.object; L.data.energy = e; L.data.size = 3
        L.rotation_euler = ((-1) * __import__("mathutils").Vector(loc) + __import__("mathutils").Vector((0, 0, 1))).to_track_quat('-Z', 'Y').to_euler()
    bpy.ops.object.camera_add(location=(0, -9, h / 2), rotation=(math.pi / 2, 0, 0)); cam = bpy.context.object
    cam.data.type = 'ORTHO'; cam.data.ortho_scale = h * 1.15; sc.camera = cam
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 32; sc.cycles.use_denoising = True
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy"
    sc.render.resolution_x, sc.render.resolution_y = 600, 900
    tmp = "/tmp/planche_" + pid; os.makedirs(tmp, exist_ok=True); imgs = []
    for nom, deg in VUES:
        p.pose(0, 0, yaw=math.radians(deg))
        sc.render.filepath = f"{tmp}/{deg:03d}.png"; bpy.ops.render.render(write_still=True); imgs.append((nom, sc.render.filepath))
    W, H, T = 600, 900, 60
    fnt = os.path.join(RACINE, "assets", "fonts", "InterDisplay-Black.otf")
    f1, f2 = ImageFont.truetype(fnt, 26), ImageFont.truetype(fnt, 64)
    sheet = Image.new("RGB", (4 * W, 2 * (H + T) + 110), (235, 235, 238)); d = ImageDraw.Draw(sheet)
    d.text((30, 25), f"{fiche['nom'].upper()} - PLANCHE DE RÉFÉRENCE", font=f2, fill=(30, 30, 35))
    for i, (nom, fp) in enumerate(imgs):
        x, y = (i % 4) * W, 110 + (i // 4) * (H + T)
        sheet.paste(Image.open(fp).convert("RGB"), (x, y))
        tw = d.textlength(nom, font=f1); d.text((x + (W - tw) / 2, y + H + 15), nom, font=f1, fill=(40, 40, 45))
    sheet.save(out); print(out)


if __name__ == "__main__":
    pid = sys.argv[1]; main(pid, sys.argv[2] if len(sys.argv) > 2 else f"/tmp/planche_{pid}.png")
