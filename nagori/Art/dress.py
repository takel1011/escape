"""cloth.blend に髪・髭・目・靴・巻き布・帯・道具を足し、全体を塗って hero.blend にする"""
from common import *
from human import body, part, FACE
from mathutils.bvhtree import BVHTree
import sys, bmesh
random.seed(9); np.random.seed(9)
bpy.ops.wm.open_mainfile(filepath=OUT + '/cloth.blend'); sc = bpy.context.scene; K = {k: np.array(v) if isinstance(v, list) else v for k, v in json.loads(sc['J']).items()}
sh, el, wr, hp, kn, an, nk, hd, wz, H = [K[k] for k in 'sh el wr hp kn an nk hd wz H'.split()]
ob = bpy.data.objects; skin, tun, tr, sk, cp, cw, tl = [ob[n] for n in ('Skin', 'Coat', 'Trousers', 'Skirt', 'Cape', 'Cowl', 'ScarfTail')]
for o in (skin, tun, tr, sk, cp, cw, tl): o.modifiers.clear()
V, UV, G = body(face=FACE); J = lambda n: V[sorted({i for f in G['joint-' + n] for i, _ in f})].mean(0); eye, mou, jaw = J('l-eye'), J('mouth'), J('jaw')
P = {}                                   # 名前 -> 色 (頂点, 4) 4つ目は素材: 0布 .25肌 .5革 .75金属 1髪・木
def bv(*os):
    vs, fs, k = [], [], 0
    for o in os: c = coords(o); vs += c.tolist(); fs += [[i + k for i in p.vertices] for p in o.data.polygons]; k += len(c)
    return BVHTree.FromPolygons(vs, fs)
def bvt(*os):
    """腕を除いた胴だけの当たり面"""
    vs, fs, k = [], [], 0
    for o in os: c = coords(o); vs += c.tolist(); fs += [[i + k for i in p.vertices] for p in o.data.polygons if o.name != 'Coat' or all(abs(c[i][0]) < .168 for i in p.vertices)]; k += len(c)
    return BVHTree.FromPolygons(vs, fs)
def sub(o, n): m = o.modifiers.new('s', 'SUBSURF'); m.levels = n; apply_mods(o); return o
def cut(o, keep):
    b = bmesh.new(); b.from_mesh(o.data); k = keep(coords(o)); bmesh.ops.delete(b, geom=[v for v in b.verts if not k[v.index]], context='VERTS'); b.to_mesh(o.data); b.free(); return o
def inflate(o, d): c = coords(o); n = np.empty(len(c) * 3); o.data.vertices.foreach_get('normal', n); o.data.vertices.foreach_set('co', (c + n.reshape(-1, 3) * np.asarray(d).reshape(-1, 1)).ravel()); o.data.update()
def cols(o, rgb, m): P[o.name] = np.concatenate([np.broadcast_to(rgb, (len(o.data.vertices), 3)), np.full((len(o.data.vertices), 1), m)], 1).copy(); return o
mixc = lambda a, b, t: a * (1 - np.asarray(t).reshape(-1, 1)) + b * np.asarray(t).reshape(-1, 1)
Sk = bv(skin); near = lambda p: Sk.find_nearest(Vector(p))

