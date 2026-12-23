"""人の動き(CMU)をこのゲームの骨へ移す計算。setup() で骨を渡してから使う"""
import numpy as np, math
from mathutils import Matrix, Vector
import mocap
nm = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
def between(a, b): return np.array(Vector(nm(np.asarray(a, float))).rotation_difference(Vector(nm(np.asarray(b, float)))).to_matrix())
def axang(ax, t): return np.array(Matrix.Rotation(t, 3, Vector(ax)))
SRCN = {'Hips': 'Hips', 'Spine': 'LowerBack', 'Chest': 'Spine', 'UpperChest': 'Spine1', 'Neck': 'Neck1', 'Head': 'Head'}
for s, l in (('L', 'Left'), ('R', 'Right')): SRCN.update({'Shoulder.' + s: l + 'Shoulder', 'UpperArm.' + s: l + 'Arm', 'LowerArm.' + s: l + 'ForeArm', 'Hand.' + s: l + 'Hand', 'UpperLeg.' + s: l + 'UpLeg', 'LowerLeg.' + s: l + 'Leg', 'Foot.' + s: l + 'Foot', 'Toe.' + s: l + 'ToeBase'})
CURL = {}
def setup(B, chains_, feet_, caps_, skirt_closed=True):
    """B=[(名前, 親, 根元, 先)]、chains_=[(名前, 親, 骨の数)]、feet_={'L':靴の点}"""
    global names, I, par, head, tail, chains, feet, CAPS, CLOSED; names = [b[0] for b in B]; I = {n: i for i, n in enumerate(names)}; par = [I[b[1]] if b[1] else -1 for b in B]; head = np.array([b[2] for b in B], float); tail = np.array([b[3] for b in B], float); chains, feet, CAPS, CLOSED = chains_, feet_, caps_, skirt_closed
