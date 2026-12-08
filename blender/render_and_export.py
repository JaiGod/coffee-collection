
import bpy, os, sys, traceback
base = r"C:\Users\jaine\Documents\coffee-collection"
def log(m):
    with open(os.path.join(base, "blender", "run.log"), "a", encoding="utf-8") as f: f.write(str(m) + "\n")
try:
    assert bpy.data.filepath.lower().endswith("coffee_collection.blend"), bpy.data.filepath
    src = open(os.path.join(base, "blender", "build_coffee_scene.py"), encoding="utf-8").read()
    exec(compile(src, "build_coffee_scene.py", "exec"), {"__name__": "__main__"})
    try:
        pr = bpy.context.preferences.addons["cycles"].preferences; pr.get_devices()
        if pr.compute_device_type != 'NONE':
            for s in bpy.data.scenes: s.cycles.device = 'GPU'
        log("device " + pr.compute_device_type)
    except Exception as e: log("gpu skip " + str(e))
    bpy.ops.wm.save_mainfile(); log("built+saved " + bpy.data.filepath)
    S3 = bpy.data.scenes["Cinematic3D"]; S2 = bpy.data.scenes["Infographic2D"]
    for d in ("renders", "models"): os.makedirs(os.path.join(base, d), exist_ok=True)
    if "render" in sys.argv:
        S2.render.filepath = os.path.join(base, "renders", "2d_coffee_guide.png")
        bpy.ops.render.render(write_still=True, scene=S2.name); log("rendered 2d")
        for cam, fn, smp, ex in (("Cam_Lineup", "3d_lineup.png", 128, 0.0), ("Cam_Hero", "3d_hero.png", 160, -0.45), ("Cam_Top", "3d_flatlay.png", 96, -0.1)):
            S3.camera = bpy.data.objects[cam]; S3.cycles.samples = smp; S3.view_settings.exposure = ex
            S3.render.filepath = os.path.join(base, "renders", fn)
            bpy.ops.render.render(write_still=True, scene=S3.name); log("rendered " + fn)
        S3.camera = bpy.data.objects["Cam_Lineup"]; S3.view_settings.exposure = 0
    if "export" in sys.argv:
        vl = bpy.context.view_layer
        def tree(o):
            out = [o]
            for c in o.children: out += tree(c)
            return out
        def export(objs, fn):
            for o in S3.objects: o.select_set(False)
            for o in objs:
                if not o.get("no_export"): o.select_set(True)
            bpy.ops.export_scene.gltf(filepath=os.path.join(base, "models", fn), use_selection=True, export_apply=True, export_format='GLB', export_cameras=False, export_lights=False)
            log("exported " + fn + " " + str(os.path.getsize(os.path.join(base, "models", fn))))
        names = ["Espresso","Macchiato","Cappuccino","Flat White","Americano","Latte","Mocha","Iced Latte","Moka Pot"]
        for n in names:
            r = bpy.data.objects[n]; loc = r.location.copy(); rz = r.rotation_euler.z
            r.location = (0,0,0); r.rotation_euler.z = 0; vl.update()
            export(tree(r), n.lower().replace(" ", "-") + ".glb")
            r.location = loc; r.rotation_euler.z = rz
        vl.update()
        allo = []
        for n in names: allo += tree(bpy.data.objects[n])
        allo += tree(bpy.data.objects["Beans"]) + tree(bpy.data.objects["ChocolateChunks"])
        export(allo, "coffee-collection.glb")
    bpy.ops.wm.save_mainfile()
    log("DONE")
except Exception:
    log("ERROR\n" + traceback.format_exc())
