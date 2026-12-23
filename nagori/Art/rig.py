"""hero.blend に骨を入れ、実際の人の動きを移して Hero.fbx / Oar.fbx を書き出す"""
from common import *
from human import body, FACE
import mocap, sys
from mathutils.kdtree import KDTree
bpy.ops.wm.open_mainfile(filepath=OUT + '/hero.blend'); sc = bpy.context.scene; sc.render.fps = 30; ob = bpy.data.objects
K = {k: np.array(v) if isinstance(v, list) else v for k, v in json.loads(sc['J']).items()}; wz = K['wz']; parts, oars = json.loads(sc['parts']), json.loads(sc['oar'])
V, UV, G = body(face=FACE); J = lambda n: V[sorted({i for f in G['joint-' + n] for i, _ in f})].mean(0)
nm = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
def between(a, b):
    a, b = nm(np.asarray(a, float)), nm(np.asarray(b, float)); return np.array(Vector(a).rotation_difference(Vector(b)).to_matrix())
def axang(ax, t): return np.array(Matrix.Rotation(t, 3, Vector(ax)))

# ---- 骨 ----
B = []; add = lambda n, p, h, t: B.append((n, p, np.array(h, float), np.array(t, float)))
sp = sorted((J(f'spine-{i}') for i in range(1, 5)), key=lambda p: p[2]); pel, nk, hd = J('pelvis'), J('neck'), J('head'); top = J('head-2')
add('Hips', None, pel, sp[1]); add('Spine', 'Hips', sp[1], sp[2]); add('Chest', 'Spine', sp[2], sp[3]); add('UpperChest', 'Chest', sp[3], nk); add('Neck', 'UpperChest', nk, hd); add('Head', 'Neck', hd, top)
for s, m in (('L', 'l'), ('R', 'r')):
    j = lambda n: J(f'{m}-{n}'); add('Shoulder.' + s, 'UpperChest', j('clavicle'), j('shoulder')); add('UpperArm.' + s, 'Shoulder.' + s, j('shoulder'), j('elbow')); add('LowerArm.' + s, 'UpperArm.' + s, j('elbow'), j('hand')); add('Hand.' + s, 'LowerArm.' + s, j('hand'), j('finger-3-1'))
    for f, fn in enumerate(('Thumb', 'Index', 'Middle', 'Ring', 'Little'), 1):
        for q in range(1, 4): add(f'{fn}{q}.{s}', f'{fn}{q - 1}.{s}' if q > 1 else 'Hand.' + s, j(f'finger-{f}-{q}'), j(f'finger-{f}-{q + 1}'))
    add('UpperLeg.' + s, 'Hips', j('upper-leg'), j('knee')); add('LowerLeg.' + s, 'UpperLeg.' + s, j('knee'), j('ankle')); add('Foot.' + s, 'LowerLeg.' + s, j('ankle'), j('foot-1')); add('Toe.' + s, 'Foot.' + s, j('foot-1'), j('foot-1') + [0, -.07, 0])
def gatt(o): a = np.empty(len(o.data.vertices) * 3); o.data.attributes['g'].data.foreach_get('vector', a); return a.reshape(-1, 3)[:, :2]
NC, NS = 11, 5; sk = ob['Skirt']; cs, gs = coords(sk), gatt(sk); chains = []
def chain(name, parent, pts):
    for i in range(len(pts) - 1): add(f'{name}_{i}', parent if i == 0 else f'{name}_{i - 1}', pts[i], pts[i + 1])
    chains.append((name, parent, len(pts)))
