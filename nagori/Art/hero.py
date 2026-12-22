"""渡し守。体の上に布を物理計算で着せ、髪・道具を付ける。結果は OUT/hero.blend"""
from common import *
from human import body, part, FACE
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
import sys
FAST = 'fast' in sys.argv
random.seed(4); np.random.seed(4)
reset(); sc = bpy.context.scene
V, UV, G = body(face=FACE); H = max(V[i, 2] for f in G['body'] for i, _ in f)
J = lambda n: V[sorted({i for f in G['joint-' + n] for i, _ in f})].mean(0)
sh, el, wr, hp, kn, an = [J('l-' + n) for n in ('shoulder', 'elbow', 'hand', 'upper-leg', 'knee', 'ankle')]; nk, hd = J('neck'), J('head'); wz = J('spine-3')[2] - .03
skin, sid = part(V, UV, G, ['body'], 'Skin')

def subdiv(o, n):
    m = o.modifiers.new('s', 'SUBSURF'); m.levels = n; m.render_levels = n; apply_mods(o); return o
def tree(*obs):
    vs, fs, k = [], [], 0
    for o in obs: c = coords(o); vs += c.tolist(); fs += [[i + k for i in p.vertices] for p in o.data.polygons]; k += len(c)
    return BVHTree.FromPolygons(vs, fs)
def inflate(o, d):
    c = coords(o); n = np.empty(len(c) * 3); o.data.vertices.foreach_get('normal', n); n = n.reshape(-1, 3); o.data.vertices.foreach_set('co', (c + n * np.asarray(d).reshape(-1, 1)).ravel()); o.data.update()
def cut(o, keep):
    """頂点の条件で面を残す"""
    import bmesh; b = bmesh.new(); b.from_mesh(o.data); k = keep(coords(o)); bmesh.ops.delete(b, geom=[v for v in b.verts if not k[v.index]], context='VERTS'); b.to_mesh(o.data); b.free(); return o
def solid(o, t):
    m = o.modifiers.new('t', 'SOLIDIFY'); m.thickness = t; m.offset = 0; apply_mods(o)
def collide(o, d=.006):
    o.modifiers.new('c', 'COLLISION'); o.collision.thickness_outer = d; o.collision.cloth_friction = 12
def drape(o, pin, frames, mass=.35, bend=.6, stiff=18, press=0, shrink=0, selfc=False, wind=None):
    g = o.vertex_groups.new(name='pin'); [g.add([i], float(w), 'REPLACE') for i, w in enumerate(pin) if w > 0]
    m = o.modifiers.new('cl', 'CLOTH'); s = m.settings; s.quality = 7; s.mass = mass; s.tension_stiffness = s.compression_stiffness = stiff; s.shear_stiffness = stiff * .4; s.bending_stiffness = bend; s.air_damping = 1.5; s.tension_damping = s.compression_damping = 8; s.vertex_group_mass = 'pin'; s.shrink_min = shrink
    if press: s.use_pressure = True; s.uniform_pressure_force = press
    c = m.collision_settings; c.distance_min = .006; c.collision_quality = 4; c.use_self_collision = selfc; c.self_distance_min = .006
    f = None
    if wind: f = bpy.data.objects.new('wind', None); sc.collection.objects.link(f); f.rotation_euler = Vector(wind[0]).to_track_quat('Z', 'Y').to_euler(); activate(f); bpy.ops.object.forcefield_toggle(); f.field.type = 'WIND'; f.field.strength = wind[1]; f.field.noise = 1.5
    m.point_cache.frame_end = frames
    for i in range(1, frames + 1): sc.frame_set(i)
    apply_mods(o); sc.frame_set(1); o.vertex_groups.clear()
    if f: bpy.data.objects.remove(f)
    return o

# ---- 上着の身頃と袖: 体に沿う型紙を膨らませて落とす ----
tun, _ = part(V, UV, G, ['helper-tights'], 'Coat'); subdiv(tun, 1)
arm = lambda c: np.linalg.norm(c - np.sign(c[:, :1]) * [1, 0, 0] * abs(sh[0]) - [0, sh[1], sh[2]], axis=1)
def body_top(c):
    ax = np.abs(c[:, 0]); t = ((np.stack([ax, c[:, 1], c[:, 2]], 1) - el) @ (wr - el)) / np.dot(wr - el, wr - el); isarm = ax > abs(sh[0]) + .02
    return (c[:, 2] > wz - .06) & (c[:, 2] < nk[2] + .035) & (~isarm | (t < 1.03))
