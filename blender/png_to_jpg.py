
import bpy, os
base = r"C:\Users\jaine\Documents\coffee-collection"
s = bpy.context.scene
s.view_settings.view_transform = 'Standard'; s.view_settings.look = 'None'
s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 90
for f in os.listdir(os.path.join(base, "renders")):
    if f.endswith(".png"):
        im = bpy.data.images.load(os.path.join(base, "renders", f))
        im.save_render(os.path.join(base, "renders", f[:-4] + ".jpg"), scene=s)
