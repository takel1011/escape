"""最初の土地『干潟』。地形・難破船・舟の家・鯨の骨・鐘・桟橋をつくり、置き場所も決める"""
from common import *
import sys, bmesh
from mathutils import Euler
from mathutils.bvhtree import BVHTree
random.seed(21); np.random.seed(21); reset(); sc = bpy.context.scene; ob = bpy.data.objects
P = {}; HC = {k: hexc(v) for k, v in dict(salt='#e2ded2', sand='#b8aa92', mud='#7f7a6e', rock='#8a8a86', rust='#9a5d40', slate='#53656c', grass='#b39a52', wood='#74706a', wood2='#a09a8c', dark='#241f1b', bone='#ded6c2', iron='#4a4440', red='#93402e', sail='#cbbfa4', moss='#6f7a4c').items()}
mixc = lambda a, b, t: a * (1 - np.asarray(t).reshape(-1, 1)) + b * np.asarray(t).reshape(-1, 1)
N3 = lambda *p: noise.noise(Vector(p)); rnd = random.uniform
def gcol(o, rgb, m=0.): c = np.ones((len(o.data.vertices), 4)); c[:, :3] = np.clip(rgb, 0, 1); c[:, 3] = m; a = o.data.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', c.ravel()); return o
class M:
    """部品をためて1つのメッシュにする"""
    def __init__(s): s.v, s.f, s.c = [], [], []
    def add(s, v, f, col): k = len(s.v); s.v += [tuple(p) for p in v]; s.f += [tuple(i + k for i in q) for q in f]; col = np.broadcast_to(col, (len(v), 3)); s.c += col.tolist(); return s
    def plank(s, a, b, w, t, col, up=(0, 0, 1), seg=3, wear=.25, bow=0):
        a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d); d = d / L; x = np.cross(d, up); x /= np.linalg.norm(x) + 1e-9; y = np.cross(x, d); v, c = [], []; sd = rnd(0, 99)
        for i in range(seg + 1):
            u = i / seg; p = a + d * L * u + y * bow * math.sin(u * math.pi); g = .82 + .35 * N3(u * 3 + sd, sd, 0); k = 1 - .12 * abs(N3(u * 5, sd, 3))
            for q, (i1, i2) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))): v.append(p + x * i1 * w / 2 * k + y * i2 * t / 2); c.append(np.array(col) * g * (1 + wear * (i2 > 0)) * rnd(.93, 1.05))
        f = [[i * 4 + q, i * 4 + (q + 1) % 4, i * 4 + 4 + (q + 1) % 4, i * 4 + 4 + q] for i in range(seg) for q in range(4)] + [[3, 2, 1, 0], [seg * 4 + q for q in range(4)]]; return s.add(v, f, c)
    def tube(s, pts, rad, col, n=7, tw=0, rough=.0, caps=True):
        pts = np.array(pts, float); tg = np.gradient(pts, axis=0); up = np.array([.13, .27, .95]); v, c = [], []; sd = rnd(0, 99)
        for i, p in enumerate(pts):
            d = tg[i] / (np.linalg.norm(tg[i]) + 1e-9); x = np.cross(d, up); x /= np.linalg.norm(x) + 1e-9; y = np.cross(x, d); up = y; r = rad[i] if np.ndim(rad) else rad
            for k in range(n): a = k / n * math.tau + tw * i; q = r * (1 + rough * N3(k * 1.7, i * .6, sd)); v.append(p + (x * math.cos(a) + y * math.sin(a)) * q); c.append(np.array(col) * (.85 + .4 * N3(k * .9, i * .4, sd) + .15 * math.sin(a)))
        m = len(pts); f = [[i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k] for i in range(m - 1) for k in range(n)]
        if caps: f += [list(range(n))[::-1], [(m - 1) * n + k for k in range(n)]]
        return s.add(v, f, c)
    def lathe(s, prof, o, col, wear, n=20, rot=(0, 0, 0)):
        R = np.array(Euler(rot).to_matrix()); v = [np.array([r * math.sin(k / n * math.tau), -r * math.cos(k / n * math.tau), z]) @ R.T + o for r, z in prof for k in range(n)]; c = [mixc(np.array(col)[None], np.array(wear), [np.clip(.35 + N3(*(p * 2.4)) * 1.1, 0, .85)])[0] for p in v]; return s.add(v, [[i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k] for i in range(len(prof) - 1) for k in range(n)], c)
    def obj(s, name, smooth=False, m=0.): o = mesh(name, s.v, s.f, smooth=smooth); return gcol(o, np.array(s.c), m)

