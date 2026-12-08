
import bpy, bmesh, math, random
from mathutils import Matrix
random.seed(11)
PI = math.pi

# ---------- clean slate (this file only) ----------
scenes = list(bpy.data.scenes)
for s in scenes[1:]: bpy.data.scenes.remove(s)
for coll in (bpy.data.objects, bpy.data.meshes, bpy.data.curves, bpy.data.materials, bpy.data.lights,
             bpy.data.cameras, bpy.data.worlds, bpy.data.collections):
    if len(coll): bpy.data.batch_remove(list(coll))
S3 = bpy.data.scenes[0]; S3.name = "Cinematic3D"
S2 = bpy.data.scenes.new("Infographic2D")
COL = S3.collection
P = None

# ---------- materials ----------
def mat(name, color, rough=.4, metal=0, trans=0, ior=1.45, coat=0, sheen=0, emit=0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Transmission Weight"].default_value = trans
    b.inputs["IOR"].default_value = ior
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Sheen Weight"].default_value = sheen
    if emit:
        b.inputs["Emission Color"].default_value = (*color, 1)
        b.inputs["Emission Strength"].default_value = emit
    return m
M = {
 "glass": mat("Glass", (1,1,1), .02, 0, 1.0, 1.45),
 "ice": mat("Ice", (.92,.96,1), .2, 0, .85, 1.31),
 "ceramic": mat("Ceramic", (.93,.91,.87), .12, coat=.6),
 "espresso": mat("Espresso", (.045,.018,.008), .15, coat=.5),
 "crema": mat("Crema", (.52,.28,.1), .4, sheen=.3),
 "surface": mat("CremaSurface", (.5,.25,.09), .45, sheen=.3),
 "milk": mat("SteamedMilk", (.8,.62,.42), .4),
 "micro": mat("MicrofoamMilk", (.72,.5,.3), .4, sheen=.2),
 "milk_cold": mat("ColdMilk", (.93,.88,.79), .3),
 "foam": mat("MilkFoam", (.95,.91,.83), .65, sheen=.5),
 "art": mat("LatteArt", (.97,.94,.88), .6, sheen=.4),
 "choc": mat("Chocolate", (.1,.04,.02), .25, coat=.3),
 "water": mat("HotWater", (.3,.14,.05), .08, coat=.4),
 "bean": mat("CoffeeBean", (.09,.045,.022), .38),
 "straw": mat("Straw", (.8,.08,.1), .3),
 "metal": mat("Aluminum", (.82,.82,.84), .24, 1.0),
 "steel": mat("Steel", (.75,.75,.76), .15, 1.0),
 "black": mat("Bakelite", (.02,.02,.02), .4),
 "ink": mat("Ink", (.15,.075,.035), .6),
 "accent": mat("Accent", (.45,.22,.08), .6),
 "paper": mat("Paper", (.93,.88,.78), .9),
 "shelf": mat("Shelf", (.5,.32,.18), .6),
 "bokeh": mat("Bokeh", (1,.62,.25), .5, emit=25),
}
# wood
wood = bpy.data.materials.new("WoodTable"); wood.use_nodes = True
nt = wood.node_tree; b = nt.nodes["Principled BSDF"]
tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
mp.inputs["Scale"].default_value = (.12, 1.4, 1)
wv = nt.nodes.new("ShaderNodeTexWave"); wv.bands_direction = 'Y'
wv.inputs["Scale"].default_value = 1.6; wv.inputs["Distortion"].default_value = 7
wv.inputs["Detail"].default_value = 4; wv.inputs["Detail Scale"].default_value = 1.4
cr = nt.nodes.new("ShaderNodeValToRGB")
cr.color_ramp.elements[0].color = (.05,.022,.01,1); cr.color_ramp.elements[1].color = (.22,.105,.045,1)
nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], wv.inputs["Vector"])
nt.links.new(wv.outputs["Fac"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], b.inputs["Base Color"])
b.inputs["Roughness"].default_value = .42
M["wood"] = wood
# steam
st = bpy.data.materials.new("Steam"); st.use_nodes = True
nt = st.node_tree; b = nt.nodes["Principled BSDF"]
b.inputs["Base Color"].default_value = (1,1,1,1); b.inputs["Roughness"].default_value = 1
b.inputs["Emission Color"].default_value = (1,.95,.88,1); b.inputs["Emission Strength"].default_value = .5
uv = nt.nodes.new("ShaderNodeUVMap"); sp = nt.nodes.new("ShaderNodeSeparateXYZ")
nt.links.new(uv.outputs["UV"], sp.inputs["Vector"])
def mth(op, a, bv):
    n = nt.nodes.new("ShaderNodeMath"); n.operation = op
    for i, v in enumerate((a, bv)):
        if isinstance(v, (int, float)): n.inputs[i].default_value = v
        else: nt.links.new(v, n.inputs[i])
    return n.outputs[0]
