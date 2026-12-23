"""舟屋根の家と巻き貝の丘。明るい厚塗り + 茶のペン線の画風。 home.py [幅]"""
from common import *
import sys
from mathutils import Euler
random.seed(5); np.random.seed(5); reset(); sc = bpy.context.scene; ob = bpy.data.objects; rnd = random.uniform
N3 = lambda *p: noise.noise(Vector(p)); C = lambda h: hexc(h); A = lambda *p: np.array(p, float)
def mix(a, b, t): t = min(max(t, 0), 1); return a * (1 - t) + b * t
def nm(v): v = np.asarray(v, float); return v / (np.linalg.norm(v) + 1e-12)
def ss(a, b, x): t = min(max((x - a) / (b - a), 0), 1); return t * t * (3 - 2 * t)
SUN = nm([-.55, -.62, .85])
def outward(o):
    import bmesh; b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.recalc_face_normals(b, faces=b.faces[:]); b.to_mesh(o.data); b.free(); o.data.shade_smooth()
class B:
    """形をためる。色と、陰影に使う向き(N)を頂点ごとに持つ"""
    def __init__(s): s.v, s.f, s.c, s.n = [], [], [], []
    def add(s, v, f, c, n=None): k = len(s.v); s.v += [tuple(p) for p in v]; s.f += [tuple(i + k for i in q) for q in f]; s.c += np.broadcast_to(c, (len(v), 3)).tolist(); s.n += [(0, 0, 0)] * len(v) if n is None else np.broadcast_to(n, (len(v), 3)).tolist()
    def grid(s, P, col, close=False, n=None):
        """P[j][i] の格子面。colは色か (j,i,p)->色"""
        J, I_ = len(P), len(P[0]); v = [p for r in P for p in r]; c = [col(j, i, P[j][i]) for j in range(J) for i in range(I_)] if callable(col) else col; s.add(v, [[j * I_ + i, j * I_ + (i + 1) % I_, (j + 1) * I_ + (i + 1) % I_, (j + 1) * I_ + i] for j in range(J - 1) for i in range(I_ if close else I_ - 1)], c, n)
    def tube(s, pts, rad, col, n=10, ridge=0., k=5, cap=True):
        pts = np.array(pts, float); T = np.gradient(pts, axis=0); up = A(.2, .3, .93); sd = rnd(0, 50); P = []; Cc = []
        for i, p in enumerate(pts):
            d = nm(T[i]); x = nm(np.cross(d, up)); y = np.cross(x, d); up = y; r = rad[i] if np.ndim(rad) else rad; row, cr = [], []
            for q in range(n): a = q / n * math.tau; g = abs(math.sin(a * k + sd + i * .22 + 1.5 * N3(i * .3, a, sd))) ** .6; row.append(p + (x * math.cos(a) + y * math.sin(a)) * r * (1 + ridge * (g - .6) + ridge * .8 * N3(math.cos(a) * 1.5, math.sin(a) * 1.5 + i * .25, sd))); cr.append(np.array(col) * ((.55 + .6 * g) if ridge else 1) * (1 + .12 * N3(i * .5, q, sd)))
            P.append(row); Cc.append(cr)
        s.grid(P, lambda j, i, p: Cc[j][i], True)
        if cap: k0 = len(s.v) - n; s.f.append(tuple(k0 + q for q in range(n)))
    def box(s, c, sz, col, rot=(0, 0, 0), wob=.03):
        R = np.array(Euler(rot).to_matrix()); v = [A(*c) + R @ (A(x, y, z) * sz / 2 * (1 + rnd(-wob, wob))) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
        for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)): s.add([v[i] for i in f], [[0, 1, 2, 3]], np.array(col) * rnd(.93, 1.06), nm(sum(v[i] for i in f) / 4 - A(*c)))
    def leaf(s, p, d, l, w, col, n, bend=.25, fold=0.):
        d = nm(d); x = nm(np.cross(d, n)); u = np.cross(x, d); m = p + d * l * .45 + u * l * .10; e = p + d * l - np.array([0, 0, l * bend]); s.add([p, m - x * w, m + x * w, e, m - u * fold * w], [[0, 1, 4], [0, 4, 2], [1, 3, 4], [4, 3, 2]], [col * .72, col, col, col * 1.12, col * .82], n)
    def obj(s, name, smooth=True):
        o = mesh(name, s.v, s.f, smooth=smooth); name in ('Leaves', 'Grass', 'Ground', 'Far') or outward(o); paint(o, np.clip(np.array(s.c), 0, 1)); g = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('normal', g); g = g.reshape(-1, 3); n = np.array(s.n); z = np.abs(n).sum(1) < 1e-6; n[z] = 0; a = o.data.attributes.new('Nrm', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', n.ravel()); fl = o.data.attributes.new('flat', 'FLOAT', 'POINT'); fl.data.foreach_set('value', (z & (not smooth)).astype(float)); return o

# ---- 地面: 丘と小道 ----
PATH = [A(9.5, -13), A(6.6, -9.4), A(4.4, -6.6), A(1.9, -4.4), A(.8, -2.4)]; SIDE = [A(3.6, -5.8), A(-1.5, -8.2), A(-6, -13)]
def dseg(p, L): return min(np.linalg.norm(p - (a + (b - a) * min(max(np.dot(p - a, b - a) / np.dot(b - a, b - a), 0), 1))) for a, b in zip(L, L[1:]))
def ghx(x, y):
    z = 3.3 * (1 - ss(3.5, 13.5, math.hypot(x * .85 - .2, y - 2.5))) + .55 * N3(x * .13, y * .13, 2) + .16 * N3(x * .5, y * .5, 3); z += 2.6 * ss(-4, -13, x) * ss(-7, 2, y) - 1.7 * ss(8, 20, x) - .16 * max(0, -8 - y) - 4 * ss(12, 26, y); return z - .10 * (1 - ss(.5, 1.0, min(dseg(A(x, y), PATH), dseg(A(x, y), SIDE) + .25)))
XS, YS = np.linspace(-22, 24, 300), np.linspace(-17, 26, 280); Z = np.array([[ghx(x, y) for x in XS] for y in YS])
def gz(x, y): i = min(max((x - XS[0]) / (XS[1] - XS[0]), 0), 298.99); j = min(max((y - YS[0]) / (YS[1] - YS[0]), 0), 278.99); a, b = int(i), int(j); u, v = i - a, j - b; return (Z[b, a] * (1 - u) + Z[b, a + 1] * u) * (1 - v) + (Z[b + 1, a] * (1 - u) + Z[b + 1, a + 1] * u) * v
GL, GM, GD, GT = C('#c6e04e'), C('#8cc845'), C('#559f43'), C('#2f7d5a')
def gcol(x, y): g = N3(x * .22, y * .22, 4) + .55 * N3(x * .75, y * .75, 6); return mix(mix(GM, GL, g * 1.8 + .45), GD, -g * 1.5 - .12)
def isp(x, y): return min(dseg(A(x, y), PATH) - .85, dseg(A(x, y), SIDE) - .62) + .30 * N3(x * 1.1, y * 1.1, 8)
g = B()
def terr(j, i, p): x, y = p[0], p[1]; q = isp(x, y); n = N3(x * 1.6, y * 1.6, 1) + .6 * N3(x * 5, y * 3, 2); pc = mix(mix(C('#f3cf77'), C('#fbe6a6'), n * 1.4 + .3), C('#c98f4c'), -n * 1.5 - .1); pc = mix(pc, C('#a06a3c'), .65 * math.exp(-((q + .10) / .10) ** 2)); return mix(pc, gcol(x, y) * .92, ss(-.10, .04, q))
g.grid([[A(x, y, Z[j, i]) for i, x in enumerate(XS)] for j, y in enumerate(YS)], terr); g.obj('Ground')
b = B()      # 草の束。地面と同じ陰影で、面をにぎわせる
HO = A(-1.2, 2.2)
def tuft(x, y, s, col, n=7, sp=.5): 
    z = gz(x, y)
    for _ in range(n): a = rnd(0, math.tau); d = A(math.cos(a) * sp, math.sin(a) * sp - .1, 1.); w = rnd(.7, 1.2); b.leaf(A(x + math.cos(a) * .06, y + math.sin(a) * .06, z - .03), d, s * w, s * .085, col * rnd(.82, 1.18), nm(A(math.cos(a) * .25, math.sin(a) * .25 - .1, 1)), .22)
cnt = 0
while cnt < 15000:
    x, y = rnd(-15, 17), rnd(-15, 13); q = isp(x, y)
    if q < .06 or math.hypot((x - HO[0]) / 3.6, (y - HO[1]) / 3) < 1: continue
    cnt += 1; e = q < .4; d = N3(x * .5, y * .5, 33); tuft(x, y, rnd(.13, .24) * (1.5 if e else 1) * (1.6 if d > .35 else 1), mix(gcol(x, y), GD if e or d > .35 else GL, rnd(0, .55)), 4)
b.obj('Grass')

# ---- 家: ひっくり返した舟が屋根 ----
h = B(); hz_ = gz(HO[0], HO[1]) - .05; YAW = -.18; cs_, sn_ = math.cos(YAW), math.sin(YAW); W3 = lambda x, y, z: A(HO[0] + x * cs_ - y * sn_, HO[1] + x * sn_ + y * cs_, hz_ + z)   # 正面は-Y、棟はX方向
hl, hw = 3.0, 1.95
def wall(p0, p1, n=16, z1=2.9):  # 漆喰 + 腰の石積み
    P = []
    for j in range(9): t = j / 8; P.append([W3(*(np.array(p0) * (1 - i / n) + np.array(p1) * (i / n)), -.4 + (z1 + .4) * t) + A(0, 0, 0) for i in range(n + 1)])
    h.grid(P, lambda j, i, p: mix(mix(C('#b9d3d6'), C('#efe9d2'), .5 + N3(p[0] * 1.2, p[2] * 1.2, 1) * 1.3 + j * .04), C('#8d97b8'), .5 - j * .14))
for a_, b_ in (((-hl, -hw), (hl, -hw)), ((hl, -hw), (hl, hw)), ((hl, hw), (-hl, hw)), ((-hl, hw), (-hl, -hw))): wall(a_, b_)
TW, TD = C('#a5683f'), C('#7b4a3a')
def beam(p, q, w=.17, col=TW): h.tube([W3(*(np.array(p) * (1 - t) + np.array(q) * t)) + A(0, 0, .03 * N3(t * 3, p[0], p[2])) for t in np.linspace(0, 1, 6)], w * .6, col * rnd(.85, 1.1), 7, .22, 3)
for x in (-hl, -1.55, -.05, 1.12, hl): beam((x, -hw - .04, -.2), (x + (.05 if x < 0 else -.03), -hw - .04, 2.9), .19)
beam((-hl - .15, -hw - .07, .62), (-.05, -hw - .07, .58), .17); beam((1.1, -hw - .07, .6), (hl + .15, -hw - .07, .64), .17); beam((-hl - .1, -hw - .05, 2.72), (hl + .1, -hw - .05, 2.72), .22)
for y in (-hw, 0, hw): beam((hl + .04, y, -.2), (hl + .04, y, 2.4), .18)
beam((hl + .06, -hw, .62), (hl + .06, hw, .62)); beam((-2.95, -hw - .05, .7), (-1.6, -hw - .05, 2.2), .12); beam((1.2, -hw - .05, 2.2), (1.75, -hw - .05, .7), .1)
for k in range(95):   # 石
    sd = random.random() < .68; x = rnd(-hl, hl); (sd and -.1 < x < 1.15) or (lambda c_: h.box(c_, (rnd(.26, .5), rnd(.2, .3), rnd(.17, .28)), mix(C('#cdbfa4'), C('#8f86a0'), rnd(0, .85)), (rnd(-.1, .1), rnd(-.1, .1), YAW + rnd(-.15, .15) + (0 if sd else 1.57)), .16))(W3(x, -hw - .07, rnd(-.35, .46)) if sd else W3(hl + .07, rnd(-hw, hw), rnd(-.6, .46)))
def window(x, z, w, hh, side=False):
    f = (lambda u, v, d: W3(x + u, -hw - .05 - d, z + v)) if not side else (lambda u, v, d: W3(hl + .05 + d, x + u, z + v)); h.grid([[f(u, v, .03) for u in np.linspace(-w / 2, w / 2, 5)] for v in np.linspace(-hh / 2, hh / 2, 5)], lambda j, i, p: mix(C('#ffd77a'), C('#7d6fa8'), .25 + .5 * abs(j / 4 - .3) + .2 * (i % 2)))
    for u in (-w / 2, 0, w / 2): h.tube([f(u, -hh / 2 - .06, .07), f(u, hh / 2 + .06, .07)], .055 if u else .028, C('#c4473a') if u else TD, 6)
    for v in (-hh / 2, 0, hh / 2): h.tube([f(-w / 2 - .06, v, .07), f(w / 2 + .06, v, .07)], .055 if v else .028, C('#c4473a') if v else TD, 6)
    bx = f(0, -hh / 2 - .2, .18); h.box(bx, (w * 1.2, .26, .2) if not side else (.26, w * 1.2, .2), TW, (0, 0, YAW))
    for _ in range(26): p = f(rnd(-w * .58, w * .58), -hh / 2 - .08, rnd(.08, .28)); a = rnd(0, 6.28); fl = random.random() < .42; h.leaf(p, A(math.cos(a), math.sin(a) - .5, rnd(.2, 1)), rnd(.13, .22), .05, C(random.choice(('#f05a5a', '#ffd34f', '#ff9ac0'))) if fl else mix(GM, GT, rnd(0, .8)), nm(A(0, -.6, .8)))
window(-2.28, 1.52, 1.02, 1.12); window(-.82, 1.52, 1.0, 1.1); window(2.08, 1.55, 1.1, 1.08); window(.0, 1.5, .8, .8, True)
P = [[W3(.53 + .47 * u, -hw - .06, v * (1.72 + .24 * math.sqrt(max(0, 1 - u * u)))) for u in np.linspace(-1, 1, 11)] for v in np.linspace(0, 1, 5)]; h.grid(P, lambda j, i, p: C('#8a5638') * (.7 if i % 2 else 1.1))
h.tube([W3(.53 + .56 * u, -hw - .12, zz) for u, zz in [(-1, 0), (-1, .9), (-1, 1.7), (-.72, 1.98), (-.3, 2.13), (.3, 2.13), (.72, 1.98), (1, 1.7), (1, .9), (1, 0)]], .10, TW * 1.1, 7, .2, 3); h.tube([W3(.85, -hw - .16, .95), W3(.85, -hw - .22, .85)], .04, C('#e8b84a'), 6)
# 舟の屋根: うねる船底を、重なる板で葺く
RL, RW, RH = 4.35, 2.70, 2.55
def keel(u): return 2.75 + RH * (1 - .10 * u * u) + 1.25 * max(0, u) ** 3 + .55 * max(0, -u) ** 3 + .10 * math.sin(u * 5)      # 棟の反り
def roof(u, v, d=0.):   # u:-1..1 船尾..船首 v:0棟..1軒
    w = RW * (1 - abs(u) ** 3.2 * .86) + .05; y = w * (v ** .82); z = keel(u) - (keel(u) - 2.42 - .75 * abs(u) ** 2.4) * v ** 1.75 + .06 * math.sin(u * 9 + v * 3); n = nm(A(.15 * u, .55 + .4 * v, 1.2 - v)); return A(u * RL + .2, y + n[1] * d, z + n[2] * d)
ROW = 11
for sd in (-1, 1):
    for r in range(ROW):
        v0, v1 = r / ROW, (r + 1.38) / ROW; NU = 222; P0, P1 = [], []
        for i in range(NU + 1):
            u = -1 + 2 * i / NU; pl = i // 18; jag = .34 / ROW * N3(pl * 3.1, r * 5.3, 1) + .20 / ROW * N3(i * .55, r * 3.3, 7); a = roof(u, v0, .02); q = roof(u, min(v1 + jag, 1.10), .13 + .03 * N3(pl, r, 3)); P0.append(W3(a[0], sd * a[1], a[2])); m_ = roof(u, (v0 + v1) / 2, .10); P1.append((W3(m_[0], sd * m_[1], m_[2]), W3(q[0], sd * q[1], q[2]), W3(q[0], sd * (q[1] - .02), q[2] - .10)))
        tone = lambda j, i, p, r=r: mix(mix(C('#ffe08a'), C('#eab45a'), .5 + .9 * N3(i // 18 * 2.7, r * 3.7, 9) + .75 * N3(i * .47, r * 9.1, j * .25)), C('#b57fae'), (.0, .10, .55, .95)[j] * .8 + .34 * N3(p[0] * .9, p[2] * 1.2, 5) + (.30 if i % 18 == 0 else 0)) * (1, 1.05, .98, .55)[j]
        RR = [P0, [q[0] for q in P1], [q[1] for q in P1], [q[2] for q in P1]]; h.grid(RR, tone, n=[nm(nm(p - W3(-RL + .2 + 2 * RL * i / NU, 0, 1.7)) + A(.22 * N3(i // 18 * 1.9, r * 2.3, 4), 0, .25 - .5 * (j == 3) * 4)) for j, row in enumerate(RR) for i, p in enumerate(row)])
kp = [W3(u * RL + .2, 0, keel(u) + .10) for u in np.linspace(-1, 1, 26)]; h.tube([W3(-RL - .1, 0, 2.7)] + kp + [W3(RL + .55, 0, keel(1) + .55), W3(RL + .75, 0, keel(1) + 1.15), W3(RL + .52, 0, keel(1) + 1.6), W3(RL + .18, 0, keel(1) + 1.52)], [.2] + [.21] * 26 + [.2, .17, .13, .09], TW * 1.05, 10, .25, 4)
for sd in (-1, 1): h.tube([W3(p[0], sd * p[1], p[2] - .05) for p in (roof(u, 1.02, .05) for u in np.linspace(-1, 1, 30))], .12, TD * 1.2, 7, .25, 3)
cx, cy = -1.7, .45      # 煙突
for r in range(7):
    for k in range(6): a = k / 6 * math.tau + r * .5; h.box(W3(cx + .33 * math.cos(a), cy + .33 * math.sin(a), 4.45 + r * .26), (.34, .26, .25), mix(C('#c9c2b6'), C('#8c86a6'), rnd(0, .9)), (0, 0, a + 1.57), .12)
h.tube([W3(cx, cy, 6.2), W3(cx, cy, 6.35), W3(cx, cy, 6.8)], [.5, .44, .05], C('#e0704f'), 9)
for i, (x, z) in enumerate(((-.2, 2.45), (1.3, 2.42), (1.62, 2.2), (3.2, 2.5))):    # 吊るした硝子玉
    p = W3(x, -RW + .15, z - .25); h.tube([p + A(0, 0, .5), p], .014, TD, 4, cap=False); h.grid([[p + A(0, 0, -.17) + .17 * A(math.sin(b_) * math.cos(a), math.sin(b_) * math.sin(a), math.cos(b_)) for a in np.linspace(0, math.tau, 11)[:-1]] for b_ in np.linspace(.05, 3.1, 8)], (C('#5cc8c0'), C('#ffb04f'), C('#6fb0e8'), C('#9ad86a'))[i], True)
house = h.obj('House')
s = B()      # 石段と丸太
for k in range(4): y = -hw - .5 - k * .42; s.box(W3(.55, y, .02 - k * .17), (1.9 + k * .22, .5, .22), mix(C('#dcd3c0'), C('#a79fb8'), rnd(.1, .5)), (0, 0, YAW + rnd(-.04, .04)), .05)
for t in np.linspace(.16, .86, 7):
    L = [PATH[0]] + PATH[1:]; f = t * (len(L) - 1); i = int(f); p = L[i] * (1 - f + i) + L[i + 1] * (f - i); d = nm(L[i + 1] - L[i]); x = A(-d[1], d[0]); s.tube([A(*(p + x * u), gz(*(p + x * u)) + .05) for u in np.linspace(-1.05, 1.05, 7)], .115 * rnd(.9, 1.2), C('#c08a55'), 8, .25, 4)
def rock(x, y, r, col='#d9cdb4'):
    z = gz(x, y); sd = rnd(0, 99); P = []
    for j in range(8):
        b_ = j / 7 * 1.75; P.append([A(x, y, z - .08 * r) + r * A(math.sin(b_) * math.cos(a), math.sin(b_) * math.sin(a), math.cos(b_) * .78) * (1 + .5 * N3(math.sin(b_) * math.cos(a) * 1.3 + sd, math.sin(b_) * math.sin(a) * 1.3, math.cos(b_) * 1.3)) for a in np.linspace(0, math.tau, 14)[:-1]])
    s.grid(P, lambda j, i, p: mix(mix(C(col), C('#fff3d2'), N3(*(p * 1.7)) + .3), C('#8d7f9c'), j / 7 * .75), True)
for x, y, r in ((-4.9, -4.3, .55), (-4.2, -4.8, .35), (-7.4, -7, .8), (-6.4, -7.7, .42), (6.4, -5.7, .5), (7.1, -6.3, .33), (2.1, -8.3, .42), (2.8, -8.8, .28), (-1.5, -10.3, .5), (8.8, -9.1, .55), (4.5, -10.8, .36), (-3.1, -6.5, .26), (10.6, -5.2, .7), (5.0, -3.6, .3), (-9.7, -8.4, .7)): rock(x, y, r)
k = 0
while k < 620:   # 小道の敷石と砂利
    x, y = rnd(-7, 11), rnd(-14, -2.4); q_ = isp(x, y)
    if q_ > .08 or (q_ < -.25 and random.random() < .78): continue
    k += 1; r = rnd(.05, .13) if q_ < -.25 else rnd(.07, .2); a0 = rnd(0, 6); z = gz(x, y); m = random.choice((5, 6, 7)); cc = mix(C('#fff0c4'), mix(C('#c99a62'), C('#a58fae'), rnd(0, 1)), rnd(0, .8)); s.add([A(x + r * math.cos(a0 + i / m * math.tau) * 1.25 * f, y + r * math.sin(a0 + i / m * math.tau) * f, z + zz) for f, zz in ((1, -.02), (.92, r * .3)) for i in range(m)], [[i, (i + 1) % m, m + (i + 1) % m, m + i] for i in range(m)] + [[m + i for i in range(m)]], [cc * .55] * m + [cc] * m)
s.obj('Stones')

# ---- 巻き貝の丘 ----
q = B(); Sc = A(-7.0, 9.0, gz(-7.0, 9.0) + 5.0); turns = 3.3; ax = nm(A(.42, -.88, .22)); e1 = nm(np.cross(ax, A(0, 0, 1))); e2 = np.cross(e1, ax); P = []; NA = 170
for i in range(NA + 1):
    t = i / NA * turns; R = 7.0 * math.exp(-.62 * t); a = -.5 - t * math.tau * .999; cen = Sc + (e1 * math.cos(a) + e2 * math.sin(a)) * R * .62 + ax * (1.05 * (6.6 - R) * .5); rr = R * .50; T = nm(-e1 * math.sin(a) + e2 * math.cos(a)); o_ = nm(cen - Sc - ax * np.dot(cen - Sc, ax)); P.append([cen + (o_ * math.cos(b_) + ax * math.sin(b_)) * rr * (1 + .045 * math.sin(i * .95) + .05 * abs(math.sin(b_ * 3.5))) for b_ in np.linspace(0, math.tau, 25)[:-1]])
q.grid(P, lambda i, k, p: mix(mix(mix(C('#ffe9c9'), C('#f3a98f'), .5 + .5 * math.sin(k / 24 * math.tau * 2 + 1)), C('#c98bb4'), .35 + .5 * N3(i * .07, k * .3, 2)), C('#8f6a94'), .8 * max(0, math.sin(i * .95)) ** 5 + .3 * (k % 6 == 0)), True); q.obj('Shell')

# ---- 木と蔦 ----
t = B(); lf = B()
def branch(p, d, L, r, dep, tips, tw=.33, ds=0.):
    pts = [np.array(p)]; d = nm(d); n = 9
    for i in range(n): d = nm(d + A(rnd(-tw, tw), rnd(-tw, tw), rnd(-tw * .6, tw * .75) - ds)); pts.append(pts[-1] + d * L / n)
    t.tube(pts, np.linspace(r, r * .56, n + 1), C('#c99a63'), 16 if dep == 0 else 10, .32 if dep < 2 else .2, 5 if dep == 0 else 3); tips.append((pts[-1], d, dep))
    if dep < 3:
        for k in range(3 if dep else 4): a = rnd(0, math.tau); i = random.choice((6, 7, 8, 9)); branch(pts[i], d + A(math.cos(a), math.sin(a), .25) * rnd(.6, 1.05), L * rnd(.58, .78), r * .5, dep + 1, tips, tw, ds)
def crown(c, R, n, cols, sz=.36, sq=.72):
    c = np.array(c)
    for _ in range(n):
        d = nm(np.random.normal(size=3)); d[2] = abs(d[2]) * .9 - .22 if random.random() < .8 else d[2]; d = nm(d); rr = rnd(.72, 1.04) * (1 + .22 * N3(*(d * 2.2 + c))); p = c + d * A(R, R, R * sq) * rr; l_ = np.dot(d, SUN) * .5 + .5 + .30 * N3(*(p * 1.1)) + (rr - .9) * .9; col = mix(cols[2], cols[1], l_ * 2.1 - .35) if l_ < .62 else mix(cols[1], cols[0], (l_ - .62) * 3.6); a = np.random.normal(size=3) * .75 + d * .8 + A(0, 0, -.45); lf.leaf(p, a, sz * rnd(.7, 1.25), sz * .24, col * rnd(.9, 1.1), d, .2, .2)
LC = (C('#dff06a'), C('#6fc04a'), C('#1f6a5c')); AC = (C('#ffe27a'), C('#f09a4a'), C('#a5476a'))
tips = []; branch(A(-10.6, 1.6, gz(-10.6, 1.6) - .4), A(.05, -.05, 1), 5.6, .85, 0, tips, .30)
for p, d, dp in tips: dp >= 2 and random.random() < .8 and crown(p + d * .25, rnd(1.1, 1.7), 330, LC, .40)
tips = []; branch(A(8.9, 4.6, gz(8.9, 4.6) - .3), A(-.32, .05, 1), 3.5, .42, 0, tips, .36)
for p, d, dp in tips: dp >= 2 and random.random() < .8 and crown(p, rnd(.8, 1.2), 230, AC, .32)
for a in np.linspace(0, math.tau, 8)[:-1]: t.tube([A(-10.6, 1.6, 0) + A(math.cos(a) * r_, math.sin(a) * r_, 0) + A(0, 0, gz(-10.6 + math.cos(a) * r_, 1.6 + math.sin(a) * r_) + zz) for r_, zz in ((.3, 1.3), (.75, .55), (1.3, .16), (2.0, .04), (2.6, -.12))], [.45, .36, .26, .16, .06], C('#c99a63'), 9, .3, 3)
def ivy(pts, n, w=.3, cols=LC):
    pts = np.array(pts)
    for _ in range(n): f = rnd(0, len(pts) - 1.001); i = int(f); p = pts[i] * (1 - f + i) + pts[i + 1] * (f - i) + np.random.normal(0, w * .4, 3); d = nm(np.random.normal(size=3) + A(0, -.8, .4)); lf.leaf(p, d + A(0, 0, -.5), rnd(.15, .26), .075, mix(cols[2], mix(cols[1], cols[0], rnd(-.4, 1)), rnd(.35, 1.1)), nm(d + SUN), .2, .2)
ivy([W3(-3.1, -1.9, .1), W3(-3.15, -2.0, 1.4), W3(-2.9, -2.6, 2.35), W3(-1.9, -2.55, 2.7), W3(-1.2, -2.2, 3.4)], 330); ivy([W3(3.2, -1.6, .1), W3(3.3, -1.7, 1.5), W3(3.3, -2.1, 2.5)], 190); ivy([Sc + A(-3, -1.5, 2.2), Sc + A(-1, -1.6, 3.4), Sc + A(1.4, -1.3, 2.9), Sc + A(3, -1.4, 1.2)], 560, .7)
def bush(x, y, R, cols=LC, n=420): crown(A(x, y, gz(x, y) + R * .35), R, n, cols, .30, .8)
for x, y, R in ((-5.4, -.6, .8), (-4.9, .4, .9), (3.6, .1, .75), (4.7, 1.2, 1.0), (7.0, 1.0, .8), (-8.2, -1.2, 1.0), (10.6, 1.9, 1.2), (-11.6, -3.6, 1.3), (6.1, 3.4, 1.1)): bush(x, y, R)
# 手前の草花
def fern(x, y, s_, col=None):
    z = gz(x, y)
    for k in range(9):
        a = k / 9 * math.tau + rnd(-.2, .2); d = A(math.cos(a), math.sin(a), 0); cc = col if col is not None else mix(C('#4aa84a'), C('#1f7a5e'), rnd(0, 1)); L = s_ * rnd(.8, 1.2); pr = None
        for i in range(9): u = i / 8; p = A(x, y, z) + d * L * u + A(0, 0, L * (1.25 * u - 1.15 * u * u)); [lf.leaf(p, np.cross(d, A(0, 0, 1)) * sd + d * .55, L * .30 * (1 - u * .75), L * .055, cc * rnd(.85, 1.25) * (1 + .3 * u), nm(d * .4 + A(0, -.2, 1)), .25) for sd in (-1, 1)]
def broad(x, y, s_, n=8):
    z = gz(x, y)
    for k in range(n): a = k / n * math.tau + rnd(-.3, .3); lf.leaf(A(x, y, z), A(math.cos(a), math.sin(a), rnd(.5, 1.3)), s_ * rnd(.8, 1.2), s_ * .22, mix(C('#8fd24a'), C('#2a8a5a'), rnd(0, 1)), nm(A(math.cos(a) * .4, math.sin(a) * .4 - .2, 1)), .3, .35)
def flower(x, y, s_, col):
    z = gz(x, y) + s_ * rnd(1.4, 2.4); c = A(x, y, z); t.tube([A(x, y, gz(x, y)), c], .012, GD, 4); [lf.leaf(c, A(math.cos(a), math.sin(a) - .35, .45), s_ * .55, s_ * .17, col * rnd(.92, 1.08), nm(A(0, -.5, .9)), .1) for a in np.linspace(0, math.tau, 6)[:-1]]; lf.leaf(c + A(0, -.03, .02), A(0, -.4, 1), s_ * .2, s_ * .1, C('#ffb52e'), nm(A(0, -.5, .9)))
for x, y, z in ((-6.6, -8.0, 1.3), (-2.9, -9.9, 1.1), (6.6, -8.8, 1.0), (.6, -10.6, .8), (-5.2, -6.0, .8), (10.4, -8.0, .75), (-3.7, -2.6, .55), (3.6, -3.0, .5), (-10.6, -6, 1)): fern(x, y, z)
for x, y, z in ((-4.9, -9.2, 1.0), (-7.6, -6.6, .9), (5.2, -9.9, .8), (-1.9, -8.9, .6), (7.8, -5.4, .7), (.9, -11.4, .6), (5.8, -11.9, .7), (-5.8, -5.3, .55), (9.2, -4.0, .5), (12, -9.6, .8), (-2.8, -11.6, .6)): broad(x, y, z)
for _ in range(430):
    cx_, cy_, col = random.choice(((-6.5, -8.8, '#ff9fb0'), (-4.6, -3.2, '#ffffff'), (4.2, -8.9, '#ffd34f'), (2.6, -10.8, '#ffffff'), (6.8, -4.2, '#f7a0d0'), (9.6, -6.9, '#ff7a5a'), (-2.4, -4.1, '#ffd34f'), (-9, -5, '#b79cff'))); x, y = random.gauss(cx_, .75), random.gauss(cy_, .5); isp(x, y) > .1 and flower(x, y, rnd(.16, .30), C(col))
# 櫂の柵、錨、水瓶、道しるべ
for k in range(7):
    x, y = 4.5 + k * .95, -1.6 - k * .28 + .15 * math.sin(k); z = gz(x, y); tl = rnd(-.14, .14); t.tube([A(x, y, z - .2), A(x + tl * .7, y, z + .8)], .05, C('#c79a63'), 7, .1); t.grid([[A(x + tl * (.7 + v * .6) + w * u, y + .015, z + .75 + v * .62) for u in np.linspace(-1, 1, 5)] for v, w in ((0, .05), (.2, .12), (.5, .15), (.85, .13), (1, .05))], lambda j, i, p, c_=random.choice(('#e9b765', '#d98a5a', '#8fc0b8')): C(c_) * (1 - .12 * abs(i - 2)))
t.tube([A(4.4 + u * 6.0, -1.62 - u * 1.75, gz(4.4 + u * 6.0, -1.62 - u * 1.75) + .55 - .10 * abs(math.sin(u * 6 * math.pi))) for u in np.linspace(0, 1, 40)], .035, C('#f0dcae'), 6)
an = A(-3.55, -3.7, gz(-3.55, -3.7)); R0 = np.array(Euler((.25, .35, .5)).to_matrix()); T_ = lambda L: [an + R0 @ A(*p) for p in L]; t.tube(T_([(0, 0, .2), (0, 0, 2.0)]), .09, C('#7f8aa8'), 9); t.tube(T_([(-.55, 0, 1.62), (.55, 0, 1.62)]), .07, C('#b5653f'), 8, .1); t.tube(T_([(.85 * math.sin(a), 0, 1.0 - .85 * math.cos(a)) for a in np.linspace(-1.3, 1.3, 13)]), [.03, .06, .08, .09, .1, .1, .1, .1, .1, .09, .08, .06, .03], C('#7f8aa8'), 8); t.tube(T_([(.17 * math.sin(a), 0, 2.15 + .17 * math.cos(a)) for a in np.linspace(0, 6.28, 13)]), .035, C('#7f8aa8'), 6, cap=False); ivy(T_([(0, -.05, .2), (.03, -.08, 1.6)]), 90, .14)
for x, y, s_ in ((-2.35, -1.35, .55), (-2.95, -1.5, .4)):
    z = gz(x, y); t.grid([[A(x + r * s_ * math.cos(a), y + r * s_ * math.sin(a), z + zz * s_) for a in np.linspace(0, math.tau, 17)[:-1]] for r, zz in ((.35, 0), (.62, .35), (.66, .7), (.42, 1.12), (.36, 1.2), (.48, 1.3), (.40, 1.3), (.3, 1.1))], lambda j, i, p: mix(C('#e8a05a'), C('#9a5a6a'), .5 + N3(*(p * 3)) - (.5 if j in (1, 5) else 0)), True)
x, y = 8.3, -7.6; z = gz(x, y); t.tube([A(x, y, z - .2), A(x + .05, y, z + 1.7)], .075, C('#b98752'), 8, .25, 3); t.tube([A(x - .1, y - .1, z + 1.32), A(x + .5, y - .12, z + 1.38), A(x + .95, y - .12, z + 1.34)], [.17, .19, .03], C('#e3b36c'), 8, .15); t.tube([A(x + .15, y - .12, z + .98), A(x - .4, y - .13, z + .92), A(x - .72, y - .12, z + .9)], [.13, .14, .03], C('#d79a5c'), 8, .15)
t.obj('Wood'); lf.obj('Leaves')
# 遠景: 草になった海と、残された舟
k_ = B(); k_.grid([[A(x, y, -7 + 1.8 * N3(x * .02, y * .02, 1) + 9 * ss(90, 190, y) * (.6 + N3(x * .012, 0, 4))) for x in np.linspace(-190, 190, 70)] for y in np.linspace(24, 230, 50)], lambda j, i, p: mix(mix(C('#a9d86a'), C('#7fc48a'), .5 + N3(p[0] * .03, p[1] * .06, 2)), C('#8fd0cf'), ss(40, 180, p[1]) * .9))
for x, y, s_ in ((26, 62, 1.6), (44, 88, 1.5), (8, 98, 1.3)): k_.grid([[A(x + u * 5 * s_, y + v * 1.6 * s_ * (1 - u * u), -5.6 + s_ * (2.0 * abs(v) + .9 * u * u)) for u in np.linspace(-1, 1, 11)] for v in np.linspace(-1, 1, 7)], C('#b98f7a')); k_.tube([A(x, y, -5), A(x + .8 * s_, y, -5 + 9 * s_)], .16 * s_, C('#9a7a72'), 6); k_.grid([[A(x + .5 * s_ + u * 3 * s_ * (1 - v * .5), y - .2, -5 + (2.6 + v * 5.6) * s_) for u in (0, .5, 1)] for v in (0, .5, 1)], C('#f6ecd0'))
k_.obj('Far')
if 'save' in sys.argv: bpy.ops.wm.save_as_mainfile(filepath=OUT + '/home.blend')

# ---- 描画: 素の色・光・向き・奥行きを別に描き、絵の具と線に組み立てる ----
if 'hero' in sys.argv:
    with bpy.data.libraries.load(OUT + '/rig.blend') as (a_, b_): b_.objects = a_.objects; b_.actions = a_.actions
    arm = [x for x in b_.objects if x.type == 'ARMATURE'][0]; ps = [x for x in b_.objects if x.type == 'MESH' and x.parent == arm]; oar = [x for x in b_.objects if x.type == 'MESH' and x.name.startswith('Oar')]
    for x in [arm] + ps + oar:
        sc.collection.objects.link(x)
        if x.type == 'MESH': a = x.data.color_attributes['Col']; q_ = np.empty(len(a.data) * 4); a.data.foreach_get('color', q_); q_ = q_.reshape(-1, 4); q_[:, :3] = np.clip(q_[:, :3] ** 1., 0, 1); a.data.foreach_set('color', q_.ravel())
    for x in ps:
        if x.name in ('Hair', 'Skin', 'Eye', 'Face'): x.visible_shadow = False      # 細い毛の影は頬を汚して見せるので落とさない
    act = [x for x in b_.actions if x.name.startswith('Walk')][0]; arm.animation_data_create(); arm.animation_data.action = act; arm.animation_data.action_slot = act.slots[0]; hp_ = PATH[2] * .45 + PATH[3] * .55; arm.location = (hp_[0], hp_[1], gz(*hp_) + .03); arm.rotation_euler = (0, 0, .35); sc.frame_set(6); bpy.context.view_layer.update(); E3 = ob.new('oar', None); sc.collection.objects.link(E3); hb = arm.pose.bones['Chest']; DD = hb.matrix.to_3x3() @ hb.bone.matrix_local.to_3x3().inverted(); E3.matrix_world = arm.matrix_world @ Matrix.Translation(hb.head + DD @ Vector((.02, .205, -.14))) @ (DD @ (Matrix.Rotation(.62, 3, 'Y') @ Matrix.Rotation(.10, 3, 'X'))).to_4x4()
    for x in oar: x.parent = E3
    hb = arm.pose.bones['Head']; DD = np.array((arm.matrix_world.to_3x3() @ hb.matrix.to_3x3() @ hb.bone.matrix_local.to_3x3().inverted())); hc_ = A(*hb.bone.head_local) + A(0, -.01, .055)
    for x in ps:   # 顔と髪は、頭を丸い塊として見た向きを混ぜて陰影をなめらかにする
        if x.name not in ('Skin', 'Hair', 'Eye', 'Face'): continue
        n_ = len(x.data.vertices); c_ = np.empty(n_ * 3); x.data.vertices.foreach_get('co', c_); c_ = c_.reshape(-1, 3); q_ = np.empty(n_ * 3); x.data.vertices.foreach_get('normal', q_); q_ = q_.reshape(-1, 3); s_ = c_ - hc_; s_ /= np.linalg.norm(s_, axis=1)[:, None]; k_ = {'Skin': .85, 'Face': .88, 'Hair': .45, 'Eye': 1.}[x.name]; m_ = s_ * k_ + q_ * (1 - k_) + (SUN @ DD) * {'Skin': 1.0, 'Face': 1.0, 'Hair': .25, 'Eye': 1.6}[x.name]; m_ /= np.linalg.norm(m_, axis=1)[:, None] + 1e-9; lo_ = (c_[:, 2] < hc_[2] - .10) & (x.name == 'Skin'); m_[lo_] = q_[lo_]; a = x.data.attributes.new('Nrm', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', (m_ @ DD.T).ravel())
cast = [a for a in sys.argv[1:] if os.path.exists(OUT + f'/hero_{a}.pkl')]
if cast:   # 主人公の候補を立たせる
    import pickle; row = len(cast) > 1; HP0 = PATH[2] * .45 + PATH[3] * .55
    for i, n in enumerate(cast):
        x, y = (HP0[0] - 1.0 + (i - (len(cast) - 1) / 2) * .98, 0) if row else (HP0[0], HP0[1] + .38); y = min(np.arange(-.9, 1.6, .05) + HP0[1], key=lambda t: abs(gz(x, t) - gz(HP0[0] - 1.0, HP0[1]) - .10 * (i % 2)) + .10 * abs(t - HP0[1])) if row else y; yw = (.10 - .07 * (i - 2.5)) if row else .22; Ry = np.array(Matrix.Rotation(yw, 3, 'Z')); z = gz(x, y)
        for k, (V, F, Co, Nn) in pickle.load(open(OUT + f'/hero_{n}.pkl', 'rb')).items():
            me = bpy.data.meshes.new(n); me.from_pydata((V @ Ry.T * 1.12 + A(x, y, z + .005)).tolist(), [], F); me.shade_smooth(); q_ = np.ones((len(V), 4)); q_[:, :3] = Co; me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', q_.ravel()); m_ = Nn @ Ry.T; bias = {'Face': 1.0, 'Skin': .6, 'Eye': 1.6, 'Hair': .25}.get(k, 0); m_ = m_ + SUN * bias if bias else m_ * 0; m_ /= np.linalg.norm(m_, axis=1)[:, None] + 1e-9; me.attributes.new('Nrm', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', m_.ravel()); x_ = ob.new(f'{n}.{k}', me); sc.collection.objects.link(x_); x_.visible_shadow = k not in ('Face', 'Eye', 'Hair')
W = next((int(a) for a in sys.argv[1:] if a.isdigit()), 900); H = int(W * (1.25 if 'tall' in sys.argv else .5 if len(cast) > 1 else .765)); r = sc.render; r.engine = 'CYCLES'; sc.cycles.use_denoising = False; r.resolution_x, r.resolution_y = W, H; sc.view_settings.view_transform = 'Raw'; r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_depth = '32'; r.film_transparent = True; sc.cycles.max_bounces = 2
cam = bpy.data.cameras.new('C'); cam.lens = 38; o = ob.new('C', cam); sc.collection.objects.link(o); sc.camera = o; o.location = (2.6, -20.4, 7.9); cam.clip_end = 600; HP = A(*arm.location) if 'hero' in sys.argv else None; o.rotation_euler = (A(.5, 0, 4.35) - A(*o.location)).tolist() and Vector((A(.5, 0, 4.35) - A(*o.location)).tolist()).to_track_quat('-Z', 'Y').to_euler()
if not cast and ('near' in sys.argv or 'face' in sys.argv):
    hd_ = arm.matrix_world @ arm.pose.bones['Head'].head; tg_ = A(*hd_) + (A(0, 0, -.52) if 'near' in sys.argv else A(0, 0, .02)); D_ = 4.6 if 'near' in sys.argv else 1.25; cam.lens = 60; o.location = tg_ + nm(A(.42, -1, .10)) * D_; o.rotation_euler = Vector((tg_ - A(*o.location)).tolist()).to_track_quat('-Z', 'Y').to_euler()
if cast:
    tg_ = A(HP0[0] - .95, HP0[1], gz(HP0[0] - .95, HP0[1]) + .98) if row else A(HP0[0], HP0[1] + .38, gz(HP0[0], HP0[1] + .38) + (.86 if 'face' not in sys.argv else 1.26)); cam.lens = 50; o.location = tg_ + (A(.3, -8.6, .75) * (.72 if len(cast) < 4 else 1) if row else nm(A(.30, -1, .10)) * (3.1 if 'face' not in sys.argv else .92 if 'zoom' in sys.argv else 1.35)); o.rotation_euler = Vector((tg_ - A(*o.location)).tolist()).to_track_quat('-Z', 'Y').to_euler()
l = bpy.data.lights.new('S', 'SUN'); l.energy = math.pi; l.angle = .035; so = ob.new('S', l); so.rotation_euler = Vector(SUN.tolist()).to_track_quat('Z', 'Y').to_euler(); sc.collection.objects.link(so); wd = bpy.data.worlds.new('W'); sc.world = wd; wd.use_nodes = True; wd.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 1, 1); wd.node_tree.nodes['Background'].inputs[1].default_value = 1
def material(kind):
    m = bpy.data.materials.new(kind); m.use_nodes = True; n, k = m.node_tree.nodes, m.node_tree.links; n.remove(n['Principled BSDF']); out = n['Material Output']; at = n.new('ShaderNodeAttribute')
    if kind == 'light':
        at.attribute_name = 'Nrm'; ge = n.new('ShaderNodeNewGeometry'); ln = n.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; k.new(at.outputs['Vector'], ln.inputs[0]); mx = n.new('ShaderNodeMix'); mx.data_type = 'VECTOR'
        gt = n.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = .1; k.new(ln.outputs['Value'], gt.inputs[0]); k.new(gt.outputs[0], mx.inputs[0]); k.new(ge.outputs['Normal'], mx.inputs[4]); k.new(at.outputs['Vector'], mx.inputs[5]); ng = n.new('ShaderNodeVectorMath'); ng.operation = 'SCALE'; ng.inputs['Scale'].default_value = -1; k.new(mx.outputs[1], ng.inputs[0])
        d, tr, ad = n.new('ShaderNodeBsdfDiffuse'), n.new('ShaderNodeBsdfTranslucent'), n.new('ShaderNodeAddShader'); d.inputs[0].default_value = tr.inputs[0].default_value = (1, 1, 1, 1); k.new(mx.outputs[1], d.inputs['Normal']); k.new(ng.outputs[0], tr.inputs['Normal']); sw = n.new('ShaderNodeMixShader'); k.new(d.outputs[0], ad.inputs[0]); k.new(tr.outputs[0], ad.inputs[1]); k.new(gt.outputs[0], sw.inputs[0]); k.new(d.outputs[0], sw.inputs[1]); k.new(ad.outputs[0], sw.inputs[2]); k.new(sw.outputs[0], out.inputs[0]); return m
    e = n.new('ShaderNodeEmission'); k.new(e.outputs[0], out.inputs[0])
    if kind == 'albedo': at.attribute_name = 'Col'; k.new(at.outputs['Color'], e.inputs[0])
    elif kind == 'normal': g_ = n.new('ShaderNodeNewGeometry'); k.new(g_.outputs['Normal'], e.inputs[0]); mp = n.new('ShaderNodeVectorMath'); mp.operation = 'MULTIPLY_ADD'; mp.inputs[1].default_value = (.5,) * 3; mp.inputs[2].default_value = (.5,) * 3; k.new(g_.outputs['Normal'], mp.inputs[0]); k.new(mp.outputs[0], e.inputs[0])
    elif kind == 'depth': c_ = n.new('ShaderNodeCameraData'); k.new(c_.outputs['View Z Depth'], e.inputs[0])
    return m
def leaflight():   # 葉のかたまりは、影で潰さず向きだけで明暗をつける
    m = material('albedo'); n, k = m.node_tree.nodes, m.node_tree.links; e = n['Emission']; at = n['Attribute']; [k.remove(q) for q in list(k) if q.to_node == e]; at.attribute_name = 'Nrm'; dt = n.new('ShaderNodeVectorMath'); dt.operation = 'DOT_PRODUCT'; dt.inputs[1].default_value = SUN; k.new(at.outputs['Vector'], dt.inputs[0]); sp = n.new('ShaderNodeSeparateXYZ'); k.new(at.outputs['Vector'], sp.inputs[0]); mr = n.new('ShaderNodeMapRange'); mr.inputs[1].default_value = -1; mr.inputs[3].default_value = .45; k.new(sp.outputs[2], mr.inputs[0]); cb = n.new('ShaderNodeCombineXYZ'); k.new(dt.outputs['Value'], cb.inputs[0]); k.new(mr.outputs[0], cb.inputs[2]); k.new(cb.outputs[0], e.inputs[0]); return m
def shot(kind, spp):
    m = material(kind); m2 = leaflight() if kind == 'light' else m; wd.node_tree.nodes['Background'].inputs[1].default_value = 1 if kind == 'light' else 0
    for x in ob:
        if x.type == 'MESH': x.data.materials.clear(); x.data.materials.append(m2 if x.name in ('Leaves', 'Skin', 'Eye', 'Face', 'Hair') or x.name.endswith(('.Face', '.Eye', '.Hair', '.Skin')) else m)
    sc.cycles.samples = spp; sc.cycles.use_denoising = kind == 'light'; r.filepath = OUT + f'/_{kind}_' + '_'.join(sys.argv[1:]) + '.exr'; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(r.filepath, check_existing=False); im.colorspace_settings.name = 'Non-Color'; a = np.empty(W * H * 4, np.float32); im.pixels.foreach_get(a); return a.reshape(H, W, 4)[::-1]
if 'film' in sys.argv:   # 立つ→歩く→走る を道に沿って。home.py 幅 film 始め 終わり 飛ばし
    import pickle, boy as BY, motion as MO
    from scipy.interpolate import PchipInterpolator as PI
    b_ = pickle.load(open(OUT + '/boy.pkl', 'rb')); cl = b_['clips']; SC = 1.12; pw, prw = cl['Walk'], cl['Run']; seq = []; s_ = .7; NI, NW, NR, BL = 26, 92, 56, 9
    leg_ = [[x[0] for x in b_['bones']].index(n) for n in ('UpperLeg.L', 'UpperLeg.R', 'LowerLeg.L', 'LowerLeg.R')]; nw, nr = len(pw['D']), len(prw['D']); df = lambda A_, B_: ((A_[leg_] - B_[leg_]) ** 2).sum()
    st_w = min(range(nw), key=lambda k: df(cl['Idle']['D'][NI], pw['D'][k])); st_r = min(range(nr), key=lambda k: df(pw['D'][(st_w + NW) % nw], prw['D'][k])); mixp = lambda P, Q, t: (MO.ortho(P[0] * (1 - t) + Q[0] * t), P[1] * (1 - t) + Q[1] * t, MO.ortho(P[2] * (1 - t) + Q[2] * t), P[3] * (1 - t) + Q[3] * t)
    get = lambda c, k: (cl[c]['D'][k % len(cl[c]['D'])], cl[c]['X'][k % len(cl[c]['D'])], cl[c]['oar'][0][k % len(cl[c]['D'])], cl[c]['oar'][1][k % len(cl[c]['D'])])
    for f in range(NI + NW + NR):
        tw, tr = sm(NI, NI + BL, f), sm(NI + NW, NI + NW + BL, f); P = get('Idle', f)
        if tw > 0: P = mixp(P, get('Walk', st_w + f - NI), tw)
        if tr > 0: P = mixp(P, get('Run', st_r + f - NI - NW), tr)
        seq.append((P, s_)); s_ += (pw['speed'] * tw * (1 - tr) + prw['speed'] * tr) / 30 * SC
    pp = np.array(PATH[::-1])[:, :2]; pl_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pp, axis=0), axis=1))]); cur = PI(pl_, pp); at_ = lambda q: cur(np.clip(q, 0, pl_[-1])); dg = bpy.context.evaluated_depsgraph_get()
    def hz(q):   # 丸太の段も踏む
        x, y = at_(q); g0 = gz(x, y); hit = sc.ray_cast(dg, Vector((x, y, g0 + .45)), Vector((0, 0, -1)), distance=.6); return max(g0, hit[1][2]) if hit[0] else g0
    qs = np.arange(-.6, 10, .05); hs = np.array([hz(q) for q in qs]); hs = np.convolve(np.pad(hs, 6, 'edge'), np.ones(13) / 13, 'valid'); obs = {}
    for k, (V, F, Co, Nn, W_) in b_['parts'].items():
        me = bpy.data.meshes.new('b'); me.from_pydata(V.tolist(), [], F); me.shade_smooth(); q_ = np.ones((len(V), 4)); q_[:, :3] = Co; me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', q_.ravel()); me.attributes.new('Nrm', 'FLOAT_VECTOR', 'POINT'); x_ = ob.new('boy.' + k, me); sc.collection.objects.link(x_); x_.visible_shadow = k not in ('Face', 'Eye', 'Hair'); obs[k] = x_
    tr_ = np.array([[*at_(q), np.interp(q, qs, hs)] for _, q in seq]); tc = np.stack([np.convolve(np.pad(tr_[:, i], 20, 'edge'), np.ones(41) / 41, 'valid') for i in range(3)], -1); cam.lens = 46; CP = A(2.9, -13.2, 0); CP[2] = gz(CP[0], CP[1]) + 1.75
    def put(f):
        (D_, X_, OR, OT), q = seq[f]; b_['clips']['_'] = dict(D=[D_], X=[X_], oar=([OR], [OT])); d_ = at_(q + .35) - at_(q - .35); Ry = np.array(Matrix.Rotation(math.atan2(d_[1], d_[0]) + math.pi / 2 + (.0 if f > NI else 0), 3, 'Z'))
        for k, (V, F, Co, Nn) in BY.posed(b_, '_', 0).items():
            me = obs[k].data; me.vertices.foreach_set('co', (V @ Ry.T * SC + tr_[f]).ravel()); m_ = Nn @ Ry.T; bias = {'Face': 1.0, 'Skin': .6, 'Eye': 1.6, 'Hair': .25}.get(k, 0); m_ = m_ + SUN * bias if bias else m_ * 0; m_ /= np.linalg.norm(m_, axis=1)[:, None] + 1e-9; me.attributes['Nrm'].data.foreach_set('vector', m_.ravel()); me.update()
        t_ = tc[f] + A(0, 0, .80); o.location = CP; o.rotation_euler = Vector((t_ - CP).tolist()).to_track_quat('-Z', 'Y').to_euler()
    i_ = sys.argv.index('film'); f0, f1, fs = (int(a) for a in sys.argv[i_ + 1:i_ + 4]); H = int(W * .5625) // 2 * 2; r.resolution_y = H; r.use_persistent_data = True; fr = range(f0, min(f1, len(seq)), fs); os.makedirs(OUT + '/film', exist_ok=True); acc = {f: {} for f in fr}; print('コマ数', len(seq), flush=True)
    import time
    for kind, key, spp in (('albedo', 'al', 8), ('light', 'li', 24), ('normal', 'no', 4), ('depth', 'de', 4)):
        t0 = time.time(); m = material(kind); m2 = leaflight() if kind == 'light' else m; wd.node_tree.nodes['Background'].inputs[1].default_value = 1 if kind == 'light' else 0; sc.cycles.samples = spp; sc.cycles.use_denoising = kind == 'light'
        for x in ob:
            if x.type == 'MESH': x.data.materials.clear(); x.data.materials.append(m2 if x.name == 'Leaves' or x.name.endswith(('.Face', '.Eye', '.Hair', '.Skin')) else m)
        for f in fr: put(f); r.filepath = OUT + f'/_film_{f0}_{kind}.exr'; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(r.filepath, check_existing=False); im.colorspace_settings.name = 'Non-Color'; a = np.empty(W * H * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); acc[f][key] = a.reshape(H, W, 4)[::-1].astype(np.float16)
        print(kind, round((time.time() - t0) / len(fr), 1), '秒/コマ', flush=True)
    for f in fr: np.savez(OUT + f'/film/{f:04d}.npz', **acc[f])
    sys.exit()
al, li, no, de = shot('albedo', 14), shot('light', 56), shot('normal', 6), shot('depth', 6); np.savez_compressed(OUT + '/' + (('cast' if len(cast) > 1 else cast[0] + ('_face' if 'face' in sys.argv else '')) if cast else 'near' if 'near' in sys.argv else 'face' if 'face' in sys.argv else 'home') + '_pass.npz', al=al, li=li, no=no, de=de)
