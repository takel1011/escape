"""体験版 (Demo/) 用の書き出し。export_demo.py land|boy|ghosts → Demo/*.bin
bin = [ヘッダ長 u32][JSON][配列…]。頂点: pos u16x4(w=環境光) col u8x4(a=そよぎ) n i8x4 sn i8x4(w=影を受けない印)"""
import sys, os, json, struct, pickle, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); DEMO = HERE + '/../Demo'; sys.path.insert(0, HERE); what = sys.argv[1]; OUT = os.environ.get('NAGORI_OUT', '/tmp/claude-0/s/793846099825/scratchpad/out')
srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 0, None) ** (1 / 2.4) - .055)
unit = lambda v: v / (np.linalg.norm(v, axis=1, keepdims=True) + 1e-9)
class Bin:
    def __init__(s): s.h, s.d, s.o = {}, [], 0
    def put(s, a): a = np.ascontiguousarray(a); b = a.tobytes(); b += b'\0' * (-len(b) % 4); r = [s.o, int(a.size), str(a.dtype)]; s.d.append(b); s.o += len(b); return r
    def mesh(s, name, V, T, C, N, SN, leaf=0, ao=None, sway=None, extra=None):
        lo, hi = V.min(0), V.max(0); sc = np.maximum(hi - lo, 1e-6); n = len(V); P = np.empty((n, 4), np.uint16); P[:, :3] = np.round((V - lo) / sc * 65535); P[:, 3] = np.clip(1 if ao is None else ao, 0, 1) * np.ones(n) * 65535; K = np.zeros((n, 4), np.uint8); K[:, :3] = np.clip(srgb(np.clip(C[:, :3], 0, 1)), 0, 1) * 255; K[:, 3] = 0 if sway is None else np.clip(sway, 0, 1) * 255
        q = lambda v, w: np.concatenate([np.round(np.clip(v, -1, 1) * 127), np.ones((n, 1)) * w], 1).astype(np.int8); s.h[name] = dict(n=n, lo=lo.tolist(), sc=sc.tolist(), pos=s.put(P), col=s.put(K), nor=s.put(q(N, 0)), sn=s.put(np.concatenate([q(SN, 0)[:, :3], (np.ones((n, 1)) * np.asarray(leaf).reshape(-1, 1) * 127)], 1).astype(np.int8)), idx=s.put(T.astype(np.uint32)), **{k: s.put(v) for k, v in (extra or {}).items()}); print(name, n, len(T), round(s.o / 1e6, 1), 'MB', flush=True)
    def save(s, f):
        j = json.dumps(s.h, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); open(f'{DEMO}/data/{f}.bin', 'wb').write(struct.pack('<I', len(j)) + j + b''.join(s.d)); print(f, os.path.getsize(f'{DEMO}/data/{f}.bin') / 1e6, 'MB')
def tris(F): return np.array([t for f in F for t in ([(f[0], f[i], f[i + 1]) for i in range(1, len(f) - 1)])], np.uint32)
def vnorm(V, T): c = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); n = np.zeros_like(V); [np.add.at(n, T[:, k], c) for k in range(3)]; return unit(n)
SUN = np.array([-.55, -.62, .85]); SUN /= np.linalg.norm(SUN); BIAS = {'Face': 1.0, 'Skin': .6, 'Eye': 1.6, 'Hair': .25}
def person(parts):
    """部品をひとつにまとめる。sn は顔・髪だけ専用の向き (太陽寄せは描画側: 長さで渡す)"""
    Vs, Ts, Cs, Ns, Sn, L, B_, Ws, o = [], [], [], [], [], [], [], [], 0
    for k, p in parts.items(): V, F, C, N = p[:4]; T = tris(F); Vs.append(V); Ts.append(T + o); o += len(V); Cs.append(C); g = vnorm(V, T); Ns.append(g); b = BIAS.get(k, 0); Sn.append(unit(N) if b else g); B_.append(np.full(len(V), b / 1.6)); L.append(np.full(len(V), float(k in ('Face', 'Eye', 'Hair', 'Skin')))); Ws.append(p[4] if len(p) > 4 else None)
    return *(np.concatenate(x) for x in (Vs, Ts, Cs, Ns, Sn, L, B_)), Ws
