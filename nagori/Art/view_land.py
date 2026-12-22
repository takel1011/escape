"""土地の見え方を確認する: view_land.py 出力 場面 [tide]"""
from common import *
import sys; out, shot, tide = sys.argv[1], sys.argv[2], 'tide' in sys.argv; bpy.ops.wm.open_mainfile(filepath=OUT + '/land.blend'); sc = bpy.context.scene; ob = bpy.data.objects; L = json.loads(sc['land']); D = json.load(open(OUT + '/land.json'))
m0 = mat('land', .92); em = bpy.data.materials.new('glow'); em.use_nodes = True; b = em.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = (1, .5, .16, 1); b.inputs['Emission Strength'].default_value = 7
for o in list(ob):
    if o.type == 'MESH': o.data.materials.append(em if 'Glow' in o.name else m0)
def inst(name, M4):
    s = ob[name]; n = s.copy(); sc.collection.objects.link(n); n.matrix_world = M4
    for c in s.children: k = c.copy(); sc.collection.objects.link(k); k.parent = None; k.matrix_world = M4 @ c.matrix_basis
from mathutils import Euler
for n, x, y, z, yaw, s, tx, ty in L['place']:
    if n == 'Boat' and tide: z = L['marks']['tide'] - .15
    inst(n, Matrix.Translation((x, y, z)) @ Matrix.Rotation(yaw, 4, 'Z') @ Euler((tx, ty, 0)).to_matrix().to_4x4() @ Matrix.Scale(s, 4))
for x, y, z, yaw, s in D['grass']: g = ob['Grass'].copy(); sc.collection.objects.link(g); g.matrix_world = Matrix.Translation((x, y, z - .03)) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Scale(s, 4)
for n in L['protos'] + ['Grass']:
    ob[n].hide_render = True
    for c in ob[n].children: c.hide_render = True
W, H = 1200, 675
sc.render.engine = 'CYCLES'; sc.cycles.samples = 28; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3; sc.render.resolution_x, sc.render.resolution_y = W, H; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
wd = bpy.data.worlds.new('W'); sc.world = wd; wd.use_nodes = True; nt = wd.node_tree; bg = nt.nodes['Background']; tc = nt.nodes.new('ShaderNodeTexCoord'); sx = nt.nodes.new('ShaderNodeSeparateXYZ'); rp = nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(tc.outputs['Generated'], sx.inputs[0]); nt.links.new(sx.outputs[2], rp.inputs[0]); nt.links.new(rp.outputs[0], bg.inputs[0]); e = rp.color_ramp.elements
P0 = ((0, '#f2dcae'), (.10, '#d9d3b6'), (.35, '#8fb0b4'), (1, '#4f7c90')) if not tide else ((0, '#8fb5b0'), (.12, '#5f8f95'), (.4, '#2f5b6b'), (1, '#152f40')); e[0].position, e[0].color = 0, (*hexc(P0[0][1]), 1); e[1].position, e[1].color = 1, (*hexc(P0[3][1]), 1)
for p, c in P0[1:3]: q = e.new(p); q.color = (*hexc(c), 1)
bg.inputs[1].default_value = 1.15
l = bpy.data.lights.new('S', 'SUN'); l.energy = 6.5 if not tide else 2.6; l.color = (1, .78, .50) if not tide else (.6, .9, 1); l.angle = .02; o = ob.new('S', l); o.rotation_euler = (math.radians(63), 0, math.radians(-62)); sc.collection.objects.link(o)
vx = sc.view_layers[0]; vx.use_pass_z = True
def fog(img_path):
    pass
