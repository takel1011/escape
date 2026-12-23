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
nmv = lambda v: np.array(v) / np.linalg.norm(v)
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
s = np.tile(hexc('#f2c9a6'), (len(c), 1)) * (1 + .03 * n1 + .015 * n2)[:, None]; ax = np.abs(c[:, 0]); f = head * (c[:, 1] < hd[1]); g = lambda p, r: np.exp(-(((ax - p[0]) / r[0]) ** 2 + ((c[:, 1] - p[1]) / r[1]) ** 2 + ((c[:, 2] - p[2]) / r[2]) ** 2))
nose = c[(ax < .01) & head][np.argmin(c[(ax < .01) & head][:, 1])]
s = mixc(s, hexc('#ee9a80'), .35 * g(nose, (.014, .03, .016)) * f + .42 * g(eye + [.018, -.02, -.035], (.022, .04, .018)) * f); s = mixc(s, hexc('#c98d7c'), .22 * g(eye + [0, -.01, -.004], (.021, .04, .0135)) * f); s = mixc(s, hexc('#dd8f80'), .6 * g(mou + [0, -.02, 0], (.022, .05, .0055)) * f)
jawm = f * (1 - sm(mou[2] + .010, mou[2] + .020, c[:, 2] - np.maximum(ax - .046, 0) * 2.2)) * (1 - g(nose + [0, .01, 0], (.013, .03, .012))) * sm(nk[2] + .015, nk[2] + .05, c[:, 2]) * (1 - .9 * g(mou + [0, -.02, 0], (.024, .05, .007))); jawm = jawm * 0
scar = np.exp(-((c[:, 0] + .040 + (c[:, 2] - eye[2] + .03) * .42) / .0016) ** 2) * sm(eye[2] - .062, eye[2] - .054, c[:, 2]) * (1 - sm(eye[2] - .014, eye[2] - .008, c[:, 2])) * f; pass
hz = lambda p: (p[..., 2] > eye[2] + .062 - .012 * np.minimum(np.abs(p[..., 0]) / .05, 1) ** 3 - np.clip(p[..., 1] - (eye[1] - .005), 0, .2) * 1.45)   # 生え際
s = mixc(s, hexc('#7d675c'), .9 * hz(c) * head); hand = ax > wr[0] - .05; s = mixc(s, hexc('#b98566'), 0 * hand * np.clip(.25 + .7 * n2, 0, .6)); cols(skin, s, .25)
ey, _ = part(V, UV, G, ['helper-l-eye', 'helper-r-eye'], 'Eye'); sub(ey, 2); c = coords(ey); e2 = np.where(c[:, :1] > 0, 1, -1) * [1, 0, 0] * eye[0] + [0, eye[1], eye[2]]; d = c - e2; d /= np.linalg.norm(d, axis=1)[:, None]; a = np.degrees(np.arccos(np.clip(d @ np.array([0, -.996, -.087]), -1, 1))); q = mixc(np.tile(hexc('#f6f2ea'), (len(c), 1)), hexc('#1b1713'), sm(33, 31, a)); q = mixc(q, hexc('#4f8f9c'), sm(30, 26, a) * .95); q = mixc(q, hexc('#050505'), sm(13, 11, a)); hl = np.degrees(np.arccos(np.clip(d @ nmv([-.24, -.93, .24]), -1, 1))); q = mixc(q, hexc('#ffffff'), sm(7, 5, hl)); cols(ey, q, .3)

# ---- 毛: 先細りの細い板を束ねる ----
hv, hf, hc = [], [], []
def strand(pts, w, col, flat=None):
    k0 = len(hv); L = len(pts); pts = np.array(pts); tg = np.gradient(pts, axis=0)
    for i, p in enumerate(pts):
        n = flat[i] if flat is not None else p - hd; b = np.cross(tg[i], n); b /= np.linalg.norm(b) + 1e-9; t = i / (L - 1); r = w * min(1, 1.5 - 1.5 * t) * min(1, .45 + t * 4) * .5; hv.extend([p - b * r, p + b * r]); hc.extend([col * (.6 + .5 * t)] * 2)
        if i: q = k0 + i * 2; hf.append([q - 2, q - 1, q + 1, q])
