"""手描きの絵にする仕上げ。揺れるペン線・二度なぞり・斜線の影・塗りむらと塗り残し・紙の地。
sketch.py 入力.npz 出力.png [揺れの番号]   (番号を変えると線が描き直されて見える)"""
import numpy as np, sys, os
from PIL import Image
from scipy import ndimage as nd
OUT = os.environ.get('NAGORI_OUT', '/tmp/claude-0/s/793846099825/scratchpad/out'); d = np.load(OUT + '/' + sys.argv[1]); al, li, no, de = [d[k].astype(float) for k in ('al', 'li', 'no', 'de')]; H, W = al.shape[:2]; S = max(W, H) / 900; boil = int(sys.argv[3]) if len(sys.argv) > 3 else 0
hx = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]); srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 0, None) ** (1 / 2.4) - .055); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); yy, xx = np.mgrid[0:H, 0:W].astype(float); G = nd.gaussian_filter
def nz(sx, sy=None, seed=0, oc=3, ang=0):   # 大きさ sx,sy(px) のむら。ang で筆の向き
    sy = sy or sx; r = np.random.default_rng(seed); c, s = np.cos(ang), np.sin(ang); u, v = (xx * c + yy * s) / (sx * S), (-xx * s + yy * c) / (sy * S); u -= u.min(); v -= v.min(); o = np.zeros((H, W)); a = 1
    for k in range(oc): f = 2 ** k; t = r.normal(size=(257, 257)); o += a * nd.map_coordinates(t, [(v * f) % 256, (u * f) % 256], order=1); a *= .55
    return o / 1.35
def warp(a, amp, size, seed):
    dx, dy = nz(size, seed=seed, oc=2) * amp * S, nz(size, seed=seed + 1, oc=2) * amp * S; c = [np.clip(yy + dy, 0, H - 1), np.clip(xx + dx, 0, W - 1)]; return nd.map_coordinates(a, c, order=1) if a.ndim == 2 else np.stack([nd.map_coordinates(a[..., k], c, order=1) for k in range(a.shape[2])], -1)
