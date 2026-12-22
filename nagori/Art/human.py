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

def body(age=.55, race=(('asian', .45), ('caucasian', .55)), muscle=.6, thin=.7, tall=.12, ideal=.6, face=()):
    """age 0=若い 1=老いた, muscle 0=並 1=最大, thin 0=並 1=最も細い"""
    V, UV, G = base()
    for a, wa in (('young', 1 - age), ('old', age)):
        for r, wr in race: target(V, f'macrodetails/{r}-male-{a}', wa * wr)
        for m, wm in (('average', 1 - muscle), ('max', muscle)):
            for t, wt in (('average', 1 - thin), ('min', thin)):
                k = f'male-{a}-{m}muscle-{t}weight'; w = wa * wm * wt
                target(V, f'macrodetails/universal-{k}', w); target(V, f'macrodetails/height/{k}-maxheight', w * tall); target(V, f'macrodetails/proportions/{k}-idealproportions', w * ideal)
    for n, w in face:
        for q in ((n.replace('*', s) for s in 'lr') if '*' in n else (n,)): target(V, q, w)
    V = np.stack([V[:, 0], -V[:, 2], V[:, 1]], 1) / 10     # メートル、Zが上、正面は-Y
    V[:, 2] -= min(V[i, 2] for f in G['body'] for i, _ in f); return V, UV, G

FACE = [('head/head-age-incr', .25), ('head/head-rectangular', .35), ('head/head-fat-decr', .55), ('cheek/*-cheek-bones-incr', .6), ('cheek/*-cheek-volume-decr', .7), ('cheek/*-cheek-inner-decr', .35),
  ('chin/chin-width-incr', .1), ('chin/chin-bones-incr', .3), ('chin/chin-prominent-incr', .2), ('nose/nose-hump-incr', .45), ('nose/nose-point-down', .25), ('nose/nose-scale-vert-incr', .25), ('nose/nose-width2-decr', .3),
  ('eyes/*-eye-height2-decr', .75), ('eyes/*-eye-height1-decr', .3), ('eyes/*-eye-eyefold-down', .55), ('eyes/*-eye-corner2-down', .2), ('eyes/*-eye-push1-in', .25), ('eyes/*-eye-bag-incr', .45),
  ('mouth/mouth-angles-down', .35), ('mouth/mouth-upperlip-volume-decr', .55), ('mouth/mouth-lowerlip-volume-decr', .4), ('mouth/mouth-laugh-lines-in', .5), ('forehead/forehead-trans-backward', .15), ('neck/neck-scale-horiz-incr', .15)]

def part(V, UV, G, names, name):
    F = [f for n in names for f in G[n]]; ids = sorted({i for f in F for i, _ in f}); m = {v: k for k, v in enumerate(ids)}
    o = mesh(name, V[ids], [[m[i] for i, _ in f] for f in F], [UV[u] for f in F for _, u in f]); return o, np.array(ids)

if __name__ == '__main__':
    reset(); V, UV, G = body(face=FACE); o, ids = part(V, UV, G, ['body'], 'Body'); print('身長', coords(o)[:, 2].max())
    e, _ = part(V, UV, G, ['helper-l-eye', 'helper-r-eye'], 'Eye'); paint(o, hexc('#a87f63')); paint(e, hexc('#d8d2c4')); o.data.materials.append(mat('skin', .55)); e.data.materials.append(mat('eye', .1))
    s = o.modifiers.new('s', 'SUBSURF'); s.render_levels = 2; H = coords(o)[:, 2].max()
    studio(500, 640, 24); shoot('b0.png', (0, 0, H - .13), 1.1, 0, 0); shoot('b1.png', (0, 0, H - .13), 1.1, 40, 0); shoot('b2.png', (0, 0, H / 2), 4.6, 25, 5, 60)