u = sp.outputs["X"]; v = sp.outputs["Y"]
a = mth('SUBTRACT', 1, mth('POWER', mth('SUBTRACT', mth('MULTIPLY', u, 2), 1), 2))
bb = mth('MULTIPLY', mth('MULTIPLY', v, mth('SUBTRACT', 1, v)), 4)
nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.2
al = mth('MULTIPLY', mth('MULTIPLY', mth('MULTIPLY', a, bb), nz.outputs["Fac"]), .32)
nt.links.new(al, b.inputs["Alpha"])
M["steam"] = st

# ---------- mesh helpers ----------
def mesh_obj(name, bm, m, loc=(0,0,0), rot=(0,0,0), scale=(1,1,1), smooth=True):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = smooth
    o = bpy.data.objects.new(name, me); COL.objects.link(o)
    o.location = loc; o.rotation_euler = rot; o.scale = scale; o.parent = P
    if m: me.materials.append(m)
    return o
def lathe(name, prof, segs=64, m=None, loc=(0,0,0), smooth=True, rot=(0,0,0)):
    bm = bmesh.new(); rings = []
    for r, z in prof:
        if r < 1e-6: rings.append([bm.verts.new((0,0,z))])
        else: rings.append([bm.verts.new((r*math.cos(2*PI*i/segs), r*math.sin(2*PI*i/segs), z)) for i in range(segs)])
    for A, B in zip(rings, rings[1:]):
        for i in range(segs):
            j = (i+1) % segs
            if len(A) == 1 and len(B) == 1: continue
            if len(A) == 1: bm.faces.new((A[0], B[j], B[i]))
            elif len(B) == 1: bm.faces.new((A[i], A[j], B[0]))
            else: bm.faces.new((A[i], A[j], B[j], B[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return mesh_obj(name, bm, m, loc, rot, smooth=smooth)
def sphere(name, m, loc, scale, rot=(0,0,0)):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=1)
    return mesh_obj(name, bm, m, loc, rot, scale)
def box(name, m, loc, scale, rot=(0,0,0)):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    return mesh_obj(name, bm, m, loc, rot, scale, smooth=False)
def cyl(name, m, loc, r, depth, rot=(0,0,0), r2=None, segs=20, smooth=True):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r, radius2=r if r2 is None else r2, depth=depth)
    return mesh_obj(name, bm, m, loc, rot, smooth=smooth)
def torus(name, m, loc, major, minor, rot=(0,0,0), scale=(1,1,1)):
    prof = [(major + minor*math.cos(2*PI*i/12), minor*math.sin(2*PI*i/12)) for i in range(13)]
    o = lathe(name, prof, 40, m, loc, rot=rot); o.scale = scale; return o
def discs(name, m, items, z):
    bm = bmesh.new()
    for cx, cy, a, bq, rot in items:
        vs = []
        for i in range(20):
            t = 2*PI*i/20; x = a*math.cos(t); y = bq*math.sin(t)
            vs.append(bm.verts.new((cx + x*math.cos(rot) - y*math.sin(rot), cy + x*math.sin(rot) + y*math.cos(rot), z)))
        bm.faces.new(vs)
    return mesh_obj(name, bm, m, smooth=False)
def lin(a, b, n): return [a + (b-a)*i/(n-1) for i in range(n)]
def empty(name, loc, rotz=0):
    o = bpy.data.objects.new(name, None); COL.objects.link(o); o.location = loc; o.rotation_euler = (0,0,rotz)
    o.empty_display_size = .3; return o
def text(name, body, loc, size, m, ax='CENTER'):
    c = bpy.data.curves.new(name, 'FONT'); c.body = body; c.size = size; c.align_x = ax; c.align_y = 'CENTER'
    o = bpy.data.objects.new(name, c); COL.objects.link(o); o.location = loc; o.rotation_euler = (PI/2,0,0); o.parent = P
    c.materials.append(m); return o

# ---------- parts ----------
def rosetta(n, top, rr):
    it = []
    for i in range(6):
        t = i/5; s = 1 - .5*t; y = (-.5 + .85*t)*rr
        for sd in (-1, 1): it.append((sd*.2*rr*s, y, .3*rr*s, .07*rr, sd*math.radians(28)))
    for sd in (-1, 1): it.append((sd*.085*rr, .52*rr, .16*rr, .095*rr, sd*math.radians(52)))
    it.append((0, -.08*rr, .018*rr, .6*rr, 0))
    discs(n+"_LatteArt", M["art"], it, top + .004)
def spiral(n, top, rr):
    bm = bmesh.new()
    for arm in range(2):
        prev = None
        for i in range(61):
            t = .06 + .94*i/60; ang = t*3.3*PI + arm*PI; r = rr*.88*t; w = rr*.11*(.25 + .75*math.sin(PI*t))
            pa = bm.verts.new(((r-w/2)*math.cos(ang), (r-w/2)*math.sin(ang), top+.004))
            pb = bm.verts.new(((r+w/2)*math.cos(ang), (r+w/2)*math.sin(ang), top+.004))
            if prev: bm.faces.new((prev[0], prev[1], pb, pa))
            prev = (pa, pb)
    mesh_obj(n+"_CocoaSwirl", bm, M["art"], smooth=False)
def steam(n, top, rr):
    for k in range(2):
        bm = bmesh.new(); uvl = bm.loops.layers.uv.new(); H = 1.25 + .3*k; ph = random.random()*6; prev = None
        for i in range(25):
            v = i/24; w = .22*(.55 + v); cx = (-.12 + .24*k)*rr*2 + .09*math.sin(v*5.5 + ph); y = .05*math.sin(v*4 + ph)
            pa = bm.verts.new((cx - w/2, y, top + .05 + H*v)); pb = bm.verts.new((cx + w/2, y, top + .05 + H*v))
            if prev:
                f = bm.faces.new((prev[0], prev[1], pb, pa))
                for lp, uvv in zip(f.loops, ((0, prev[2]), (1, prev[2]), (1, v), (0, v))): lp[uvl].uv = uvv
            prev = (pa, pb, v)
        o = mesh_obj(n+"_Steam%d" % k, bm, M["steam"]); o["no_export"] = 1
        o.visible_shadow = False
def spoon(n, r):
    sphere(n+"_SpoonBowl", M["steel"], (-.28, -(r+.1), .16), (.13, .085, .025), (0, -.12, .25))
    box(n+"_SpoonHandle", M["steel"], (.12, -(r+.0), .15), (.62, .035, .012), (0, 0, .25))

def make_drink(d, loc, info=False, rotz=0):
    global P
    n = d["name"].replace(" ", "")
    root = empty(d["name"], loc, rotz); P = root
    if d.get("moka"):
        prof = [(0,0),(.7,0),(.72,.05),(.62,.72),(.45,.78),(.43,.84),(.52,.92),(.62,1.6),(.64,1.7),(.56,1.78),(.3,1.9),(0,1.96)]
        lathe(n+"_Body", prof, 8, M["metal"], smooth=False, rot=(0,0,PI/8))
        for nm, sc, x, z in (("Grip",(.08,.17,.78),1.0,1.22),("ArmLow",(.34,.15,.07),.8,.9),("ArmTop",(.34,.15,.07),.8,1.56)):
            box(n+"_Handle"+nm, M["black"], (x,0,z), sc)
        cyl(n+"_Spout", M["metal"], (-.72,0,1.66), .17, .34, (0,-PI/2,0), r2=.02, segs=8, smooth=False)
        sphere(n+"_Knob", M["black"], (0,0,2.0), (.1,.1,.1))
        if info:
            for lb, z in (("Brewed coffee",1.3),("Filter basket",.82),("Water chamber",.38)):
                text(n+"_lbl", lb, (-1.05,0,z), .17, M["ink"], 'RIGHT'); box(n+"_ln", M["accent"], (-.86,-.75,z), (.28,.01,.012))
        P = None; return root
    glass = True if info else d.get("glass", True)
    r0, r1, h = d["r0"], d["r1"], d["h"]
    t = .035 if glass else .05; base = .11 if glass else .09
    R = lambda z: r0 + (r1-r0)*(z/h)**.8
    Rin = lambda z: R(z) - t
    z0 = 0
    if d.get("saucer") and not info:
        s = r1 + .45
        lathe(n+"_Saucer", [(0,.035),(.55*s,.035),(.8*s,.07),(.96*s,.13),(s,.135),(.97*s,.1),(.8*s,.03),(.5*s,0),(0,0)], 64, M["ceramic"])
        z0 = .035
        if d.get("spoon"): spoon(n, r1)
    cm = M["glass"] if glass else M["ceramic"]
    prof = [(0,0),(r0-.08,0),(r0-.03,.012),(r0,.05)] + [(R(z),z) for z in lin(.1,h,16)]
    prof += [(r1+.006,h+.006),(r1-t*.5,h+.012),(r1-t,h)]
    prof += [(Rin(z),z) for z in lin(h-.03,base+.03,14)] + [(Rin(base)-.05,base),(0,base)]
    lathe(n+"_Cup", prof, 64, cm, (0,0,z0))
    mj = min(.21, h*.26); zc = h*.56
    torus(n+"_Handle", cm, (R(zc)+mj, 0, z0+zc), mj, .032, (PI/2,0,0), (1,1,1.12))
    U = h - base - d.get("margin", .08); z = base; lay = []
    for key, lb, fr in d["layers"]:
        z1 = z + fr*U
        lathe(n+"_"+lb.replace(" ",""), [(0,z)] + [(Rin(zz)-.003, zz) for zz in lin(z,z1,4)] + [(0,z1)], 64, M[key], (0,0,z0))
        lay.append((lb, z, z1)); z = z1
    top = z + z0; rr = Rin(z) - .003
    if d.get("dome"):
        lathe(n+"_FoamDollop", [(rr*math.cos(math.radians(a))*.82, top + d["dome"]*math.sin(math.radians(a))) for a in range(0,90,10)] + [(0, top+d["dome"])], 64, M["foam"])
    if d.get("art"):
        lathe(n+"_Surface", [(0, top+.002), (rr*.96, top+.002)], 64, M["surface"])
        (rosetta if d["art"] == "rosetta" else spiral)(n, top, rr)
    if d.get("ice"):
        for i in range(5):
            a = i/5*2*PI + random.random()*.5; rad = rr*(.25 + .4*random.random())
            o = box(n+"_Ice%d" % i, M["ice"], (math.cos(a)*rad, math.sin(a)*rad, top - .03 + random.random()*.1), (.24,.24,.24), (random.random(), random.random(), random.random()*6))
            bv = o.modifiers.new("Bevel", 'BEVEL'); bv.width = .035; bv.segments = 3
            for p in o.data.polygons: p.use_smooth = True
        cyl(n+"_Straw", M["straw"], (.1,.04,z0+h*.72), .035, h*1.25, (math.radians(-5), math.radians(9), 0))
        lay.append(("Ice", top - z0 + .02, top - z0 + .16))
    if d.get("steam") and not info: steam(n, top, rr)
    if info:
        last = -9
        for lb, a, bq in lay:
            zz = max((a+bq)/2, last + .2); last = zz; xr = R(min(zz, h))
            text(n+"_lbl", lb, (-xr-.34, 0, zz), .17, M["ink"], 'RIGHT')
            box(n+"_ln", M["accent"], (-xr-.17, 0, zz), (.26,.01,.012))
    P = None
    return root

DRINKS = [
 dict(name="Espresso", note="Pure shot + crema", r0=.25, r1=.4, h=.5, glass=False, saucer=True, steam=True,
      layers=[("espresso","Espresso",.8),("crema","Crema",.2)]),
 dict(name="Macchiato", note="Espresso marked with foam", r0=.27, r1=.42, h=.62, saucer=True, dome=.1, margin=.14,
      layers=[("espresso","Espresso",.72),("foam","Milk foam",.28)]),
 dict(name="Cappuccino", note="1 : 1 : 1", r0=.4, r1=.68, h=.82, saucer=True, spoon=True, art="rosetta", steam=True,
      layers=[("espresso","Espresso",.33),("milk","Steamed milk",.33),("foam","Milk foam",.34)]),
 dict(name="Flat White", note="Double shot + microfoam", r0=.38, r1=.64, h=.62, glass=False, saucer=True, art="rosetta", steam=True,
      layers=[("espresso","Espresso",.36),("micro","Microfoam milk",.64)]),
 dict(name="Americano", note="Espresso + hot water", r0=.38, r1=.5, h=1.0, steam=True,
      layers=[("espresso","Espresso",.3),("water","Hot water",.63),("crema","Crema",.07)]),
 dict(name="Latte", note="Mostly steamed milk", r0=.35, r1=.5, h=1.35, art="rosetta",
      layers=[("espresso","Espresso",.2),("milk","Steamed milk",.66),("foam","Milk foam",.14)]),
 dict(name="Mocha", note="Chocolate + espresso + milk", r0=.4, r1=.66, h=.84, glass=False, saucer=True, spoon=True, art="spiral", steam=True,
      layers=[("choc","Chocolate",.18),("espresso","Espresso",.24),("milk","Steamed milk",.42),("foam","Milk foam",.16)]),
 dict(name="Iced Latte", note="Cold milk, espresso, ice", r0=.37, r1=.52, h=1.45, ice=True, margin=.26,
      layers=[("milk_cold","Cold milk",.6),("espresso","Espresso",.4)]),
 dict(name="Moka Pot", note="Stovetop brewer", moka=True),
]
D = {d["name"]: d for d in DRINKS}

def tracked(o, tgt):
    c = o.constraints.new('TRACK_TO'); c.target = tgt; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
def area(name, loc, energy, size, color, tgt):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = energy; l.size = size; l.color = color
    o = bpy.data.objects.new(name, l); COL.objects.link(o); o.location = loc; tracked(o, tgt); return o
def camera(name, loc, tgt, lens=50, ortho=None, fstop=None, focus=None):
    cd = bpy.data.cameras.new(name); cd.lens = lens
    if ortho: cd.type = 'ORTHO'; cd.ortho_scale = ortho
    o = bpy.data.objects.new(name, cd); COL.objects.link(o); o.location = loc; tracked(o, tgt)
    if fstop: cd.dof.use_dof = True; cd.dof.focus_object = focus; cd.dof.aperture_fstop = fstop
    return o
def world(name, color, strength):
    w = bpy.data.worlds.new(name); w.use_nodes = True
    bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*color, 1); bg.inputs[1].default_value = strength
    return w

