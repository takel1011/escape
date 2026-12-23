"""cloth.blend に髪・髭・目・靴・巻き布・帯・道具を足し、全体を塗って hero.blend にする"""
from common import *
from human import body, part, FACE, lips
from mathutils.bvhtree import BVHTree
import sys, bmesh
random.seed(9); np.random.seed(9)
bpy.ops.wm.open_mainfile(filepath=OUT + '/cloth.blend'); sc = bpy.context.scene; K = {k: np.array(v) if isinstance(v, list) else v for k, v in json.loads(sc['J']).items()}
sh, el, wr, hp, kn, an, nk, hd, wz, H = [K[k] for k in 'sh el wr hp kn an nk hd wz H'.split()]
ob = bpy.data.objects; skin, tun, tr, sk, cp, cw, tl = [ob[n] for n in ('Skin', 'Coat', 'Trousers', 'Skirt', 'Cape', 'Cowl', 'ScarfTail')]
for o in (skin, tun, tr, sk, cp, cw, tl): o.modifiers.clear()
V, UV, G = body(face=FACE); J = lambda n: V[sorted({i for f in G['joint-' + n] for i, _ in f})].mean(0); eye, mou, jaw = J('l-eye'), lips(V), J('jaw'); nk, hd = J('neck'), J('head'); H = max(V[i, 2] for f in G['body'] for i, _ in f)
bpy.data.objects.remove(skin); skin, _ = part(V, UV, G, ['body'], 'Skin')   # 顔だけ直した時も布はそのまま使う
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
cut(skin, lambda c: (c[:, 2] > nk[2] - .06) & (np.abs(c[:, 0]) < .2) | (np.abs(c[:, 0]) > el[0] + .06) & (c[:, 2] > hp[2] - .35))
c = coords(skin); ax = np.abs(c[:, 0]); eb = np.sqrt(((ax - eye[0]) / .026) ** 2 + ((c[:, 2] - eye[2]) / .017) ** 2); mb = np.sqrt((c[:, 0] / .026) ** 2 + ((c[:, 2] - mou[2]) / .011) ** 2); tipz = c[(ax < .01) & (c[:, 2] > mou[2] + .008) & (c[:, 2] < eye[2])]; tipz = tipz[np.argmin(tipz[:, 1])][2]; nb = np.sqrt((c[:, 0] / .017) ** 2 + ((c[:, 2] - tipz) / .013) ** 2)
wv = sm(1., 1.5, eb) * sm(1.5, 2.6, mb) * sm(1.3, 2.0, nb) * (c[:, 1] < eye[1] + .06) * (c[:, 2] > mou[2] - .024) * (c[:, 2] < eye[2] + .06) * (ax < .09); g_ = skin.vertex_groups.new(name='sm'); [g_.add([i], float(w), 'REPLACE') for i, w in enumerate(wv) if w > 0]; m_ = skin.modifiers.new('s', 'SMOOTH'); m_.factor = .5; m_.iterations = 14; m_.vertex_group = 'sm'; apply_mods(skin); skin.vertex_groups.clear()   # 頬と額の凹凸をならす
from scipy.ndimage import gaussian_filter as gf, map_coordinates
T0 = bv(skin); GX, GZ = np.linspace(-.066, .066, 133), np.linspace(mou[2] - .024, eye[2] + .062, 137); xx, zz = np.meshgrid(GX, GZ); hy = np.full(xx.shape, np.nan)
for i in range(len(GZ)):
    for j_ in range(len(GX)): h = T0.ray_cast(Vector((GX[j_], eye[1] - .2, GZ[i])), Vector((0, 1, 0))); hy[i, j_] = h[0][1] if h[0] else np.nan