# ---- 地形 ----
SZ, RES = 180, 340; TIDE = 3.4
def sstep(a, b, x): t = min(max((x - a) / (b - a), 0), 1); return t * t * (3 - 2 * t)
path_pts = [(0, -70), (-4, -52), (-9, -40), (1, -28), (9, -16), (12, 0), (4, 14), (0, 26), (18, 6), (34, 6)]
def dpath(x, y): return min(math.hypot(x - (a[0] + (b[0] - a[0]) * t), y - (a[1] + (b[1] - a[1]) * t)) for a, b in zip(path_pts, path_pts[1:]) for t in [min(max(((x - a[0]) * (b[0] - a[0]) + (y - a[1]) * (b[1] - a[1])) / ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2), 0), 1)])
def height(x, y):
    r = math.hypot(x * .95, y + 4); wx, wy = x + 7 * N3(x * .05, y * .05, 1), y + 7 * N3(x * .05, y * .05, 5); base = .35 * N3(x * .07, y * .07, 9) + .10 * N3(x * .35, y * .35, 2); q = 0.
    rim = sstep(46, 74, r + 11 * N3(wx * .035, wy * .035, 3)) * 17; q += rim
    mesa = 1 - sstep(8.5, 11.5, math.hypot(wx * .9, wy - 52) + 1.5 * N3(wx * .2, wy * .2, 8)); q = max(q, 5.2 * mesa)          # 大鐘の岩台
    for cx, cy, R, h in ((-34, 6, 9, 5), (-30, 24, 7, 7.5), (27, 34, 8, 6.5), (40, -18, 9, 6), (-38, -24, 8, 4.5), (22, -38, 6, 3.2), (-16, 34, 4.5, 4)): q = max(q, h * (1 - sstep(R * .72, R, math.hypot(wx - cx, wy - cy) + 1.6 * N3(wx * .22, wy * .22, cx))))
    if q > .15: st = 1.5 + 1.5 * abs(N3(wx * .018, wy * .018, 6)); q += .8 * N3(wx * .06, wy * .06, 12) * sstep(1, 4, q); q = max(q, .05); k = q / st; fl = math.floor(k); q = (fl + sstep(.55, .95, k - fl)) * st + .45 * N3(x * .3, y * .3, 4) + .22 * N3(x * .9, y * .9, 4)       # 地層の段
    ch = math.exp(-((math.hypot(x, y - 52) - 17) / 6) ** 2) * -.9; d = dpath(x, y); flat = 1 - sstep(2.2, 6.5, d); z = base + ch + q
    return z * (1 - flat) + flat * (.12 * N3(x * .2, y * .2, 7))
G = np.linspace(-SZ / 2, SZ / 2, RES); Z = np.array([[height(x, y) for x in G] for y in G]); step = G[1] - G[0]
def hz(x, y): fx, fy = (x - G[0]) / step, (y - G[0]) / step; i, j = int(min(max(fx, 0), RES - 2)), int(min(max(fy, 0), RES - 2)); u, v = fx - i, fy - j; return (Z[j, i] * (1 - u) + Z[j, i + 1] * u) * (1 - v) + (Z[j + 1, i] * (1 - u) + Z[j + 1, i + 1] * u) * v
gy, gx = np.gradient(Z, step); slope = np.hypot(gx, gy)
vs = np.array([[x, y, Z[j, i]] for j, y in enumerate(G) for i, x in enumerate(G)]); fs = [[j * RES + i, j * RES + i + 1, (j + 1) * RES + i + 1, (j + 1) * RES + i] for j in range(RES - 1) for i in range(RES - 1)]; ter = mesh('Terrain', vs, fs); z = vs[:, 2]; n1, n2, n3 = fbm(vs * [1, 1, 0], .09, 4, 1), fbm(vs * [1, 1, 0], .8, 3, 2), fbm(vs * [.2, .2, 1], 1.3, 3, 3); sl = slope.ravel(); dp = np.array([dpath(x, y) for x, y, _ in vs])
c = mixc(np.tile(HC['sand'], (len(vs), 1)), HC['mud'], np.clip(.4 + n1 * 1.3, 0, 1)); c = mixc(c, HC['salt'], np.clip(.55 - np.abs(z) * 1.3 + n1 + n2 * .5, 0, .9) * (z < 1)); c = mixc(c, HC['grass'], np.clip(n1 * 1.5 + n2 * .6 + .25, 0, .85) * sm(.5, 1.6, z) * (1 - sm(.35, .8, sl)))
strat = .5 + .5 * np.sin(z * 5.2 + n2 * 1.6); rk = mixc(mixc(np.tile(HC['rock'], (len(vs), 1)), HC['slate'], strat), HC['rust'], np.clip(n3 * 1.6 - .1, 0, .6)); c = mixc(c, rk, sm(.38, .85, sl)); c = mixc(c, HC['salt'], .55 * np.exp(-((z - TIDE + n2 * .25) / .13) ** 2) * sm(.3, .7, sl)); c = mixc(c, HC['mud'] * .85, .55 * (1 - sm(.6, 2.4, dp + n2 * 1.6))); lap = np.pad(Z, 2, 'edge'); lap = (lap[:-4, 2:-2] + lap[4:, 2:-2] + lap[2:-2, :-4] + lap[2:-2, 4:]) / 4 - Z; c *= np.clip(1 - lap.ravel() * 1.1, .45, 1.2)[:, None] * (1 + n2 * .22)[:, None]; gcol(ter, c)