# ================= CINEMATIC 3D =================
COL = S3.collection
place = {"Espresso":(-4.5,-1.3),"Macchiato":(-2.3,-1.5),"Cappuccino":(0,-1.7),"Mocha":(2.35,-1.5),"Flat White":(4.6,-1.3),
         "Latte":(-3.5,1.3),"Moka Pot":(-1.15,1.6),"Americano":(1.2,1.5),"Iced Latte":(3.5,1.3)}
roots = {}
for nm, (x, y) in place.items():
    roots[nm] = make_drink(D[nm], (x, y, 0), False, math.radians(-25 + random.random()*20))
roots["Moka Pot"].rotation_euler.z = math.radians(200)
bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=45)
tbl = mesh_obj("Table", bm, M["wood"], smooth=False)
# beans (shared mesh)
bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=8, radius=1)
bmesh.ops.scale(bm, vec=(.115,.078,.055), verts=bm.verts)
g = bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=(.2,.012,.02), verts=g["verts"]); bmesh.ops.translate(bm, vec=(0,0,.05), verts=g["verts"])
bean_me = bpy.data.meshes.new("CoffeeBean"); bm.to_mesh(bean_me); bm.free()
for p in bean_me.polygons: p.use_smooth = True
bean_me.materials.append(M["bean"])
beans = empty("Beans", (0,0,0)); cnt = 0
while cnt < 150:
    x = random.uniform(-7, 7); y = random.uniform(-4.2, 3.2)
    if any((x-px)**2 + (y-py)**2 < 1.25**2 for px, py in place.values()): continue
    o = bpy.data.objects.new("Bean%03d" % cnt, bean_me); COL.objects.link(o); o.parent = beans
    o.location = (x, y, .05); o.rotation_euler = (random.uniform(-.25,.25), random.uniform(-.25,.25), random.uniform(0, 6.28))
    s = random.uniform(.85, 1.15); o.scale = (s, s, s); cnt += 1
