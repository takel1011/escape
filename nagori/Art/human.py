"""MakeHumanの人体に変形を重ね、痩せた壮年の体と顔をつくる"""
from common import *

def base():
    V, UV, G, cur = [], [], {}, None
    for ln in open(MH + '/3dobjs/base.obj'):
        t = ln.split()
        if not t: continue
        if t[0] == 'v': V.append([float(x) for x in t[1:4]])
        elif t[0] == 'vt': UV.append([float(x) for x in t[1:3]])
        elif t[0] == 'g': cur = G.setdefault(t[1], [])
        elif t[0] == 'f': cur.append([[int(k or 0) - 1 for k in q.split('/')[:2]] for q in t[1:]])
    return np.array(V), np.array(UV), G

def target(V, name, w):
    if abs(w) < 1e-4: return
    p = f'{MH}/targets/{name}.target'
    for ln in open(p):
        if ln[0] in '#\n': continue
        i, x, y, z = ln.split()[:4]; V[int(i)] += w * np.array([float(x), float(y), float(z)])

def _body(child=1.0, race=(('asian', .40), ('caucasian', .60)), muscle=.1, thin=.55, tall=.42, ideal=.5, face=()):
    """child 0=青年 1=子ども, muscle 0=並 1=最大, thin 0=並 1=最も細い"""
    V, UV, G = base()
    for a, wa in (('young', 1 - child), ('child', child)):
        for r, wr in race: target(V, f'macrodetails/{r}-male-{a}', wa * wr)
        for m, wm in (('average', 1 - muscle), ('max', muscle)):
            for t, wt in (('average', 1 - thin), ('min', thin)):
                k = f'male-{a}-{m}muscle-{t}weight'; w = wa * wm * wt
                target(V, f'macrodetails/universal-{k}', w); target(V, f'macrodetails/height/{k}-maxheight', w * tall); target(V, f'macrodetails/proportions/{k}-idealproportions', w * ideal)
    for n, w in face:
        for q in ((n.replace('*', s) for s in 'lr') if '*' in n else (n,)): target(V, q, w)
    V = np.stack([V[:, 0], -V[:, 2], V[:, 1]], 1) / 10     # メートル、Zが上、正面は-Y
    V[:, 2] -= min(V[i, 2] for f in G['body'] for i, _ in f); return V, UV, G

def body(face=(), head=.72, **k):
    """体は12歳、頭だけ少し年上の骨格 (head: 0=青年 1=子ども) にして、首でなめらかにつなぐ"""
    V, UV, G = _body(face=face, **k); U, _, _ = _body(child=head, face=face); jn = lambda X: X[sorted({i for f in G['joint-neck'] for i, _ in f})].mean(0); top = lambda X: max(X[i, 2] for f in G['body'] for i, _ in f)
    a, b = jn(V), jn(U); s = 1.08 * (top(V) - a[2]) / (top(U) - b[2]); Q = (U - b) * s + a; w = sm(a[2] - .005, a[2] + .05, V[:, 2]) * (np.abs(V[:, 0]) < .14); return sculpt(V + (Q - V) * w[:, None], G), UV, G

def lips(V):
    """唇の合わせ目。素材の joint-mouth は口の奥で、実際の唇より上にある"""
    r = []
    for q in ('upper', 'lower'):
        A = np.array([[float(k) for k in l.split()[:4]] for l in open(f'{MH}/targets/mouth/mouth-{q}lip-volume-incr.target') if l[0] not in '#\n']); w = np.linalg.norm(A[:, 1:], axis=1); r.append((V[A[:, 0].astype(int)] * w[:, None]).sum(0) / w.sum())
    return (r[0] + r[1]) / 2 * [0, 1, 1]
