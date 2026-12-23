"""主人公の候補6人。絵本の頭身 (約4.6頭身) の体を一から作り、髪・服・武器・立ち方を変える。
これは部品集。人物は heroes_cast.py"""
from common import *
from mathutils.bvhtree import BVHTree
from scipy.interpolate import PchipInterpolator
import sys, pickle
A = lambda *v: np.array(v, float); TAU = math.tau; nm = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12); U = random.uniform
def C(h): return hexc(h) if isinstance(h, str) else np.asarray(h, float)
def rotm(ax, t): return np.array(Matrix.Rotation(t, 3, Vector(ax)))
def band(x, a, b, e=.008): return sm(a - e, a + e, x) * (1 - sm(b - e, b + e, x))
def mixc(a, b, t): t = np.asarray(t)[..., None]; return a * (1 - t) + C(b) * t

class Hero:
    def __init__(s, name): s.name = name; s.parts = {}; s.kind = 'Body'; random.seed(name); np.random.seed(sum(map(ord, name)))
    def add(s, V, F, Co, N=None):
        p = s.parts.setdefault(s.kind, [[], [], [], [], 0]); V = np.asarray(V, float).reshape(-1, 3); p[0].append(V); p[1] += [[i + p[4] for i in f] for f in F]; p[2].append(np.broadcast_to(C(Co) if isinstance(Co, str) else np.asarray(Co).reshape(-1, 3), (len(V), 3))); p[3].append(np.zeros_like(V) if N is None else N); p[4] += len(V)
    def grid(s, G, Co, close=False, th=0, inner=.62):
        """点の格子 (m,n,3)。th>0 なら布の厚みと裏地をつける"""
        m, n = G.shape[:2]; Co = np.broadcast_to(C(Co) if isinstance(Co, str) else Co, G.shape); q = lambda i, j: i * n + j % n; F = [[q(i, j), q(i, j + 1), q(i + 1, j + 1), q(i + 1, j)] for i in range(m - 1) for j in range(n if close else n - 1)]
        if not th: return s.add(G, F, Co)
        du = np.gradient(G, axis=1) if not close else (np.roll(G, -1, 1) - np.roll(G, 1, 1)); nn = nm(np.cross(du, np.gradient(G, axis=0))); k = m * n; F2 = F + [[k + i for i in f[::-1]] for f in F]; J = range(n if close else n - 1)
        for e in (0, m - 1): F2 += [[q(e, j), q(e, j + 1), k + q(e, j + 1), k + q(e, j)] for j in J]
        if not close:
            for e in (0, n - 1): F2 += [[q(i, e), q(i + 1, e), k + q(i + 1, e), k + q(i, e)] for i in range(m - 1)]
        s.add(np.concatenate([G.reshape(-1, 3), (G + nn * th * s.sgn(G, nn)).reshape(-1, 3)]), F2, np.concatenate([Co.reshape(-1, 3), Co.reshape(-1, 3) * inner]))
    @staticmethod
    def sgn(G, nn): c = G.mean(1, keepdims=True); return -np.sign(((G - c) * nn).sum(-1).mean() + 1e-9)
    def loft(s, P, R, col, n=48, m=40, a0=0, a1=TAU, fold=None, up=(0, -1, 0), th=0, shape=None, inner=.62, cap=False):
        """線に沿って断面 (左右rx, 前後ry) をつなぐ。a=0が正面、+が本人の左"""
        P = np.array(P, float); R = np.array([(r, r) if np.isscalar(r) else r for r in R], float); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); d /= d[-1]; t = np.linspace(0, 1, m); c = PchipInterpolator(d, P)(t); r = PchipInterpolator(d, R)(t); T = nm(np.gradient(c, axis=0)); X = nm(np.cross(np.array(up, float), T)); Fr = np.cross(T, X); close = abs(a1 - a0 - TAU) < 1e-6; a = np.linspace(a0, a1, n, endpoint=not close); TT, AA = np.meshgrid(t, a, indexing='ij'); f = fold(TT, AA) if fold else np.zeros_like(TT); ca, sa = np.cos(AA), np.sin(AA)
        G = c[:, None] + X[:, None] * (sa * (r[:, :1] + f))[..., None] + Fr[:, None] * (ca * (r[:, 1:] + f))[..., None]; G = shape(G, TT, AA) if shape else G; Co = np.broadcast_to(col(TT, AA) if callable(col) else C(col), G.shape); s.grid(G, Co, close, th, inner)
        if cap: s.add(np.concatenate([G[-1], G[-1].mean(0)[None]]), [[j, (j + 1) % n, n] for j in range(n)], Co[-1].mean(0))
        return G
    def tube(s, P, r, col, n=10, m=None): P = np.array(P, float); r = np.broadcast_to(r, len(P)); up = (0, -1, 0) if abs(nm(P[-1] - P[0])[1]) < .8 else (0, 0, 1); return s.loft(P, [float(x) for x in r], col, n, m or max(6, len(P) * 4), up=up, cap=True)
    def ball(s, c, r, col, n=16, R=None):
        r = np.broadcast_to(r, 3); G = np.array([[[math.sin(p) * math.sin(a) * r[0], -math.sin(p) * math.cos(a) * r[1], math.cos(p) * r[2]] for a in np.linspace(0, TAU, n, endpoint=False)] for p in np.linspace(.001, math.pi - .001, n // 2 + 1)]); G = G if R is None else G @ np.array(R).T; s.grid(G + np.array(c), col, True)
    def ribbon(s, P, w, col, nrm=(0, -1, 0), th=.004, m=30, wave=None):
        """布の帯。Pの線に幅wで沿う"""
        P = np.array(P, float); d = np.linspace(0, 1, len(P)); t = np.linspace(0, 1, m); c = PchipInterpolator(d, P)(t); w = PchipInterpolator(np.linspace(0, 1, len(np.atleast_1d(w))), np.atleast_1d(w))(t) if np.size(w) > 1 else np.full(m, w); T = nm(np.gradient(c, axis=0)); N = np.broadcast_to(np.array(nrm, float), T.shape) if np.ndim(nrm) < 2 else nm(PchipInterpolator(np.linspace(0, 1, len(nrm)), np.array(nrm, float))(t)); B = nm(np.cross(T, N)); N2 = np.cross(B, T); v = np.linspace(-1, 1, 9); G = c[:, None] + B[:, None] * (v[None] * w[:, None] / 2)[..., None]
        if wave: G = G + N2[:, None] * wave(t[:, None], v[None])[..., None]
        TT, VV = np.meshgrid(t, v, indexing='ij'); s.grid(G, np.broadcast_to(col(TT, VV) if callable(col) else C(col), G.shape), False, th)
    def belt(s, z, w, rx, ry, col, cy=0, dz=None, th=.006, n=72):
        def sh(G, T, A_): G[..., 2] += dz(A_) if dz else 0; return G
        s.loft([(0, cy, z + w / 2), (0, cy, z - w / 2)], [(rx, ry)] * 2, col, n, 4, th=th, shape=sh)
    def box(s, c, size, col, R=None, bev=.25, edge=1.18):
        """角の丸い箱"""
        g = np.array([[x, y, z] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], float); k = 6; V = []; F = []; Co = []
        for ax in range(3):
            for sd in (-1, 1):
                a, b = [i for i in range(3) if i != ax]; u = np.linspace(-1, 1, k); G = np.zeros((k, k, 3)); G[..., ax] = sd; G[..., a] = u[:, None]; G[..., b] = u[None]; I = np.clip(G, -1 + bev, 1 - bev); G = I + nm(G - I) * bev; e = np.sort(np.abs(G), -1)[..., 1]; G = G * np.array(size) / 2; G = G if R is None else G @ np.array(R).T; s.grid(G + np.array(c), np.clip(C(col) * (1 + (edge - 1) * sm(.7, 1, e))[..., None], 0, 1))

# ---- 寸法 (メートル)。正面は-Y ----
ZC, HH = 1.020, .292                       # 顎の高さ、頭の高さ
HC = A(0, .004, ZC + .56 * HH); RA = A(.121, .128, .130)
SHZ, SHX = .915, .098; L1, L2 = .158, .150
def ik(s, h, l1, l2, pole):
    """2本の骨の肘・膝の位置"""
    d = h - s; L = min(np.linalg.norm(d), (l1 + l2) * .995); d = nm(d); h = s + d * L; a = (l1 * l1 - l2 * l2 + L * L) / (2 * L); p = np.array(pole, float); p = nm(p - d * p.dot(d)); return s + d * a + p * math.sqrt(max(l1 * l1 - a * a, 0)), h

# ---- 顔 ----
SOFTW, SHARPW = [.004, .040, .071, .097, .112, .116, .118, .113, .087, .050, .002], [.004, .026, .050, .077, .100, .111, .116, .112, .086, .050, .002]
def drawn_eyes(sheet, st, brow):
    """手描きの目。線はすべて太さの変わる筆の跡として置く。
    fude 筆 / pen ペン / suisai 水彩 / kire 切れ長 / hori 版画 / iro 色鉛筆"""
    rg = random.Random(7); EZ = ZC + .385 * HH; INK = '#3a2a2c'
    EW, H, EX, ir = {'fude': (.0270, .0180, .0510, .0165), 'pen': (.0265, .0185, .0510, .0160), 'suisai': (.0265, .0185, .0510, .0175), 'kire': (.0290, .0135, .0525, .0140), 'hori': (.0265, .0175, .0510, .0165), 'iro': (.0265, .0185, .0510, .0170)}[st]
    U = PchipInterpolator([-1, -.62, -.12, .45, 1], [-.22, .52, .72, .62, .14]); L_ = PchipInterpolator([-1, -.5, .1, .6, 1], [-.22, -.60, -.74, -.52, .14])
    for sd in (-1, 1):
        wob = lambda t, a, s_=0: a * (np.sin(t * 9 + s_ + sd) + .6 * np.sin(t * 21 + 2 * s_))
        def stroke(px, pz, w, col, off, n=60, j=.00032, s_=0):   # 点列をなめらかにつなぎ、手ぶれを足す
            d = np.linspace(0, 1, len(px)); t = np.linspace(0, 1, n); x = PchipInterpolator(d, px)(t); z = PchipInterpolator(d, pz)(t) + wob(t, j, s_); w = PchipInterpolator(np.linspace(0, 1, len(w)), w)(t) * (1 + wob(t * 1.7, .07, s_)); tx, tz = np.gradient(x), np.gradient(z); l = np.hypot(tx, tz) + 1e-9; v = np.linspace(-.5, .5, 5)[:, None]; X = x - tz / l * w * v; Z = z + tx / l * w * v; sheet(sd * X, Z, np.broadcast_to(C(col), X.shape + (3,)), off)
        u = np.linspace(-1, 1, 151); up = H * U(u); lo = np.minimum(H * L_(u), up - 1e-5); v = np.linspace(0, 1, 121)[:, None]; X = np.tile(EX + u * EW, (121, 1)); Z = EZ + lo + v * (up - lo); x = (X - EX + .0006 + .0015 * (sd < 0) * 0) / ir; y = (Z - EZ - .0004) / ir; r = np.hypot(x, y); a = np.arctan2(y, x); re = r + .025 * np.sin(a * 3 + 1) + .018 * np.sin(a * 7); q = np.broadcast_to(C('#fff6e6'), X.shape + (3,)); body = sm(1.02, .97, re)
        gr = .5 + .5 * np.sin(x * 31 + 2.5 * np.sin(y * 4) + y * 6)   # 筆目
        if st == 'fude': I = mixc(np.broadcast_to(C('#3d3440'), q.shape), '#8d8094', sm(.0, -1., y) * (.55 + .45 * gr)); I = mixc(I, '#fff6e6', sm(.23, .17, np.hypot((x + .36) * .8, y - .30)))
        if st == 'pen':
            I = mixc(np.broadcast_to(C('#fff6e6'), q.shape), '#5f8794', .85); ln = np.abs(((x * 5.2 + .35 * y + .1 * np.sin(y * 9)) % 1) - .5); I = mixc(I, '#33414c', sm(.27, .19, ln) * sm(-1.0, .0, y)); I = mixc(I, INK, np.maximum(band(re, .86, 1.1, .03), sm(.46, .40, np.hypot(x, y - .06)))); I = mixc(I, '#fff6e6', sm(.21, .16, np.hypot(x + .34, y - .34)))
        if st == 'suisai': f = y + .13 * np.sin(x * 4 + 1) + .06 * np.sin(x * 11); I = mixc(np.broadcast_to(C('#2f6f86'), q.shape), '#8fcfc4', sm(.35, -.8, f)); I = mixc(I, '#1f4258', .75 * band(re, .84, 1.1, .05)); I = mixc(I, '#234556', .85 * sm(.44, .26, np.hypot(x, y - .05))); I = mixc(I, '#fff6e6', sm(.22, .14, np.hypot(x + .32, y - .34)))
        if st == 'kire': I = mixc(np.broadcast_to(C('#35302f'), q.shape), '#8a6a4a', sm(.1, -.8, y) * (.6 + .4 * gr)); I = mixc(I, '#fff6e6', sm(.17, .12, np.hypot(x + .32, y - .22)))
        if st == 'hori': I = np.broadcast_to(C('#28465c'), q.shape); cut = np.maximum(sm(.055, .03, np.abs(y + .04 + .02 * np.sin(x * 5))), sm(.05, .02, np.abs(np.hypot(x, y + .04) - .30)) * (y > -.04)); I = mixc(I, '#f3e2b8', cut * (np.abs(x) < .86)); [I := mixc(I, '#a8d4cc', sm(.045, .02, np.abs(y - yy + .03 * np.sin(x * 8))) * (np.abs(x - xx) < ww)) for yy, xx, ww in ((-.26, -.10, .50), (-.46, .14, .38), (-.64, -.04, .24))]
        if st == 'iro': g2 = np.abs(((x * 4.3 + y * 2.6 + .12 * np.sin(y * 13)) % 1) - .5); I = mixc(np.broadcast_to(C('#7fae8a'), q.shape), '#3f7a5e', sm(.32, .16, g2)); I = mixc(I, '#24503f', .8 * sm(.0, .8, y) * sm(.40, .2, g2)); I = mixc(I, '#e8c46a', .7 * sm(-.25, -.7, y) * sm(.14, .3, g2)); I = mixc(I, '#2c4438', sm(.36, .28, r)); I = mixc(I, '#fff6e6', sm(.20, .14, np.hypot(x + .34, y - .34)))
        q = mixc(q, '#c9bcc4', .55 * sm(.0050, .0030, EZ + up - Z)); q = q * (1 - body[..., None]) + I * body[..., None]; sheet(sd * X, Z, q, .0008)
        t = np.array([-1.0, -.62, -.12, .45, .95, 1.10]); px = EX + t * EW; pz = EZ + H * np.array([U(-1), U(-.62), U(-.12), U(.45), U(.95), -.06]); T = {'fude': (.0012, .0036, .0046, .0050, .0040, .0003), 'pen': (.0008, .0014, .0018, .0018, .0014, .0004), 'suisai': (.0006, .0022, .0028, .0026, .0018, .0003), 'kire': (.0008, .0028, .0036, .0044, .0040, .0003), 'hori': (.0022, .0034, .0038, .0040, .0034, .0008), 'iro': (.0008, .0018, .0024, .0024, .0018, .0004)}[st]; c = '#5a4038' if st in ('suisai', 'iro') else INK
        stroke(px, pz + .0008, T, c, .0016)
        if st in ('pen', 'iro'): stroke(px[:-1] + .0012, pz[:-1] + .0026, (.0002, .0009, .0011, .0010, .0002), c, .0014, s_=2); stroke(px[1:] - .0010, pz[1:] - .0002 + .0014 * np.array([0, 1, 1, .4, 0]), (.0002, .0009, .0010, .0008, .0002), c, .0015, s_=4)
        b0, b1 = {'fude': (.1, .8), 'pen': (-.55, .85), 'suisai': (.0, .8), 'kire': (.2, .9), 'hori': (-.5, .8), 'iro': (-.4, .8)}[st]; tt = np.linspace(b0, b1, 6); stroke(EX + tt * EW, EZ + H * L_(tt) - .0004, (.0002, .0009, .0011, .0010, .0008, .0002), '#8a5a4c', .0014, s_=1)
        stroke([EX - .62 * EW, EX - .1 * EW, EX + .55 * EW], [EZ + H * .92, EZ + H * 1.10, EZ + H * .98], (.0002, .0008, .0002), '#b98468', .0010, s_=3)
        by = EZ + H + .0072; stroke([EX - .0215, EX - .006, EX + .012, EX + .029], [by - .0010, by + .0010, by + .0026, by + .0006], (.0036, .0052, .0044, .0006), brow, .0012, s_=5)
        if st in ('pen', 'iro'): stroke([EX - .019, EX - .004, EX + .015], [by - .0044, by - .0024, by - .0010], (.0003, .0010, .0002), brow, .0013, s_=6)
        for k in range(3): cx = EX + .004 + .0062 * k; cz = EZ - .0310 - .0008 * k; stroke([cx + .0030, cx, cx - .0022], [cz + .0052, cz, cz - .0040], (.0002, .0009, .0002), '#dd8468', .0010, 20, s_=k)   # 頬の筆あと
    sd = 1
    def one(px, pz, w, col): t = np.linspace(0, 1, 40); d = np.linspace(0, 1, len(px)); x = PchipInterpolator(d, px)(t); z = PchipInterpolator(d, pz)(t); w = PchipInterpolator(np.linspace(0, 1, len(w)), w)(t); tx, tz = np.gradient(x), np.gradient(z); l = np.hypot(tx, tz); v = np.linspace(-.5, .5, 5)[:, None]; X = x - tz / l * w * v; sheet(X, z + tx / l * w * v, np.broadcast_to(C(col), X.shape + (3,)), .0010)
    nz = ZC + .200 * HH; one([.0014, .0044, .0008, -.0036], [nz + .0100, nz + .0010, nz - .0012, nz - .0004], (.0002, .0013, .0015, .0002), '#b8694e'); mz = ZC + .122 * HH; one([-.0150, -.006, .004, .0160], [mz + .0012, mz - .0004, mz - .0003, mz + .0024], (.0003, .0016, .0018, .0003), '#8f4a3e'); one([-.0040, .0040], [mz - .0072, mz - .0070], (.0003, .0010, .0003), '#d08f78')
def soft_eyes(sheet, rib, st, brow, browy):
    """まるみのある縦長の目。st: sea水平線 / dot点 / ember灯 / drop雫 / moon三日月 / wash にじみ"""
    st, shp = (st.split(':') + ['tall'])[:2]; dot = st == 'dot'; EW, EH, EX, EZ = (.0135, .0200, .0490, ZC + .375 * HH) if dot else (.0218, .0262, .0500, ZC + .378 * HH); LASH = '#5a3c34'; n = 91; LID = .94 if dot else .74; IR = (.0175, .0235); DR = 0
    if shp != 'tall':   # 縦長でない形: round まる / wide 横長 / tare たれ目
        LID = .94 if dot else .80; EZ = ZC + .374 * HH; EW, EH, EX, IR, DR = {'round': (.0238, .0232, .0510, (.0196, .0192), 0), 'wide': (.0292, .0186, .0525, (.0190, .0182), 0), 'tare': (.0280, .0198, .0525, (.0188, .0184), .0058)}[shp]
        if dot: EW, EH = {'round': (.0152, .0152), 'wide': (.0180, .0125), 'tare': (.0168, .0138)}[shp]
    dz = lambda u: -DR * u - DR * .6 * np.maximum(u, 0) ** 2; by = .0347 if shp == 'tall' else EH * LID + (.0170 if dot else .0125)
    for sd in (-1, 1):
        u = np.linspace(-1, 1, n); up = EH * (1 - np.abs(u) ** 2.5) ** (1 / 2.1) * LID; lo = -EH * (1 - np.abs(u) ** 2.3) ** (1 / 2.1) * .96 - 1e-5; v = np.linspace(0, 1, n)[:, None]; X = np.tile(sd * (EX + u * EW), (n, 1)); Z = EZ + lo + v * (up - lo); ZD = Z + dz(u)[None]; cx = sd * (EX - .0012); x = (X - cx) / (IR[0] if not dot else EW); y = (Z - EZ + .0006) / (IR[1] if not dot else EH); r = np.hypot(x, y); g = lambda c: np.broadcast_to(C(c), X.shape + (3,)); hl = lambda q, a, b, s_, c='#ffffff', k=1.: mixc(q, c, k * sm(1.12, .88, np.hypot((x - a) / s_, (y - b) / (s_ * .92))))
        if dot: q = mixc(g('#33262a'), '#7a5540', .9 * sm(.1, -1.0, y)); q = hl(q, -.30, .42, .27)
        else:
            q = mixc(g('#fffaf0'), '#cfc4d4', .7 * sm(.0075, .0035, EZ + up - Z)); W = lambda a: a + .07 * np.sin(x * 7 + sd)
            if st == 'sea':   # 上は空、下は海。瞳孔の代わりに沈む陽
                I = mixc(g('#234a78'), '#4f8fb8', sm(.75, .0, y)); I = mixc(I, '#f3cf96', sm(.13, -.03, y)); sea = sm(-.05, -.09, y); I = mixc(I, mixc(mixc(g('#2b8a92'), '#8fdccb', sm(-.25, -1., y)), '#d8f5e4', .8 * (band(y, -.36, -.30, .02) * (np.abs(x + .1) < .42) + band(y, -.60, -.55, .02) * (np.abs(x - .12) < .30))), sea); I = np.where((sea > .5)[..., None], I, hl(I, 0, -.02, .25, '#fff3cc')); I = mixc(I, '#1c3658', .85 * sm(.80, .95, r))
            if st == 'ember': I = mixc(g('#3d2a30'), '#7a4632', sm(.95, .45, np.hypot(x, y + .12))); I = mixc(I, '#f09a3c', sm(.55, .22, np.hypot(x * 1.25, y + .14))); I = mixc(I, '#fff0b8', sm(.30, .08, np.hypot(x * 1.25, y + .16))); I = hl(I, -.36, .46, .19)
            if st == 'drop': w_ = .40 * np.sqrt(np.clip(1 - ((y + .22) / .42) ** 2, 0, 1)); w_ = np.where(y > -.10, .385 * np.clip((.62 - y) / .72, 0, 1) ** 1.25, w_); I = mixc(g('#5f8f74'), '#b9d79a', sm(.2, -.9, y)); I = mixc(I, '#3a6054', sm(.78, .95, r)); I = mixc(I, '#22383a', sm(.02, -.02, np.abs(x) - w_)); I = hl(I, -.13, -.28, .11); I = hl(I, .46, .30, .14, '#fffbe8')
            if st == 'moon': I = mixc(g('#28305c'), '#5a5f9c', sm(.2, -.95, y)); m = sm(.60, .54, np.hypot(x, y + .06)) * sm(.50, .56, np.hypot(x + .20, y - .10)); I = mixc(I, '#ffe9a6', m); I = hl(I, -.38, .30, .10, '#fff8dc'); I = hl(I, -.10, .46, .06, '#fff8dc')
            if st == 'wash': f = y + .10 * np.sin(x * 4 + 1) + .05 * np.sin(x * 9); I = mixc(mixc(g('#5a4a86'), '#c47a94', sm(.55, .0, f)), '#f8c98a', sm(.0, -.75, f)); I = mixc(I, '#46356a', .75 * sm(.42, .16, np.hypot(x, (y - .02) * .9))); I = hl(I, -.34, .42, .20)
            k = sm(1.10, .86, r) if st == 'wash' else sm(1.03, .95, r); q = q * (1 - k[..., None]) + I * k[..., None]
        sheet(X, ZD, q, .0008)
        if not dot: t = np.linspace(-1.0, 1.0, 50); zu = EZ + dz(t) + EH * LID * (1 - np.abs(np.clip(t, -.995, .995)) ** 2.5) ** (1 / 2.1); th = .0036 * np.clip(1 - np.abs(t + -.12) ** 3 * .82, .05, 1); rib(sd * (EX + t * EW * 1.02), zu, th * .5, th * .7, LASH, .0016); t = np.linspace(-.45, .5, 20); w = .0006 * np.cos((t - .02) / .5 * math.pi / 2) ** .5; rib(sd * (EX + t * EW), EZ + dz(t) - EH * .985 + .0035 * t ** 2, w, w, '#b0705c', .0014)
        t = np.linspace(0, 1, 26); w = .0030 * np.sin(np.clip(t * .92 + .06, 0, 1) * math.pi) ** .55; rib(sd * (EX - .015 + .031 * t), (ZC + .378 * HH if shp == 'tall' else EZ) + by + browy - DR * .5 * t + .0022 * np.sin(t * math.pi * .9) - .0022 * t, w, w, brow, .0012)
def head(h, skin='#fbdcc0', eye='#2f8fa3', lid=.0, tilt=.0, brow='#5a4038', blush=.38, browy=0, freckle=False, smile=0, soft=None, slim=0):
    t_ = [0, .035, .10, .20, .33, .46, .60, .75, .88, .96, 1]; w = PchipInterpolator(t_, np.array(SOFTW) * (1 - slim) + np.array(SHARPW) * slim if soft else SHARPW); f = PchipInterpolator(t_, [.080, .094, .099, .101, .103, .104, .109, .106, .084, .050, .002]); b = PchipInterpolator(t_, [-.066, -.050, -.026, .010, .058, .098, .121, .121, .094, .055, .002]); n, m = 120, 130; t = np.concatenate([np.linspace(0, .12, 26)[:-1], np.linspace(.12, 1, m - 25)]); a = np.linspace(0, TAU, n, endpoint=False); T, A_ = np.meshgrid(t, a, indexing='ij'); yc = (b(T) - f(T)) / 2; yr = (b(T) + f(T)) / 2; ca, sa = np.cos(A_), np.sin(A_); X = w(T) * np.sign(sa) * np.abs(sa) ** .94; Y = yc - yr * ca; Z = ZC + T * HH
    tz = .205; up = np.clip((T - tz) / .20, 0, 1); pr = np.where(T >= tz, (1 - up) ** 2.0, np.exp(-((T - tz) / .018) ** 2)); Y = Y - (ca > 0) * (.0062 if soft else .0088) * pr * np.exp(-(X / (.0060 + .004 * (1 - up))) ** 2); G = np.stack([X, Y, Z], -1); q = np.broadcast_to(C(skin), G.shape); fr = (ca > 0)
    q = mixc(q, '#f58f78', blush * fr * np.exp(-((np.abs(X) - .058) / .017) ** 2 - ((T - .285) / .032) ** 2)); q = mixc(q, '#e0907a', .8 * fr * np.exp(-(X / .0052) ** 2 - ((T - tz + .020) / .0065) ** 2)); q = mixc(q, '#eba992', .5 * fr * np.exp(-(X / .008) ** 2 - ((T - .098) / .005) ** 2))
    if freckle:
        for fx, ft in ((.046, .30), (.056, .285), (.066, .305), (-.046, .30), (-.056, .285), (-.066, .305), (.004, .27), (-.006, .285)): q = mixc(q, '#c9785a', .7 * fr * np.exp(-((X - fx) / .0021) ** 2 - ((T - ft) * HH / .0021) ** 2))
    h.kind = 'Face'; h.grid(G, q, True); bv = BVHTree.FromPolygons(G.reshape(-1, 3).tolist(), [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(m - 1) for j in range(n)] if len(t) == m else [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(len(t) - 1) for j in range(n)])
    for sd in (-1, 1): h.ball((sd * .113, .012, ZC + .40 * HH), (.010, .022, .034), skin, 14, rotm((0, 0, 1), sd * .5) @ rotm((1, 0, 0), -.15)); h.ball((sd * .119, .006, ZC + .40 * HH), (.006, .013, .022), C(skin) * [.9, .72, .66], 12, rotm((0, 0, 1), sd * .5))
    h.kind = 'Eye'
    def fy(x, z): return np.array([(lambda r: r[0][1] if r[0] else -.05)(bv.ray_cast(Vector((float(i), -.4, float(k))), Vector((0, 1, 0)))) for i, k in zip(np.ravel(x), np.ravel(z))]).reshape(np.shape(x))
    def sheet(X, Z, Co, off): h.grid(np.stack([X, fy(X, Z) - off, Z], -1), np.clip(Co, 0, 1))
    def rib(X, Z, w0, w1, col, off): V = np.linspace(0, 1, 5)[:, None]; sheet(np.tile(X, (5, 1)), Z - w0 + V * (w0 + w1), np.broadcast_to(C(col), (5, len(X), 3)), off)
    if soft and soft.startswith('d:'): drawn_eyes(sheet, soft[2:], brow); h.kind = 'Body'; return
    if soft: soft_eyes(sheet, rib, soft, brow, browy); q_ = np.linspace(-1, 1, 20); rib(.0062 * q_ + .001, ZC + .192 * HH + .0022 * q_ ** 2, .0010 * np.cos(q_ * 1.5) ** .6, .0008 * np.cos(q_ * 1.5) ** .6, '#c77a60', .0010); rib(.0150 * np.linspace(-1, 1, 24), ZC + .128 * HH + (.0030 * smile - .0009) * np.linspace(-1, 1, 24) ** 2, .0009 * (1 - np.linspace(-1, 1, 24) ** 4) + .0003, .0009 * (1 - np.linspace(-1, 1, 24) ** 4) + .0003, '#a05a4a', .0010); h.kind = 'Body'; return
    EW, EH, EX, EZ = .0268, .0245, .0500, ZC + .395 * HH; u = np.linspace(-1, 1, 71); UP = lambda u: EH * ((.92 - lid) * (1 - np.abs(u + .14 * (1 - u * u)) ** 3.4) + .16 * u * (1 - u * u) - .04) + tilt * u * EH * .5; LO = lambda u: -EH * (.86 * (1 - np.abs(u - .12 * (1 - u * u)) ** 2.6) - .05 * u) + tilt * u * EH * .5
    e = C(eye); INK = '#2e1f2a'
    for sd in (-1, 1):
        ul = UP(u); ll = np.minimum(LO(u), ul - .0004); v = np.linspace(0, 1, 71)[:, None]; X = np.tile(sd * (EX + u * EW), (71, 1)); Z = EZ + ll + v * (ul - ll); q = np.broadcast_to(C('#fffaf4'), (71, 71, 3)); cx, cz, rx, rz = sd * (EX - .0010), EZ - .0002, .0150, .0206; r = np.hypot((X - cx) / rx, (Z - cz) / rz); y = (Z - cz) / rz
        q = mixc(q, '#b3aed0', .8 * sm(.0085, .0050, EZ + ul - Z)); I = np.broadcast_to(e, q.shape); I = mixc(I, np.clip(e * 1.6 + .22, 0, 1), sm(.10, -.85, y)); I = mixc(I, e * .28, sm(.0, .70, y)); I = mixc(I, e * .22, sm(.80, .93, r)); I = mixc(I, e * .10, sm(1.1, .9, np.hypot((X - cx) / (rx * .40), (Z - cz - .0006) / (rz * .45)))); k = sm(1.03, .95, r)[..., None]; q = q * (1 - k) + I * k
        q = mixc(q, '#ffffff', sm(1.12, .9, np.hypot((X - cx + .0058) / .0038, (Z - cz - .0085) / .0047))); q = mixc(q, '#fffbe8', .8 * sm(1.15, .85, np.hypot((X - cx - .0060) / .0022, (Z - cz + .0092) / .0024))); sheet(X, Z, q, .0008)
        ue = np.linspace(-1.02, 1.15, 50); zu = EZ + np.where(ue <= 1, UP(np.clip(ue, -1, 1)), UP(1.) + (ue - 1) * .02); th = (.0040 * sm(-1.05, -.2, ue) + .0026 * sm(.1, .95, ue)) * (1 - .92 * sm(1., 1.15, ue)); rib(sd * (EX + ue * EW), zu, th * .5, th * .75 + .0003, INK, .0016)
        ue = np.linspace(.05, .98, 24); rib(sd * (EX + ue * EW), EZ + LO(ue), .0013 * np.sin((ue - .05) / .93 * math.pi) ** .6, .0002 + 0 * ue, '#7a4640', .0014); ue = np.linspace(-.5, .8, 24); k = np.sin((ue + .5) / 1.3 * math.pi); rib(sd * (EX + ue * EW), EZ + UP(ue) + .0080, .0005 * k, .0005 * k, '#cf9078', .0010)
        t2 = np.linspace(0, 1, 26); wb = .0032 * np.sin(np.clip(t2 * 1.3 + .15, 0, 1) * math.pi / 2) * (1 - t2 ** 3) + .0002; rib(sd * (EX - .023 + .054 * t2), EZ + EH + .0125 + browy + .0062 * np.sin(t2 * 2.1) - .0010 * t2, wb, wb, brow, .0012)
    t2 = np.linspace(-1, 1, 24); wm = .0008 * (1 - t2 ** 4) + .0002; rib(.0125 * t2, ZC + .128 * HH + (.0030 * smile - .0009) * t2 ** 2 + .0008 * t2, wm, wm, '#94483e', .0010); h.kind = 'Body'

# ---- 髪 ----
def dirv(th, ph): th, ph = math.radians(th), math.radians(ph); return A(math.sin(th) * math.cos(ph), -math.cos(th) * math.cos(ph), math.sin(ph))
def lock(h, ctrl, w, col, th=.36, tip=1.8, drop=(0, 0, 0), N=16, glow=.42, gt=.46):
    """毛束。ctrl=(方位, 高さ, 浮き)を頭の楕円体の上でベジェ補間し、dropぶん毛先を垂らす"""
    D = [dirv(a, b) for a, b, _ in ctrl]; O = [o for *_, o in ctrl]; k = len(ctrl) - 1; P = []; Fl = []
    for t in np.linspace(0, 1, N): B = [math.comb(k, i) * t ** i * (1 - t) ** (k - i) for i in range(k + 1)]; v = nm(sum(b * q for b, q in zip(B, D))); o = sum(b * q for b, q in zip(B, O)); P.append(HC + v * (1 / np.linalg.norm(v / RA) + o) + np.array(drop) * t ** 2.2); Fl.append(v)
    lockp(h, np.array(P), np.array(Fl), w, col, th, tip, glow, gt)
def lockp(h, P, Fl, w, col, th=.36, tip=1.8, glow=.42, gt=.46):
    k0 = h.kind; h.kind = 'Hair'; N = len(P); M = 10; T = nm(np.gradient(P, axis=0)); n = nm(Fl - T * (Fl * T).sum(1, keepdims=True)); b = np.cross(T, n); t = np.linspace(0, 1, N); r = np.minimum(1, .45 + t * 1.8) * (1 - np.clip((t - .32) / .68, 0, 1) ** tip) + .012; a = np.arange(M) / M * TAU; x, y = np.cos(a), np.sin(a); y2 = np.where(y > 0, y, y * .5)
    G = P[:, None] + b[:, None] * (x[None] * w * .5 * r[:, None])[..., None] + n[:, None] * ((y2[None] * th * .5 - x[None] ** 2 * .10) * w * r[:, None])[..., None]; q = C(col)[None, None] * (.60 + .10 * t[:, None] + .36 * np.maximum(y, 0)[None] ** 1.3)[..., None] + np.clip(C(col) * .7 + .28, 0, 1)[None, None] * (glow * np.exp(-((t[:, None] - gt - .03 * x[None]) / .06) ** 2) * np.maximum(y, 0)[None] ** .6)[..., None]; h.grid(G, np.clip(q, 0, 1), True); h.kind = k0
def scalp(h, col): k0 = h.kind; h.kind = 'Hair'; G = np.array([[HC + dirv(th, ph) * (1 / np.linalg.norm(dirv(th, ph) / RA) + .002) for th in np.linspace(-180, 180, 49)[:-1]] for ph in np.concatenate([[89.9], np.linspace(80, -30, 16)])]); an = np.abs(np.linspace(-180, 180, 49)[:-1]); lim = np.where(an < 62, 40, np.where(an < 80, 12, -30)); G2 = G.copy(); ph = np.concatenate([[89.9], np.linspace(80, -30, 16)]); [G2.__setitem__((slice(None), j), np.array([HC + dirv(np.linspace(-180, 180, 49)[j], max(p, lim[j])) * (1 / np.linalg.norm(dirv(np.linspace(-180, 180, 49)[j], max(p, lim[j])) / RA) + .002) for p in ph])) for j in range(48)]; h.grid(G2, C(col) * .66, True); h.kind = k0
def hair(h, col, part=20, bangs=(), side=(-38, 5), back=(-48, 12), flick=.008, vol=.02, crown=1., spike=0, var=.10, tipcol=None):
    """後ろ・横・前髪・頭頂の順に束を重ねる"""
    scalp(h, col); cc = lambda: np.clip(C(col) * U(1 - var, 1 + var), 0, 1)
    for ring, (p0, dp, o, n) in enumerate(((54, 0, .004, back[1]), (66, 20, .5 * vol + .006, back[1] - 2), (78, 44, vol + .006, back[1] - 3))):
        for i in range(n): th = 90 + 180 * (i + .5 + U(-.2, .2)) / n; e = abs(th - 180) / 90; p1 = back[0] + dp + 12 * e; lock(h, ((th * .4 + 108, p0 + 16, .002), (th, p0 * .5 + 10, vol * .7 + .003 * ring), (th + U(-4, 4), p1 + 18, o + .004), (th + U(-10, 10), p1 + U(-6, 6), o + U(0, 1) * flick + spike * .5)), U(.040, .052), cc())
    for sd in (-1, 1):
        for lay, dp in enumerate((0, 15, 32)):
            n = side[1] - (lay > 0)
            for i in range(n): th = sd * (54 + 48 * (i + .5) / n + U(-3, 3)); s0 = part + sd * (14 + 22 * i / n); pe = side[0] + dp; lock(h, ((s0, 76 - 4 * lay, .003), (th * .9, 44, vol * .8), (th, pe * .3, .5 * vol + .004 * lay + .006), (th + sd * U(-3, 9), pe + 14 * (.5 - i / n) + U(-6, 6), .004 * lay + U(-.002, 1.3) * flick + spike * .5)), U(.032, .042), cc())
    for e, hh, w, o in bangs:
        sg = -1 if e < part else 1; lock(h, ((part + sg * 4 + U(-3, 3), 78, .004), (part + (e - part) * .3, 60, vol + .010), (part + (e - part) * .82, 32, o + .012), (e, hh, o - .004)), w, cc(), tip=2.1)
    for th, ph, o in ((-60, 40, .024), (-100, 32, .027), (-140, 34, .029), (180, 36, .030), (140, 32, .029), (100, 34, .026), (62, 38, .023), (-30, 42, .022), (-80, 54, .022), (120, 54, .022), (-160, 56, .022)): lock(h, ((part + (th - part) * .15, 85, .003), (th * .8, 70, vol + .002), (th, ph + 14, o * vol / .02), (th + U(-6, 6), ph - U(4, 14), o * vol / .02 * crown + spike)), U(.042, .054), cc())

# ---- 体 ----
def hand(h, w, d, n, col, curl=.5, sd=1, thumb=.5):
    """w=手首, d=指の向き, n=手のひらの向き"""
    d, n = nm(np.array(d, float)), np.array(n, float); n = nm(n - d * n.dot(d)); s_ = np.cross(d, n) * sd; R = np.stack([s_, n, d], 1); h.ball(w + d * .030, (.0225, .0135, .033), col, 16, R)
    for i in range(4):
        p = w + d * (.052 - .004 * abs(i - 1.3)) + s_ * (.0155 - .0105 * i); P = [p - d * .01]; a = 0
        for k, l in enumerate((.022, .017, .014)): a += curl * (.8 if k == 0 else 1.05); P.append(P[-1] + (d * math.cos(a) + n * math.sin(a)) * (l + (.01 if k == 0 else 0)) * (1 - .08 * abs(i - 1.3)))
        h.tube(P, [.0076, .0078, .0072, .0052], col, 9, 12)
    p = w + d * .016 + s_ * .017; h.tube([p, p + (s_ * .8 + d * .7 + n * .35) * .017, p + (s_ * .8 + d * .7 + n * .35) * .017 + (d * .8 + n * (.3 + thumb) - s_ * thumb * .6) * .020], [.0088, .0082, .0058], col, 9, 10)
def foot(h, an, yaw, col, sole='#4a322c', top=.13, cuff=None, w=1., lace=None):
    """靴。anは足首"""
    R = rotm((0, 0, 1), yaw); g = an[2] - .062; q = lambda T, A_: mixc(np.broadcast_to(C(col), T.shape + (3,)), np.clip(C(col) * 1.25, 0, 1), .5 * band(T, .78, 1.2, .05))
    def sh(G, T, A_): G = (G - an) @ R.T + an; z = G[..., 2]; G[..., 2] = np.maximum(z, g + .010 + 0 * z); return G
    P = [an + A(0, .044, -.030), an + A(0, .034, -.026), an + A(0, .0, -.020), an + A(0, -.045, -.030), an + A(0, -.085, -.036), an + A(0, -.112, -.040), an + A(0, -.122, -.041)]; Rr = [(.0005, .0005), (.028 * w, .032), (.034 * w, .040), (.039 * w, .030), (.041 * w, .025), (.030 * w, .019), (.0005, .0005)]; h.loft(P, Rr, q, 28, 30, up=(0, 0, 1), shape=sh)
    def so(G, T, A_): G = (G - an) @ R.T + an; return G
    ys = np.linspace(-1, 1, 24); o = [(.045 * w * math.cos(a) * (1 - .22 * (math.sin(a) > 0) * math.sin(a)), -.039 - .092 * math.sin(a) if math.sin(a) > 0 else -.039 - .092 * math.sin(a) * .96) for a in np.linspace(0, TAU, 40, endpoint=False)]; G = np.array([[[x * k, (y + .039) * k - .039, g - an[2] + z] for x, y in o] for k, z in ((.01, .013), (.98, .013), (1, .009), (1, .002), (.97, 0), (.01, 0))]); h.grid(so(G + an, 0, 0), sole, True)
    h.loft([an + A(0, .004, -.018), an + A(0, .003, .03), an + A(0, .002, top)][::-1], [(.047 * w, .049 * w), (.037 * w, .040 * w), (.036 * w, .042 * w)], col, 32, 20, th=.004, fold=lambda T, A_: .0022 * np.sin(T * 22 + np.sin(A_) * 1.5) * band(T, .25, .95, .1))
    if cuff: h.loft([an + A(0, .002, top + .010), an + A(0, .002, top - .034)], [(.051 * w, .053 * w), (.055 * w, .057 * w)], cuff, 32, 8, th=.006, fold=lambda T, A_: .002 * np.sin(A_ * 6))
    if lace:
        for k in (.25, .55): h.loft([an + A(0, .003, top * k + .008), an + A(0, .003, top * k - .008)], [(.042 * w, .046 * w)] * 2, lace, 32, 4, th=.004)
def leg(h, hip, an, pole, col, r=(.066, .064, .052, .045), puff=.5, end=.10, seed=0, stripe=None):
    k, an = ik(hip, an, .262, .258, pole); e = an + nm(k - an) * end; f = lambda T, A_: puff * (.0045 * np.sin(A_ * 3 + T * 9 + seed) * (.3 + T) + .0065 * np.sin(T * 34 + 1.8 * np.sin(A_ + seed)) * sm(.62, .85, T) + .003 * np.sin(T * 40 + 2 * np.sin(A_)) * band(T, .36, .56, .06)); q = (lambda T, A_: mixc(np.broadcast_to(C(col), T.shape + (3,)), stripe, band(np.abs(np.abs(A_ - math.pi) - math.pi / 2), -1, .13, .02))) if stripe else col
    h.loft([hip + A(0, 0, .03), hip * .55 + k * .45, k, e + (k - e) * .28, e], [r[0], r[1], r[2] * (1 + .15 * puff), r[2] * (1 + .45 * puff), r[3]], q, 40, 60, fold=f); return k, an
def arm(h, sd, wr, pole, col, r=(.047, .040, .037, .040), puff=.4, end=1., cuff=None, cl=.16, th=.004, s0=None, bare=None):
    """袖。端は前腕の割合end"""
    s_ = A(sd * SHX, 0, SHZ) if s0 is None else np.array(s0); e, wr = ik(s_, np.array(wr, float), L1, L2, pole); E_ = e + (wr - e) * end; f = lambda T, A_: puff * (.0045 * np.sin(T * 30 + 1.6 * np.sin(A_)) * (band(T, .36, .60, .07) + .8 * sm(.74, .92, T)) + .003 * np.sin(A_ * 4 + T * 8)); q = (lambda T, A_: mixc(np.broadcast_to(C(col), T.shape + (3,)), cuff, sm(1 - cl - .004, 1 - cl + .004, T))) if cuff else col
    up = (0, -1, 0) if abs(nm(wr - s_)[1]) < .75 else (0, 0, 1)
    if bare: h.loft([s_, e, wr], [.031, .026, .0195], bare, 28, 24, up=up)
    else: h.loft([e, wr], [.024, .0195], '#fbdcc0', 20, 8, up=up)
    if end > 0: h.loft([s_ + A(-sd * .035, 0, .012), s_ + A(sd * .006, 0, -.004), s_ * .5 + e * .5, e, e + (E_ - e) * .55, E_], [r[0] * .50, r[0] * .92, r[1], r[1] * .98, r[2], r[3]], q, 40, 56, fold=f, th=th, up=up)
    return e, wr
TOR = [(.968, .040, .038), (.950, .066, .046), (.930, .104, .056), (.895, .112, .066), (.840, .104, .071), (.770, .092, .068), (.700, .090, .068), (.640, .098, .075), (.570, .100, .080)]
def torso(h, col, k=1., z0=.57, fold=.4, col2=None): T_ = [q for q in TOR if q[0] >= z0 - 1e-6]; h.loft([(0, .002, z) for z, *_ in T_], [(x * k, y * k) for _, x, y in T_], col, 64, 60, fold=lambda T, A_: fold * (.003 * np.sin(A_ * 5 + T * 6) * sm(.2, .6, T) + .004 * np.sin(T * 26 + 1.5 * np.sin(A_ * 2)) * band(T, .52, .72, .06)))
def neck(h, col='#fbdcc0'): h.kind = 'Skin'; h.loft([(0, .012, 1.055), (0, .010, .985), (0, .006, .95)], [.038, .037, .048], C(col) * [.93, .84, .82], 28, 10); h.kind = 'Body'
def tails(h, z, rx, ry, L, col, open_=.35, flare=.5, trim=None, nf=9, amp=.012, a1=None, lenf=None, sway=(0, 0), th=.005, z0w=0, seed=0, line=None, cy=0, m=50):
    """帯から下の裾。前がopen_ラジアンずつ開く"""
    a0 = open_; a1 = TAU - open_ if a1 is None else a1
    def sh(G, T, A_):
        l = L * (lenf(A_) if lenf else 1); c = A(0, cy, z); out = np.stack([np.sin(A_), -np.cos(A_), 0 * A_], -1); w = T ** 1.15; r = np.stack([np.sin(A_) * rx, -np.cos(A_) * ry, 0 * A_], -1); f = amp * T * np.sin(A_ * nf + seed + .8 * np.sin(A_ * 2 + T * 2)); G = c + r + out * (flare * l * w + f)[..., None]; G[..., 2] = z - l * T * (1 - .10 * flare * T) + f * .15; G[..., 0] += sway[0] * T ** 1.8; G[..., 1] += sway[1] * T ** 1.8; return G
    def q(T, A_):
        k = np.broadcast_to(C(col), T.shape + (3,)); ed = np.minimum(A_ - a0, a1 - A_)
        if trim: k = mixc(k, trim, np.maximum(sm(.900, .908, T), sm(.075, .062, ed) if open_ > .02 else 0))
        if line: k = mixc(k, line, np.maximum(band(T, .845, .868, .004), band(ed, .11, .135, .008) * (T < .868) if open_ > .02 else 0))
        return k
    h.loft([(0, 0, z), (0, 0, z - L)], [(rx, ry)] * 2, q, 150, m, a0, a1, th=th, shape=sh)
def cape(h, L, col, a0=.55, a1=TAU - .55, trim=None, line=None, flare=.42, nf=8, amp=.013, r=1., lenf=None, sway=(0, 0), z=.965, th=.005, seed=0, edge=None, motif=None):
    """肩に掛けた布。首→肩→垂れ"""
    def sh(G, T, A_):
        l = L * (lenf(A_) if lenf else 1); s_ = T * l; sx, cx = np.sin(A_), np.cos(A_); R0 = .050; sh_ = .078 * r + .040 * np.abs(sx) * r; an = .20 + (math.atan2(.93, flare) - .20) * sm(.45, 1.45, s_ / sh_); ds = np.diff(s_, axis=0, prepend=0); rr = R0 + np.cumsum(np.cos(an) * ds, 0) * 1.06; zz = np.cumsum(np.sin(an) * ds, 0); f = amp * sm(.25, 1, T) * np.sin(A_ * nf + seed + .7 * np.sin(A_ * 3)); rr = rr + f; G = np.stack([sx * rr * 1.04, -cx * rr * .92 + .012, z + .006 - zz + (edge(T, A_) if edge else 0)], -1); G[..., 0] += sway[0] * T ** 2; G[..., 1] += sway[1] * T ** 2; return G
    def q(T, A_):
        k = np.broadcast_to(C(col), T.shape + (3,)); ed = np.minimum(A_ - a0, a1 - A_); cl = a1 - a0 > TAU - .02
        if trim: k = mixc(k, trim, np.maximum(sm(.915, .923, T), 0 if cl else sm(.060, .050, ed)))
        if line: k = mixc(k, line, np.maximum(band(T, .860, .885, .004), 0 if cl else band(ed, .10, .125, .008) * (T < .885)))
        return motif(k, T, A_) if motif else k
    h.loft([(0, 0, z), (0, 0, z - L)], [(.1, .1)] * 2, q, 170, 60, a0, a1, th=th, shape=sh)
def scarf(h, col, z=.985, R=.070, r=.030, tail=None, hi=1., y=.006):
    n, m = 90, 26; a, b = np.meshgrid(np.linspace(0, TAU, n, endpoint=False), np.linspace(0, TAU, m, endpoint=False), indexing='ij'); fo = .0045 * np.sin(b * 4 + a * 2) + .0030 * np.sin(b * 7 - a * 3) + .004 * np.sin(a * 3 + 1); rr = r + fo; q = R + .006 * np.cos(a) + rr * np.cos(b); G = np.stack([np.sin(a) * q * 1.06, -np.cos(a) * q + y, z + rr * hi * np.sin(b) + .010 * np.sin(a + .6) - .010 * np.cos(a)], -1); G = np.concatenate([G, G[:1]], 0); co = C(col)[None, None] * (.80 + .24 * np.cos(b * 4 + a * 2) * .5 + .12)[..., None]; h.grid(G, np.clip(np.concatenate([co, co[:1]], 0), 0, 1), True)
    if tail: P, w, tr = tail; h.ribbon(P, w, lambda T, V: mixc(mixc(np.broadcast_to(C(col), T.shape + (3,)), tr, band(T, .86, .90, .006)), tr, band(T, .93, .95, .005)), (0, -1, .1), .005, 44, lambda t, v: .010 * np.sin(v * 2.4 + t * 5) + .012 * np.sin(t * 9))
def strap(h, p0, p1, w, col, out=(.0, 0, 0), k=1.12, n=30, th=.005):
    """胴に斜めに掛けた革 (前後ひとまわり)"""
    zf = lambda a: p0 + (p1 - p0) * (.5 - .5 * np.sin(a))
    P = []; N = []
    for a in np.linspace(0, TAU, 60):
        z = zf(a); rx = np.interp(z, [q[0] for q in TOR][::-1], [q[1] for q in TOR][::-1]) * k; ry = np.interp(z, [q[0] for q in TOR][::-1], [q[2] for q in TOR][::-1]) * k; P.append(A(math.sin(a) * rx, -math.cos(a) * ry, z)); N.append(A(math.sin(a), -math.cos(a), .15))
    h.ribbon(P, w, lambda T, V: mixc(np.broadcast_to(C(col), T.shape + (3,)), np.clip(C(col) * 1.5 + .05, 0, 1), band(np.abs(V), .72, .82, .04)), N, th, 90)
def buckle(h, c, s_, col='#e3b45a', yaw=0): R = rotm((0, 0, 1), yaw); h.box(c, (s_, .008, s_), col, R, .3); h.box(np.array(c) + R @ A(0, -.003, 0), (s_ * .55, .008, s_ * .55), C(col) * .55, R, .3)
def pouch(h, c, s_, col, yaw=0): R = rotm((0, 0, 1), yaw); h.box(c, (s_, s_ * .55, s_), col, R, .35); h.box(np.array(c) + R @ A(0, -.004, s_ * .24), (s_ * 1.08, s_ * .62, s_ * .56), C(col) * .82, R, .35); h.ball(np.array(c) + R @ A(0, -s_ * .33, .02 * s_), s_ * .08, '#e3b45a', 8)
def pose(h, G0, yaw=0, tilt=0, nod=0):
    """頭まわり (Face/Eye/Hair) を首で傾ける"""
    R = rotm((0, 0, 1), yaw) @ rotm((0, 1, 0), tilt) @ rotm((1, 0, 0), nod); c = A(0, .012, 1.0)
    for k, n0 in G0.items():
        p = h.parts.get(k)
        if p:
            for i in range(n0, len(p[0])): p[0][i] = (p[0][i] - c) @ R.T + c - A(0, 0, .024)
    h.hc = R @ (HC - c) + c - A(0, 0, .024)
def star(k, T, A_, col, n, t0, s_, L=1.): 
    a = ((A_ * n / TAU) % 1 - .5) * 6.2832 / n * .30; d = (T - t0) * L; r = np.hypot(a, d); g = np.arctan2(d, a); return mixc(k, col, sm(s_ * 1.06, s_ * .94, r / (.55 + .45 * np.abs(np.cos(g * 2)) ** 1.5) ))
