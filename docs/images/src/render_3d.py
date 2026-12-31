"""Blender scenes for the DitDeck drawings. Made from the case STLs and the KiCad board.
Usage: blender -b -P render_3d.py -- SCENE BOARD.glb SCREEN.png OUT_DIR [samples]
SCENE: hero | exploded | inside | board | step1..step5.  Writes SCENE.png and SCENE.json (label anchors, 0..1).
The CYD, jacks and speaker are simplified models placed from measured positions."""
import bpy, sys, math, json, os
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view
scene, GLB, SCREEN, OUT = sys.argv[sys.argv.index('--')+1:][:4]
extra = sys.argv[sys.argv.index('--')+5:]
CASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../hardware/case/')
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
def mat(name, rgb, rough=.5, metal=0, emit=None, tex=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if tex:
        t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(tex); t.interpolation = 'Closest'
        m.node_tree.links.new(t.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.0
        b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Specular IOR Level'].default_value = .05; b.inputs['Roughness'].default_value = 1
    return m
M = dict(shell=mat('shell', (.022,.03,.042), .42), rear=mat('rear', (.03,.042,.058), .45), pcb=mat('pcb', (.012,.10,.17), .35),
  black=mat('black', (.012,.012,.014), .35), metal=mat('metal', (.75,.76,.78), .28, 1), gold=mat('gold', (.9,.62,.2), .3, 1),
  white=mat('white', (.8,.8,.76), .5), cone=mat('cone', (.05,.32,.30), .4), cap=mat('cap', (.75,.36,.05), .5),
  mask=mat('mask', (.004,.085,.075), .3), silk=mat('silk', (.9,.9,.88), .6), copper=mat('copper', (.02,.16,.13), .35),
  cable=mat('cable', (.02,.02,.022), .5), red=mat('red', (.6,.03,.03), .5), resist=mat('resist', (.55,.36,.18), .5), ceramic=mat('ceramic', (.80,.27,.03), .45),
  screen=mat('screen', (0,0,0), .15, tex=SCREEN))
m = bpy.data.materials.new('clear'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.85,.9,.92,1); b.inputs['Roughness'].default_value = .05; b.inputs['Alpha'].default_value = .22; M['clear'] = m
def group(name):
    o = bpy.data.objects.new(name, None); sc.collection.objects.link(o); return o
def add(o, m, parent=None, bevel=0, smooth=False):
    if m: o.data.materials.clear(); o.data.materials.append(M[m])
    if bevel: b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = 3
    if smooth:
        for p in o.data.polygons: p.use_smooth = True
    if parent: o.parent = parent
    return o
def box(x0, x1, y0, y1, z0, z1, m, p=None, bevel=.15):
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x0+x1)/2, (y0+y1)/2, (z0+z1)/2)); o = bpy.context.object
    o.scale = (x1-x0, y1-y0, z1-z0); bpy.ops.object.transform_apply(location=False, scale=True); return add(o, m, p, bevel)
def cyl(c, r, h, m, p=None, axis='Z', bevel=0):
    rot = {'Z': (0,0,0), 'X': (0, math.pi/2, 0), 'Y': (math.pi/2, 0, 0)}[axis]
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=c, rotation=rot, vertices=64); return add(bpy.context.object, m, p, bevel)
def stl(f, m, p):
    bpy.ops.wm.stl_import(filepath=CASE+f); return add(bpy.context.object, m, p)