raw = hy.copy(); far_ = np.isnan(hy); hy[far_] = np.nanmax(hy); er = np.minimum(*[np.sqrt(((xx - q * eye[0]) / .025) ** 2 + ((zz - eye[2]) / .019) ** 2) for q in (-1, 1)]); nose_ = (np.abs(xx) < .017) & (zz > mou[2] + .004) & (zz < eye[2] + .006); lipm = (np.abs(xx) < .026) & (np.abs(zz - mou[2]) < .012); ok = ~far_ & (er > 1) & ~nose_ & ~lipm & (np.abs(xx) < .060)
B_ = lambda x, z: np.stack([np.ones_like(x), x ** 2, x ** 4, x ** 6, z, z ** 2, z ** 3, z ** 4, x ** 2 * z, x ** 2 * z ** 2, x ** 4 * z], -1); sx, sz = xx / .06, (zz - (eye[2] + mou[2]) / 2) / .05; co_, *_ = np.linalg.lstsq(B_(sx[ok], sz[ok]), hy[ok], rcond=None); base_ = B_(sx, sz) @ co_   # 目・鼻・口のない、なめらかな顔の面
rest = np.where(ok, hy - base_, 0); wt = gf(ok.astype(float), 5); base_ = base_ + gf(rest, 5) / np.maximum(wt, .15)
tz = mou[2] + .019; up_ = np.clip((zz - tz) / (eye[2] + .004 - tz), 0, 1); prof = np.where(zz >= tz, (1 - up_) ** 2.2 * .86 + .14 * (1 - up_ ** 3), np.exp(-((zz - tz) / .0042) ** 2)); base_ -= .0088 * prof * np.exp(-(xx / (.0042 + .0030 * (1 - up_))) ** 2)   # 小さく尖った鼻
base_ -= .0016 * np.exp(-(xx / .013) ** 2 - ((zz - mou[2] + .0055) / .0045) ** 2) ; base_ = gf(base_, .8)
rE = np.sqrt((xx / .056) ** 2 + ((zz - (GZ[0] + GZ[-1]) / 2) / ((GZ[-1] - GZ[0]) / 2)) ** 4 ** 1); wE = 1 - sm(.62, .92, rE); raw = gf(np.where(far_, 0, raw), 1.2) / np.maximum(gf((~far_).astype(float), 1.2), .05); fy = np.where(far_, base_, base_ * wE + np.nan_to_num(raw) * (1 - wE)) - .0006
FY = lambda x, z: map_coordinates(fy, [(np.asarray(z) - GZ[0]) / (GZ[1] - GZ[0]), (np.asarray(x) - GX[0]) / (GX[1] - GX[0])], order=1, mode='nearest')
keep_ = (rE < .985) & ~far_; idx = -np.ones(xx.shape, int); idx[keep_] = np.arange(keep_.sum()); face = mesh('Face', np.stack([xx[keep_], fy[keep_], zz[keep_]], 1), [[idx[i, k], idx[i, k + 1], idx[i + 1, k + 1], idx[i + 1, k]] for i in range(len(GZ) - 1) for k in range(len(GX) - 1) if keep_[i:i + 2, k:k + 2].all()])
c = coords(skin); q = np.sqrt((c[:, 0] / .056) ** 2 + ((c[:, 2] - (GZ[0] + GZ[-1]) / 2) / ((GZ[-1] - GZ[0]) / 2)) ** 4); un = (q < .88) & (c[:, 1] < eye[1] + .03); c[un, 1] = np.maximum(c[un, 1], FY(c[un, 0], c[un, 2]) + .004); skin.data.vertices.foreach_set('co', c.ravel()); skin.data.update()   # 元の目鼻は面の裏へ隠す
sub(skin, 1); c = coords(skin); head = c[:, 2] > nk[2] - .02
pass; n1, n2, n3 = fbm(c, 14, 4, 1), fbm(c, 60, 3, 5), fbm(c, 170, 2, 9)
SKN = hexc('#fbd9bb'); s = np.tile(SKN, (len(c), 1)); ax = np.abs(c[:, 0])
hz = lambda p: (p[..., 2] > eye[2] + .056 - .010 * np.minimum(np.abs(p[..., 0]) / .05, 1) ** 3 - np.clip(p[..., 1] - (eye[1] - .005), 0, .2) * 1.45)   # 生え際
s = mixc(s, hexc('#5a4038'), .95 * hz(c) * head); cols(skin, s, .25)
c = coords(face); q = np.tile(SKN, (len(c), 1)); ax = np.abs(c[:, 0]); q = mixc(q, hexc('#f79f86'), .38 * np.exp(-((ax - eye[0] - .004) / .012) ** 2 - ((c[:, 2] - eye[2] + .027) / .007) ** 2)); q = mixc(q, hexc('#d98a74'), .75 * np.exp(-((c[:, 0] + .001) / .0042) ** 2 - ((c[:, 2] - tz + .0052) / .0016) ** 2)); q = mixc(q, hexc('#e8a48c'), .55 * np.exp(-(c[:, 0] / .0055) ** 2 - ((c[:, 2] - mou[2] + .0085) / .0013) ** 2)); q = mixc(q, hexc('#5a4038'), .95 * hz(c)); cols(face, q, .25)
# ---- 目・眉・口: 面に沿って貼る絵 ----
av, af, ac = [], [], []
def sheet(X, Z, C, off):
    n_, m_ = X.shape; k0 = len(av); av.extend(np.stack([X, FY(X, Z) - off, Z], -1).reshape(-1, 3)); ac.extend(np.clip(C, 0, 1).reshape(-1, 3)); af.extend([[k0 + i * m_ + k, k0 + i * m_ + k + 1, k0 + (i + 1) * m_ + k + 1, k0 + (i + 1) * m_ + k] for i in range(n_ - 1) for k in range(m_ - 1)])