# ---- 難破船 ----
def hull(m, L, Wd, D, n=26, rows=9, miss=0., col=HC['wood'], ribs=True, deck=True, sheer=.35, keepf=lambda u, k: True):
    """板を1枚ずつ張る。船首は+Y"""
    def pt(u, v):  # u:0船尾..1船首  v:0竜骨..1舷側
        w = Wd / 2 * (1 - abs(2 * u - .92) ** 2.6 * .97) if u < .96 else Wd / 2 * .05; w = max(w, .04) * (.80 if u < .05 else 1); y = (u - .5) * L + (u > .8) * (u - .8) * L * .5 * v; zz = D * (v ** 1.35) + D * sheer * (abs(2 * u - 1) ** 2.4) * v + D * .5 * max(0, u - .82) / .18 * (1 - v) ** 2 * .8; return np.array([w * math.sin(min(v * 1.25, 1) * math.pi / 2) ** .8, y, zz])
    for sd in (-1, 1):
        S = np.array([sd, 1, 1])
        for r in range(rows):
            u = 0.
            while u < 1:
                l = rnd(.14, .3); e = min(u + l, 1); k = max(2, int((e - u) * n)); tone = rnd(.72, 1.2); gone = random.random() < miss * (1.4 if .25 < u < .75 else .5) or not keepf((u + e) / 2, r / rows)
                if not gone:
                    v, cc = [], []; lift = rnd(0, .02) * L / 12
                    for i in range(k + 1):
                        t = u + (e - u - .004) * i / k
                        for q in (r / rows, (r + .94) / rows):
                            p = pt(t, q) * S; nn = np.array([sd, 0, -.35]) / 1.06; v += [p + nn * (.03 + lift) * L / 14, p - nn * .03 * L / 14]; g = tone * (.8 + .5 * N3(t * 14, q * 9, r)); a = mixc(np.array(col)[None], HC['rust'], [np.clip(N3(t * 5, q * 4, 7), 0, .5)])[0]; a = mixc(a[None], HC['salt'], [np.clip(.55 - q * 1.6 + N3(t * 6, 1, 1) * .5, 0, .6)])[0]; cc += [a * g, a * g * .45]
                    f = []
                    for i in range(k): b = i * 4; f += [[b, b + 4, b + 6, b + 2], [b + 1, b + 3, b + 7, b + 5], [b + 2, b + 6, b + 7, b + 3], [b, b + 1, b + 5, b + 4]]
                    if sd < 0: f = [q[::-1] for q in f]
                    m.add(v, f + [[0, 2, 3, 1], [4 * k, 4 * k + 1, 4 * k + 3, 4 * k + 2]], cc)
                u = e
        if ribs:
            for i in range(int(L * 1.1)): u = .04 + .9 * i / (L * 1.1); top = rnd(.85, 1.12); m.tube([pt(u, q) * S * [.965, 1, 1] + [0, 0, .06] for q in np.linspace(0, top, 9)], np.linspace(.013, .008, 9) * L, HC['wood'] * .7, 5, 0, .2)
    m.tube([pt(u, 0) - [pt(u, 0)[0], 0, .1] for u in np.linspace(0, 1, 14)] + [pt(1, q) * [0, 1, 1] + [0, .1, 0] for q in np.linspace(.1, 1.15, 7)], .017 * L, HC['wood'] * .75, 6, 0, .15)
    if deck:
        for i in range(int(L * 2.2)):
            u = .06 + .84 * i / (L * 2.2)
            if random.random() < miss * 1.1: continue
            p = pt(u, .82); m.plank([-p[0] * .96, p[1], p[2]], [p[0] * .96, p[1], p[2] + rnd(-.03, .03)], L / 46, .05, HC['wood2'] * rnd(.7, 1.05), seg=3)
    return pt
m = M(); pt = hull(m, 30, 8.4, 5.6, 40, 13, .17, keepf=lambda u, k: not (.36 < u < .52 and k > .22 and True) or random.random() < .25)
for y0, h, tl_, r in ((-6.5, 14, .05, .30), (5.5, 9.5, -.12, .27)):
    top = np.array([tl_ * h, y0 + .06 * h, 3 + h]); m.tube([np.array([0, y0, .5]) * (1 - t) + top * t for t in np.linspace(0, 1, 9)], np.linspace(r, r * .55, 9), HC['wood'] * 1.05, 8, 0, .12)
    for q, w in ((.62, 5.0), (.88, 3.4)): c0 = np.array([0, y0, .5]) * (1 - q) + top * q; m.tube([c0 + np.array([x * w, .25, -.10 * x * x * 2 + .30 * x]) for x in np.linspace(-1, 1, 7)], [.06, .09, .12, .13, .12, .09, .06], HC['wood'], 6)
    for sd in (-1, 1):
        for k in range(3): a_ = top * [1, 1, .93]; b_ = np.array([sd * 3.7, y0 - 2 + k * 1.6, 5.2]); m.tube([a_ * (1 - t) + b_ * t - [0, 0, .5 * math.sin(t * math.pi)] for t in np.linspace(0, 1, 9)], .028, HC['dark'] * 1.5, 4)