hcol = lambda: mixc(hexc('#a97c5c')[None], hexc('#f0cda0'), [np.clip(random.gauss(.35, .16), 0, .9)])[0] * random.uniform(.94, 1.06)
tie = np.array(near([0, .4, hd[2] + .015])[0]) + [0, .012, 0]; c = coords(skin); nor = np.empty(len(c) * 3); skin.data.vertices.foreach_get('normal', nor); nor = nor.reshape(-1, 3); roots = np.where(hz(c) & (c[:, 2] > nk[2] + .035) & (ax < .11))[0]
top = c[head][:, 2].max(); whorl = np.array(near([.018, hd[1] + .055, top + .1])[0])
def lock(pts, fl, w, th, col):
    """先の細い、ふっくらした毛束。断面は平たい菱形"""
    k0 = len(hv); L = len(pts); tg = np.gradient(pts, axis=0); M = 6
    for i, p in enumerate(pts):
        n = fl[i] - tg[i] * fl[i].dot(tg[i]) / (tg[i].dot(tg[i]) + 1e-12); n /= np.linalg.norm(n) + 1e-9; b = np.cross(tg[i], n); b /= np.linalg.norm(b) + 1e-9; t = i / (L - 1); r = min(1, .55 + t * 2.2) * (1 - max(0, (t - .45) / .55) ** 1.7) + .015
        for k in range(M): a = k / M * math.tau; x, y = math.cos(a), math.sin(a); hv.append(p + b * x * w * .5 * r + n * y * th * .5 * r); hc.append(col * (.74 + .20 * t + .12 * max(y, 0) + .16 * math.exp(-((t - .38) / .12) ** 2)))
        if i: q = k0 + (i - 1) * M; hf.extend([[q + k, q + (k + 1) % M, q + M + (k + 1) % M, q + M + k] for k in range(M)])
def flow(p0, n0, zt_, sd_, lift):
    """つむじから頭に沿って流し、狙った高さで毛先を揃える"""
    p = p0.copy(); pts = [p.copy()]; fl = [n0]; dr = None; st = .008; flk = random.uniform(-.12, .20) if p0[1] > hd[1] - .03 else random.uniform(0, .25); fr = p0[1] < hd[1] - .03
    for i in range(34):
        l, n, _, _ = near(p); l, n = np.array(l), np.array(n); a = p - whorl; a = a / (np.linalg.norm(a) + 1e-6); t = min(1, i / 16); g_ = np.array([((.58 if p0[0] > -.022 else -.48) if fr else .06) + .10 * math.sin(sd_ * 5), -.18 if fr else .04, -1.]); d_ = a * (.9 - .6 * t) + g_ * (.3 + .8 * t) + np.array([math.sin(sd_ * 9), math.cos(sd_ * 7), 0]) * .10
        d_ -= n * min(d_.dot(n), 0); d_ = nmv(d_) + n * flk * sm(9, 17, i); dr = d_ if dr is None else nmv(dr * .6 + d_ * .4); p = p + dr * st; l, n, _, _ = near(p); l, n = np.array(l), np.array(n); h_ = (p - l).dot(n); want = .004 + lift * math.sin(min(i / 18, 1) * math.pi * .62)
        if h_ < want: p = l + n * want
        pts.append(p.copy()); fl.append(n)
        if p[2] < zt_: break
    pts, fl = np.array(pts), np.array(fl); u = np.linspace(0, len(pts) - 1, 12); k = np.minimum(u.astype(int), len(pts) - 2); f = (u - k)[:, None]; return pts[k] * (1 - f) + pts[k + 1] * f, fl[k]
gi = [roots[0]]; pool = np.random.choice(roots, 5000)
for r in pool:
    if len(gi) < 330 and np.linalg.norm(c[gi] - c[r], axis=1).min() > .0095: gi.append(r)