P = empty("ChocolateChunks", (3.75,-2.55,0))
for i, (x, y, r) in enumerate(((0,0,.3),(.3,.12,1.1),(.12,-.28,2.0))):
    box("Chunk%d" % i, M["choc"], (x, y, .07), (.24,.2,.13), (0,0,r))
P = None
bk = empty("BokehLights", (0,0,0)); P = bk
for i in range(32):
    r = random.uniform(.1,.28)
    o = sphere("Bokeh%02d" % i, M["bokeh"], (random.uniform(-16,16), random.uniform(13,24), random.uniform(.6,7.5)), (r,r,r)); o["no_export"] = 1
P = None
tgt = empty("Target_Lineup", (0,-.2,.55)); hero = empty("Target_Hero", (0,-1.7,.75)); topt = empty("Target_Top", (0,-.1,0))
area("Key_Warm", (-6,5,6.5), 2200, 5, (1,.82,.6), tgt)
area("Fill_Soft", (5,-8,5), 500, 8, (1,.93,.85), tgt)
area("Rim_Back", (6,7,4), 1400, 4, (1,.75,.5), tgt)
area("Top_Soft", (0,-1,9), 350, 10, (1,.95,.9), tgt)
camL = camera("Cam_Lineup", (0,-11.2,3.9), tgt, 36, fstop=4.0, focus=tgt)
camH = camera("Cam_Hero", (-2.5,-5.6,2.35), hero, 70, fstop=2.0, focus=hero)
camT = camera("Cam_Top", (0,-.1,14), topt, 40)
S3.camera = camL
S3.world = world("CafeDark", (.05,.028,.015), 1.0)
S3.render.resolution_x, S3.render.resolution_y = 1920, 1080

