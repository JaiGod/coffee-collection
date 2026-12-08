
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
 "ceramic": mat("Ceramic", (.84,.82,.78), .12, coat=.6),
 "espresso": mat("Espresso", (.045,.018,.008), .15, coat=.5),
 "crema": mat("Crema", (.36,.18,.065), .4, sheen=.3),
 "surface": mat("CremaSurface", (.33,.15,.055), .45, sheen=.3),
 "surface_mocha": mat("MochaSurface", (.2,.085,.035), .45, sheen=.3),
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
 "brass": mat("Brass", (.78,.57,.2), .3, 1.0),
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
mp.inputs["Scale"].default_value = (.5, 16, 1)
wv = nt.nodes.new("ShaderNodeTexNoise")
wv.inputs["Scale"].default_value = 2.5; wv.inputs["Distortion"].default_value = .8
wv.inputs["Detail"].default_value = 9
cr = nt.nodes.new("ShaderNodeValToRGB")
cr.color_ramp.elements[0].color = (.085,.038,.017,1); cr.color_ramp.elements[1].color = (.2,.095,.042,1); cr.color_ramp.elements[0].position = .3; cr.color_ramp.elements[1].position = .72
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
nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.4
al = mth('MULTIPLY', mth('MULTIPLY', mth('MULTIPLY', a, bb), nz.outputs["Fac"]), .085)
nt.links.new(al, b.inputs["Alpha"])
M["steam"] = st