# ---- 肌: 服に隠れる所を消し、顔と手を細かくする ----
cut(skin, lambda c: (c[:, 2] > nk[2] - .06) & (np.abs(c[:, 0]) < .2) | (np.abs(c[:, 0]) > el[0] + .06) & (c[:, 2] > hp[2] - .35)); sub(skin, 1); c = coords(skin); head = c[:, 2] > nk[2] - .02
pass; n1, n2, n3 = fbm(c, 14, 4, 1), fbm(c, 60, 3, 5), fbm(c, 170, 2, 9)
s = np.tile(hexc('#e3b48e'), (len(c), 1)) * (1 + .06 * n1 + .05 * n2 + .02 * n3)[:, None]; ax = np.abs(c[:, 0]); f = head * (c[:, 1] < hd[1]); g = lambda p, r: np.exp(-(((ax - p[0]) / r[0]) ** 2 + ((c[:, 1] - p[1]) / r[1]) ** 2 + ((c[:, 2] - p[2]) / r[2]) ** 2))
nose = c[(ax < .01) & head][np.argmin(c[(ax < .01) & head][:, 1])]
s = mixc(s, hexc('#dd8a6c'), .55 * g(nose, (.014, .03, .016)) * f + .42 * g(eye + [.018, -.02, -.035], (.022, .04, .018)) * f); s = mixc(s, hexc('#9a6a62'), .50 * g(eye + [0, -.01, -.004], (.021, .04, .0135)) * f); s = mixc(s, hexc('#b8705f'), .7 * g(mou + [0, -.02, 0], (.022, .05, .0055)) * f)
jawm = f * (1 - sm(mou[2] + .010, mou[2] + .020, c[:, 2] - np.maximum(ax - .046, 0) * 2.2)) * (1 - g(nose + [0, .01, 0], (.013, .03, .012))) * sm(nk[2] + .015, nk[2] + .05, c[:, 2]) * (1 - .9 * g(mou + [0, -.02, 0], (.024, .05, .007))); jawm = jawm * 0
scar = np.exp(-((c[:, 0] + .040 + (c[:, 2] - eye[2] + .03) * .42) / .0016) ** 2) * sm(eye[2] - .062, eye[2] - .054, c[:, 2]) * (1 - sm(eye[2] - .014, eye[2] - .008, c[:, 2])) * f; pass
hz = lambda p: (p[..., 2] > eye[2] + .062 - .012 * np.minimum(np.abs(p[..., 0]) / .05, 1) ** 3 - np.clip(p[..., 1] - (eye[1] - .005), 0, .2) * 1.45)   # 生え際
s = mixc(s, hexc('#4a3f40'), .8 * hz(c) * head); hand = ax > wr[0] - .05; s = mixc(s, hexc('#b98566'), .5 * hand * np.clip(.25 + .7 * n2, 0, .6)); cols(skin, s, .25)
ey, _ = part(V, UV, G, ['helper-l-eye', 'helper-r-eye'], 'Eye'); sub(ey, 2); c = coords(ey); e2 = np.where(c[:, :1] > 0, 1, -1) * [1, 0, 0] * eye[0] + [0, eye[1], eye[2]]; d = c - e2; d /= np.linalg.norm(d, axis=1)[:, None]; a = np.degrees(np.arccos(np.clip(d @ np.array([0, -.996, -.087]), -1, 1))); q = mixc(np.tile(hexc('#e6e0d4'), (len(c), 1)), hexc('#1b1713'), sm(29, 26, a)); q = mixc(q, hexc('#5f7a80'), sm(24, 21, a) * .9); q = mixc(q, hexc('#050505'), sm(12, 10, a)); cols(ey, q, .3)

# ---- 毛: 先細りの細い板を束ねる ----
hv, hf, hc = [], [], []
def strand(pts, w, col, flat=None):
    k0 = len(hv); L = len(pts); pts = np.array(pts); tg = np.gradient(pts, axis=0)
    for i, p in enumerate(pts):
        n = flat[i] if flat is not None else p - hd; b = np.cross(tg[i], n); b /= np.linalg.norm(b) + 1e-9; t = i / (L - 1); r = w * min(1, 1.5 - 1.5 * t) * min(1, .45 + t * 4) * .5; hv.extend([p - b * r, p + b * r]); hc.extend([col * (.6 + .5 * t)] * 2)
        if i: q = k0 + i * 2; hf.append([q - 2, q - 1, q + 1, q])