for r in gi:
    p = c[r]; k_ = random.uniform(0, 1); front = p[1] < hd[1] - .02
    zt_ = eye[2] + (.022 + .016 * k_ if abs(p[0]) < .046 else -.034 + .03 * k_) if front else (nk[2] + .035 + .03 * k_)
    pts, fl = flow(p, nor[r], zt_, r * .37, random.uniform(.012, .030)); col = hcol(); L_ = np.linalg.norm(np.diff(pts, axis=0), axis=1).sum()
    if L_ < .02 or ((np.abs(pts[:, 0]) < .044) & (pts[:, 2] < eye[2] + .006) & (pts[:, 1] < hd[1] - .02)).any(): continue
    lock(pts, fl, random.uniform(.015, .029), .0085, col)
    for _ in range(2): o_ = np.random.normal(0, .0028, 3); t = np.linspace(0, 1, 12)[:, None]; strand(pts + fl * .0042 + o_ * (1 - .5 * t), random.uniform(.0014, .0026), col * random.uniform(1.0, 1.22), fl)
for i in range(16):   # うなじで小さく結んだ後ろ髪
    a = i / 16 * math.tau * 3; l = random.uniform(.07, .115); o0 = np.array([math.cos(a), 0, math.sin(a)]) * (.002 + .004 * (i % 3) / 2); P_ = np.array([tie + o0 * (1 + 1.6 * math.sin(t * 2.4)) + np.array([.012 * t * t, .040 * math.sin(t * 1.7), .010 * math.sin(t * 3) - l * t ** 1.3]) for t in np.linspace(0, 1, 9)]); lock(P_, np.tile([math.cos(a), .3, math.sin(a)], (9, 1)), .011, .006, hcol())
Te = bv(skin, ey); ns_ = len(skin.data.polygons); inkc = hexc('#4a322e')
for sd in (-1, 1):                     # まつ毛の線と、細い眉
    ed_ = []
    for x in np.linspace(-.019, .021, 15):
        X = sd * (eye[0] + x); z = eye[2] + .024; prev = None
        while z > eye[2] - .02:
            h = Te.ray_cast(Vector((X, eye[1] - .15, z)), Vector((0, 1, 0)))
            if h[0] and h[2] >= ns_: ed_.append(np.array(prev if prev is not None else h[0]) + [0, -.0009, .0002]); break
            prev = h[0]; z -= .0004
    if len(ed_) > 5: ed_ = np.array(ed_); ed_[1:-1] = (ed_[:-2] + ed_[1:-1] + ed_[2:]) / 3; ed_ = np.concatenate([ed_, [ed_[-1] + [sd * .003, .001, -.0008]]]); strand(ed_, .0040, inkc * 1.1, np.tile([0., -1., .15], (len(ed_), 1)))
    for q_ in range(3):
        br = []
        for t in np.linspace(0, 1, 9): X = sd * (eye[0] - .017 + .038 * t); Z = eye[2] + .0235 + .0022 * math.sin(t * 2.6) - .0062 * t + (q_ - 1) * .0012 * (1 - t); l0, n, _, _ = near([X, eye[1] - .05, Z]); br.append(np.array(l0) + np.array(n) * .0012)
        strand(br, .0026, hexc('#7a5444') * 1.1, np.tile([0., -1., 0.], (9, 1)))
hair = mesh('Hair', hv, hf); cols(hair, np.array(hc), 1)