def ribbon(X, Z, w0, w1, col, off): V_ = np.linspace(0, 1, 5)[:, None]; sheet(np.tile(X, (5, 1)), Z - w0 + V_ * (w0 + w1), np.tile(col, (5, len(X), 1)), off)
EW, EH, EZ = .0205, .0150, eye[2] - .003; u = np.linspace(-1, 1, 91)
UPL = lambda u: EH * (.90 * (1 - np.abs(u + .12 * (1 - u * u)) ** 3.6) + .16 * u * (1 - u * u) - .06); LOL = lambda u: -EH * (.84 * (1 - np.abs(u - .10 * (1 - u * u)) ** 2.6) - .06 * u)
UPL_, LOL_ = UPL(u), LOL(u); LOL_ = np.minimum(LOL_, UPL_ - .0004); INK = hexc('#33222a')
for sd in (-1, 1):
    X0 = sd * (eye[0] + .001) + sd * u * EW; v_ = np.linspace(0, 1, 91)[:, None]; Z = EZ + LOL_ + v_ * (UPL_ - LOL_); X = np.tile(X0, (91, 1)); C_ = np.tile(hexc('#fffaf4'), (91, 91, 1)); mx = lambda C_, col, t: C_ * (1 - t[..., None]) + hexc(col) * t[..., None]
    cx, cz = sd * (eye[0] - .0002), EZ + .0014; r = np.sqrt(((X - cx) / .0110) ** 2 + ((Z - cz) / .0142) ** 2); zz_ = (Z - cz) / .0142; top_ = EZ + UPL_ - Z
    C_ = mx(C_, '#b9b4cf', .75 * sm(.0050, .0030, top_)); I_ = np.tile(hexc('#2f8fa3'), (91, 91, 1)); I_ = mx(I_, '#8fe0da', sm(.15, -.85, zz_)); I_ = mx(I_, '#164a63', sm(.05, .75, zz_)); I_ = mx(I_, '#123446', sm(.80, .93, r)); pu = np.sqrt(((X - cx) / .0046) ** 2 + ((Z - cz - .0005) / .0068) ** 2); I_ = mx(I_, '#0d1f2c', sm(1.08, .92, pu)); t = sm(1.02, .96, r)[..., None]; C_ = C_ * (1 - t) + I_ * t
    C_ = mx(C_, '#ffffff', sm(1.12, .92, np.sqrt(((X - cx + .0042) / .0027) ** 2 + ((Z - cz - .0060) / .0033) ** 2))); C_ = mx(C_, '#e8ffff', .85 * sm(1.15, .85, np.sqrt(((X - cx - .0044) / .0015) ** 2 + ((Z - cz + .0066) / .0017) ** 2))); sheet(X, Z, C_, .0005)
    ue = np.linspace(-1.02, 1.17, 60); zu = EZ + np.where(ue <= 1, UPL(np.clip(ue, -1, 1)), UPL(1.) + (ue - 1) * .012); th = .0032 * sm(-1.05, -.2, ue) * (1 - .92 * sm(1.0, 1.17, ue)) + .0016 * sm(.1, .95, ue) * (1 - sm(1.0, 1.17, ue)); ribbon(sd * (eye[0] + .001) + sd * ue * EW, zu, th * .45, th * .75 + .0002, INK, .0010)   # 上まつ毛
    ue = np.linspace(.10, .98, 26); ribbon(sd * (eye[0] + .001) + sd * ue * EW, EZ + LOL(ue), .0009 * np.sin((ue - .10) / .88 * math.pi) ** .6, .0002 + 0 * ue, hexc('#7a4a48'), .0009)          # 下まつ毛
    ue = np.linspace(-.55, .85, 30); ribbon(sd * (eye[0] + .001) + sd * ue * EW, EZ + UPL(ue) + .0056, .0004 * np.sin((ue + .55) / 1.4 * math.pi), .0003 * np.sin((ue + .55) / 1.4 * math.pi), hexc('#c98b78'), .0006)   # 二重
    t = np.linspace(0, 1, 30); wb = .0021 * np.sin(np.clip(t * 1.25 + .12, 0, 1) * math.pi * .5) * (1 - t ** 3) + .0002; ribbon(sd * (eye[0] - .019 + .043 * t), EZ + EH + .0082 + .0042 * np.sin(t * 2.0) - .0012 * t, wb, wb, hexc('#5d4038'), .0008)   # 眉