hcol = lambda: mixc(hexc('#6a5650')[None], hexc('#c2a48c'), [np.clip(random.gauss(.22, .2), 0, .9)])[0] * random.uniform(.85, 1.15)
tie = np.array(near([0, .4, hd[2] + .015])[0]) + [0, .012, 0]; c = coords(skin); nor = np.empty(len(c) * 3); skin.data.vertices.foreach_get('normal', nor); nor = nor.reshape(-1, 3); roots = np.where(hz(c) & (c[:, 2] > nk[2] + .035) & (ax < .11))[0]
top = c[head][:, 2].max(); whorl = np.array(near([.018, hd[1] + .055, top + .1])[0])
def flow(p0, n0, L, sd_):
    """つむじから放射状に、頭に沿って垂れる毛の道"""
    p = p0.copy(); pts = [p.copy()]; fl = [n0]; N = 11; st = L / N; dr = None
    for i in range(N):
        l, n, _, _ = near(p); l, n = np.array(l), np.array(n); a = p - whorl; a = a / (np.linalg.norm(a) + 1e-6); g_ = np.array([.10 * math.sin(sd_ * 5), -.28 if p0[1] < hd[1] else .05, -1.]); d_ = a * (.9 - .6 * i / N) + g_ * (.35 + .8 * i / N) + np.array([math.sin(sd_ * 9 + i * .5), math.cos(sd_ * 7), 0]) * .30
        d_ -= n * min(d_.dot(n), 0) ; d_ /= np.linalg.norm(d_); dr = d_ if dr is None else (dr * .55 + d_ * .45); p = p + dr * st; l, n, _, _ = near(p); l, n = np.array(l), np.array(n); h_ = (p - l).dot(n); want = .006 + .015 * math.sin(min(i / N * 1.5, 1) * math.pi * .7)
        if h_ < want: p = l + n * want
        pts.append(p.copy()); fl.append(n)
    return np.array(pts), np.array(fl)
gi = [roots[0]]; pool = np.random.choice(roots, 2500)
for r in pool:
    if len(gi) < 230 and np.linalg.norm(c[gi] - c[r], axis=1).min() > .0125: gi.append(r)
Gd = []
for r in gi:
    p = c[r]; fr = p[1] < hd[1] - .045 and p[2] > eye[2] + .03; L = random.uniform(.10, .15) if fr else random.uniform(.10, .15); L *= .74 if fr and abs(p[0] - .02) < .022 else 1; Gd.append(flow(p, nor[r], L, r * .37))
gp = c[gi]
for r in np.random.choice(roots, 4200):
    k = np.argsort(np.linalg.norm(gp - c[r], axis=1))[:2]; k = k[0] if random.random() < .85 else k[1]; pts, fl = Gd[k]; t = np.linspace(0, 1, len(pts))[:, None]; q = pts + (c[r] - pts[0]) * (1 - .88 * t ** .8) + np.random.normal(0, .0016, 3) * (1 - t); strand(q[:random.randint(9, 12)], random.uniform(.0028, .0062), hcol() * (.72 + .4 * (k % 3) / 2), fl)
for _ in range(110):   # うなじで結んだ短い後ろ髪
    a, l = random.uniform(0, math.tau), random.uniform(.08, .15); o0 = np.array([math.cos(a), 0, math.sin(a)]) * random.uniform(0, .007); sp = np.random.normal(0, .014, 3); strand([tie + o0 * (1 + 2.2 * math.sin(t * 2.4)) + np.array([.01 * t * t, .045 * math.sin(t * 1.7), .010 * math.sin(t * 3) - l * t ** 1.3]) + sp * t * t for t in np.linspace(0, 1, 9)], random.uniform(.0025, .005), hcol(), [np.array([math.cos(a), .3, math.sin(a)])] * 9)
for sd in (-1, 1):                     # 眉
    for _ in range(90):
        t = random.random(); x = sd * (.014 + .042 * t); z = eye[2] + .0165 + .0035 * math.sin(t * 2.3) - .0055 * t + random.gauss(0, .0013 * (1.25 - t)); l0, n, _, _ = near([x, eye[1] - .05, z]); n = np.array(n); p = np.array(l0) + n * .0004; d = np.array([sd, 0, .75 - 1.25 * t]); d -= n * d.dot(n); d /= np.linalg.norm(d); l = random.uniform(.005, .009); strand([p, p + d * l * .5 + n * .0014, p + d * l + n * .0008], .0010, hcol() * 1.15, [n] * 3)