# ---- 靴と巻き布 ----
bt, _ = part(V, UV, G, ['helper-tights'], 'Boots'); cut(bt, lambda c: c[:, 2] < an[2] + .13); sub(bt, 1); c = coords(bt); inflate(bt, .012 + .010 * sm(an[2] + .06, an[2] + .16, c[:, 2]) + .008 * sm(.05, .0, c[:, 2])); c = coords(bt)
m_ = bt.modifiers.new('sm', 'SMOOTH'); m_.factor = .6; m_.iterations = 6; apply_mods(bt); c = coords(bt); wrk = np.sin(c[:, 2] * 190 + fbm(c, 20, 2, 4) * 5) * .0016 * sm(.05, .09, c[:, 2]); inflate(bt, wrk + fbm(c, 40, 3, 2) * .0014); c = coords(bt); c[:, 2] = np.maximum(c[:, 2], -.012); bt.data.vertices.foreach_set('co', c.ravel())
n1 = fbm(c, 30, 4, 2); q = mixc(np.tile(hexc('#7d4a33'), (len(c), 1)), hexc('#a86b48'), np.clip(n1 * .5 + .1, 0, .4)); q = mixc(q, hexc('#a39a88'), 0 * c[:, 2]); q = mixc(q, hexc('#4a3230'), sm(.004, -.004, c[:, 2])); cols(bt, q, .5)
def wrap(name, A, B, target, turns, w, col, seed, r0=.16):
    """骨の線A→Bのまわりに帯を螺旋に巻く"""
    T = bv(target); ax_ = (B - A) / np.linalg.norm(B - A); L = np.linalg.norm(B - A); u = np.cross(ax_, [0, 1, 0]); u /= np.linalg.norm(u); v = np.cross(ax_, u); N = turns * 26; vs, fs, us = [], [], []
    for i in range(N + 1):
        a = i / 26 * math.tau; s0 = i / N * L * .93 + .02 * L
        for k in range(5):
            s_ = s0 + (k / 4 - .5) * w + .006 * noise.noise(Vector((i * .13, seed, 0))); o = A + ax_ * s_; d = u * math.cos(a) + v * math.sin(a); h = T.ray_cast(Vector(o + d * r0), Vector(-d), r0); r = r0 - h[3] if h[0] else .045; vs.append(o + d * (r + .003 + .0035 * (1 - abs(k / 2 - 1)) + .004 * (k / 4) + .0014 * noise.noise(Vector((i * .4, k * .7, seed)))))
        if i: q = (i - 1) * 5; fs += [[q + k, q + k + 5, q + k + 6, q + k + 1] for k in range(4)]
    o = mesh(name, vs, fs); c = np.array(vs); kk = np.tile(np.arange(5) / 4, N + 1); n = fbm(c, 35, 3, seed); qn = mixc(np.tile(hexc(col), (len(c), 1)), hexc('#8a6a5c'), np.clip((1 - np.abs(kk * 2 - 1)) * -.6 + .40, 0, .4)); return cols(o, qn, 0)
mr = np.array([-1, 1, 1]); W = []
for i, sd in enumerate((np.ones(3), mr)): W += [wrap(f'LegWrap{i}', kn * sd * .45 + an * sd * .55 + [0, 0, 0], an * sd + [0, 0, .105], tr, 6, .050, '#f1e8d4', 3 + i)]

# ---- 帯・縄・道具 ----
Tb = bvt(tun, tr, sk)
def loop(name, zf, w, t, col, m, n=96, amp=0, seg=6, sag=0, cy=None):
    cy = J('spine-3')[1] if cy is None else cy; vs, fs = [], []
    for i in range(n):
        a = i / n * math.tau; d = np.array([math.sin(a), -math.cos(a), 0]); z = zf(a); o = np.array([0, cy, z]); best = max((.26 - h[3] for h in (Tb.ray_cast(Vector(o + d * .26 + [0, 0, dz]), Vector(-d), .26) for dz in (-w * .4, 0, w * .4)) if h[0]), default=.14)
        for k in range(seg): b = k / seg * math.tau; vs.append(o + d * (best + t * .6 + t * math.cos(b) + amp * noise.noise(Vector((a * 3, k, 1)))) + np.array([0, 0, w * .5 * math.sin(b)]))
    for i in range(n):
        for k in range(seg): i2 = (i + 1) % n; fs.append([i * seg + k, i2 * seg + k, i2 * seg + (k + 1) % seg, i * seg + (k + 1) % seg])
    o = mesh(name, vs, fs); n_ = fbm(coords(o), 45, 3, 6); return cols(o, mixc(np.tile(hexc(col), (len(vs), 1)), hexc('#5a3530'), np.clip(.05 - n_ * .4, 0, .25)), m)