EYE, JAW = (1.0, 1.0), .24
def sculpt(V, G):
    """絵としての顔立ちに彫る: 顎を細く、目を縦に大きく、鼻を小さく、鼻の下を短く"""
    V = V.copy(); J = lambda n: V[sorted({i for f in G['joint-' + n] for i, _ in f})].mean(0); e, m, n = J('l-eye'), lips(V), J('neck'); hd = (np.abs(V[:, 0]) < .13) * sm(n[2] - .01, n[2] + .03, V[:, 2]); fr = 1 - sm(e[1] + .05, e[1] + .11, V[:, 1])
    x, y, z = V.T; ch = m[2] - .030
    t = sm(e[2] + .005, ch, z) * hd * (1 - .75 * sm(e[1] + .055, e[1] + .115, y)); V[:, 0] = x * (1 - JAW * t); x = V[:, 0]                          # 顎へ向けて細く
    for sd in (-1, 1):                                                                 # 目
        dx, dz = x - sd * e[0], z - e[2]; r = np.sqrt((dx / .030) ** 2 + (dz / .024) ** 2 + (np.maximum(y - e[1] - .012, 0) / .02) ** 2); w = (1 - sm(.6, 2.1, r)) * hd; V[:, 0] += dx * (EYE[0] - 1) * w; V[:, 2] += dz * (EYE[1] - 1) * w
    x, y, z = V.T; nz = np.exp(-(x / .017) ** 2) * sm(m[2] + .009, m[2] + .018, z) * (1 - sm(e[2] - .002, e[2] + .014, z)) * hd * fr; ny = y[(np.abs(x) < .012) & (z > e[2] - .005) & (z < e[2] + .005) & (hd > .5)].min(); V[:, 1] += np.maximum(ny - y, 0) * .28 * nz; V[:, 0] *= 1 - .20 * nz   # 鼻
    k = (1 - sm(m[2] + .008, e[2] - .012, z)) * hd * fr; z = V[:, 2]; mz = lips(V)[2]; V[:, 2] += .0125 * k + .30 * np.clip(mz - z, 0, .034) * (1 - sm(.034, .075, mz - z)) * hd * fr                      # 鼻の下から顎を引き上げ、幼さを残す
    return V

# 整った顔の少年: 卵形の輪郭に細い顎、切れ長で大きめの目、通った細い鼻筋、小さな口
FACE = [('head/head-oval', .55), ('head/head-scale-horiz-decr', .15), ('chin/chin-triangle', .55), ('chin/chin-width-decr', .45), ('chin/chin-jaw-drop-decr', .30), ('chin/chin-prominent-incr', .10),
  ('nose/nose-scale-horiz-decr', .60), ('nose/nose-volume-decr', .30), ('nose/nose-nostrils-width-decr', .50), ('nose/nose-point-width-decr', .50), ('nose/nose-scale-vert-decr', .15), ('nose/nose-point-up', .10), ('nose/nose-hump-decr', .2),
  ('eyes/*-eye-scale-incr', .95), ('eyes/*-eye-height2-incr', .15), ('eyes/*-eye-corner2-up', .20), ('eyes/*-eye-bag-decr', .50), ('mouth/mouth-scale-horiz-decr', .55), ('mouth/mouth-upperlip-volume-decr', .10), ('neck/neck-scale-horiz-decr', .25)]

def part(V, UV, G, names, name):
    F = [f for n in names for f in G[n]]; ids = sorted({i for f in F for i, _ in f}); m = {v: k for k, v in enumerate(ids)}
    o = mesh(name, V[ids], [[m[i] for i, _ in f] for f in F], [UV[u] for f in F for _, u in f]); return o, np.array(ids)

if __name__ == '__main__':
    reset(); V, UV, G = body(face=FACE); o, ids = part(V, UV, G, ['body'], 'Body'); print('身長', coords(o)[:, 2].max())
    e, _ = part(V, UV, G, ['helper-l-eye', 'helper-r-eye'], 'Eye'); paint(o, hexc('#a87f63')); paint(e, hexc('#d8d2c4')); o.data.materials.append(mat('skin', .55)); e.data.materials.append(mat('eye', .1))
    s = o.modifiers.new('s', 'SUBSURF'); s.render_levels = 2; H = coords(o)[:, 2].max()
    studio(500, 640, 24); shoot('b0.png', (0, 0, H - .13), 1.1, 0, 0); shoot('b1.png', (0, 0, H - .13), 1.1, 40, 0); shoot('b2.png', (0, 0, H / 2), 4.6, 25, 5, 60)