hair = mesh('Hair', hv, hf); cols(hair, np.array(hc), 1)

# ---- 靴と巻き布 ----
bt, _ = part(V, UV, G, ['helper-tights'], 'Boots'); cut(bt, lambda c: c[:, 2] < an[2] + .17); sub(bt, 1); c = coords(bt); inflate(bt, .009 + .005 * sm(.05, .0, c[:, 2])); c = coords(bt)
m_ = bt.modifiers.new('sm', 'SMOOTH'); m_.factor = .6; m_.iterations = 6; apply_mods(bt); c = coords(bt); wrk = np.sin(c[:, 2] * 190 + fbm(c, 20, 2, 4) * 5) * .0016 * sm(.05, .09, c[:, 2]); inflate(bt, wrk + fbm(c, 40, 3, 2) * .0014); c = coords(bt); c[:, 2] = np.maximum(c[:, 2], -.012); bt.data.vertices.foreach_set('co', c.ravel())
n1 = fbm(c, 30, 4, 2); q = mixc(np.tile(hexc('#8a5c3f'), (len(c), 1)), hexc('#b98a5e'), np.clip(n1 * .9 + .15, 0, .7)); q = mixc(q, hexc('#a39a88'), (1 - sm(.0, .07, c[:, 2] + n1 * .03)) * .6); q = mixc(q, hexc('#4a3230'), sm(.004, -.004, c[:, 2])); cols(bt, q, .5)
def wrap(name, A, B, target, turns, w, col, seed, r0=.16):
    """骨の線A→Bのまわりに帯を螺旋に巻く"""
    T = bv(target); ax_ = (B - A) / np.linalg.norm(B - A); L = np.linalg.norm(B - A); u = np.cross(ax_, [0, 1, 0]); u /= np.linalg.norm(u); v = np.cross(ax_, u); N = turns * 26; vs, fs, us = [], [], []
    for i in range(N + 1):
        a = i / 26 * math.tau; s0 = i / N * L * .93 + .02 * L
        for k in range(5):
            s_ = s0 + (k / 4 - .5) * w + .006 * noise.noise(Vector((i * .13, seed, 0))); o = A + ax_ * s_; d = u * math.cos(a) + v * math.sin(a); h = T.ray_cast(Vector(o + d * r0), Vector(-d), r0); r = r0 - h[3] if h[0] else .045; vs.append(o + d * (r + .003 + .0035 * (1 - abs(k / 2 - 1)) + .004 * (k / 4) + .0014 * noise.noise(Vector((i * .4, k * .7, seed)))))
        if i: q = (i - 1) * 5; fs += [[q + k, q + k + 5, q + k + 6, q + k + 1] for k in range(4)]
    o = mesh(name, vs, fs); c = np.array(vs); kk = np.tile(np.arange(5) / 4, N + 1); n = fbm(c, 35, 3, seed); qn = mixc(np.tile(hexc(col), (len(c), 1)), hexc('#8a6a5c'), np.clip((1 - np.abs(kk * 2 - 1)) * -.6 + .55 - n * .5, 0, .8)); return cols(o, qn, 0)
mr = np.array([-1, 1, 1]); W = []
for i, sd in enumerate((np.ones(3), mr)): W += [wrap(f'LegWrap{i}', kn * sd + [0, 0, -.05], an * sd + [0, 0, .05], tr, 9, .052, '#dccba4', 3 + i), wrap(f'ArmWrap{i}', el * sd + (wr - el) * sd * .52, wr * sd + (wr - el) * sd * .03, skin, 6, .036, '#dccba4', 13 + i, .11)]