sash = loop('Sash', lambda a: wz + .020 + .006 * math.sin(a), .058, .007, '#33486e', 0, 120, .006, 8); belt = loop('Belt', lambda a: wz - .040 + .046 * math.cos(a + 1.1), .040, .007, '#9a5f38', .5); belt2 = loop('Belt2', lambda a: wz - .030 + .050 * math.cos(a - 1.6), .022, .005, '#7a4c33', .5)
Tb = bvt(tun, tr, sk, sash)
def box(name, c0, size, col, m, rot=(0, 0, 0), bev=.12, wear='#b79a6c'):
    b = bmesh.new(); bmesh.ops.create_cube(b, size=1); bmesh.ops.bevel(b, geom=b.edges[:], offset=bev, segments=2, affect='EDGES'); bmesh.ops.subdivide_edges(b, edges=b.edges[:], cuts=1, use_grid_fill=True); me = bpy.data.meshes.new(name); b.to_mesh(me); b.free(); o = ob.new(name, me); sc.collection.objects.link(o); l = coords(o); e = np.sort(np.abs(l), 1)[:, 1:].sum(1); R_ = np.array(__import__('mathutils').Euler(rot).to_matrix()); w = (l * size) @ R_.T + c0; w += fbm(w, 60, 2, 2)[:, None] * .0012; me.vertices.foreach_set('co', w.ravel()); me.update(); me.shade_smooth()
    return cols(o, mixc(np.tile(hexc(col), (len(l), 1)), hexc(wear), np.clip((e - .8) * 1.4, 0, .45)), m)
def at(a, z, off=.0): d = np.array([math.sin(a), -math.cos(a), 0]); cy = J('spine-3')[1]; h = Tb.ray_cast(Vector((0, cy, z)) + Vector(d) * .26, Vector(-d), .26); return np.array([0, cy, z]) + d * ((.26 - h[3] if h[0] else .15) + off), a
bits = [sash, belt, belt2]
p, a = at(.12, wz - .040 + .046 * math.cos(1.22), .015); bits += [box('Buckle', p, (.05, .008, .046), '#c79a4e', .75, (0, 0, a), .2, '#f0d28a')]
p, a = at(-1.05, wz - .095, .03); bits += [box('Pouch', p, (.10, .05, .105), '#a87448', .5, (0, .06, a), .16), box('PouchLid', p + np.array([math.sin(a), -math.cos(a), 0]) * .008 + [0, 0, .026], (.108, .056, .06), '#8f5f3b', .5, (.05, .06, a), .16)]
for i in range(4):   # 名札: 運んできた人の名
    p, a = at(.62 + i * .085, wz - .100 - .02 * (i % 3), .014 + .006 * (i % 2)); bits += [box(f'Tag{i}', p, (.024, .0055, .075 + .012 * ((i * 3) % 4)), ('#a4865c', '#8c7350', '#b89a6e')[i % 3], 1, (.06, .1 * math.sin(i * 2.1), a), .1, '#d7bd90'), box(f'TagCord{i}', p + [0, 0, .052], (.0035, .0035, .05), '#6d2f25', 0, (0, 0, a), .2)]
def lathe(name, prof, c0, col, m, wear, n=28, rot=None):
    vs = [np.array([r * math.sin(k / n * math.tau), -r * math.cos(k / n * math.tau), z]) for r, z in prof for k in range(n)]; vs = np.array(vs)
    if rot is not None: vs = vs @ np.array(__import__('mathutils').Euler(rot).to_matrix()).T
    vs = vs + c0; fs = [[i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k] for i in range(len(prof) - 1) for k in range(n)]; o = mesh(name, vs, fs); t = fbm(vs, 38, 4, 2); return cols(o, mixc(np.tile(hexc(col), (len(vs), 1)), hexc(wear), np.clip(t * 1.3 + .1, 0, .8)), m)
p, a = at(-.42, wz - .115, .036); bits += [lathe('Bell', [(0, .05), (.012, .05), (.02, .044), (.025, .03), (.027, 0), (.031, -.02), (.037, -.032), (.033, -.032), (.024, -.012)], p, '#c0924a', .75, '#edcf88'), box('BellCord', p + [0, 0, .075], (.006, .006, .06), '#6d2f25', 0, (0, 0, 0), .2)]
# 肩から斜めにかけた縄
Tr = bvt(tun, sash, cp); rv, rf = [], []; n0 = 150
for i in range(n0):
    a = i / n0 * math.tau; d = np.array([math.sin(a), -math.cos(a), 0]); z = wz + .20 + .19 * math.sin(a + .15); o = np.array([0, J('spine-3')[1] + .0, z]); h = Tr.ray_cast(Vector(o + d * .30), Vector(-d), .3); r = (.30 - h[3] if h[0] else .16) + .006
    for s_ in range(3):
        for k in range(6): b, tw = k / 6 * math.tau, a * 34 + s_ * math.tau / 3; e = np.array([math.cos(tw), math.sin(tw)]) * .0055; rv.append(o + d * (r + e[0] + .0055 * math.cos(b)) + np.array([0, 0, e[1] + .0055 * math.sin(b)]))