for i in range(NC): u = i / (NC - 1); pts = [cs[np.argsort(np.abs(gs[:, 0] - u) * 3 + np.abs(gs[:, 1] - v))[:12]].mean(0) for v in np.linspace(.01, .97, NS + 1)]; chain(f'Skirt{i:02d}', 'Hips', pts)
tl = ob['ScarfTail']; ct, gt_ = coords(tl), gatt(tl); chain('Scarf', 'UpperChest', [ct[np.argsort(np.abs(gt_[:, 1] - v))[:30]].mean(0) for v in (.0, .25, .5, .75, .98)])
hr = coords(ob['Hair']); tie = hr[np.argsort(-hr[:, 1])[:1]][0]; tz = hr[(hr[:, 1] > hd[1] + .07) & (hr[:, 2] < hd[2] + .06)]; zt = hd[2] + .05
tp = [np.array([0, tz[np.abs(tz[:, 2] - z) < .02][:, 1].mean() if (np.abs(tz[:, 2] - z) < .02).any() else tie[1], z]) for z in np.linspace(zt, tz[:, 2].min() + .02, 4)]; chain('HairTail', 'Head', tp)
cp = ob['Cape']; cc, gc = coords(cp), gatt(cp)
for i, u in enumerate((.30, .40, .5, .60, .70)): chain(f'Cape{i}', 'UpperChest', [cc[np.argsort(np.abs(gc[:, 0] - u) * 3 + np.abs(gc[:, 1] - v))[:12]].mean(0) for v in (.42, .62, .82, .99)])
names = [b[0] for b in B]; I = {n: i for i, n in enumerate(names)}; par = [I[b[1]] if b[1] else -1 for b in B]; head = np.array([b[2] for b in B]); tail = np.array([b[3] for b in B])
arm = ob.new('Hero', bpy.data.armatures.new('Hero')); sc.collection.objects.link(arm); activate(arm); bpy.ops.object.mode_set(mode='EDIT')
for n, p, h, t in B: e = arm.data.edit_bones.new(n); e.head, e.tail = h, t; e.parent = arm.data.edit_bones[p] if p else None
bpy.ops.object.mode_set(mode='OBJECT'); Rr = np.array([np.array(arm.data.bones[n].matrix_local.to_3x3()) for n in names])

# ---- 重み ----
W0 = json.load(open(MH + '/rigs/default_weights.mhw'))['weights']; skel = json.load(open(MH + '/rigs/default.mhskel'))['bones']
def keep(n):
    s = n[-2:] if n[-2:] in ('.L', '.R') else ''; k = n[:-2] if s else n
    for a, b in (('root', 'Hips'), ('pelvis', 'Hips'), ('spine05', 'Hips'), ('spine04', 'Spine'), ('spine03', 'Chest'), ('spine02', 'UpperChest'), ('spine01', 'UpperChest'), ('neck', 'Neck'), ('head', 'Head')):
        if k.startswith(a): return b
    for a, b in (('clavicle', 'Shoulder'), ('shoulder01', 'Shoulder'), ('upperarm', 'UpperArm'), ('lowerarm', 'LowerArm'), ('wrist', 'Hand'), ('metacarpal', 'Hand'), ('upperleg', 'UpperLeg'), ('lowerleg', 'LowerLeg'), ('foot', 'Foot'), ('toe', 'Toe')):
        if k.startswith(a): return b + s
    if k.startswith('finger'): return ('Thumb', 'Index', 'Middle', 'Ring', 'Little')[int(k[6]) - 1] + k[8] + s
    return keep(skel[n]['parent']) if skel[n]['parent'] else 'Hips'
Wb = np.zeros((len(V), len(B)))
for n, l in W0.items():
    k = I[keep(n)]
    for i, w in l: Wb[int(i), k] += w
okv = np.where(Wb.sum(1) > .5)[0]; use = {i for g, F in G.items() if g in ('body', 'helper-tights') for f in F for i, _ in f}; okv = np.array([i for i in okv if i in use]); Wb[okv] /= Wb[okv].sum(1, keepdims=True); kd = KDTree(len(okv)); [kd.insert(V[i], k) for k, i in enumerate(okv)]; kd.balance()
def near_w(c, k=5):
    W = np.zeros((len(c), len(B)))
    for i, p in enumerate(c):
        for _, j, d in kd.find_n(p, k): W[i] += Wb[okv[j]] / (d + .004)
    return W / W.sum(1, keepdims=True)