for i in range(7): m.plank([-3, -14.6 + i * .02, 4.6 + i * .42], [3, -14.6, 4.6 + i * .42], .4, .09, HC['wood'] * rnd(.7, 1.2), up=(0, 1, 0), seg=4)
ship = m.obj('Ship')
def sail(name, w, h, seed, holes):
    nx, ny = 40, 34; v, c, f = [], [], []
    for j in range(ny):
        for i in range(nx): u, t = i / (nx - 1), j / (ny - 1); e = 1 - .30 * abs(N3(u * 5, seed, 0)) - .16 * abs(N3(u * 17, seed, 2)); t2 = t * e; b = math.sin(u * math.pi) * math.sin(min(t * 1.2, 1) * math.pi * .7); v.append([(u - .5) * w * (1 - .10 * t), .9 * b + .22 * math.sin(u * 17 + seed) * t + .12 * N3(u * 9, t * 5, seed), -t2 * h + .28 * abs(math.sin(u * math.pi * 5)) * (1 - t) * -1]); g = .8 + .4 * N3(u * 6, t * 7, seed) + (.10 if int(u * 9) % 2 else 0); c.append(mixc(HC['sail'][None], HC['rust'], [np.clip(N3(u * 3, t * 3, seed + 5) + t * .25, 0, .45)])[0] * g)
    for j in range(ny - 1):
        for i in range(nx - 1):
            u, t = i / nx, j / ny
            if any(((u - a) / r) ** 2 + ((t - b) / (r * 1.5)) ** 2 < 1 + .9 * N3(u * 14, t * 14, seed) for a, b, r in holes): continue
            f.append([j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i])
    return gcol(mesh(name, v, f), np.array(c))
s1 = sail('Sail1', 8.6, 6.6, 3.3, [(.3, .5, .09), (.68, .32, .06), (.8, .75, .1)]); s2 = sail('Sail2', 5.6, 4.6, 8.1, [(.5, .55, .11)])
for s_, p in ((s1, (.62, -5.9, 11.6)), (s2, (-.8, 5.9, 8.6))): s_.parent = ship; s_.location = p

# ---- 舟をひっくり返した家 ----
m = M(); hull(m, 9.5, 4.6, 2.5, 22, 9, .0, HC['wood'] * .95, ribs=False, deck=False); m2 = M(); vv = np.array(m.v) * [1, 1, -1] + [0, 0, 4.6]; m2.add(vv, [q[::-1] for q in m.f], np.array(m.c))
for sd in (-1, 1):
    for i in range(13): y = -3.7 + i * .6; w = 2.05 * (1 - abs(y / 4.75) ** 3 * .8); m2.plank([sd * w, y, -.4], [sd * w, y, 2.5], .56, .10, HC['wood2'] * rnd(.6, 1.05), up=(sd, 0, 0), seg=3)
for i in range(7): x = -1.5 + i * .5; m2.plank([x, 3.75, -.4], [x, 3.75, 3.3 - abs(x) * .4], .48, .1, HC['wood2'] * rnd(.6, 1), up=(0, 1, 0)); (abs(x) > .6) and m2.plank([x, -3.75, -.4], [x, -3.75, 3.3 - abs(x) * .4], .48, .1, HC['wood2'] * rnd(.6, 1), up=(0, 1, 0))
m2.plank([-.62, -3.85, -.2], [-.62, -3.85, 2.3], .16, .16, HC['wood']); m2.plank([.62, -3.85, -.2], [.62, -3.85, 2.3], .16, .16, HC['wood']); m2.plank([-.85, -3.85, 2.3], [.85, -3.85, 2.3], .2, .2, HC['wood']); m2.plank([-.55, -3.72, 1.05], [.55, -3.72, 1.05], 2.2, .06, HC['red'] * .7, up=(0, 1, 0))
m2.tube([[.9, 1.8, 3.6], [.95, 1.8, 4.6], [1.05, 1.75, 5.6]], [.24, .23, .22], HC['iron'], 9, 0, .1); m2.lathe([(.0, .35), (.4, 0), (.38, -.04)], np.array([1.05, 1.75, 5.85]), HC['iron'], HC['rust'], 9)
for k in range(5): m2.plank([-1.1, -4.3 - k * .42, -.05 - k * .07], [1.1, -4.3 - k * .42, -.05 - k * .07], .36, .08, HC['wood2'] * rnd(.7, 1))
house = m2.obj('HullHouse'); m = M()
for sd in (-1, 1):
    for y in (-1.6, 1.2):
        for a, b in (((sd * 2.14, y - .36, 1.45), (sd * 2.14, y + .36, 1.45)),): m.plank(a, b, .74, .03, np.array([1., .55, .2]), up=(sd, 0, 0), seg=1, wear=0)
glow = m.obj('HouseGlow', m=.9); glow.parent = house; m = M()
for sd in (-1, 1):
    for y in (-1.6, 1.2):
        for q in (-.4, 0, .4): m.plank([sd * 2.18, y + q, 1.0], [sd * 2.18, y + q, 1.9], .07 if q else .04, .07, HC['wood'] * .6, up=(sd, 0, 0), seg=1); m.plank([sd * 2.18, y - .44, 1.45 + q * 1.05], [sd * 2.18, y + .44, 1.45 + q * 1.05], .07 if q else .04, .07, HC['wood'] * .6, up=(sd, 0, 0), seg=1)
fr = m.obj('HouseFrames'); fr.parent = house