for i in range(n0):
    for s_ in range(3):
        for k in range(6): q = lambda i, k: (i % n0) * 18 + s_ * 6 + k % 6; rf.append([q(i, k), q(i + 1, k), q(i + 1, k + 1), q(i, k + 1)])
rope = mesh('Rope', rv, rf); cols(rope, mixc(np.tile(hexc('#8a5636'), (len(rv), 1)), hexc('#5f3a28'), np.clip(.4 - fbm(np.array(rv), 80, 2, 1) * .9, 0, .8)), 0)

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
def cloth(o, base, dark, light, seed, trim=None):
    """清潔な布。ごく淡い染めむらだけを残し、縁に別布を縫い付ける"""
    c = coords(o); n1, n2 = fbm(c, 6, 3, seed), fbm(c * [1, 1, .35], 40, 2, seed + 3); q = np.tile(hexc(base), (len(c), 1)); q = mixc(q, hexc(dark), np.clip(.12 - n1 * .5, 0, .4)); q = mixc(q, hexc(light), np.clip(n2 * .25, 0, .15))
    if trim is not None: q = mixc(q, hexc(trim[0]), np.clip(trim[1], 0, 1))
    return cols(o, q, 0)
uvs = {}
for o, n, m in ((sk, 110, 56), (cp, 150, 52), (tl, 18, 44)):
    u = np.array([[(i % n) / (n - 1), (i // n) / (m - 1)] for i in range(len(o.data.vertices))]); a = o.data.attributes.new('g', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', np.concatenate([u, u[:, :1] * 0], 1).ravel()); sub(o, 1); g = np.empty(len(o.data.vertices) * 3); o.data.attributes['g'].data.foreach_get('vector', g); uvs[o.name] = g.reshape(-1, 3)[:, :2]
band = lambda x, a, b, e=.006: sm(a - e, a + e, x) * (1 - sm(b - e, b + e, x))
c = coords(tun); t = ((np.stack([np.abs(c[:, 0]), c[:, 1], c[:, 2]], 1) - el) @ (wr - el)) / np.dot(wr - el, wr - el); cuff = (np.abs(c[:, 0]) > sh[0] + .05) * np.maximum(band(t, .80, 2, .02), band(t, .70, .74, .012)); plk = band(np.abs(c[:, 0]), -1, .013, .002) * (c[:, 1] < J('spine-3')[1])
IND, IVO = '#3f6394', '#f7edd8'
cloth(tun, IND, '#2f4a78', '#5f86b4', 1, (IVO, np.maximum(cuff, plk))); cloth(tr, '#6b6480', '#544e6a', '#8a839e', 2)
u, v = uvs['Skirt'].T; cloth(sk, IND, '#2f4a78', '#5f86b4', 3, (IVO, np.max([band(v, .925, 2), band(v, .875, .890, .004), 1 - sm(.022, .028, u), sm(.972, .978, u)], 0)))
u, v = uvs['Cape'].T; cloth(cp, IVO, '#e6d3b2', '#fffaf0', 4, ('#4a72a6', np.maximum(band(v, .87, .955), 0)))
cloth(cw, '#d9503c', '#b23a3c', '#f08a68', 5); u, v = uvs['ScarfTail'].T; cloth(tl, '#d9503c', '#b23a3c', '#f08a68', 5, (IVO, np.maximum(band(v, .84, .89, .008), band(v, .925, .95, .008))))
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
    P[o.name][:, :3] *= (1 - (.20 if o is skin else .50) * np.clip(occ * 1.35, 0, 1) ** .9)[:, None]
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