# ---- 帯・縄・道具 ----
Tb = bvt(tun, tr, sk)
def loop(name, zf, w, t, col, m, n=96, amp=0, seg=6, sag=0, cy=None):
    cy = J('spine-3')[1] if cy is None else cy; vs, fs = [], []
    for i in range(n):
        a = i / n * math.tau; d = np.array([math.sin(a), -math.cos(a), 0]); z = zf(a); o = np.array([0, cy, z]); best = max((.26 - h[3] for h in (Tb.ray_cast(Vector(o + d * .26 + [0, 0, dz]), Vector(-d), .26) for dz in (-w * .4, 0, w * .4)) if h[0]), default=.14)
        for k in range(seg): b = k / seg * math.tau; vs.append(o + d * (best + t * .6 + t * math.cos(b) + amp * noise.noise(Vector((a * 3, k, 1)))) + np.array([0, 0, w * .5 * math.sin(b)]))
    for i in range(n):
        for k in range(seg): i2 = (i + 1) % n; fs.append([i * seg + k, i2 * seg + k, i2 * seg + (k + 1) % seg, i * seg + (k + 1) % seg])
    o = mesh(name, vs, fs); n_ = fbm(coords(o), 45, 3, 6); return cols(o, mixc(np.tile(hexc(col), (len(vs), 1)), hexc('#5a3530'), np.clip(.3 - n_, 0, .7)), m)
sash = loop('Sash', lambda a: wz + .012 + .01 * math.sin(a), .10, .008, '#a8563f', 0, 120, .006, 8); belt = loop('Belt', lambda a: wz - .012 + .016 * math.cos(a + .6), .036, .006, '#8a5a3a', .5); belt2 = loop('Belt2', lambda a: wz + .035 + .03 * math.sin(a + .4), .02, .005, '#7a4c33', .5)
Tb = bvt(tun, tr, sk, sash)
def box(name, c0, size, col, m, rot=(0, 0, 0), bev=.12, wear='#b79a6c'):
    b = bmesh.new(); bmesh.ops.create_cube(b, size=1); bmesh.ops.bevel(b, geom=b.edges[:], offset=bev, segments=2, affect='EDGES'); bmesh.ops.subdivide_edges(b, edges=b.edges[:], cuts=1, use_grid_fill=True); me = bpy.data.meshes.new(name); b.to_mesh(me); b.free(); o = ob.new(name, me); sc.collection.objects.link(o); l = coords(o); e = np.sort(np.abs(l), 1)[:, 1:].sum(1); R_ = np.array(__import__('mathutils').Euler(rot).to_matrix()); w = (l * size) @ R_.T + c0; w += fbm(w, 60, 2, 2)[:, None] * .0012; me.vertices.foreach_set('co', w.ravel()); me.update(); me.shade_smooth()
    return cols(o, mixc(np.tile(hexc(col), (len(l), 1)), hexc(wear), np.clip((e - .8) * 2.2 + fbm(w, 50, 3, 3) * .5, 0, .75)), m)
def at(a, z, off=.0): d = np.array([math.sin(a), -math.cos(a), 0]); cy = J('spine-3')[1]; h = Tb.ray_cast(Vector((0, cy, z)) + Vector(d) * .26, Vector(-d), .26); return np.array([0, cy, z]) + d * ((.26 - h[3] if h[0] else .15) + off), a
bits = [sash, belt, belt2]
p, a = at(.12, wz - .012, .014); bits += [box('Buckle', p, (.05, .008, .046), '#6a5a3c', .75, (0, 0, a), .2, '#c9a765')]
p, a = at(-1.05, wz - .075, .03); bits += [box('Pouch', p, (.10, .05, .105), '#a87448', .5, (0, .06, a), .16), box('PouchLid', p + np.array([math.sin(a), -math.cos(a), 0]) * .008 + [0, 0, .026], (.108, .056, .06), '#8f5f3b', .5, (.05, .06, a), .16)]
for i in range(7):   # 名札: 運んできた人の名
    p, a = at(.62 + i * .085, wz - .085 - .02 * (i % 3), .014 + .006 * (i % 2)); bits += [box(f'Tag{i}', p, (.024, .0055, .075 + .012 * ((i * 3) % 4)), ('#a4865c', '#8c7350', '#b89a6e')[i % 3], 1, (.06, .1 * math.sin(i * 2.1), a), .1, '#d7bd90'), box(f'TagCord{i}', p + [0, 0, .052], (.0035, .0035, .05), '#6d2f25', 0, (0, 0, a), .2)]