# ---- 鯨の骨 ----
m = M(); C_ = HC['bone']; sp_ = [np.array([1.6 * math.sin(t * 2.2), -9 + 20 * t, 1.1 + 2.7 * math.sin(min(t * 1.35, 1) * math.pi) ** .8 * (1 - t * .5)]) for t in np.linspace(0, 1, 34)]
for i, p in enumerate(sp_):
    r = .40 * (1 - i / 40); d = sp_[min(i + 1, 33)] - sp_[max(i - 1, 0)]; d /= np.linalg.norm(d); m.tube([p - d * .2, p - d * .1, p + d * .1, p + d * .2], [r, r * .78, r * .78, r], C_ * rnd(.8, 1.05), 9, 0, .12); m.plank(p + [0, 0, r * .7], p + [0, .1, r * 2.6], r * .5, .1, C_ * rnd(.75, 1), up=(1, 0, 0), seg=2); [m.plank(p + [sd * r * .7, 0, 0], p + [sd * r * 2.3, .1, -.1], r * .45, .1, C_ * rnd(.75, 1), seg=2) for sd in (-1, 1)]
    if 3 <= i <= 21:
        R_ = 3.5 * math.sin((i - 1) / 23 * math.pi) ** .55
        for sd in (-1, 1):
            if random.random() < .10: continue
            e = rnd(.62, 1) if random.random() < .3 else 1; m.tube([p + np.array([sd * R_ * math.sin(a) * .95, .5 * a, -.1 + R_ * .62 * (math.cos(a) - 1) * 1.05]) for a in np.linspace(.12, 2.35 * e, 13)], np.linspace(.17, .065, 13), C_ * rnd(.78, 1.05), 6, 0, .2)
for sd in (-1, 1): m.tube([np.array([sd * (.35 + 1.3 * math.sin(t * math.pi) ** .8), -9.4 - 6.4 * t, .55 + .5 * math.sin(t * 2.6)]) for t in np.linspace(0, 1, 14)], .23 * np.linspace(1.3, .5, 14), C_ * .95, 8, 0, .18)
sv = []
for i in range(16):
    t = i / 15; w = 1.5 * (1 - t) ** .55 + .22; h = 1.35 * (1 - t) ** 1.2 + .2
    for k in range(14): a = k / 14 * math.tau; q = 1 + .12 * N3(k * .8, i * .5, 3); sv.append([w * math.copysign(abs(math.cos(a)) ** .75, math.cos(a)) * q, -8.9 - 6.6 * t, 1.55 - .5 * t + h * .62 * math.copysign(abs(math.sin(a)) ** .8, math.sin(a)) * q])
m.add(sv, [[i * 14 + k, i * 14 + (k + 1) % 14, i * 14 + 14 + (k + 1) % 14, i * 14 + 14 + k] for i in range(15) for k in range(14)] + [list(range(14))[::-1]], [C_ * (.85 + .4 * N3(*(np.array(p) * .9))) * (.6 if p[2] < 1 else 1) for p in sv]); whale = m.obj('Whale', True)

# ---- 鐘と鐘楼 ----
BELL = [(0, .62), (.10, .62), (.13, .58), (.23, .52), (.285, .36), (.30, .10), (.34, -.12), (.42, -.27), (.42, -.31), (.36, -.30), (.28, -.10), (.24, .3), (0, .45)]
def bellpost(name, s, big=False):
    m = M(); w, h = (1.05, 3.1) if not big else (2.5, 6.6)
    for sd in (-1, 1): m.tube([[sd * w * 1.18, 0, -.5], [sd * w * 1.02, 0, h * .5], [sd * w * .94, 0, h]], [.13 * s, .12 * s, .10 * s], HC['wood'], 7, 0, .2); [m.tube([[sd * w * 1.1, y * .8 * s, -.3], [sd * w * .98, y * .08, h * .72]], .07 * s, HC['wood'] * .85, 6, 0, .2) for y in (-1, 1)]
    m.tube([[-w * 1.45, 0, h * .97], [0, 0, h * 1.0], [w * 1.45, 0, h * .97]], .12 * s, HC['wood'], 7, 0, .15); m.plank([-w, 0, h * .80], [w, 0, h * .80], .16 * s, .12 * s, HC['wood'] * .9)
    for sd in (-1, 1):
        for r in range(5 if big else 4):
            for i in range(9 if big else 6): n_ = 9 if big else 6; x = (i / (n_ - 1) - .5) * w * 3.1 + rnd(-.03, .03); a = r / (5 if big else 4); y0 = sd * (.02 + a * .75 * s * (1.3 if big else 1)); zz = h * 1.07 + (.55 if not big else 1.0) - a * (.62 if not big else 1.2); (random.random() > .07) and m.plank([x, y0, zz], [x, y0 + sd * .30 * s, zz - .27 * s], w * 3.1 / n_ * .94, .035, mixc(HC['slate'][None], HC['moss'], [rnd(0, .7)])[0] * rnd(.7, 1.15), seg=1)
    for sd in (-1, 1): m.tube([[sd * w * 1.0, .1 + .02 * k, h * .8 - k * .11 - .03 * math.sin(k)] for k in range(8)], .018, HC['red'], 4)
    o = m.obj(name); b = M(); k = 1. if not big else 2.35; b.lathe([(r * k, zz * k) for r, zz in BELL], np.zeros(3), hexc('#4f5a48'), hexc('#8d6a3a'), 26); b.lathe([(0, .12 * k), (.05 * k, .1 * k), (.05 * k, -.26 * k), (.09 * k, -.32 * k), (.0, -.42 * k)], np.zeros(3), HC['iron'], HC['rust'], 8); q = b.obj(name + '_Bell', True, .75); q.parent = o; q.location = (0, 0, h * .80 - .68 * k); return o