cov = al[..., 3]; c1 = np.maximum(cov, 1e-3); A_ = srgb(np.clip(al[..., :3] / c1[..., None], 0, 1)); sun = li[..., 0]; sky = G(li[..., 2], 1.5 * S); z = np.where(cov < .5, 400, de[..., 0] / c1); far = ss(24, 130, z); paper = hx('#fbf2dd'); INK = hx('#43303a')
# 線: 向き・奥行き・色の変わり目。遠くは細く少なく
n = no[..., :3] / c1[..., None]; g = lambda a: np.hypot(nd.sobel(a, 0), nd.sobel(a, 1)); en = sum(g(n[..., k]) for k in range(3)); ez = g(np.log(np.maximum(z, 1))); ec = sum(g(A_[..., k]) for k in range(3)); near = 1 - ss(16, 60, z) * .8
E = np.clip(ss(1.0, 2.8, en) * .55 + ss(.05, .16, ez) * 1.0 + ss(.8, 1.9, ec) * .55, 0, 1) * near; busy = ss(.16, .40, G(E, 7 * S)); E = E * (1 - .75 * busy)
press = np.clip(.72 + .42 * nz(34, seed=8), .15, 1.25)   # 筆圧
def line(seed, w): e = warp(E, 1.5, 38, seed); e = np.maximum(e, nd.grey_dilation(e, 3) * .55 * (press > .85)) if w > 1 else e; return np.clip(G(e, .42 * S) * 1.55, 0, 1)
l1 = line(101 + boil * 10, 2) * press; l2 = line(102 + boil * 10, 1) * ss(.0, .9, nz(60, seed=9 + boil)) * .55; ink = np.clip(np.maximum(l1, l2) * (.80 + .25 * nz(2.2, seed=4, oc=1)), 0, .95)
# 色: 線と少しずれた水彩。ふち溜まり・むら・塗り残し
w_ = lambda a: warp(a, 2.1, 46, 31); Cw, sw, kw, cw, fw = w_(A_), w_(sun), w_(sky), w_(cov), w_(far); hat = lambda a: a + (a - a.mean(-1, keepdims=True)) * .10
sh = ss(.18, .52, sw + .10 * nz(20, 9, 1, ang=-.5)); ao = ss(.08, .85, kw); lit = hat(Cw) * hx('#fffaec') * 1.02 + .035; shd = hat(Cw) * hx('#b3a6d6') * (.80 + .22 * ao[..., None]); img = shd * (1 - sh[..., None]) + lit * sh[..., None]
pig = 1 + .085 * nz(70, 45, 12, 4) + .050 * nz(26, 3.2, 5, 3, -.62) + .030 * nz(2.0, seed=6, oc=1); img = paper * (1 - (1 - img / paper) * np.clip(pig, .6, 1.4)[..., None])
eb = G(np.clip(ss(.05, .16, ez) + ss(.8, 1.9, ec) * .8, 0, 1) * near, 2.6 * S); rim = np.clip(eb * 1.5, 0, 1) * (1 - .6 * busy); img *= 1 - .13 * rim[..., None]
gap = ss(.75, 1.25, nz(24, 11, 77, 3, -.6)) * np.clip(eb * 3.2, 0, 1) * sh * (1 - .8 * busy) * (cw > .5); img = img * (1 - gap[..., None] * .80) + paper * gap[..., None] * .80
img = img * (1 - fw[..., None] * .60) + hx('#cfeae0') * fw[..., None] * .60
# 空: クレヨンで塗った空と、紙を残した雲
t = np.clip(yy / H / .62, 0, 1)[..., None]; skyc = hx('#5fc3d6') * (1 - t) + hx('#d8f0df') * t; st = np.clip(.80 + .20 * nz(60, 3.4, 21, 3, -.35), 0, 1.1)[..., None]; skyc = paper * (1 - st) + skyc * st; X, Y = xx / H, yy / H; cl = np.full((H, W), -1.)
for cx, cy, r in ((1.02, .20, .16), (1.17, .165, .13), (.90, .235, .09), (.36, .10, .10), (.50, .13, .08), (1.24, .33, .10), (.66, .30, .08)): cl = np.maximum(cl, 1 - np.hypot((X - cx) / 1.7, (Y - cy) * np.where(Y > cy, 1.9, 1.)) / r)
cn = cl + .16 * nz(60, seed=11, oc=4); c = ss(.02, .10, cn)[..., None]; low = ss(.30, .75, cn + (Y - .20) * 2.2)[..., None]; skyc = skyc * (1 - c) + (paper * (1 - low * .35) + hx('#a9cbe0') * low * .35) * c; cl_ink = ss(.10, .25, g(c[..., 0])) * .35 * press * (cov < .5)
img = img * cw[..., None] + skyc * (1 - cw[..., None]); ink = np.maximum(ink * np.maximum(G(cov, 2), .0), cl_ink)
# 斜線の影: 暗いほど太く、いちばん暗い所は交差させる
def hatch(ang, gap_, seed, amt): u = xx * np.cos(ang) + yy * np.sin(ang) + nz(48, seed=seed, oc=2) * 2.6 * S; p = np.abs((u / (gap_ * S)) % 1 - .5) * 2; w = np.clip(amt, 0, 1) * .42 * np.clip(.8 + .35 * nz(30, seed=seed + 3), .2, 1.4); return ss(w + .16, w - .06, p) * (amt > .03)
dk = ss(.35, .95, 1 - sh) * (cw > .5) * (1 - fw) * near * (1 - .65 * ss(.10, .30, G(E, 9 * S))); h1 = hatch(.62, 6.6, 51 + boil, dk * .85); h2 = hatch(-.75, 7.4, 61 + boil, dk * ss(.55, .25, ao) * .8); hh = np.clip(h1 * .34 + h2 * .26, 0, .55)[..., None]; img = img * (1 - hh) + img * hx('#5a4a78') * hh
img = img * (1 - ink[..., None]) + (img * .22 + INK * .78) * ink[..., None]
# 紙
pg = nz(1.6, seed=71, oc=2) * .5 + nz(5, seed=72, oc=2) * .5; img = np.clip(img, 0, 1) * (1 + .020 * pg[..., None]); L = img.mean(-1, keepdims=True); img = L + (img - L) * 1.06; Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).save(OUT + '/' + sys.argv[2])