def curve(pts, r, m, p=None):
    c = bpy.data.curves.new('w', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 6; s = c.splines.new('BEZIER'); s.bezier_points.add(len(pts)-1)
    for b, q in zip(s.bezier_points, pts): b.co = q; b.handle_left_type = b.handle_right_type = 'AUTO'
    o = bpy.data.objects.new('w', c); sc.collection.objects.link(o); c.materials.append(M[m]); o.parent = p; return o
BT = -9.4                      # board surface in the case: jack axis (3.2 mm up) meets the hole centre at z -6.2
def jack(x, y, z, p, nut):     # PJ-324M0 from its datasheet: 14.2 x 11.5 x 6.45 mm, M6 collar 3.55 mm long towards -x
    box(x, x+14.2, y-6, y+5.5, z, z+5.35, 'black', p, .15); box(x+.1, x+14.1, y-5.9, y+5.4, z+5.36, z+6.45, 'clear', p, .1)
    for px, py in ((x+1.6, y-4.6), (x+1.6, y+4.2), (x+11.5, y+3.2)): cyl((px, py, z+6.5), .75, .3, 'black', p)
    for s in (-1, 1): curve([(x+13, y+s*4.2, z+5.5), (x+9, y+s*3.6, z+5.5), (x+6.5, y+s*1.3, z+5.5), (x+4, y+s*2.9, z+5.5), (x+2.6, y+s*2.2, z+5.5)], .16, 'metal', p)
    for k in range(4): cyl((x+9.6+k*.7, y-1.4, z+5.55), .8, .22, 'metal', p, 'X')
    cyl((x-1.77, y, z+3.2), 2.75, 3.55, 'metal', p, 'X')
    for k in range(7): cyl((x-.35-k*.5, y, z+3.2), 3, .26, 'metal', p, 'X', .1)
    cyl((x-3.56, y, z+3.2), 1.8, .06, 'black', p, 'X')
    if nut:
        cyl((x-1.3, y, z+3.2), 3.75, 2, 'metal', p, 'X')
        for k in range(30): a = k*math.pi/15; box(x-2.3, x-.3, y+3.8*math.cos(a)-.2, y+3.8*math.cos(a)+.2, z+3.2+3.8*math.sin(a)-.2, z+3.2+3.8*math.sin(a)+.2, 'metal', p, .05)
def board(p, headers=True, step=9, nut=False):    # keyer PCB in case coordinates, jacks towards x=0
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=GLB); new = [o for o in bpy.data.objects if o not in before]
    T = Matrix.Translation((-97.8, -100, BT-1.6)) @ Matrix.Rotation(math.pi/2, 4, 'Z') @ Matrix.Scale(1000, 4)
    for o in [o for o in new if o.type == 'MESH']:
        w = T @ o.matrix_world; o.parent = None; o.matrix_world = Matrix(); o.data = o.data.copy(); o.data.transform(w); o.parent = p
        names = [m.name for m in o.data.materials]
        co = [v.co for v in o.data.vertices]; w3 = [max(c[i] for c in co)-min(c[i] for c in co) for i in range(3)]; top = max(c.z for c in co)
        flat = w3[2] < .2
        if 'mat_9' in names or 'mat_10' in names or 'mat_11' in names: o.data.materials[0] = M['mask']
        elif flat and 'mat_7' in names: o.data.materials[0] = M['silk']
        elif 'mat_8' in names: o.data.materials[0] = M['silk']
        elif 'mat_5' in names or 'mat_6' in names: o.data.materials[0] = M['gold'] if 'mat_6' in names else M['copper']
        if 'mat_3' in names and w3[1] > 9 and not headers: o.hide_render = True
        need = 1 if 'mat_0' in names else 2 if 'mat_2' in names else 3 if 'mat_3' in names and 'mat_1' in names else 0
        if need > step: o.hide_render = True
    if step >= 4:
      for y in (14.9, 28.2): jack(2.2, y, BT, p, nut)
def cyd(p):                    # simplified ESP32-2432S028R, screen up
    box(2, 88, 3, 53, -1.0, .6, 'pcb', p); box(10, 79.6, 3.2, 52.8, .6, 4.4, 'black', p, .2)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(41.4, 29.3, 4.45)); o = bpy.context.object; o.scale = (57.6, 43.2, 1); add(o, 'screen', p)
    box(2.5, 28, 17, 37, -4.2, -1.0, 'metal', p); box(41, 56, 3, 16, -3, -1, 'metal', p)
    for y, w in ((15.7, 7.6), (26.3, 9)): box(82, 89, y-w/2, y+w/2, -4, -1, 'metal', p, .5)
    box(83, 88, 32, 42, -5.5, -1, 'white', p); box(55, 63, 48, 53, -4.5, -1, 'white', p)
    for x in (33, 18): box(x-5, x+5, 3, 7.5, -5, -1, 'white', p)
    for x in (16, 12): box(x-1.6, x+1.6, 44, 49, -3, -1, 'metal', p)
def speaker(p):
    cyl((61.5, 28, -13.6), 20, 1.6, 'black', p, bevel=.3); cyl((61.5, 28, -12.4), 18.5, 1, 'cone', p, bevel=.4); cyl((61.5, 28, -10.7), 8.5, 3.4, 'metal', p, bevel=.4)
anchors = {}
def mark(name, pt, p=None): anchors[name] = (Vector(pt), p)
target, dist, az, el, lens, res = (45, 28, -4), 270, -60, 42, 70, (1800, 1200)
if scene == 'hero':
    g = group('g'); stl('Case-Front_Panel-CYD2USB.stl', 'shell', g); stl('Case-Rear_Panel-CYD2USB.stl', 'rear', g); cyd(g)
    for y, bend in ((14.9, -26), (28.2, 22)):
        cyl((-9, y, -6.4), 4.4, 15, 'black', None, 'X', 1); cyl((-18, y, -6.4), 3, 5, 'black', None, 'X', .6)
        curve([(-19, y, -6.4), (-34, y, -7), (-62, y+bend*.5, -14), (-120, y+bend, -14.3)], 1.7, 'cable')
    target, dist, az, el, res = (32, 26, -5), 268, -72, 40, (2000, 1200)