bk = bpy.data.materials.new("BokehSoft"); bk.use_nodes = True
nt = bk.node_tree; b = nt.nodes["Principled BSDF"]
b.inputs["Base Color"].default_value = (0,0,0,1)
b.inputs["Emission Color"].default_value = (1,.58,.22,1); b.inputs["Emission Strength"].default_value = 1.3
uv = nt.nodes.new("ShaderNodeUVMap"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(uv.outputs["UV"], sp.inputs["Vector"])
r2 = mth('ADD', mth('POWER', mth('SUBTRACT', mth('MULTIPLY', sp.outputs["X"], 2), 1), 2), mth('POWER', mth('SUBTRACT', mth('MULTIPLY', sp.outputs["Y"], 2), 1), 2))
nt.links.new(mth('MULTIPLY', mth('POWER', mth('MAXIMUM', mth('SUBTRACT', 1, r2), 0), 2), .4), b.inputs["Alpha"])
M["bokeh"] = bk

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
    for i in range(8):
        t = i/7; s = .88 - .5*t; y = (-.55 + .9*t)*rr
        for sd in (-1, 1): it.append((sd*.2*rr*s, y, .3*rr*s, .05*rr, sd*math.radians(28)))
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
        bm = bmesh.new(); uvl = bm.loops.layers.uv.new(); H = .85 + .2*k; ph = random.random()*6; prev = None
        for i in range(25):
            v = i/24; w = .15*(.55 + v); cx = (-.12 + .24*k)*rr*2 + .06*math.sin(v*5.5 + ph); y = .05*math.sin(v*4 + ph)
            pa = bm.verts.new((cx - w/2, y, top + .05 + H*v)); pb = bm.verts.new((cx + w/2, y, top + .05 + H*v))
            if prev:
                f = bm.faces.new((prev[0], prev[1], pb, pa))
                for lp, uvv in zip(f.loops, ((0, prev[2]), (1, prev[2]), (1, v), (0, v))): lp[uvl].uv = uvv
            prev = (pa, pb, v)
        o = mesh_obj(n+"_Steam%d" % k, bm, M["steam"]); o["no_export"] = 1
        o.visible_shadow = False
def spoon(n, r):
    sphere(n+"_SpoonBowl", M["steel"], (-.42, -(r+.17), .1), (.105, .07, .02), (0, -.1, .12))
    box(n+"_SpoonHandle", M["steel"], (.1, -(r+.11), .1), (.86, .03, .01), (0, 0, .12))

def ear(n, m, R, z0, zlo, zhi):
    # ear-shaped handle: a flattened tube joined to the wall at two points, sized for one or two fingers
    reach = min(.3, max(.17, .42*(zhi-zlo) + .06)); bm = bmesh.new(); prev = None; N = 22; pts = []
    for i in range(N+1):
        t = i/N; z = zlo + (zhi-zlo)*(.5 - .5*math.cos(PI*t))
        pts.append((R(zlo) + (R(zhi)-R(zlo))*t - .015 + reach*math.sin(PI*t)**.85, z))
    for i, (x, z) in enumerate(pts):
        a = pts[max(i-1,0)]; b = pts[min(i+1,N)]; tx, tz = b[0]-a[0], b[1]-a[1]; L = math.hypot(tx, tz) or 1; nx, nz = -tz/L, tx/L
        ring = [bm.verts.new((x + nx*.034*math.cos(2*PI*k/10), .058*math.sin(2*PI*k/10), z + nz*.034*math.cos(2*PI*k/10))) for k in range(10)]
        if prev:
            for k in range(10): bm.faces.new((prev[k], prev[(k+1)%10], ring[(k+1)%10], ring[k]))
        prev = ring
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh_obj(n+"_Handle", bm, m, (0,0,z0))

def make_drink(d, loc, info=False, rotz=0):
    global P
    n = d["name"].replace(" ", "")
    root = empty(d["name"], loc, rotz); P = root
    if d.get("moka"):
        prof = [(0,0),(.48,0),(.49,.04),(.42,.59),(.31,.64),(.29,.69),(.35,.75),(.42,1.31),(.435,1.39),(.38,1.46),(.2,1.56),(0,1.6)]
        lathe(n+"_Body", prof, 8, M["metal"], smooth=False, rot=(0,0,PI/8))
        for nm, sc, x, z, ry in (("Grip",(.07,.13,.6),.8,.97,-.14),("Arm",(.34,.11,.06),.6,1.3,0),("LidHinge",(.07,.1,.05),.41,1.43,0)):
            box(n+"_Handle"+nm, M["black"], (x,0,z), sc, (0,ry,0))
        cyl(n+"_Spout", M["metal"], (-.5,0,1.37), .12, .24, (0,-PI/2,0), r2=.02, segs=8, smooth=False); cyl(n+"_SafetyValve", M["brass"], (0,-.45,.36), .035, .07, (PI/2,0,0))
        sphere(n+"_Knob", M["black"], (0,0,1.66), (.07,.07,.08))
        if info:
            for lb, z in (("Brewed coffee",1.07),("Filter basket",.67),("Water chamber",.3)):
                text(n+"_lbl", lb, (-.78,0,z), .15, M["ink"], 'RIGHT'); box(n+"_ln", M["accent"], (-.64,-.55,z), (.2,.01,.012))
        P = None; return root
    glass = True if info else d.get("glass", True)
    r0, r1, h = d["r0"], d["r1"], d["h"]
    t = .03 if glass else .05; base = .1 if glass else .08
    R = lambda z: r0 + (r1-r0)*(z/h)**.8
    Rin = lambda z: R(z) - t
    z0 = 0
    if d.get("saucer") and not info:
        s = r1*1.62
        lathe(n+"_Saucer", [(0,.03),(r0+.02,.03),(r0+.05,.043),(.8*s,.07),(.96*s,.125),(s,.13),(.97*s,.1),(.62*s,.02),(.45*s,0),(0,0)], 64, M["ceramic"])
        z0 = .03
        if d.get("spoon"): spoon(n, r1)
    cm = M["glass"] if glass else M["ceramic"]
    prof = [(0,0),(r0-.08,0),(r0-.03,.012),(r0,.05)] + [(R(z),z) for z in lin(.1,h,16)]
    prof += [(r1+.006,h+.006),(r1-t*.5,h+.012),(r1-t,h)]
    prof += [(Rin(z),z) for z in lin(h-.03,base+.03,14)] + [(Rin(base)-.05,base),(0,base)]
    lathe(n+"_Cup", prof, 64, cm, (0,0,z0))
    if d.get("handle", True): ear(n, cm, R, z0, h*d.get("hlo", .28), h*d.get("hhi", .8))
    pass
    U = h - base - d.get("margin", .08); z = base; lay = []
    for key, lb, fr in d["layers"]:
        z1 = z + fr*U
        lathe(n+"_"+lb.replace(" ",""), [(0,z)] + [(Rin(zz)-.003, zz) for zz in lin(z,z1,4)] + [(0,z1)], 64, M[key], (0,0,z0))
        lay.append((lb, z, z1)); z = z1
    top = z + z0; rr = Rin(z) - .003
    if d.get("dome"):
        lathe(n+"_FoamDollop", [(rr*math.cos(math.radians(a))*.82, top + d["dome"]*math.sin(math.radians(a))) for a in range(0,90,10)] + [(0, top+d["dome"])], 64, M["foam"])
    if d.get("art"):
        lathe(n+"_Surface", [(0, top+.002), (rr*.96, top+.002)], 64, M[d.get("surf", "surface")])
        (rosetta if d["art"] == "rosetta" else spiral)(n, top, rr)
    if d.get("ice"):
        for i in range(5):
            a = i/5*2*PI + random.random()*.5; rad = rr*(.25 + .4*random.random())
            o = box(n+"_Ice%d" % i, M["ice"], (math.cos(a)*rad, math.sin(a)*rad, top - .03 + random.random()*.1), (.24,.24,.24), (random.random(), random.random(), random.random()*6))
            bv = o.modifiers.new("Bevel", 'BEVEL'); bv.width = .035; bv.segments = 3
            for p in o.data.polygons: p.use_smooth = True
        cyl(n+"_Straw", M["straw"], (.1,.04,z0+h*.64), .03, h*1.28, (math.radians(-5), math.radians(9), 0))
        lay.append(("Ice", top - z0 + .02, top - z0 + .16))
    if d.get("steam") and not info: steam(n, top, rr)
    if info:
        last = -9
        for lb, a, bq in lay:
            zz = max((a+bq)/2, last + .17); last = zz; xr = R(min(zz, h))
            text(n+"_lbl", lb, (-xr-.28, 0, zz), .15, M["ink"], 'RIGHT')
            box(n+"_ln", M["accent"], (-xr-.14, 0, zz), (.2,.01,.012))
    P = None
    return root

DRINKS = [
 dict(name="Espresso", note="Pure shot + crema", r0=.2, r1=.325, h=.55, glass=False, saucer=True, steam=True,
      layers=[("espresso","Espresso",.8),("crema","Crema",.2)]),
 dict(name="Macchiato", note="Espresso marked with foam", r0=.24, r1=.35, h=.68, saucer=True, dome=.05, margin=.1,
      layers=[("espresso","Espresso",.72),("foam","Milk foam",.28)]),
 dict(name="Cappuccino", note="1 : 1 : 1", r0=.27, r1=.475, h=.65, saucer=True, spoon=True, art="rosetta", steam=True,
      layers=[("espresso","Espresso",.33),("milk","Steamed milk",.33),("foam","Milk foam",.34)]),
 dict(name="Flat White", note="Double shot + microfoam", r0=.26, r1=.45, h=.6, glass=False, saucer=True, art="rosetta", steam=True,
      layers=[("espresso","Espresso",.36),("micro","Microfoam milk",.64)]),
 dict(name="Americano", note="Espresso + hot water", r0=.31, r1=.41, h=.95, steam=True,
      layers=[("espresso","Espresso",.3),("water","Hot water",.63),("crema","Crema",.07)]),
 dict(name="Latte", note="Mostly steamed milk", r0=.28, r1=.4, h=1.3, hlo=.3, hhi=.72, art="rosetta",
      layers=[("espresso","Espresso",.2),("milk","Steamed milk",.66),("foam","Milk foam",.14)]),
 dict(name="Mocha", note="Chocolate + espresso + milk", r0=.29, r1=.5, h=.75, glass=False, saucer=True, spoon=True, art="spiral", surf="surface_mocha", steam=True,
      layers=[("choc","Chocolate",.18),("espresso","Espresso",.24),("milk","Steamed milk",.42),("foam","Milk foam",.16)]),
 dict(name="Iced Latte", note="Cold milk, espresso, ice", r0=.3, r1=.425, h=1.45, handle=False, ice=True, margin=.26,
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
place = {"Espresso":(-3.3,-1.0),"Macchiato":(-1.7,-1.15),"Cappuccino":(0,-1.3),"Mocha":(1.75,-1.15),"Flat White":(3.4,-1.0),
         "Latte":(-2.5,.9),"Moka Pot":(-.85,1.15),"Americano":(.85,1.05),"Iced Latte":(2.5,.9)}
roots = {}
for nm, (x, y) in place.items():
    roots[nm] = make_drink(D[nm], (x, y, 0), False, math.radians(-25 + random.random()*20))
roots["Moka Pot"].rotation_euler.z = math.radians(200)
bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=45)
tbl = mesh_obj("Table", bm, M["wood"], smooth=False)
# beans (shared mesh)
bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=8, radius=1)
bmesh.ops.scale(bm, vec=(.058,.04,.028), verts=bm.verts)
for v in bm.verts:
    if v.co.z > 0: v.co.z -= .014*math.exp(-(v.co.y/.01)**2)
bean_me = bpy.data.meshes.new("CoffeeBean"); bm.to_mesh(bean_me); bm.free()
for p in bean_me.polygons: p.use_smooth = True
bean_me.materials.append(M["bean"])
beans = empty("Beans", (0,0,0)); cnt = 0
while cnt < 230:
    x = random.uniform(-5.2, 5.2); y = random.uniform(-3.1, 2.4)
    if any((x-px)**2 + (y-py)**2 < .92**2 for px, py in place.values()): continue
    o = bpy.data.objects.new("Bean%03d" % cnt, bean_me); COL.objects.link(o); o.parent = beans
    o.location = (x, y, .026); o.rotation_euler = (random.uniform(-.25,.25), random.uniform(-.25,.25), random.uniform(0, 6.28))
    s = random.uniform(.85, 1.15); o.scale = (s, s, s); cnt += 1
P = empty("ChocolateChunks", (2.75,-1.95,0))
for i, (x, y, r) in enumerate(((0,0,.3),(.3,.12,1.1),(.12,-.28,2.0))):
    box("Chunk%d" % i, M["choc"], (x*.7, y*.7, .045), (.17,.14,.09), (0,0,r))
P = None
bk = empty("BokehLights", (0,0,0)); P = bk
for i in range(26):
    r = random.uniform(.3,.95)
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new()
    f = bm.faces.new([bm.verts.new(q) for q in ((-1,0,-1),(1,0,-1),(1,0,1),(-1,0,1))])
    for lp, q in zip(f.loops, ((0,0),(1,0),(1,1),(0,1))): lp[uvl].uv = q
    o = mesh_obj("Bokeh%02d" % i, bm, M["bokeh"], (random.uniform(-24,24), random.uniform(22,36), random.uniform(.9,6.5)), scale=(r,r,r)); o["no_export"] = 1; o.visible_shadow = False
P = None
tgt = empty("Target_Lineup", (0,-.15,.5)); hero = empty("Target_Hero", (0,-1.3,.5)); topt = empty("Target_Top", (0,-.1,0))
area("Key_Warm", (-4.3,3.6,4.7), 950, 3.6, (1,.82,.6), tgt)
area("Fill_Soft", (3.6,-5.8,3.6), 140, 5.8, (1,.93,.85), tgt)
area("Rim_Back", (4.3,5,2.9), 730, 2.9, (1,.75,.5), tgt)
area("Top_Soft", (0,-.7,6.5), 115, 7, (1,.95,.9), tgt)
camL = camera("Cam_Lineup", (0,-8.4,2.35), tgt, 36, fstop=4.0, focus=tgt)
camH = camera("Cam_Hero", (-1.75,-4.0,1.6), hero, 70, fstop=1.8, focus=hero)
camT = camera("Cam_Top", (0,-.1,10.2), topt, 40)
S3.camera = camL
S3.world = world("CafeDark", (.05,.028,.015), 1.0)
S3.render.resolution_x, S3.render.resolution_y = 1920, 1080

# ================= INFOGRAPHIC 2D =================
COL = S2.collection
cols = [-5.8, 0, 5.8]; rows = [8.4, 4.2, 0]
order = ["Espresso","Macchiato","Cappuccino","Flat White","Americano","Latte","Mocha","Iced Latte","Moka Pot"]
for i, nm in enumerate(order):
    x = cols[i % 3] + .85; z = rows[i // 3]
    r = make_drink(D[nm], (x, 0, z), True); sc = 1.5 if nm == "Moka Pot" else 1.6; r.scale = (sc, sc, sc)
    text("Name_"+nm, nm.upper(), (x, -1.2, z - .5), .42, M["ink"])
    text("Note_"+nm, D[nm]["note"], (x, -1.2, z - .95), .21, M["accent"])
for z in rows: box("Shelf", M["shelf"], (0, 0, z - .04), (18, 2.2, .07))
text("Title", "THE COFFEE GUIDE", (0, 0, 11.95), 1.0, M["ink"])
text("Subtitle", "What goes in every cup: espresso, steamed milk and foam", (0, 0, 11.05), .32, M["accent"])
box("TitleRule", M["accent"], (0, 0, 10.6), (10, .02, .025))
bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=40)
mesh_obj("Backdrop", bm, M["paper"], (0, 2.2, 4), (PI/2, 0, 0), smooth=False)
it = empty("Target_Info", (0, 0, 5.6))
camI = camera("Cam_Info", (0, -30, 5.6), it, ortho=19.4)
area("Info_Key", (-6, -14, 12), 600, 14, (1,1,1), it)
S2.camera = camI
S2.world = world("StudioLight", (1,.98,.95), .7)
S2.render.resolution_x, S2.render.resolution_y = 1632, 1200

for s in (S3, S2):
    s.unit_settings.scale_length = .1; s.render.engine = 'CYCLES'; s.cycles.samples = 96; s.cycles.use_denoising = True
    s.cycles.max_bounces = 16; s.cycles.transmission_bounces = 16; s.cycles.transparent_max_bounces = 16
    s.render.image_settings.file_format = 'PNG'
S3.view_settings.view_transform = 'AgX'; S3.view_settings.look = 'AgX - Medium High Contrast'
S2.view_settings.view_transform = 'Standard'