bn = Bin()
if what == 'land':
    sys.argv = ['home.py']; src = open(HERE + '/home.py').read().split("if 'save' in sys.argv")[0]; exec(compile(src, 'home.py', 'exec'), globals())
    q = B(); q.tube([A(-.62, 0, -.3), A(-.58, 0, 1.0), A(-.62, 0, 2.05)], [.085, .07, .075], C('#a5683f'), 9, .25, 3); q.tube([A(.62, 0, -.3), A(.60, 0, 1.0), A(.64, 0, 2.05)], [.085, .07, .075], C('#a5683f'), 9, .25, 3); q.tube([A(-.95, 0, 1.92), A(0, 0, 2.02), A(.95, 0, 1.90)], [.06, .075, .06], C('#8a5638'), 9, .25, 3); q.tube([A(-.62, 0, 1.62), A(-.30, 0, 1.96)], .04, C('#a5683f'), 7, .2); q.tube([A(.62, 0, 1.62), A(.30, 0, 1.96)], .04, C('#a5683f'), 7, .2); q.box(A(0, 0, .02), (1.7, .5, .12), C('#b9b2bd'), (0, 0, .05), .12); q.obj('Frame')
    q = B(); q.grid([[A(r * math.cos(a), r * math.sin(a), z) for a in np.linspace(0, math.tau, 25)[:-1]] for r, z in ((.02, 0), (.10, -.005), (.155, -.05), (.18, -.14), (.195, -.27), (.225, -.38), (.285, -.46), (.30, -.485), (.27, -.485), (.20, -.38), (.16, -.2), (.02, -.08))], lambda j, i, p: mix(C('#d9a441'), C('#5f8f86'), .32 + 1.3 * N3(*(p * 5)) + (.35 if j in (5, 6) else 0)) * (.45 if j > 8 else 1), True); q.tube([A(0, 0, .16), A(0, 0, -.02)], .03, C('#7b4a3a'), 7); q.tube([A(0, 0, -.1), A(0, 0, -.5)], [.016, .05], C('#7d7f92'), 7); q.obj('Bell')
    q = B(); hull = lambda u, v, d=0.: A(u * 1.75, v * (.62 - d) * (1 - abs(u) ** 2.6) + 0, .10 + .46 * abs(v) ** 2.2 + .34 * u * u + d)
    for d in (0., .05): q.grid([[hull(u, v, d) for u in np.linspace(-1, 1, 29)] for v in np.linspace(-1, 1, 17)], lambda j, i, p, d=d: mix(C('#4f93a0') if abs(j - 8) > 6 and not d else C('#c08a55'), C('#7b4a3a'), .25 + .8 * N3(p[0] * 2, j * 1.7, d * 9) + (.5 if j % 3 == 0 else 0)))
    for sd in (-1, 1): q.tube([hull(u, sd) for u in np.linspace(-1, 1, 24)], .045, C('#8a5638'), 7, .2)
    for u in (-.42, .30): q.box(A(u * 1.75, 0, .42), (.24, 1.0, .05), C('#d9a866'), (0, 0, .03), .06)
    q.tube([A(1.72, 0, .5), A(1.86, 0, .8), A(1.72, 0, 1.0)], [.07, .06, .03], C('#8a5638'), 8); q.obj('Boat')
    import bmesh; from mathutils.bvhtree import BVHTree
    dg = bpy.context.evaluated_depsgraph_get(); hitters = [ob[n] for n in ('Ground', 'Stones', 'House', 'Wood', 'Shell')]; allv, allf, o_ = [], [], 0
    for x in hitters + [ob['Leaves']]: me = x.data; v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', v); allv += [Vector(p) for p in v.reshape(-1, 3)]; allf += [tuple(i + o_ for i in p.vertices) for p in me.polygons]; o_ = len(allv)
    bvh = BVHTree.FromPolygons(allv, allf); rg = np.random.default_rng(1); DIR = unit(rg.normal(size=(4000, 3)))[:20]
    def ao(V, N):   # 頂点ごとの空の見え方
        r = np.empty(len(V))
        for i in range(len(V)): d = unit(DIR + N[i] * 1.02); p = Vector((V[i] + N[i] * .02).tolist()); r[i] = sum(bvh.ray_cast(p, Vector(e.tolist()), 6)[0] is None for e in d) / len(d)
        return r
    for n in ('Ground', 'Stones', 'House', 'Wood', 'Shell', 'Far', 'Grass', 'Leaves', 'Frame', 'Bell', 'Boat'):
        me = ob[n].data; me.calc_loop_triangles(); k = len(me.vertices); g = lambda a, m, t=float: (lambda z: (a[0].foreach_get(a[1], z), z.reshape(-1, m))[1])(np.empty(k * m, t)); V = g((me.vertices, 'co'), 3); N = g((me.vertices, 'normal'), 3); K = g((me.color_attributes['Col'].data, 'color'), 4); T = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', T); T = T.reshape(-1, 3); S_ = np.zeros((k, 3)); at = me.attributes.get('Nrm')
        if at: S_ = g((at.data, 'vector'), 3)
        S_ = np.where(np.linalg.norm(S_, axis=1, keepdims=True) > .1, S_, N); keep = None
        if n == 'Ground': c_ = V[T].mean(1); keep = (np.abs(c_[:, 0] - 1) < 19) & (c_[:, 1] < 17)
        if n == 'Grass': c_ = V[T].mean(1); keep = (c_[:, 0] > -12) & (c_[:, 0] < 15) & (c_[:, 1] < 7)
        if keep is not None: T = T[keep]; u, iv = np.unique(T, return_inverse=True); T = iv.reshape(-1, 3); V, N, K, S_ = V[u], N[u], K[u], S_[u]
        sw = None
        if n == 'Grass': sw = np.array([(p[2] - gz(p[0], p[1])) / .5 for p in V])
        if n == 'Leaves': sw = np.full(len(V), .22)
        bn.mesh(n, V, T, K, N, S_, 1. if n == 'Leaves' else 0., None if n in ('Far', 'Bell', 'Boat', 'Frame') else np.full(len(V), .8) if n in ('Grass', 'Leaves') else np.maximum(ao(V, N), ao(V, -N)), sw)
    gx, gy = np.arange(-13, 14.05, .1), np.arange(-17, 5.05, .1); hm = np.empty((len(gy), len(gx))); st = BVHTree.FromObject(ob['Stones'], dg); hs_ = BVHTree.FromObject(ob['House'], dg)
    for j, y in enumerate(gy):
        for i, x in enumerate(gx): z = gz(x, y); h_ = st.ray_cast(Vector((x, y, z + .34)), Vector((0, 0, -1)), .34)[0]; hm[j, i] = max(z, h_[2]) if h_ else z
    from scipy import ndimage; hm = ndimage.gaussian_filter(hm, 1.5); bn.h['height'] = dict(x0=-13, y0=-17, d=.1, w=len(gx), h=len(gy), a=bn.put(hm.astype(np.float32)))
    print('高さ', {p: round(float(gz(*p)), 2) for p in ((.8, -2.4), (.3, -6), (1.9, -4.4), (4.4, -6.6), (6.6, -9.4), (9.5, -13), (7, -12.4), (0, -12), (-6, -13), (-5.5, -5), (8, -4.5), (12, -8))}); bn.save('land')