cut(tun, body_top); tr, _ = part(V, UV, G, ['helper-tights'], 'Trousers'); cut(tr, lambda c: (c[:, 2] < wz + .03) & (c[:, 2] > an[2] + .06) & (np.abs(c[:, 0]) < .4) & ~((np.abs(c[:, 0]) > .27) & (c[:, 2] > hp[2] - .25))); subdiv(tr, 1)
c = coords(tr); inflate(tr, .012 + .022 * sm(kn[2] - .22, kn[2] + .06, c[:, 2]) * (1 - sm(hp[2], wz, c[:, 2]) * .6))
c = coords(tun); lx = np.stack([np.abs(c[:, 0]), c[:, 1], c[:, 2]], 1); t = np.clip(((lx - el) @ (wr - el)) / np.dot(wr - el, wr - el), -1, 1.1)
inflate(tun, .012 + .010 * sm(-.8, .5, t) * 1.5 * (np.abs(c[:, 0]) > .2) + .006)
collide(skin, .004)
for o, pin, sk in ((tun, None, -.10), (tr, None, -.09)):
    c = coords(o)
    if o is tun: lx = np.stack([np.abs(c[:, 0]), c[:, 1], c[:, 2]], 1); t = ((lx - el) @ (wr - el)) / np.dot(wr - el, wr - el); pin = np.maximum(sm(.95, 1.02, t) * (lx[:, 0] > .25), np.maximum(sm(nk[2] - .02, nk[2] + .02, c[:, 2]), 1 - sm(wz - .05, wz - .01, c[:, 2])))
    else: pin = np.maximum(sm(wz - .02, wz + .02, c[:, 2]), 1 - sm(an[2] + .1, an[2] + .2, c[:, 2]))
    drape(o, pin, 24, bend=.25, shrink=sk); subdiv(o, 1)
for o in (tun, tr): collide(o, .005)