def lathe(name, prof, c0, col, m, wear, n=28, rot=None):
    vs = [np.array([r * math.sin(k / n * math.tau), -r * math.cos(k / n * math.tau), z]) for r, z in prof for k in range(n)]; vs = np.array(vs)
    if rot is not None: vs = vs @ np.array(__import__('mathutils').Euler(rot).to_matrix()).T
    vs = vs + c0; fs = [[i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k] for i in range(len(prof) - 1) for k in range(n)]; o = mesh(name, vs, fs); t = fbm(vs, 38, 4, 2); return cols(o, mixc(np.tile(hexc(col), (len(vs), 1)), hexc(wear), np.clip(t * 1.3 + .1, 0, .8)), m)
p, a = at(-.42, wz - .115, .036); bits += [lathe('Bell', [(0, .05), (.012, .05), (.02, .044), (.025, .03), (.027, 0), (.031, -.02), (.037, -.032), (.033, -.032), (.024, -.012)], p, '#4f5a48', .75, '#a9824a'), box('BellCord', p + [0, 0, .075], (.006, .006, .06), '#6d2f25', 0, (0, 0, 0), .2)]
# 肩から斜めにかけた縄
Tr = bvt(tun, sash, cp); rv, rf = [], []; n0 = 150
for i in range(n0):
    a = i / n0 * math.tau; d = np.array([math.sin(a), -math.cos(a), 0]); z = wz + .20 + .19 * math.sin(a + .15); o = np.array([0, J('spine-3')[1] + .0, z]); h = Tr.ray_cast(Vector(o + d * .30), Vector(-d), .3); r = (.30 - h[3] if h[0] else .16) + .006
    for s_ in range(3):
        for k in range(6): b, tw = k / 6 * math.tau, a * 34 + s_ * math.tau / 3; e = np.array([math.cos(tw), math.sin(tw)]) * .0055; rv.append(o + d * (r + e[0] + .0055 * math.cos(b)) + np.array([0, 0, e[1] + .0055 * math.sin(b)]))
for i in range(n0):
    for s_ in range(3):
        for k in range(6): q = lambda i, k: (i % n0) * 18 + s_ * 6 + k % 6; rf.append([q(i, k), q(i + 1, k), q(i + 1, k + 1), q(i, k + 1)])
rope = mesh('Rope', rv, rf); cols(rope, mixc(np.tile(hexc('#d2b680'), (len(rv), 1)), hexc('#8a6848'), np.clip(.4 - fbm(np.array(rv), 80, 2, 1) * .9, 0, .8)), 0)

# ---- 櫂 (原点は握り。Zが柄、+Zが水かき) ----
def oar():
    vs, fs, q = [], [], []; n = 16; Zs = np.concatenate([np.linspace(-.92, .42, 40), np.linspace(.45, 1.12, 44)])
    for z in Zs:
        b = sm(.42, .60, z); tip = np.clip((z - .98) / .14, 0, 1); wx = .0165 * (1 - b) + .078 * b * (1 - .55 * tip ** 2) + .012 * b * noise.noise(Vector((z * 9, 0, 3))); wy = .0165 * (1 - b) + .0085 * b
        for k in range(n):
            a = k / n * math.tau; cx, cy = math.copysign(abs(math.cos(a)) ** (1 - .45 * b), math.cos(a)), math.sin(a); x = wx * cx; y = wy * cy + .004 * b * math.exp(-(x / .012) ** 2) * np.sign(cy); nick = .012 * b * max(0, noise.noise(Vector((z * 26, np.sign(cx) * 4, 1))) - .25) * abs(cx); vs.append([x - np.sign(cx) * nick, y, z]); g = noise.noise(Vector((x * 90, y * 60, z * 5))) * .5 + .5; e = b * sm(.75, 1, abs(cx)); c_ = mixc(hexc('#9a6b42')[None], hexc('#cf9f64'), [g * .8])[0]; c_ = mixc(c_[None], hexc('#f0dcaa'), [min(1, e * .7 + tip * .5)])[0]; q.append([*c_, 1])
    m = len(Zs); fs = [[i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k] for i in range(m - 1) for k in range(n)] + [list(range(n))[::-1], [(m - 1) * n + k for k in range(n)]]; o = mesh('Oar', vs, fs); P['Oar'] = np.array(q); return o