if what == 'boy':
    d = pickle.load(open(OUT + '/boy_demo.pkl', 'rb')); P = dict(d['parts']); nb = len(d['bones']); oar = P.pop('Oar'); P['Oar'] = oar; V, T, C, N, S_, L, Bs, Ws = person(P); W = np.concatenate([np.pad(w, ((0, 0), (0, 1))) if w is not None else np.eye(nb + 1)[np.full(len(oar[0]), nb)] for w in Ws]); i4 = np.argsort(-W, 1)[:, :4]; w4 = np.take_along_axis(W, i4, 1); w4 /= w4.sum(1, keepdims=True); w8 = np.round(w4 * 65535).astype(int); w8[:, 0] += 65535 - w8.sum(1)
    bn.mesh('Boy', V, T, C, N, S_, L, None, Bs, dict(bi=i4.astype(np.uint8), bw=w8.astype(np.uint16))); from scipy.spatial.transform import Rotation as Ro; bn.h['bones'] = [x[0] for x in d['bones']] + ['Oar']; bn.h['head'] = np.vstack([d['head'], [0, 0, 0]]).round(5).tolist(); bn.h['clips'] = {}
    for n, c in d['clips'].items():
        f = len(c['D']); R = np.concatenate([np.asarray(c['D']), np.asarray(c['oar'][0])[:, None]], 1); X = np.concatenate([np.asarray(c['X']), np.asarray(c['oar'][1])[:, None]], 1); Q = Ro.from_matrix(R.reshape(-1, 3, 3)).as_quat().reshape(f, nb + 1, 4)
        for i in range(1, f): Q[i] *= np.where((Q[i] * Q[i - 1]).sum(-1, keepdims=True) < 0, -1, 1)
        bn.h['clips'][n] = dict(f=f, speed=float(c['speed']), loop=bool(c['loop']), a=bn.put(np.concatenate([Q, X], -1).astype(np.float32)))
    bn.save('boy')
if what == 'ghosts':   # 昔の海の人たち。軽くして1つの青い絵の具で描く
    import bpy
    for n in ('yoru', 'kai', 'sora'):
        parts = {}
        for k, (V, F, C, N) in pickle.load(open(f'{OUT}/hero_{n}.pkl', 'rb')).items():
            if k == 'Glow': continue
            me = bpy.data.meshes.new('g'); me.from_pydata(V.tolist(), [], [tuple(f) for f in F]); me.validate(); me.update(); o = bpy.data.objects.new('g', me); bpy.context.scene.collection.objects.link(o); w = o.modifiers.new('w', 'WELD'); w.merge_threshold = 1e-5; m = o.modifiers.new('d', 'DECIMATE'); m.ratio = {'Eye': 1, 'Skin': 1, 'Face': .5}.get(k, .24)
            if k == 'Eye': o.modifiers.clear()
            e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); v2 = np.array([x.co for x in e.vertices]); f2 = [tuple(p.vertices) for p in e.polygons]; from scipy.spatial import cKDTree; ix = cKDTree(V).query(v2)[1]; parts[k] = (v2, f2, C[ix], N[ix])
        V, T, C, N, S_, L, Bs, _ = person(parts); bn.mesh(n, V, T, C, N, S_, L, None, Bs)
    bn.save('ghosts')