bp = bellpost('BellPost', 1.); bt = bellpost('GreatBell', 2.1, True)

# ---- 岩・珊瑚・小物 ----
def rockpile(name, seed, R, H_, lay):
    m = M(); r_ = random.Random(seed); z0 = -.6; ox = oy = 0
    for l in range(lay):
        t = l / lay; h = H_ / lay * r_.uniform(.7, 1.35); n = r_.choice((6, 7, 8)); rr = R * (1 - t * r_.uniform(.3, .75)) * r_.uniform(.8, 1.1); ox += r_.uniform(-.14, .14) * R; oy += r_.uniform(-.14, .14) * R; ph = r_.uniform(0, 6); A = [ph + (k + r_.uniform(-.28, .28)) / n * math.tau for k in range(n)]; q = [rr * r_.uniform(.78, 1.12) for _ in A]; v, c = [], []; tone = mixc(HC['rock'][None], HC[('slate', 'rust', 'mud')[l % 3]], [r_.uniform(.1, .65)])[0]
        for lv, (sc_, zz) in enumerate(((.97, 0), (1.04, h * .25), (1.0, h * .86), (.90, h))):
            for a, qq in zip(A, q): v.append([ox + math.cos(a) * qq * sc_, oy + math.sin(a) * qq * sc_, z0 + zz + r_.uniform(-.04, .04) * h]); c.append(tone * (.62, .9, 1.02, 1.2)[lv] * r_.uniform(.9, 1.08))
        m.add(v, [[i * n + k, i * n + (k + 1) % n, i * n + n + (k + 1) % n, i * n + n + k] for i in range(3) for k in range(n)] + [[3 * n + k for k in range(n)]], c); z0 += h * .96
    return m.obj(name)
rocks = [rockpile(f'Rock{i}', 5 + i, *q) for i, q in enumerate(((1.6, 2.2, 4), (1.1, 4.6, 7), (2.6, 7.5, 8), (.6, .6, 2), (1.9, 1.2, 2)))]
def coral(name, seed, h):
    m = M(); r_ = random.Random(seed)
    def br(p, d, l, r, dep):
        pts = [p]; 
        for i in range(4): d = d + np.array([r_.uniform(-.22, .22), r_.uniform(-.22, .22), r_.uniform(-.02, .2)]); d /= np.linalg.norm(d); pts.append(pts[-1] + d * l / 4)
        t = dep / 5; col = mixc(HC['red'][None] * .8, HC['bone'], [min(1, .12 + t * .95)])[0]; m.tube(pts, np.linspace(r, r * .68, 5), col, 6 if dep < 2 else 5, 0, .25)
        if dep < 4:
            for k in range(r_.choice((2, 2, 3))): a = r_.uniform(0, math.tau); s_ = r_.uniform(.5, .95); br(pts[-1], d + np.array([math.cos(a) * s_, math.sin(a) * s_ * .8, .15]), l * r_.uniform(.62, .85), r * .66, dep + 1)
    br(np.array([0, 0, -.2]), np.array([.1, 0, 1.]), h * .33, h * .035, 0); return m.obj(name, True)
corals = [coral('Coral0', 3, 4.6), coral('Coral1', 8, 3.0), coral('Coral2', 14, 6.2)]
m = M(); m.tube([[0, 0, 0], [0, 0, 2.6]], .10, HC['iron'], 8, 0, .1); m.tube([[-.85, 0, 2.2], [0, 0, 2.24], [.85, 0, 2.2]], .075, HC['rust'], 7, 0, .1); m.tube([[1.25 * math.sin(a), 0, 1.05 - 1.15 * math.cos(a)] for a in np.linspace(-1.25, 1.25, 13)], [.05, .07, .09, .11, .12, .13, .13, .13, .12, .11, .09, .07, .05], HC['iron'], 7, 0, .12); [m.plank([sd * 1.02, 0, .55], [sd * 1.34, 0, 1.02], .34, .07, HC['rust'], up=(0, 1, 0), seg=1) for sd in (-1, 1)]; m.tube([[.24 * math.sin(a), 0, 2.84 + .24 * math.cos(a)] for a in np.linspace(0, math.tau, 13)], .035, HC['iron'], 6, caps=False); anchor = m.obj('Anchor')
def post(name, h):
    m = M(); m.tube([[0, 0, -.5], [.03, 0, h * .5], [0, .04, h]], [.13, .115, .10], HC['wood'], 7, 0, .22); m.tube([[.15 * math.cos(a), .15 * math.sin(a), h * .72 + a * .012] for a in np.linspace(0, 17, 60)], .022, HC['sail'] * .7, 4); return m.obj(name)