def soften(o, W, n):
    e = np.array([x.vertices[:] for x in o.data.edges]); dg = np.bincount(e.ravel(), minlength=len(W))[:, None] + 1e-9
    for _ in range(n): S = np.zeros_like(W); np.add.at(S, e[:, 0], W[e[:, 1]]); np.add.at(S, e[:, 1], W[e[:, 0]]); W = .5 * W + .5 * S / dg
    return W
def along(W, name, n, v):
    """v:0..1 を鎖の骨へなめらかに割り当てる"""
    t = np.clip(v, 0, 1) * n; k = np.minimum(t.astype(int), n - 1); f = t - k
    for i in range(len(v)):
        a = max(0, .5 - f[i]) if k[i] > 0 else 0; b = max(0, f[i] - .5) if k[i] < n - 1 else 0; W[i, I[f'{name}_{k[i]}']] += 1 - a - b
        if a: W[i, I[f'{name}_{k[i] - 1}']] += a
        if b: W[i, I[f'{name}_{k[i] + 1}']] += b
one = lambda n, b: np.eye(len(B))[[I[b]] * n]
for nme in parts:
    o = ob[nme]; c = coords(o); n = len(c)
    if nme == 'Skirt':
        W = np.zeros((n, len(B))); t = gs[:, 0] * (NC - 1); k = np.minimum(t.astype(int), NC - 2); f = t - k
        for i in range(NC): w = np.where(k == i, 1 - f, 0) + np.where(k + 1 == i, f, 0); Q = np.zeros_like(W); along(Q, f'Skirt{i:02d}', NS, gs[:, 1]); W += Q * w[:, None]
        h = (1 - sm(.0, .07, gs[:, 1]))[:, None]; W = W * (1 - h) + one(n, 'Hips') * h
    elif nme == 'ScarfTail': W = np.zeros((n, len(B))); along(W, 'Scarf', 4, gt_[:, 1])
    elif nme == 'Cape':
        A = near_w(c); 
        for b in names:
            if b.startswith(('LowerArm', 'Hand', 'Thumb', 'Index', 'Middle', 'Ring', 'Little')): A[:, I['UpperArm' + b[-2:]]] += A[:, I[b]]; A[:, I[b]] = 0
        A = soften(o, A, 60); Q = np.zeros_like(A); t = np.clip((gc[:, 0] - .30) / .1, 0, 4); k = np.minimum(t.astype(int), 3); f = t - k
        for i in range(5): w = np.where(k == i, 1 - f, 0) + np.where(k + 1 == i, f, 0); q = np.zeros_like(A); along(q, f'Cape{i}', 3, (gc[:, 1] - .42) / .57); Q += q * w[:, None]
        m = (sm(.40, .62, gc[:, 1]) * sm(.22, .32, gc[:, 0]) * (1 - sm(.68, .78, gc[:, 0])))[:, None]; W = A * (1 - m) + Q * m
    elif nme == 'Hair':
        W = one(n, 'Head'); L = 9; t = (c[:, 1] > hd[1] + .05) & (c[:, 2] < zt) & (np.abs(c[:, 0]) < .06); v = (zt - c[:, 2]) / (zt - tp[-1][2]); m = (sm(0, .15, v) * t)[:, None]; Q = np.zeros_like(W); along(Q, 'HairTail', 3, v); W = W * (1 - m) + Q * m
    elif nme in ('Eye', 'Face'): W = one(n, 'Head')
    elif nme.startswith(('Belt', 'Buckle', 'Pouch', 'Tag', 'Bell', 'Sash')): W = one(n, 'Hips')
    elif nme == 'Rope': W = near_w(c, 24); W[:, [I[b] for b in names if 'Arm' in b or 'Shoulder' in b]] *= .15; W /= W.sum(1, keepdims=True); W = soften(o, W, 20)
    elif nme == 'Skin': W = near_w(c, 4)
    elif nme.startswith('LegWrap'): W = one(n, 'LowerLeg.' + 'LR'[int(nme[-1])])
    elif nme.startswith('ArmWrap'): W = one(n, 'LowerArm.' + 'LR'[int(nme[-1])])
    else: W = soften(o, near_w(c, 8), 12 if nme in ('Coat', 'Trousers', 'Cowl') else 2)
    tp4 = np.argsort(-W, 1)[:, 4:]; np.put_along_axis(W, tp4, 0, 1); W /= W.sum(1, keepdims=True); o.vertex_groups.clear(); gsr = {}
    for b in np.where(W.max(0) > .004)[0]:
        g = o.vertex_groups.new(name=names[b])
        for i in np.where(W[:, b] > .004)[0]: g.add([int(i)], float(W[i, b]), 'REPLACE')

