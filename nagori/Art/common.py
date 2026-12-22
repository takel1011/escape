"""造形の共通道具。素材: MakeHuman (CC0), CMU Mocap (自由利用)。場所は環境変数 NAGORI_SRC で指定する。"""
import bpy, os, json, math, random
import numpy as np
from mathutils import Vector, Matrix, Quaternion, noise
SRC = os.environ.get('NAGORI_SRC', '/tmp/claude-0/s/793846099825/scratchpad/tools')
OUT = os.environ.get('NAGORI_OUT', '/tmp/claude-0/s/793846099825/scratchpad/out')
MH = SRC + '/mh/makehuman/data'
os.makedirs(OUT, exist_ok=True)

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def sm(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

def hexc(h):
    """#rrggbb -> 線形RGB"""
    c = np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]); return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)

def mesh(name, verts, faces, uvs=None, smooth=True):
    m = bpy.data.meshes.new(name); m.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces]); m.validate(); m.update()
    if uvs is not None:
        l = m.uv_layers.new(name='UV'); l.data.foreach_set('uv', np.asarray(uvs, float).ravel())
    if smooth: m.shade_smooth()
    o = bpy.data.objects.new(name, m); bpy.context.scene.collection.objects.link(o); return o

def coords(o, ev=False):
    m = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh() if ev else o.data
    a = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', a); return a.reshape(-1, 3)

def activate(o):
    for x in bpy.context.selected_objects: x.select_set(False)
    o.select_set(True); bpy.context.view_layer.objects.active = o

def apply_mods(o):
    activate(o)
    for m in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)

def paint(o, rgb, name='Col'):
    """頂点ごとの線形RGB"""
    a = o.data.color_attributes.get(name) or o.data.color_attributes.new(name, 'FLOAT_COLOR', 'POINT')
    c = np.ones((len(o.data.vertices), 4)); c[:, :3] = rgb; a.data.foreach_set('color', c.ravel())
    return o

def fbm(p, s=1.0, oct=4, seed=0.0):
    return np.array([noise.fractal(Vector((x * s + seed, y * s - seed, z * s + seed * .7)), 1.0, 2.0, oct) for x, y, z in p])

def mat(name, rough=.85, bump=None, col='Col'):
    m = bpy.data.materials.new(name); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links
    b = n['Principled BSDF']; b.inputs['Roughness'].default_value = rough
    a = n.new('ShaderNodeVertexColor'); a.layer_name = col; l.new(a.outputs[0], b.inputs['Base Color'])
    return m

# ---- 確認用の描画 ----
def studio(w=900, h=1200, samples=48, bg=(.62, .6, .55), key=3.2):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = samples; s.cycles.use_denoising = True; s.cycles.max_bounces = 4
    s.render.resolution_x, s.render.resolution_y = w, h; s.view_settings.view_transform = 'AgX'
    wd = bpy.data.worlds.new('W'); s.world = wd; wd.use_nodes = True; wd.node_tree.nodes['Background'].inputs[0].default_value = (*bg, 1); wd.node_tree.nodes['Background'].inputs[1].default_value = .55
    for rot, e, c, sz in ((( .9, .1, -.75), key, (1, .9, .76), .12), ((1.2, 0, 2.5), key * .55, (.62, .74, 1), .3)):
        L = bpy.data.lights.new('S', 'SUN'); L.energy = e; L.color = c; L.angle = sz; o = bpy.data.objects.new('S', L); o.rotation_euler = rot; s.collection.objects.link(o)

def shoot(path, target, dist, yaw=0, pitch=5, lens=70):
    s = bpy.context.scene; c = bpy.data.cameras.new('C'); c.lens = lens; o = bpy.data.objects.new('C', c); s.collection.objects.link(o); s.camera = o
    t = Vector(target); y, p = math.radians(yaw), math.radians(pitch); d = Vector((math.sin(y) * math.cos(p), -math.cos(y) * math.cos(p), math.sin(p)))
    o.location = t + d * dist; o.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); s.render.filepath = OUT + '/' + path; bpy.ops.render.render(write_still=True)