mp = post('Post', 1.3)
m = M(); m.tube([[0, 0, -.4], [.05, 0, 1.3], [0, 0, 2.7]], [.07, .06, .05], HC['wood'], 6, 0, .2); m.tube([[0, 0, 2.6], [.3, 0, 2.78], [.55, 0, 2.7]], .035, HC['wood'], 5); m.lathe([(0, .17), (.17, .03), (.13, .01), (.115, -.26), (.14, -.30), (0, -.32)], np.array([.55, 0, 2.42]), HC['iron'], HC['rust'], 6); lamp = m.obj('Lamp'); m = M(); m.lathe([(.0, .0), (.095, -.02), (.10, -.24), (0, -.25)], np.array([.55, 0, 2.42]), np.array([1., .6, .25]), np.array([1., .7, .35]), 6); lg = m.obj('LampGlow', m=.9); lg.parent = lamp; lg.scale = (1.23, 1.0, 1.0); lg.location = (-.13, 0, 0)
m = M(); pb = hull(m, 5.2, 1.55, .62, 18, 5, 0, HC['wood2'] * .8, ribs=False, deck=False, sheer=.55); [m.plank([-.62, y, .40], [.62, y, .40], .30, .05, HC['wood2']) for y in (-1.3, .1, 1.3)]; [m.plank([-.32 + .16 * k, -1.9, .13], [-.32 + .16 * k, 1.9, .13], .14, .03, HC['wood'] * rnd(.7, 1)) for k in range(5)]; m.tube([[0, 2.35, .7], [0, 2.75, 1.5]], .04, HC['wood'], 6); m.lathe([(0, .17), (.13, .04), (.10, -.2), (0, -.24)], np.array([0, 2.80, 1.36]), HC['iron'], HC['rust'], 6); boat = m.obj('Boat')
def jetty(name, L):
    m = M(); n = int(L / .34)
    for i in range(n):
        (random.random() > .06) and m.plank([-1.0 + rnd(-.08, .08), i * .34, TIDE + .28 + rnd(-.015, .015)], [1.0 + rnd(-.08, .08), i * .34, TIDE + .28 + rnd(-.015, .015)], .29, .07, HC['wood2'] * rnd(.6, 1.08))
    for i in range(int(L / 2.2) + 1):
        for sd in (-1, 1): m.tube([[sd * 1.02, i * 2.2, -1.2], [sd * .95, i * 2.2, TIDE + (1.15 if i % 2 == 0 else .2)]], .11, HC['wood'] * .85, 7, 0, .2)
        m.plank([-1.1, i * 2.2, TIDE + .12], [1.1, i * 2.2, TIDE + .12], .16, .14, HC['wood'] * .8); (i % 2 == 0) and m.plank([-1, i * 2.2, .5], [1, i * 2.2, TIDE - .3], .12, .08, HC['wood'] * .7)
    for sd in (-1, 1): m.plank([sd * .85, 0, TIDE + .19], [sd * .85, L, TIDE + .19], .14, .14, HC['wood'] * .8)
    return m.obj(name)
je = jetty('Jetty', 11); m = M(); [m.plank([-1, -i * .36, TIDE + .28 - i * .158], [1, -i * .36, TIDE + .28 - i * .158], .33, .07, HC['wood2'] * rnd(.65, 1.05)) for i in range(24)]; [m.plank([sd * .9, 0, TIDE + .14], [sd * .9, -8.5, TIDE + .14 - 3.72], .14, .16, HC['wood'] * .8) for sd in (-1, 1)]; ramp = m.obj('Ramp')
m = M()
for k in range(46):
    a = rnd(0, math.tau); r = rnd(0, .16) ** 1; h = rnd(.35, .95); d = np.array([math.cos(a), math.sin(a), 0]); ln = rnd(.10, .45); p0 = d * r; w = rnd(.012, .022); x = np.array([-d[1], d[0], 0]); col = mixc(HC['grass'][None], HC['bone'] if random.random() < .35 else HC['moss'], [rnd(.1, .8)])[0]; v, cc = [], []
    for i in range(4): t = i / 3; p = p0 + d * ln * t * t * h + np.array([0, 0, h * (t - .18 * t * t)]); q = w * (1 - t * .92); v += [p - x * q, p + x * q]; cc += [col * (.42 + .8 * t)] * 2
    m.add(v, [[i * 2, i * 2 + 1, i * 2 + 3, i * 2 + 2] for i in range(3)], cc)