# ---- 裾: 帯から下、前が開いた布 ----
def tube(n, m, fn, name, close=False):
    U = [[fn(i / (n - (0 if close else 1)), j / (m - 1)) for i in range(n)] for j in range(m)]; vs = [p for r in U for p in r]; fs = [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(m - 1) for i in range(n if close else n - 1)]
    uv = [[((q % n) + (1 if k in (1, 2) else 0)) / n, 1 - q0 / (m)] for q0, f in ((f[0] // n, f) for f in fs) for k, q in enumerate([f[0]] * 4)]; return mesh(name, vs, fs, uv)
import bmesh as _b
def torso(o):
    q = o.copy(); q.data = o.data.copy(); return cut(q, lambda c: np.abs(c[:, 0]) < .165)
_tq = [torso(tun), torso(tr)]; Tb = tree(*_tq); [bpy.data.objects.remove(q) for q in _tq]
def ring(a, z, off, cy=None):
    """胴のまわりの点。a=0が正面"""
    cy = J('spine-3')[1] if cy is None else cy; d = Vector((math.sin(a), -math.cos(a), 0)); far = Vector((0, cy, z)) + d * .6; h = Tb.ray_cast(far, -d); p = h[0] if h[0] else Vector((0, cy, z)) + d * .14; r = min((p - Vector((0, cy, z))).length, .165) + off; return np.array(Vector((0, cy, z)) + d * r)
def skirt_fn(u, v):
    a = .24 + u * (math.tau - .48) + v * 0; p0 = ring(a, wz + .01, .012); L = (hp[2] - an[2]) * .93; ple = 1 + .10 * math.sin(a * 13) * sm(0, .3, v); out = np.array([math.sin(a), -math.cos(a) * 1.05, 0]); return p0 + out * (.012 + .13 * v ** .9) * ple + np.array([0, .03 * v, -v * L * (1 + .02 * math.sin(a * 3))])
sk = tube(110, 56, skirt_fn, 'Skirt'); c = coords(sk); drape(sk, np.repeat((sm(.06, 0, np.linspace(0, 1, 56)) if False else np.clip(1 - np.linspace(0, 1, 56) / .05, 0, 1)), 110), 26 if FAST else 46, bend=.5, stiff=22, wind=((.25, 1, .05), 60))

# ---- 肩にかけた帆布 (破れた肩マント) ----
collide(sk, .006); cy0 = nk[1]
def cape_fn(u, v):
    a = -.16 + u * (math.tau - .12); r0 = np.array([math.sin(a) * .092, -math.cos(a) * .098 + cy0 + .006, 0]); out = np.array([math.sin(a) * 1.25, -math.cos(a) * .95, 0]); back = (1 - math.cos(a)) / 2; L = .31 + .20 * back - .05 * math.sin(a); L *= .92; s = v * L; f = min(s, .19); ple = 1 + .05 * math.sin(a * 11) * v
    return r0 + out * f * ple + out * max(s - .19, 0) * .28 + np.array([0, .03 * back * v, nk[2] + .012 - .03 * (1 - back) - f * .24 - max(s - .19, 0) * .93 - .0])
cp = tube(150, 52, cape_fn, 'Cape'); drape(cp, np.repeat(np.clip(1 - np.linspace(0, 1, 52) / .06, 0, 1), 150), 30 if FAST else 52, bend=.4, stiff=20, wind=((.3, 1, .1), 40))
def tear(o, n, m, depth, seed, slits):
    """裾を不揃いに縮め、裂け目を入れる。格子の並び (列n, 行m) は保つ"""
    c = coords(o).reshape(m, n, 3); q = c.copy(); u = np.arange(n) / n
    e = 1 - depth * np.array([abs(noise.noise(Vector((i / n * 9, seed, 0)))) * 1.5 + abs(noise.noise(Vector((i / n * 47, seed, 5)))) * .5 + (.10 * ((i * 7919) % 5) / 4) for i in range(n)]); kill = []
    for p, d in slits: e -= d * .35 * np.exp(-((u - p) * n / 2.2) ** 2); kill.append((int(p * n), 1 - d))
    for i in range(n):
        t = np.linspace(0, 1, m) * e[i] * (m - 1); k = np.minimum(t.astype(int), m - 2); f = (t - k)[:, None]; q[:, i] = c[k, i] * (1 - f) + c[k + 1, i] * f
    b = _b.new(); b.from_mesh(o.data); b.verts.ensure_lookup_table()
    for v in b.verts: v.co = q[v.index // n, v.index % n]
    _b.ops.delete(b, geom=[f for f in b.faces if any(min(v.index % n for v in f.verts) == a and min(v.index // n for v in f.verts) > r * (m - 1) for a, r in kill)], context='FACES'); b.to_mesh(o.data); b.free()
tear(sk, 110, 56, .13, 1.3, [(.18, .4), (.41, .25), (.63, .5), (.86, .3)]); tear(cp, 150, 52, .24, 7.7, [(.2, .35), (.47, .45), (.58, .3), (.8, .4)])

# ---- 首巻き ----
def cowl(u, v):
    a, b = u * math.tau, v * math.tau; w = .5 + .5 * math.sin(a * 2 + 1.1); R = .098 + .012 * math.sin(a * 2 + .4); fold = .0075 * math.sin(b * 5 + a * 2.2) + .004 * math.sin(b * 9 - a * 3); r1, r2 = .030 + fold, .046 + fold + .008 * w; q = R + r1 * math.cos(b); return np.array([q * math.sin(a), cy0 - .004 - q * math.cos(a) * 1.02, nk[2] + .032 + r2 * math.sin(b) + .02 * math.cos(a) * -1])
cw = tube(120, 40, cowl, 'Cowl', True)
def tail_fn(u, v): x = (u - .5) * (.075 + .03 * v); return np.array([.055 + x + .02 * math.sin(v * 5), cy0 - .100 - .053 * sm(0, .22, v) - .008 * math.sin(u * 14 + v * 3), nk[2] + .05 - v * .42])
tl = tube(18, 44, tail_fn, 'ScarfTail'); tear(tl, 18, 44, .25, 3.1, [(.4, .4)])

bpy.context.view_layer.update(); print('身長', round(H, 3), {o.name: len(o.data.vertices) for o in (tun, tr, sk, cp, cw, tl)})
for o in (tun, tr, sk, cp, cw, tl):
    for m in list(o.modifiers): o.modifiers.remove(m)
sc['J'] = json.dumps(dict(sh=sh.tolist(), el=el.tolist(), wr=wr.tolist(), hp=hp.tolist(), kn=kn.tolist(), an=an.tolist(), nk=nk.tolist(), hd=hd.tolist(), wz=float(wz), H=float(H)))
for f in bpy.data.objects:
    if f.type == 'EMPTY': bpy.data.objects.remove(f)
bpy.ops.wm.save_as_mainfile(filepath=OUT + '/cloth.blend')
if 'show' in sys.argv:
    for o, k in ((skin, '#a87f63'), (tun, '#4b5558'), (tr, '#4a433b'), (sk, '#566064'), (cp, '#8d8672'), (cw, '#7b3a2c'), (tl, '#7b3a2c')): paint(o, hexc(k)); o.data.materials.append(mat(o.name, .9)); o.data.shade_smooth()
    studio(560, 900, 20); [shoot(f'c{i}.png', (0, 0, .95), 4.6, y, 4, 78) for i, y in enumerate((0, 50, 180))]
