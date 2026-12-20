import sys, time, json, glob, bpy, math
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.dirname(__import__("os").path.abspath(__file__))))
from cubik.lib import Perso
from cubik import decors
eng, deco, out = sys.argv[1], sys.argv[2], sys.argv[3]
bpy.ops.wm.read_factory_settings(use_empty=True)
pl = decors.DECORS[deco]()
P = [Perso(json.load(open(f))) for f in sorted(glob.glob(sys.path[0] + "/personnages/*.json"))]
emo = ["peur", "joie", "surpris", "colere"]
for k, p in enumerate(P): p.pose(-2.4 + k * 1.6, -3.3, 0, t=1.0, emotion=emo[k], bras=[-1, 1, 0, 0][k])
bpy.ops.object.camera_add(location=(0, -6.2, 2.0), rotation=(math.radians(88), 0, 0)); cam = bpy.context.object
cam.data.lens = 24; sc = bpy.context.scene; sc.camera = cam
sc.render.resolution_x, sc.render.resolution_y = 540, 960
sc.render.engine = eng
if eng == "CYCLES":
    sc.cycles.device = "CPU"; sc.cycles.samples = int(sys.argv[4]); sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 1; sc.cycles.transmission_bounces = 0; sc.render.use_persistent_data = True; sc.cycles.use_adaptive_sampling = True
sc.render.filepath = out
for i in range(3):
    P[0].pose(-2.4, -3.3, 0, t=1.0 + i*0.1, marche=1)
    t = time.time(); bpy.ops.render.render(write_still=True); print("RENDER", eng, deco, sys.argv[4], round(time.time() - t, 2), "s")