grass = m.obj('Grass')
m = M()   # 遠くの岩山
for k in range(26):
    a = k / 26 * math.tau + rnd(-.08, .08); R_ = rnd(150, 260); o = np.array([math.cos(a) * R_, math.sin(a) * R_, -6]); w, h = rnd(14, 38), rnd(16, 58) * (1.4 if math.sin(a) > .5 else .8); n = 9; z0 = 0; v0 = [rnd(.75, 1.15) for _ in range(n)]
    for l in range(6):
        t = l / 6; hh = h / 6; rr = w * (1 - t * .55) * rnd(.86, 1.05); tone = mixc(HC['rock'][None], HC['slate'], [rnd(0, .6)])[0]; v = [o + [math.cos(j / n * math.tau) * rr * v0[j] * q, math.sin(j / n * math.tau) * rr * v0[j] * q, z0 + zz] for q, zz in ((1.03, 0), (1, hh * .9), (.93, hh)) for j in range(n)]; m.add(v, [[i * n + j, i * n + (j + 1) % n, i * n + n + (j + 1) % n, i * n + n + j] for i in range(2) for j in range(n)] + [[2 * n + j for j in range(n)]], [tone * rnd(.8, 1.1) for _ in v]); z0 += hh * .97
far = m.obj('Far')

# ---- 配置 ----
place = []; protos = {}
def put(o, x, y, z=None, yaw=0., s=1., tilt=(0, 0), keep=False):
    zz = hz(x, y) if z is None else z; place.append([o.name, x, y, zz, yaw, s, tilt[0], tilt[1]]); protos[o.name] = o
put(ship, -9, 4, hz(-9, 4) - 1.1, .62, 1, (.0, -.21)); put(house, -13.5, -39, None, .55); put(whale, 33, 14, None, -.55, 1.0); put(bp, 5.4, -22.5, None, -.3); put(bt, 0, 53, None, 0); put(je, 21, -33, 0, .0); put(ramp, 21, -33, 0, .0); put(je, 10.5, 41.5, 0, .75, 1); put(boat, 23.2, -25, None, .2)
for x, y, yaw, t in ((-20, -20, .7, .5), (14, 17, 2.2, .7), (-3, 33, 4, .4)): put(anchor, x, y, hz(x, y) - .35, yaw, rnd(.9, 1.3), (t, rnd(-.3, .3)))
for x, y, yw in ((-5.5, -48, 2.6), (-9.2, -33.5, .4), (4.2, -26, 1.7), (18.9, -40.5, .2), (22.4, -22.4, 1.8), (13.6, -8, 3.0), (3.8, 47.6, 2.2), (-3.4, 48.6, .8)): put(lamp, x, y, None, yw)
for _ in range(900):
    x, y = rnd(-72, 72), rnd(-78, 74); d = dpath(x, y); i, j = int((x - G[0]) / step), int((y - G[0]) / step); zz, s_ = hz(x, y), slope[j, i]
    if d < 3 or math.hypot(x + 9, y - 4) < 13 or math.hypot(x + 13.5, y + 39) < 7.5 or math.hypot(x - 33, y - 14) < 11 or abs(x - 21) < 4 and -44 < y < -18 or math.hypot(x, y - 52) < 8 or math.hypot(x - 8, y - 44) < 8 or math.hypot(x - 23, y + 20) < 7: continue
    k = random.random()
    if k < .055 and s_ < .5: put(rocks[1 if random.random() < .7 else 2], x, y, None, rnd(0, 6), rnd(.7, 1.35))
    elif k < .20: put(rocks[random.choice((0, 3, 3, 4))], x, y, None, rnd(0, 6), rnd(.5, 1.4))
    elif k < .29 and s_ < .4 and zz < 3: put(random.choice(corals), x, y, None, rnd(0, 6), rnd(.6, 1.15))
    elif k < .32 and zz < 1 and s_ < .3: put(mp, x, y, None, rnd(0, 6), rnd(.8, 1.4), (rnd(-.25, .25), rnd(-.25, .25)))
gr = []
for _ in range(90000):
    x, y = rnd(-74, 74), rnd(-80, 76); i, j = int((x - G[0]) / step), int((y - G[0]) / step); s_ = slope[j, i]; zz = hz(x, y); f = N3(x * .09, y * .09, 1) + .5 * N3(x * .3, y * .3, 7)
    if s_ < .55 and dpath(x, y) > 1.9 + N3(x * .4, y * .4, 0) and random.random() < (.10 + max(0, f) * 1.5 if zz < .8 else .5 + f) * .5: gr.append([round(x, 2), round(y, 2), round(zz, 2), round(rnd(0, 6.28), 2), round(rnd(.6, 1.35), 2)])
print('草', len(gr), '物', len(place), '地形', len(vs))
marks = dict(start=[0, -64], camp=[-9.5, -45], bell=[5.4, -22.5], great=[0, 53], board=[23.2, -24.5], dock=[4.5, 36.5], tide=TIDE, ghosts=[[-3, 13.5], [28, 4], [-19, -27]], crabs=[[11, -4], [14, 10], [26, 10], [3, 22], [20, -10]], path=path_pts)
for v in ('start', 'camp', 'bell', 'great', 'board', 'dock'): marks[v].append(round(hz(*marks[v]), 3))
for v in ('ghosts', 'crabs'): [q.append(round(hz(*q[:2]), 3)) for q in marks[v]]
json.dump(dict(place=place, grass=gr, marks=marks), open(OUT + '/land.json', 'w')); far.hide_render = False
sc['land'] = json.dumps(dict(place=place, marks=marks, protos=list(protos))); bpy.ops.wm.save_as_mainfile(filepath=OUT + '/land.blend')