oa = oar(); O = [oa]
for nme, z, r, h_, col, me_, we in (('OarCap', -.93, .021, .05, '#4d4a45', .75, '#9a8f7a'), ('OarBand', .40, .0215, .035, '#5b4a30', .75, '#b8935a'), ('OarBand2', .47, .0235, .02, '#5b4a30', .75, '#b8935a')): O.append(lathe(nme, [(0, -h_ / 2), (r * .9, -h_ / 2), (r, -h_ * .4), (r, h_ * .4), (r * .9, h_ / 2), (0, h_ / 2)], [0, 0, z], col, me_, we, 16))
for nme, z0, z1, col in (('OarGrip', -.17, .17, '#b84a38'), ('OarGrip2', -.66, -.50, '#dcc79a')):
    vs, fs = [], []; N = int((z1 - z0) / .017) * 14
    for i in range(N + 1):
        a = i / 14 * math.tau; z = z0 + (z1 - z0) * i / N
        for k, (dr, dz) in enumerate(((.0, -.010), (.0035, -.003), (.0045, .004), (.0015, .011))): r = .0175 + dr; vs.append([r * math.cos(a), r * math.sin(a), z + dz])
        if i: q = (i - 1) * 4; fs += [[q + k, q + k + 4, q + k + 5, q + k + 1] for k in range(3)]
    o = mesh(nme, vs, fs); cols(o, mixc(np.tile(hexc(col), (len(vs), 1)), hexc('#7a3a34'), np.clip(np.tile([.9, .1, 0, .3], N + 1) - fbm(np.array(vs), 50, 2, 2) * .5, 0, .9)), 0); O.append(o)
rag = mesh('OarRag', *(lambda n, m: ([[.018 + .11 * v * (.7 + .3 * math.sin(u * 5)), .012 * math.sin(v * 7 + u) + (u - .5) * .02, .44 + (u - .5) * .05 * (1 - .4 * v) - .17 * v ** 1.6 + .012 * math.sin(v * 9)] for v in np.linspace(0, 1, m) for u in np.linspace(0, 1, n)], [[j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i] for j in range(m - 1) for i in range(n - 1)]))(7, 16)); cols(rag, hexc('#c4553c'), 0); O.append(rag)

# ---- 布の色 ----
def cloth(o, base, dark, light, seed, hem=None, patches=(), weave=1):
    """染めむら、擦れ、塩の跡、継ぎ当て。格子布は列nで u,v を復元"""
    c = coords(o); n1, n2 = fbm(c, 7, 4, seed), fbm(c * [1, 1, .35], 48, 3, seed + 3); q = np.tile(hexc(base), (len(c), 1)); uv = uvs.get(o.name)
    if uv is not None:
        for (u0, v0, du, dv, col, tilt) in patches:
            x, y = (uv[:, 0] - u0) / du, (uv[:, 1] - v0) / dv; x, y = x + y * tilt, y - x * tilt; e = np.maximum(np.abs(x), np.abs(y)) + .06 * n2; q = mixc(q, hexc(col) * 1.0, sm(1.03, .97, e)); q = mixc(q, hexc('#6a4a48'), .75 * np.exp(-((e - .93) / .045) ** 2) * (np.sin((x + y) * 22) > -.1))
    q = mixc(q, hexc(dark), np.clip(.35 - n1 * 1.1, 0, .85)); q = mixc(q, hexc(light), np.clip(n2 * .7 - .05, 0, .5) * weave)
    if hem is not None: z = c[:, 2] + n1 * .10; q = mixc(q, hexc('#b8b2a2'), .62 * sm(hem + .16, hem - .02, z) * np.clip(.6 + n2 * 1.6, 0, 1)); q = mixc(q, hexc('#cfcabb'), .5 * np.exp(-((z - hem - .17) / .008) ** 2))
    return cols(o, q, 0)