# ---- 動きの移し替え ----
SRCN = {'Hips': 'Hips', 'Spine': 'LowerBack', 'Chest': 'Spine', 'UpperChest': 'Spine1', 'Neck': 'Neck1', 'Head': 'Head'}
for s, l in (('L', 'Left'), ('R', 'Right')): SRCN.update({'Shoulder.' + s: l + 'Shoulder', 'UpperArm.' + s: l + 'Arm', 'LowerArm.' + s: l + 'ForeArm', 'Hand.' + s: l + 'Hand', 'UpperLeg.' + s: l + 'UpLeg', 'LowerLeg.' + s: l + 'Leg', 'Foot.' + s: l + 'Foot', 'Toe.' + s: l + 'ToeBase'})
def retarget(name, t0, t1, yaw=None):
    """-> 骨ごとの世界回転の変化 D (F,B,3,3) (静止姿勢から)、腰の位置"""
    N, P, R, X, fps = mocap.load(name); a = 1 + int(t0 * fps); b = min(len(X), 1 + int(t1 * fps)) if t1 else len(X); X0, R0 = X[0], R[0]; R, X = R[a:b], X[a:b]; q = lambda n: N.index(n)
    if yaw == 'travel': d = X[-1, 0] - X[0, 0]
    else: f = R[:, 0] @ np.linalg.inv(R0[0]) @ np.array([0, -1, 0]); d = f[:max(3, len(f) // 8)].mean(0)
    Y = axang((0, 0, 1), math.atan2(-1, 0) - math.atan2(d[1], d[0])); leg = lambda x: np.linalg.norm(x[q('LeftUpLeg')] - x[q('LeftLeg')]) + np.linalg.norm(x[q('LeftLeg')] - x[q('LeftFoot')]); k = (np.linalg.norm(head[I['UpperLeg.L']] - head[I['LowerLeg.L']]) + np.linalg.norm(head[I['LowerLeg.L']] - head[I['Foot.L']])) / leg(X0); D = np.tile(np.eye(3), (len(X), len(B), 1, 1))
    for n, s in SRCN.items():
        j = q(s); A = np.eye(3)
        if n[:-2] in ('UpperArm', 'LowerArm', 'UpperLeg', 'LowerLeg'): ch = {'Arm': 'ForeArm', 'ForeArm': 'Hand', 'UpLeg': 'Leg', 'Leg': 'Foot'}; c = [v for u, v in ch.items() if s in ('Left' + u, 'Right' + u)][0]; A = between(tail[I[n]] - head[I[n]], X0[q(s[:4 if s[0] == 'L' else 5] + c)] - X0[j])
        elif n[:-2] in ('Hand',): A = between(tail[I[n]] - head[I[n]], [1 if n[-1] == 'L' else -1, 0, 0])
        D[:, I[n]] = Y @ R[:, j] @ np.linalg.inv(R0[j]) @ A
    H = (X[:, 0] - X[0, 0] * [1, 1, 0]) @ Y.T * k; return D, H, fps
SRCSET = set(SRCN)
def fk(D, H):
    """変化Dと腰位置から、骨の根元の世界位置。SRCNにない骨は親に従う"""
    F = len(D); X = np.zeros((F, len(B), 3)); D = D.copy()
    for i, n in enumerate(names):
        p = par[i]
        if p < 0: X[:, i] = H
        else:
            X[:, i] = X[:, p] + (D[:, p] @ (head[i] - head[p])[None, :, None])[..., 0]
            if n not in SRCSET and n not in FREE: D[:, i] = D[:, p] @ CURL.get(n, np.eye(3))
    return D, X
CURL, FREE = {}, set()
def curl(s, a, th=.35):
    pn = np.cross(head[I['Index1.' + s]] - head[I['Hand.' + s]], head[I['Little1.' + s]] - head[I['Hand.' + s]]); pn = nm(pn) * (1 if s == 'L' else -1)
    for f in ('Index', 'Middle', 'Ring', 'Little', 'Thumb'):
        for q in range(1, 4): i = I[f'{f}{q}.{s}']; d = nm(tail[i] - head[i]); ax = nm(np.cross(d, -pn)); w = a * (1, 1.15, .8)[q - 1] if f != 'Thumb' else th * a; CURL[names[i]] = axang(ax, w)
def ik(D, X, a, b, c, tgt, pull=1.):
    """2本の骨を曲げて c を tgt へ"""
    A, Bb, Cc = I[a], I[b], I[c]; l1, l2 = np.linalg.norm(head[Bb] - head[A]), np.linalg.norm(head[Cc] - head[Bb])
    for f in range(len(D)):
        pa, pb, pc = X[f, A], X[f, Bb], X[f, Cc]; t = pc + (tgt[f] - pc) * pull; d = t - pa; L = np.clip(np.linalg.norm(d), .05, (l1 + l2) * .999); u = d / np.linalg.norm(d); pole = pb - pa - u * np.dot(pb - pa, u); pole /= np.linalg.norm(pole) + 1e-9; x = (l1 * l1 - l2 * l2 + L * L) / (2 * L); nb = pa + u * x + pole * math.sqrt(max(l1 * l1 - x * x, 0)); nc = pa + u * L
        r1 = between(pb - pa, nb - pa); D[f, A] = r1 @ D[f, A]; r2 = between(r1 @ (pc - pb), nc - nb); D[f, Bb] = r2 @ r1 @ D[f, Bb]
def smooth(x, n): k = np.hanning(n + 2)[1:-1]; k /= k.sum(); p = np.pad(x, [(n // 2, n // 2)] + [(0, 0)] * (x.ndim - 1), 'edge'); return np.stack([np.tensordot(k, p[i:i + n], 1) for i in range(len(x))])
def ortho(R): u, _, v = np.linalg.svd(R); return u @ v
def loop(D, H, lo, hi, bl=5):
    """最も似た2コマを探し、つなぎ目を混ぜて繰り返しにする。戻り値に進む速さ"""
    w = [I[n] for n in SRCN]; best = (1e9,)
    for a in range(bl, len(D) - lo):
        for p in range(lo, min(hi, len(D) - a - 1)):
            e = sum(((D[a + k][w] - D[a + p + k][w]) ** 2).sum() for k in (-1, 0, 1) if a + p + k < len(D)) + 40 * (H[a, 2] - H[a + p, 2]) ** 2
            if e < best[0]: best = (e, a, p)
    e, a, p = best; Q, Hh = D[a:a + p].copy(), H[a:a + p].copy(); v = (H[a + p] - H[a]) / p; v[2] = 0
    for k in range(bl): t = .5 * (1 - (k + 1) / (bl + 1)); t = (1 - (k + .5) / bl) ** 2 * 1.0; i = p - 1 - k; j = a - 1 - k; Q[i] = ortho(Q[i] * (1 - t) + D[j] * t); Hh[i] = Hh[i] * (1 - t) + (H[j] + v * p) * t
    Hh -= v * np.arange(p)[:, None]; Hh[:, 2] -= (H[a + p, 2] - H[a, 2]) * np.arange(p) / p; Hh[:, :2] -= Hh[:, :2].mean(0); return Q, Hh, -v[1], e
def resample(D, H, fps, dur=None, cyc=False):
    F = len(D); n = max(2, round((dur or F / fps) * 30)); t = np.arange(n) * F / n if cyc else np.linspace(0, F - 1, n); a = np.floor(t).astype(int); f = t - a; b = (a + 1) % F if cyc else np.minimum(a + 1, F - 1); return ortho(D[a] * (1 - f)[:, None, None, None] + D[b] * f[:, None, None, None]), H[a] * (1 - f)[:, None] + H[b] * f[:, None]
SOLE = min(coords(ob['Boots'])[:, 2]); foot = coords(ob['Boots']); fs_ = {s: foot[(foot[:, 0] > 0) == (s == 'L')][::23] for s in 'LR'}
def ground(D, H, each=False):
    """靴底の一番低い所が地面に触れるように腰の高さを合わせる"""
    D2, X = fk(D, H); lo = np.full(len(D), 9.)
    for s in 'LR':
        for b in ('Foot.' + s, 'Toe.' + s): i = I[b]; pt = fs_[s]; pt = pt[(pt[:, 1] < head[I['Toe.' + s]][1]) == (b[0] == 'T')]; z = X[:, i, 2][:, None] + ((pt - head[i]) @ D2[:, i].transpose(0, 2, 1))[..., 2]; lo = np.minimum(lo, z.min(1))
    H = H.copy(); H[:, 2] -= smooth(lo, 5) if each else np.percentile(lo, 12); return H

# ---- 揺れもの (Unity側 ClothChains.cs と同じ計算) ----
CAPS = [('UpperLeg.L', .080, .080), ('LowerLeg.L', .078, .056), ('UpperLeg.R', .080, .080), ('LowerLeg.R', .078, .056)]
def sim(D, X, cyc, vel):
    F = len(D); D = D.copy(); X = X.copy(); dt = 1 / 30 / 4; st = []
    for n, p, k in chains: ix = [I[f'{n}_{j}'] for j in range(k - 1)]; rest = np.vstack([head[ix], tail[ix[-1:]]]); st.append([n, I[p], ix, rest, None, None])
    skirt = [s for s in st if s[0].startswith('Skirt')]; order = list(range(F)) * (4 if cyc else 1); order = [0] * 40 + order; pf = 0; rec = {}
    for it, f in enumerate(order):
        for sub in range(4):
            a = (sub + 1) / 4; di = lambda i: D[pf, i] * (1 - a) + D[f, i] * a; xi = lambda i: X[pf, i] * (1 - a) + X[f, i] * a; tm = (it + a) / 30
            for s in st:
                n, p, ix, rest, q, o = s; goal = xi(p) + (rest - head[p]) @ di(p).T
                if q is None: s[4] = q = goal.copy(); s[5] = o = goal.copy()
                kind = n[:5]; gs_ = {'Skirt': .010, 'Cape0': .03}.get(kind, .03 if n.startswith('Cape') else .004); v = (q - o) * .965; o[:] = q; wv = np.array([.25 * math.sin(tm * 1.3) + .1, vel * .8 + .35 + .3 * math.sin(tm * 2.1 + ix[0]), .05]); q += v + (np.array([0, 0, -9.8]) + (wv * 2.2 - (q - o) / dt * .25)) * dt * dt; q += (goal - q) * gs_
            for _ in range(5):
                for s in st:
                    n, p, ix, rest, q, o = s; q[0] = xi(p) + (rest[0] - head[p]) @ di(p).T; ln = np.linalg.norm(np.diff(rest, axis=0), axis=1)
                    if n.startswith('Skirt'):
                        for b, r0, r1 in CAPS:
                            i = I[b]; pa = xi(i); pb = pa + di(i) @ (tail[i] - head[i]); ab = pb - pa; t = np.clip((q - pa) @ ab / (ab @ ab), 0, 1); c = pa + t[:, None] * ab; dl = q - c; L = np.linalg.norm(dl, axis=1); r = r0 + (r1 - r0) * t + .012; hit = L < r; hit[0] = False; q[hit] += dl[hit] / L[hit][:, None] * (r - L)[hit][:, None]
                    for k in range(len(ln)):
                        d = q[k + 1] - q[k]; L = np.linalg.norm(d); e = d * (L - ln[k]) / L
                        if k == 0: q[1] -= e
                        else: q[k] += e * .5; q[k + 1] -= e * .5
                for a_, b_ in zip(skirt, skirt[1:]):
                    d = b_[4] - a_[4]; L = np.linalg.norm(d, axis=1); r = np.linalg.norm(b_[3] - a_[3], axis=1); e = (np.maximum(L - r * 1.06, 0) + np.minimum(L - r * .55, 0)) / (L + 1e-9) * .4; a_[4][1:] += d[1:] * e[1:, None]; b_[4][1:] -= d[1:] * e[1:, None]
        pf = f; rec[f] = [(s[2], s[3], s[1], s[4].copy()) for s in st]
        if not cyc and it >= 40 or it >= len(order) - F:
            for ix, rest, p, q in rec[f]:
                pr = D[f, p]
                for k, i in enumerate(ix): d0 = pr @ (rest[k + 1] - rest[k]); D[f, i] = between(d0, q[k + 1] - q[k]) @ pr; X[f, i] = q[k]
    return D
def key(name, D, H):
    act = bpy.data.actions.new(name); arm.animation_data_create(); arm.animation_data.action = act; F = len(D); WR = D @ Rr
    for i, n in enumerate(names):
        pb = arm.pose.bones[n]; pb.rotation_mode = 'QUATERNION'; p = par[i]; lr = Rr[i] if p < 0 else Rr[p].T @ Rr[i]; loc = WR[:, i] if p < 0 else WR[:, p].transpose(0, 2, 1) @ WR[:, i]; bs = lr.T @ loc; prev = None
        for f in range(F):
            q = Matrix(bs[f]).to_quaternion(); q = -q if prev is not None and q.dot(prev) < 0 else q; prev = q; pb.rotation_quaternion = q; pb.keyframe_insert('rotation_quaternion', frame=f)
            if p < 0: pb.location = Rr[i].T @ (H[f] - head[i]); pb.keyframe_insert('location', frame=f)
    act.use_fake_user = True; act.use_frame_range = True; act.frame_start, act.frame_end = 0, F - 1; return act
info = {}
def back_clear(D):   # 厚着なので、腕を少し外へ
    for s, a in (('L', -.13), ('R', .13)): R = axang((0, 1, 0), a); D[:, I['UpperArm.' + s]] = R @ D[:, I['UpperArm.' + s]]; D[:, I['LowerArm.' + s]] = axang((0, 1, 0), a * .7) @ D[:, I['LowerArm.' + s]]; D[:, I['Hand.' + s]] = axang((0, 1, 0), a * .7) @ D[:, I['Hand.' + s]]
def finish(name, D, H, cyc, vel=0., each=False, oar=None):
    H = ground(D, H, each); D2, X = fk(D, H)
    if oar is not None:
        s = smooth(X[:, I['Hand.R']] - X[:, I['Hand.L']], 7); el = X[:, I['Hand.R']] - X[:, I['LowerArm.R']]; ax = nm(nm(s) * .5 + nm(smooth(el, 5)) * .7); ax = nm(smooth(ax, 5)); g = X[:, I['Hand.R']] + (D2[:, I['Hand.R']] @ (head[I['Middle1.R']] - head[I['Hand.R']]) * .8); lt = g - ax * .34 - (D2[:, I['Hand.L']] @ (head[I['Middle1.L']] - head[I['Hand.L']]) * .8); D3 = D2; ik(D3, X, 'UpperArm.L', 'LowerArm.L', 'Hand.L', lt); D2, X = fk(D3, H)
        up = nm(np.cross(ax, np.gradient(smooth(ax, 5), axis=0) + [1e-4, 0, 0])); M = np.stack([nm(np.cross(up, ax)), up, ax], -1)   # 刃面を振る向きへ
        for i in range(1, len(M)):
            if M[i, :, 0] @ M[i - 1, :, 0] < 0: M[i, :, :2] *= -1
        M = ortho(smooth(M, 9)); hR = D2[:, I['Hand.R']]; info.setdefault('oar', {})[name] = [[(hR[f].T @ (g[f] + ax[f] * .30 - X[f, I['Hand.R']])).tolist(), (hR[f].T @ M[f]).tolist()] for f in range(len(M))]
    D2 = sim(D2, X, cyc, vel); key(name, D2, H); info.setdefault('clips', {})[name] = dict(frames=len(D), speed=round(float(vel), 3), loop=cyc); print(name, len(D), 'コマ 速さ', round(float(vel), 2)); return D2, H
def clip_loop(name, src, t0, t1, lo, hi, fast=1.):
    D, H, fps = retarget(src, t0, t1, 'travel'); D, H, v, e = loop(D, H, int(lo * fps), int(hi * fps)); D, H = resample(D, H, fps, len(D) / fps / fast, True); back_clear(D); print(name, 'つなぎ目の差', round(e, 3)); return finish(name, D, H, True, v * fps * fast)
curl('L', .24, .15); curl('R', .24, .15)
want = [a for a in sys.argv[1:] if a[0].isupper()]; on = lambda n: not want or n in want
if on('Walk'): clip_loop('Walk', '07_01', 0, 0, .8, 1.35, .94)
if on('Run'): clip_loop('Run', '16_35', 0, 0, .55, .95, 1.06)
if on('Idle'):
    D, H, fps = retarget('77_02', 1.0, 7.4); n = len(D); D, H = resample(D, H, fps); m = len(D); w = 20; D0 = D.copy(); H[:, :2] -= H[:, :2].mean(0)
    for k in range(w): t = (k + 1) / (w + 1); t = t * t * (3 - 2 * t); D[m - w + k] = ortho(D0[m - w + k] * (1 - t) + D0[k] * t); H[m - w + k] = H[m - w + k] * (1 - t) + H[k] * t
    D, H = D[w:], H[w:]; back_clear(D); D[:, I['Head']] = axang((1, 0, 0), -.20) @ D[:, I['Head']]; D[:, I['Neck']] = axang((1, 0, 0), -.10) @ D[:, I['Neck']]; finish('Idle', D, H, True)
if on('Kneel'): D, H, fps = retarget('111_17', .1, 4.4); D, H = resample(D, H, fps); back_clear(D); finish('Kneel', D, H, False, 0, True)
curl('L', 1.05, .7); curl('R', 1.05, .7)
for nme, a, b, dur in (('Attack1', .55, 2.05, .95), ('Attack2', 3.3, 4.4, .85), ('Attack3', 7.0, 8.4, 1.1)):
    if on(nme): D, H, fps = retarget('02_07', a, b); D, H = resample(D, H, fps, dur); H[:, :2] -= H[0, :2]; back_clear(D); finish(nme, D, H, False, 0, True, oar=1)

# ---- まとめて書き出し ----
for nme in parts: o = ob[nme]; o.parent = arm; m = o.modifiers.new('a', 'ARMATURE'); m.object = arm
json.dump(info, open(OUT + '/clips.json', 'w')); sc['info'] = json.dumps(info); bpy.ops.wm.save_as_mainfile(filepath=OUT + '/rig.blend')