# ================= INFOGRAPHIC 2D =================
COL = S2.collection
cols = [-4.6, 0, 4.6]; rows = [6.4, 3.2, 0]
order = ["Espresso","Macchiato","Cappuccino","Flat White","Americano","Latte","Mocha","Iced Latte","Moka Pot"]
for i, nm in enumerate(order):
    x = cols[i % 3] + .55; z = rows[i // 3]
    make_drink(D[nm], (x, 0, z), True)
    text("Name_"+nm, nm.upper(), (x, -.8, z - .42), .36, M["ink"])
    text("Note_"+nm, D[nm]["note"], (x, -.8, z - .8), .18, M["accent"])
for z in rows: box("Shelf", M["shelf"], (0, 0, z - .04), (14.6, 1.5, .07))
text("Title", "THE COFFEE GUIDE", (0, 0, 9.3), .82, M["ink"])
text("Subtitle", "What goes in every cup: espresso, steamed milk and foam", (0, 0, 8.55), .27, M["accent"])
box("TitleRule", M["accent"], (0, 0, 8.2), (9, .02, .02))
bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=40)
mesh_obj("Backdrop", bm, M["paper"], (0, 2.2, 4), (PI/2, 0, 0), smooth=False)
it = empty("Target_Info", (0, 0, 4.35))
camI = camera("Cam_Info", (0, -30, 4.35), it, ortho=15.4)
area("Info_Key", (-6, -14, 12), 6000, 14, (1,1,1), it)
S2.camera = camI
S2.world = world("StudioLight", (1,.98,.95), 1.0)
S2.render.resolution_x, S2.render.resolution_y = 1632, 1200

for s in (S3, S2):
    s.render.engine = 'CYCLES'; s.cycles.samples = 96; s.cycles.use_denoising = True
    s.cycles.max_bounces = 16; s.cycles.transmission_bounces = 16; s.cycles.transparent_max_bounces = 16
    s.render.image_settings.file_format = 'PNG'
S3.view_settings.view_transform = 'AgX'; S3.view_settings.look = 'AgX - Medium High Contrast'
S2.view_settings.view_transform = 'Standard'