def retarget(name, t0, t1, yaw=None):
    N, P, R, X, fps = mocap.load(name); a = 1 + int(t0 * fps); b = min(len(X), 1 + int(t1 * fps)) if t1 else len(X); X0, R0 = X[0], R[0]; R, X = R[a:b], X[a:b]; q = lambda n: N.index(n)
    if yaw == 'travel': d = X[-1, 0] - X[0, 0]
    else: f = R[:, 0] @ np.linalg.inv(R0[0]) @ np.array([0, -1, 0]); d = f[:max(3, len(f) // 8)].mean(0)
    Y = axang((0, 0, 1), math.atan2(-1, 0) - math.atan2(d[1], d[0])); leg = lambda x: np.linalg.norm(x[q('LeftUpLeg')] - x[q('LeftLeg')]) + np.linalg.norm(x[q('LeftLeg')] - x[q('LeftFoot')]); k = (np.linalg.norm(head[I['UpperLeg.L']] - head[I['LowerLeg.L']]) + np.linalg.norm(head[I['LowerLeg.L']] - head[I['Foot.L']])) / leg(X0); D = np.tile(np.eye(3), (len(X), len(names), 1, 1)); ch = {'Arm': 'ForeArm', 'ForeArm': 'Hand', 'UpLeg': 'Leg', 'Leg': 'Foot'}
    for n, s in SRCN.items():
        j = q(s); A = np.eye(3)
        if n[:-2] in ('UpperArm', 'LowerArm', 'UpperLeg', 'LowerLeg'): sd = 'Left' if s[0] == 'L' else 'Right'; A = between(tail[I[n]] - head[I[n]], X0[q(sd + ch[s[len(sd):]])] - X0[j])
        elif n[:-2] == 'Hand': A = between(tail[I[n]] - head[I[n]], [1 if n[-1] == 'L' else -1, 0, 0])
        D[:, I[n]] = Y @ R[:, j] @ np.linalg.inv(R0[j]) @ A
    return D, (X[:, 0] - X[0, 0] * [1, 1, 0]) @ Y.T * k, fps
def fk(D, H):
    X = np.zeros((len(D), len(names), 3)); D = D.copy()
    for i, n in enumerate(names):
        p = par[i]
        if p < 0: X[:, i] = H; continue
        X[:, i] = X[:, p] + (D[:, p] @ (head[i] - head[p])[None, :, None])[..., 0]
        if n not in SRCN: D[:, i] = D[:, p] @ CURL.get(n, np.eye(3))
    return D, X
def ik(D, X, a, b, c, tgt, pull=1.):
    A, Bb, Cc = I[a], I[b], I[c]; l1, l2 = np.linalg.norm(head[Bb] - head[A]), np.linalg.norm(head[Cc] - head[Bb])
    for f in range(len(D)):
        pa, pb, pc = X[f, A], X[f, Bb], X[f, Cc]; t = pc + (tgt[f] - pc) * pull; d = t - pa; L = np.clip(np.linalg.norm(d), .05, (l1 + l2) * .999); u = d / np.linalg.norm(d); pole = pb - pa - u * np.dot(pb - pa, u); pole /= np.linalg.norm(pole) + 1e-9; x = (l1 * l1 - l2 * l2 + L * L) / (2 * L); nb = pa + u * x + pole * math.sqrt(max(l1 * l1 - x * x, 0)); nc = pa + u * L; r1 = between(pb - pa, nb - pa); D[f, A] = r1 @ D[f, A]; r2 = between(r1 @ (pc - pb), nc - nb); D[f, Bb] = r2 @ r1 @ D[f, Bb]
def smooth(x, n): k = np.hanning(n + 2)[1:-1]; k /= k.sum(); p = np.pad(x, [(n // 2, n // 2)] + [(0, 0)] * (x.ndim - 1), 'edge'); return np.stack([np.tensordot(k, p[i:i + n], 1) for i in range(len(x))])
def ortho(R): u, _, v = np.linalg.svd(R); return u @ v
def loop(D, H, lo, hi, bl=5):
    w = [I[n] for n in SRCN]; best = (1e9,)
    for a in range(bl, len(D) - lo):
        for p in range(lo, min(hi, len(D) - a - 1)):
            e = sum(((D[a + k][w] - D[a + p + k][w]) ** 2).sum() for k in (-1, 0, 1) if a + p + k < len(D)) + 40 * (H[a, 2] - H[a + p, 2]) ** 2
            if e < best[0]: best = (e, a, p)
    e, a, p = best; Q, Hh = D[a:a + p].copy(), H[a:a + p].copy(); v = (H[a + p] - H[a]) / p; v[2] = 0
    for k in range(bl): t = (1 - (k + .5) / bl) ** 2; i = p - 1 - k; j = a - 1 - k; Q[i] = ortho(Q[i] * (1 - t) + D[j] * t); Hh[i] = Hh[i] * (1 - t) + (H[j] + v * p) * t
    Hh -= v * np.arange(p)[:, None]; Hh[:, 2] -= (H[a + p, 2] - H[a, 2]) * np.arange(p) / p; Hh[:, :2] -= Hh[:, :2].mean(0); return Q, Hh, -v[1], e
def resample(D, H, fps, dur=None, cyc=False):
    F = len(D); n = max(2, round((dur or F / fps) * 30)); t = np.arange(n) * F / n if cyc else np.linspace(0, F - 1, n); a = np.floor(t).astype(int); f = t - a; b = (a + 1) % F if cyc else np.minimum(a + 1, F - 1); return ortho(D[a] * (1 - f)[:, None, None, None] + D[b] * f[:, None, None, None]), H[a] * (1 - f)[:, None] + H[b] * f[:, None]
def ground(D, H, each=False):
    D2, X = fk(D, H); lo = np.full(len(D), 9.)
    for s in 'LR':
        for b in ('Foot.' + s, 'Toe.' + s): i = I[b]; pt = feet[s]; pt = pt[(pt[:, 1] < head[I['Toe.' + s]][1]) == (b[0] == 'T')]; lo = np.minimum(lo, (X[:, i, 2][:, None] + ((pt - head[i]) @ D2[:, i].transpose(0, 2, 1))[..., 2]).min(1))
    H = H.copy(); H[:, 2] -= smooth(lo, 5) if each else np.percentile(lo, 12); return H
def sim(D, X, cyc, vel):
    """裾と首巻きの揺れ。骨(カプセル)に当てて、裾は輪としてつなぐ"""
    F = len(D); D = D.copy(); X = X.copy(); dt = 1 / 120; st = []
    for n, p, k in chains: ix = [I[f'{n}_{j}'] for j in range(k)]; st.append([n, I[p], ix, np.vstack([head[ix], tail[ix[-1:]]]), None, None])
    sk = [s for s in st if s[0].startswith('Skirt')]; pair = list(zip(sk, sk[1:] + sk[:1] if CLOSED else sk[1:])); order = [0] * 40 + list(range(F)) * (4 if cyc else 1); pf = 0
    for it, f in enumerate(order):
        for sub in range(4):
            a = (sub + 1) / 4; di = lambda i: D[pf, i] * (1 - a) + D[f, i] * a; xi = lambda i: X[pf, i] * (1 - a) + X[f, i] * a; tm = (it + a) / 30
            for s in st:
                n, p, ix, rest, q, o = s; goal = xi(p) + (rest - head[p]) @ di(p).T
                if q is None: s[4] = q = goal.copy(); s[5] = o = goal.copy()
                v = (q - o) * .955; o[:] = q; wv = np.array([.1 + .2 * math.sin(tm * 1.3), vel * .8 + .3 + .25 * math.sin(tm * 2.1 + ix[0]), .05]); q += v + (np.array([0, 0, -9.8]) + (wv * 2.2 - (q - o) / dt * .25)) * dt * dt; q += (goal - q) * (.05 if n.startswith('Skirt') else .010)
            for _ in range(5):
                for s in st:
                    n, p, ix, rest, q, o = s; q[0] = xi(p) + (rest[0] - head[p]) @ di(p).T; ln = np.linalg.norm(np.diff(rest, axis=0), axis=1)
                    for b, r0, r1, who in CAPS:
                        if not n.startswith(who): continue
                        i = I[b]; pa = xi(i); ab = di(i) @ (tail[i] - head[i]); t = np.clip((q - pa) @ ab / (ab @ ab), 0, 1); dl = q - pa - t[:, None] * ab; L = np.linalg.norm(dl, axis=1); r = r0 + (r1 - r0) * t; hit = L < r; hit[0] = False; q[hit] += dl[hit] / L[hit][:, None] * (r - L)[hit][:, None]
                    for k in range(len(ln)):
                        d = q[k + 1] - q[k]; L = np.linalg.norm(d); e = d * (L - ln[k]) / L
                        if k == 0: q[1] -= e
                        else: q[k] += e * .5; q[k + 1] -= e * .5
                for a_, b_ in pair: d = b_[4] - a_[4]; L = np.linalg.norm(d, axis=1); r = np.linalg.norm(b_[3] - a_[3], axis=1); e = (np.maximum(L - r * 1.15, 0) + np.minimum(L - r * .6, 0)) / (L + 1e-9) * .4; a_[4][1:] += d[1:] * e[1:, None]; b_[4][1:] -= d[1:] * e[1:, None]
        pf = f
        if it >= len(order) - F:
            for n, p, ix, rest, q, o in st:
                pr = D[f, p]
                for k, i in enumerate(ix): D[f, i] = between(pr @ (rest[k + 1] - rest[k]), q[k + 1] - q[k]) @ pr; X[f, i] = q[k]
    return D, X