t = np.linspace(-1, 1, 30); wm = .00055 * (1 - t ** 4) + .00025 * (1 - (np.abs(t) - .8) ** 2 * 20).clip(0, 1); ribbon(.0085 * t, mou[2] + .0004 - .0012 * t ** 2, wm, wm, hexc('#8a4038'), .0007)   # 口
ey = mesh('Eye', av, af); cols(ey, np.array(ac), .3)

# ---- 毛: 先細りの細い板を束ねる ----
hv, hf, hc = [], [], []
def strand(pts, w, col, flat=None):
    k0 = len(hv); L = len(pts); pts = np.array(pts); tg = np.gradient(pts, axis=0)
    for i, p in enumerate(pts):
        n = flat[i] if flat is not None else p - hd; b = np.cross(tg[i], n); b /= np.linalg.norm(b) + 1e-9; t = i / (L - 1); r = w * min(1, 1.5 - 1.5 * t) * min(1, .45 + t * 4) * .5; hv.extend([p - b * r, p + b * r]); hc.extend([col * (.6 + .5 * t)] * 2)
        if i: q = k0 + i * 2; hf.append([q - 2, q - 1, q + 1, q])
hcol = lambda: mixc(hexc('#7a5240')[None], hexc('#b98a66'), [np.clip(random.gauss(.40, .12), 0, .9)])[0] * random.uniform(.94, 1.06)
tie = np.array(near([0, .4, hd[2] + .015])[0]) + [0, .012, 0]; c = coords(skin); ax = np.abs(c[:, 0]); nor = np.empty(len(c) * 3); skin.data.vertices.foreach_get('normal', nor); nor = nor.reshape(-1, 3); roots = np.where(hz(c) & (c[:, 2] > nk[2] + .035) & (ax < .11))[0]
top = c[head][:, 2].max(); whorl = np.array(near([.018, hd[1] + .055, top + .1])[0])
GLOW = hexc('#ffd9a0') * .62
def lock(pts, fl, w, th, col, tip=1.5):
    """根元は細く、中ほどでふくらみ、鋭い先で終わる毛束"""
    k0 = len(hv); L = len(pts); tg = np.gradient(pts, axis=0); M = 8
    for i, p in enumerate(pts):
        n = fl[i] - tg[i] * fl[i].dot(tg[i]) / (tg[i].dot(tg[i]) + 1e-12); n /= np.linalg.norm(n) + 1e-9; b = np.cross(tg[i], n); b /= np.linalg.norm(b) + 1e-9; t = i / (L - 1); r = min(1, .5 + t * 1.6) * (1 - max(0, (t - .35) / .65) ** tip) + .012
        for k in range(M): a = k / M * math.tau; x, y = math.cos(a), math.sin(a); hv.append(p + b * x * w * .5 * r + n * (y * th * .5 - x * x * w * .10) * r); hc.append(col * (.58 + .10 * t + .36 * max(y, 0) ** 1.5) + GLOW * math.exp(-((t - .46 - .03 * x) / .060) ** 2) * max(y, 0) ** .7)
        if i: q = k0 + (i - 1) * M; hf.extend([[q + k, q + (k + 1) % M, q + M + (k + 1) % M, q + M + k] for k in range(M)])