V_ = {'start': ((1.5, -71, 3.1), (-3, -20, 4.2), 30), 'ship': ((13, -15, 2.6), (-8, 6, 5.6), 28), 'house': ((-3, -50, 2.4), (-13, -38, 2.6), 32), 'whale': ((21, 1, 2.2), (34, 15, 2.6), 28), 'great': ((14, 31, 7.6), (0, 53, 8), 30), 'air': ((60, -86, 52), (0, 4, 0), 34), 'jetty': ((12, -39, 5.2), (23, -22, 3), 30)}[shot]
if shot != 'air':   # 空気の厚み
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 20)); vb = bpy.context.object; vb.scale = (640, 640, 90); vm = bpy.data.materials.new('v'); vm.use_nodes = True; nn = vm.node_tree; nn.nodes.remove(nn.nodes['Principled BSDF']); vs = nn.nodes.new('ShaderNodeVolumePrincipled'); vs.inputs['Density'].default_value = .0016 if not tide else .0055; vs.inputs['Color'].default_value = (*((.9, .82, .68) if not tide else (.45, .85, .9)), 1); nn.links.new(vs.outputs[0], nn.nodes['Material Output'].inputs['Volume']); vb.data.materials.append(vm); sc.cycles.volume_step_rate = 4; sc.cycles.volume_max_steps = 64
if tide:
    bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, L['marks']['tide'])); w = bpy.context.object; wm = bpy.data.materials.new('w'); wm.use_nodes = True; q = wm.node_tree.nodes['Principled BSDF']; q.inputs['Base Color'].default_value = (.35, .75, .75, 1); q.inputs['Roughness'].default_value = .06; q.inputs['Transmission Weight'].default_value = .92; q.inputs['IOR'].default_value = 1.12; nz = wm.node_tree.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 60; bp = wm.node_tree.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .25; wm.node_tree.links.new(nz.outputs[0], bp.inputs['Height']); wm.node_tree.links.new(bp.outputs[0], q.inputs['Normal']); w.data.materials.append(wm); sc.cycles.max_bounces = 6
if 'hero' in sys.argv:
    with bpy.data.libraries.load(OUT + '/rig.blend') as (a, b): b.objects = a.objects; b.actions = a.actions
    arm = [x for x in b.objects if x.type == 'ARMATURE'][0]; mk = {'start': (.4, -64.5, 2.95), 'ship': (6.5, -9, 2.6), 'house': (-7.6, -45.4, .5), 'whale': (24.5, 5.5, 2.4), 'great': (9, 38.6, 2.7), 'jetty': (18.5, -34, 3.2)}.get(shot, (0, -60, 3.1)); r = bpy.data.scenes; info = json.load(open(OUT + '/clips.json')); parts = [x for x in b.objects if x.type == 'MESH' and x.parent == arm]; oar = [x for x in b.objects if x.type == 'MESH' and x.name.startswith('Oar')]
    for x in [arm] + parts + oar: sc.collection.objects.link(x)
    mm = {k: mat('h', v) for k, v in {0: .95, .25: .5, .5: .55, .75: .4, 1: .6}.items()}
    for x in parts + oar: a0 = x.data.color_attributes['Col'].data[0].color[3]; x.data.materials.append(mm[min(mm, key=lambda k: abs(k - a0))])
    act = [x for x in b.actions if x.name.startswith('Walk')][0]; arm.animation_data_create(); arm.animation_data.action = act; arm.animation_data.action_slot = act.slots[0]; z = {'jetty': L['marks']['tide'] + .3}.get(shot); hit = ob['Terrain'].ray_cast(Vector((mk[0], mk[1], 60)), Vector((0, 0, -1))); arm.location = (mk[0], mk[1], z or hit[1].z); arm.rotation_euler = (0, 0, mk[2]); sc.frame_set(6); bpy.context.view_layer.update(); E3 = ob.new('oar', None); sc.collection.objects.link(E3); h = arm.pose.bones['Chest']; DD = h.matrix.to_3x3() @ h.bone.matrix_local.to_3x3().inverted(); E3.matrix_world = arm.matrix_world @ Matrix.Translation(h.head + DD @ Vector((.02, .205, -.14))) @ (DD @ (Matrix.Rotation(.62, 3, 'Y') @ Matrix.Rotation(.10, 3, 'X'))).to_4x4()
    for x in oar: x.parent = E3
c = bpy.data.cameras.new('C'); c.lens = V_[2]; o = ob.new('C', c); sc.collection.objects.link(o); sc.camera = o; o.location = V_[0]; o.rotation_euler = (Vector(V_[1]) - Vector(V_[0])).to_track_quat('-Z', 'Y').to_euler(); c.clip_end = 900; sc.render.filepath = OUT + '/' + out; bpy.ops.render.render(write_still=True)