elif scene == 'exploded':
    zs = dict(front=64, cyd=38, board=9, cap=16, spk=-2, rear=-32); G = {k: group(k) for k in zs}
    stl('Case-Front_Panel-CYD2USB.stl', 'shell', G['front']); cyd(G['cyd']); board(G['board'], False); stl('Speaker-Cap.stl', 'cap', G['cap']); speaker(G['spk']); stl('Case-Rear_Panel-CYD2USB.stl', 'rear', G['rear'])
    for k, z in zs.items(): G[k].location.z = z
    mark('front', (89, 10, 4), G['front']); mark('cyd', (84, 6, 0), G['cyd']); mark('screen', (12.5, 6, 4.4), G['cyd']); mark('cap', (82.5, 24, -9), G['cap']); mark('spk', (76, 17, -12), G['spk'])
    mark('board', (25, 8.6, BT-.8), G['board']); mark('jacks', (4, 14.9, BT+6), G['board']); mark('rear', (89, 8, -8), G['rear'])
    target, dist, az, el, res = (45, 28, 13), 345, -58, 28, (1800, 1800)
elif scene == 'inside':
    g = group('g'); stl('Case-Rear_Panel-CYD2USB.stl', 'rear', g); board(g, False); speaker(g); stl('Speaker-Cap.stl', 'cap', g)
    mark('paddle', (8, 14.9, BT+6.4)); mark('key', (8, 28.2, BT+6.4)); mark('spk', (61.5, 28, -9)); mark('cap', (76, 45, -8.8)); mark('board', (33, 41, BT)); mark('p3', (34.8, 14.5, BT)); mark('cn1', (34.8, 28, BT))
    target, dist, az, el, res = (44, 28, -10), 262, -65, 50, (1800, 1200)
elif scene == 'board':
    g = group('g'); board(g, False, nut=True)
    b = lambda x, y, z: (y+2.2, x+8.5, z+BT)     # board mm from top left corner
    for k, v in dict(J1=(6.4, 7, 6.4), J2=(19.7, 7, 6.4), R2=(2, 20, 2.5), R1=(14.7, 20, 2.5), C2=(6.2, 19, 3), C1=(10.3, 22, 3), R3=(23.1, 24, 2.5), U1=(31.2, 23.5, 3.7), J4=(5.6, 32.6, 0), J6=(19.3, 32.6, 0), J3=(5.6, 29, 0), J5=(19.3, 29, 0)).items(): mark(k, b(*v))
    target, dist, az, el, res = (19, 26, -9), 142, 38, 46, (1800, 1300)
elif scene.startswith('step'):
    n = int(scene[4:]); g = group('g'); board(g, False, n, nut=True)
    if n >= 5:
        M.update({c: mat(c, rgb, .45) for c, rgb in dict(w1=(.25,.25,.27), w2=(.03,.2,.7), w3=(.8,.45,.0), w4=(.01,.01,.01), w5=(.7,.02,.02), w6=(.02,.4,.12)).items()})
        for x0, cols in ((1.8, ('w1','w2','w3','w4')), (15.5, ('w5','w6','w1','w4'))):
            for i, c in enumerate(cols):
                y = x0+8.5+2.54*i; curve([(34.8, y, BT-1), (34.8, y, BT+2.4), (38, y, BT+5), (52, y, BT+4), (64, y, BT+3.4)], .55, c, g)
    target, dist, az, el, res = (22 if n >= 5 else 19.5, 26, -8), 128, 12, 58, (1100, 860)
a, e = math.radians(az), math.radians(el); tgt = Vector(target)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = lens; cam.data.clip_end = 5000
cam.location = tgt + dist*Vector((math.cos(a)*math.cos(e), math.sin(a)*math.cos(e), math.sin(e))); cam.rotation_euler = (tgt-cam.location).to_track_quat('-Z', 'Y').to_euler()
def light(loc, size, power, col=(1,1,1)):
    L = bpy.data.lights.new('l', 'AREA'); L.size = size; L.energy = power*(dist/270)**2*(.42 if dist < 200 else .8); L.color = col; o = bpy.data.objects.new('l', L); sc.collection.objects.link(o)
    o.location = tgt+Vector(loc)*(dist/270); L.size = size*dist/270; o.rotation_euler = (tgt-o.location).to_track_quat('-Z', 'Y').to_euler()
light((-160, -120, 260), 160, 1.5e6, (1,.97,.93)); light((220, 60, 160), 200, 9e5, (.8,.9,1)); light((0, 260, 90), 200, 9e5, (.7,.9,1)); light((60, -260, 60), 220, 5e5)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.5,.6,.7,1); w.node_tree.nodes['Background'].inputs[1].default_value = .35
sc.render.engine = 'CYCLES'; sc.cycles.samples = int(extra[0]) if extra else 48; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5
sc.view_settings.view_transform = 'Standard'
sc.render.film_transparent = True; sc.render.resolution_x, sc.render.resolution_y = res
if len(extra) > 1: sc.render.resolution_percentage = int(extra[1])
sc.render.filepath = os.path.join(OUT, scene+'.png'); bpy.context.view_layer.update()
J = {}
for k, (v, p) in anchors.items():
    q = world_to_camera_view(sc, cam, (p.matrix_world @ v) if p else v); J[k] = [round(q.x, 4), round(1-q.y, 4)]
json.dump(J, open(os.path.join(OUT, scene+'.json'), 'w')); sc.cycles.samples > 1 and bpy.ops.render.render(write_still=True)   # samples 1: anchors only