uvs = {}
for o, n, m in ((sk, 110, 56), (cp, 150, 52), (tl, 18, 44)):
    u = np.array([[(i % n) / (n - 1), (i // n) / (m - 1)] for i in range(len(o.data.vertices))]); a = o.data.attributes.new('g', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', np.concatenate([u, u[:, :1] * 0], 1).ravel()); sub(o, 1); g = np.empty(len(o.data.vertices) * 3); o.data.attributes['g'].data.foreach_get('vector', g); uvs[o.name] = g.reshape(-1, 3)[:, :2]
cloth(tun, '#7fa3ab', '#53727f', '#b9cdc6', 1); cloth(tr, '#a5866a', '#7a5c50', '#cbb08e', 2); cloth(sk, '#6f96a3', '#476577', '#b3c9c4', 3, .36, ((.16, .62, .05, .10, '#6a5a45', .1), (.72, .45, .04, .13, '#5b3a30', -.12), (.5, .8, .06, .08, '#57636b', .05)))
cloth(cp, '#ecd8a8', '#c9a87c', '#fbf0cf', 4, None, ((.30, .62, .045, .17, '#5e6a6c', .1), (.70, .55, .05, .2, '#6d4a38', -.08), (.52, .78, .035, .12, '#a39a83', .06), (.12, .7, .035, .15, '#4c5558', -.1))); cloth(cw, '#c4553c', '#8a3340', '#e58f6a', 5); cloth(tl, '#c4553c', '#8a3340', '#e58f6a', 5)
allo = [skin, ey, hair, tun, tr, sk, cp, cw, tl, bt, rope, *W, *bits]; A = bv(*[o for o in allo if o is not hair]); Ao = bv(*O); dirs = np.random.normal(size=(20, 3)); dirs /= np.linalg.norm(dirs, axis=1)[:, None]
for o in allo + O:                       # 奥まった所を暗く
    c = coords(o); n = np.empty(len(c) * 3); o.data.vertices.foreach_get('normal', n); n = n.reshape(-1, 3); T = Ao if o in O else A; occ = np.zeros(len(c)); two = o in (sk, cp, tl, hair)
    if o is hair: P[o.name] = np.clip(P[o.name], 0, 1); continue
    for i in range(len(c)):
        nn = Vector(n[i]); p = Vector(c[i]) + nn * .004; k = 0
        for d in dirs:
            d = Vector(d); d = -d if d.dot(nn) < 0 else d; h = T.ray_cast(p, d, .16)
            if h[0]: k += 1 - h[3] / .16
        occ[i] = k / len(dirs)
    P[o.name][:, :3] *= (1 - .50 * np.clip(occ * 1.35, 0, 1) ** .9)[:, None]
for o in allo + O:
    q = np.clip(P[o.name], 0, 1); a = o.data.color_attributes.get('Col') or o.data.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', q.ravel()); o.data.materials.clear()
sc['parts'] = json.dumps([o.name for o in allo]); sc['oar'] = json.dumps([o.name for o in O]); print('三角形', sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in allo + O))
bpy.ops.wm.save_as_mainfile(filepath=OUT + '/hero.blend')
# ---- 確認 ----
def look(rough): m = mat('v', rough); return m
ms = {0: look(.95), .25: look(.5), .5: look(.55), .75: look(.4), 1: look(.6), .3: look(.12)}; ms[.75].node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = .7
for o in allo + O: o.data.materials.append(ms[min(ms, key=lambda k: abs(k - P[o.name][0, 3]))]); o.data.shade_smooth()
for o in O: o.location = (-.62, -.05, .95)
studio(560, 900, 24); S = [((0, 0, .95), 4.5, 20, 4, 78), ((0, 0, .95), 4.5, 200, 4, 78), ((0, 0, H - .14), 1.05, 24, 2, 85)]; w = [int(a) for a in sys.argv[1:] if a.isdigit()] or range(3)
for i in w: shoot(f'd{i}.png', *S[i])