# 頭を楕円体とみなし、向き (方位 th: 0=正面 +=本人の左, 高さ ph) で毛束の道を決める
hs = c[head & (c[:, 2] > eye[2])]; ce = np.array([0, (hs[:, 1].min() + hs[:, 1].max()) / 2, eye[2] + .012]); ra = np.array([np.abs(hs[hs[:, 2] > eye[2] + .03][:, 0]).max(), (hs[:, 1].max() - hs[:, 1].min()) / 2 - .002, top - ce[2]])
def dirv(th, ph): th, ph = math.radians(th), math.radians(ph); return np.array([math.sin(th) * math.cos(ph), -math.cos(th) * math.cos(ph), math.sin(ph)])
def path(ctrl, N=14):
    """ctrl: (方位, 高さ, 浮き) を3〜4点。向きの上でベジェ曲線を引く"""
    P_, F_ = [], []; D_ = [dirv(a, b) for a, b, _ in ctrl]; O_ = [o for _, _, o in ctrl]; m = len(ctrl) - 1
    for t in np.linspace(0, 1, N):
        B_ = [math.comb(m, k) * t ** k * (1 - t) ** (m - k) for k in range(m + 1)]; v = nmv(sum(b * q for b, q in zip(B_, D_))); o = sum(b * q for b, q in zip(B_, O_)); r = 1 / np.linalg.norm(v / ra); h = Sk.ray_cast(Vector(ce + v * .4), Vector(-v), .4); kb = float(sm(.05, -.45, v[2]) * sm(-.35, .15, v[1])) if h[0] else 0; r = r * (1 - kb) + (min(r, .4 - h[3] + .004) if h[0] else r) * kb; P_.append(ce + v * (r + o)); F_.append(v)
    return np.array(P_), np.array(F_)
U_ = random.uniform; PART = 24          # 分け目は本人の左寄り
def put(ctrl, w, th=.008, col=None, tip=1.5, fine=0):
    P_, F_ = path(ctrl); col = hcol() if col is None else col; lock(P_, F_, w * 1.30, th * 1.35, col, tip)
    for _ in range(fine): o_ = U_(-.35, .35) * w; b = np.cross(np.gradient(P_, axis=0), F_); b /= np.linalg.norm(b, axis=1)[:, None]; strand((P_ + b * o_ * np.linspace(1, .1, 14)[:, None] + F_ * th * .42)[1:], U_(.0014, .0024), col * U_(.80, 1.28), F_[1:])
for ring_, (p0, p1, o1, n_) in enumerate(((52, -56, .012, 15), (64, -34, .018, 13), (76, -10, .028, 11))):   # 後ろ: 襟足は長く首に沿い、上ほど短く重なる
    for i in range(n_):
        th = 92 + (176 * (i + .5 + U_(-.25, .25)) / n_); e = abs(th - 180) / 88; put(((th * .4 + 108, p0 + 14, .003), (th, p0 * .5 + 8, .016 + .004 * ring_), (th + U_(-5, 5), p1 + 16 * e + 18, o1 + .002), (th + U_(-12, 12), p1 + 16 * e + U_(-7, 7), o1 + U_(0, .010))), U_(.022, .032), .009)
