"""rig.blend の動きをコマ並べで描く: look.py 出力名 枚数 向き 動き名..."""
from common import *
import sys; out, n, yaw = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]); bpy.ops.wm.open_mainfile(filepath=OUT + '/rig.blend'); sc = bpy.context.scene; ob = bpy.data.objects; info = json.loads(sc['info']); arm = ob['Hero']
from PIL import Image
def look(rough, me=0): m = mat('v', rough); m.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = me; return m
ms = {0: look(.95), .25: look(.5), .5: look(.55), .75: look(.4, .7), 1: look(.6), .3: look(.12)}; O = json.loads(sc['oar'])
for k in json.loads(sc['parts']) + O: o = ob[k]; a = o.data.color_attributes['Col'].data[0].color[3]; o.data.materials.append(ms[min(ms, key=lambda q: abs(q - a))])
bpy.ops.mesh.primitive_plane_add(size=30); pl = bpy.context.object; paint(pl, hexc('#8f8a7c')); pl.data.materials.append(mat('g', .95)); W, Hh = 260, 330; studio(W, Hh, 10); im = Image.new('RGB', (W * n, Hh * len(sys.argv[4:])))
E3 = bpy.data.objects.new('oar', None); sc.collection.objects.link(E3); [setattr(ob[k], 'parent', E3) for k in O]
for r, c in enumerate(sys.argv[4:]):
    act = bpy.data.actions[c]; arm.animation_data.action = act; arm.animation_data.action_slot = act.slots[0]; F = info['clips'][c]['frames']
    for i in range(n):
        f = int(i * F / n) if info['clips'][c]['loop'] else int(i * (F - 1) / (n - 1)); sc.frame_set(f); q = info.get('oar', {}).get(c); pb = arm.pose.bones
        if q: h = pb['Hand.R']; D = h.matrix.to_3x3() @ h.bone.matrix_local.to_3x3().inverted(); E3.matrix_world = Matrix.Translation(h.head + D @ Vector(q[f][0])) @ (D @ Matrix(q[f][1])).to_4x4()
        else: h = pb['Chest']; D = h.matrix.to_3x3() @ h.bone.matrix_local.to_3x3().inverted(); E3.matrix_world = Matrix.Translation(h.head + D @ Vector((.02, .205, -.14))) @ (D @ (Matrix.Rotation(.62, 3, 'Y') @ Matrix.Rotation(.10, 3, 'X'))).to_4x4()
        shoot('_' + out, (0, 0, .95 if not q else 1.05), 5.2 if not q else 6.4, yaw, 6, 80); im.paste(Image.open(OUT + '/_' + out).convert('RGB'), (i * W, r * Hh))
im.save(OUT + '/' + out)