for sd in (-1, 1):                      # 横: 耳にかかり、頬の線に沿って内へ入る
    for lay, (n_, pe, o_) in enumerate(((6, -46, .004), (5, -30, .014), (5, -12, .024))):
        for i in range(n_):
            th = sd * (50 + 50 * (i + .5) / n_ + U_(-3, 3)); s0 = PART + sd * (14 + 22 * i / n_); put(((s0, 74 - 4 * lay, .004), (th * .9, 42, .017 + .003 * lay), (th, pe * .3, o_ + .008), (th + sd * U_(-3, 9), pe + 16 * (i / n_ - .5) * -1 + U_(-7, 7), o_ + U_(-.003, .010))), U_(.018, .026), .008)
# 前髪: 分け目から大きく流し、額と眉をのぞかせる。(終わりの方位, 高さ, 太さ, 浮き)
for e_, h_, w_, o_ in ((-54, -30, .024, .008), (-46, -20, .027, .012), (-36, -9, .028, .016), (-26, -2, .027, .018), (-15, -7, .021, .017), (-6, -14, .015, .015), (-40, 4, .026, .022), (-20, 7, .024, .022), (-7, 3, .022, .020), (2, -2, .019, .017)):
    put(((PART - 6 + U_(-3, 3), 76, .006), (PART * .4 + e_ * .30, 60, .030), (e_ * .66 + 4, 32, o_ + .012), (e_, h_, o_ - .006)), w_, .009, tip=2.1)
for e_, h_, w_, o_ in ((56, -30, .024, .008), (48, -18, .027, .013), (39, -7, .026, .017), (29, 0, .024, .018), (20, 3, .020, .017), (50, 3, .025, .022), (33, 11, .023, .022)):
    put(((PART + 2 + U_(-3, 3), 76, .006), (PART + (e_ - PART) * .25, 60, .027), (PART + (e_ - PART) * .8 - 2, 32, o_ + .011), (e_, h_, o_ - .006)), w_, .009, tip=2.1)
for th, ph, o_ in ((-60, 38, .026), (-100, 30, .028), (-140, 32, .030), (180, 34, .032), (140, 30, .030), (100, 32, .027), (62, 36, .024), (-30, 40, .024), (-80, 52, .024), (120, 52, .024), (-160, 54, .024)): put(((PART + (th - PART) * .15, 84, .004), (th * .8, 68, .018), (th, ph + 14, o_), (th + U_(-6, 6), ph - U_(4, 14), o_ + .004)), U_(.022, .028), .009)   # 頭頂の動き
put(((150, 84, .004), (120, 80, .012), (60, 82, .018), (20, 74, .017)), .009, .005); put(((-160, 82, .004), (-150, 74, .022), (-120, 66, .032), (-100, 56, .030)), .010, .005)
hair = mesh('Hair', hv, hf); b_ = bmesh.new(); b_.from_mesh(hair.data); bmesh.ops.recalc_face_normals(b_, faces=b_.faces[:]); b_.to_mesh(hair.data); b_.free(); cols(hair, np.array(hc), 1)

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
allo = [skin, face, ey, hair, tun, tr, sk, cp, cw, tl, bt, rope, *W, *bits]; A = bv(*[o for o in allo if o is not hair]); Ao = bv(*O); dirs = np.random.normal(size=(20, 3)); dirs /= np.linalg.norm(dirs, axis=1)[:, None]
for o in allo + O:                       # 奥まった所を暗く
    c = coords(o); n = np.empty(len(c) * 3); o.data.vertices.foreach_get('normal', n); n = n.reshape(-1, 3); T = Ao if o in O else A; occ = np.zeros(len(c)); two = 0
    if o in (hair, ey, face): P[o.name] = np.clip(P[o.name], 0, 1); continue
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
studio(560, 900, 24); S = [((0, 0, .95), 4.5, 20, 4, 78), ((0, 0, .95), 4.5, 200, 4, 78), ((0, 0, H - .14), 1.05, 24, 2, 85), ((0, 0, H - .14), 1.05, 0, 0, 85), ((0, 0, H - .14), 1.05, 100, 4, 85), ((0, 0, H - .14), 1.05, 180, 4, 85)]; w = [int(a) for a in sys.argv[1:] if a.isdigit()] or range(3)
for i in w: shoot(f'd{i}.png', *S[i])
