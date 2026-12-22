"""素の色・光・向き・奥行きから、厚塗りと茶のペン線の絵にする (Unityの画面効果と同じ手順)"""
import numpy as np, sys, os
from PIL import Image
from scipy import ndimage as nd
OUT = os.environ.get('NAGORI_OUT', '/tmp/claude-0/s/793846099825/scratchpad/out'); d = np.load(OUT + '/' + sys.argv[1]); al, li, no, de = [d[k].astype(float) for k in ('al', 'li', 'no', 'de')]; H, W = al.shape[:2]; rng = np.random.default_rng(2)
hx = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]); lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 0, None) ** (1 / 2.4) - .055); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def fbm(sx, sy, oc=4, seed=0):
    r = np.random.default_rng(seed); o = np.zeros((H, W)); a = 1
    for k in range(oc): h, w = max(2, int(H / sy * 2 ** k)) + 3, max(2, int(W / sx * 2 ** k)) + 3; o += a * nd.map_coordinates(r.normal(size=(h, w)), np.meshgrid(np.linspace(1, h - 2, H), np.linspace(1, w - 2, W), indexing='ij'), order=1); a *= .55
    return o / 1.6
S = W / 900; cov = al[..., 3]; sun = li[..., 0]; sky = nd.gaussian_filter(li[..., 2], 1.2 * S); br = fbm(26 * S, 12 * S, 3, 1); sh = ss(.20, .50, sun + .07 * br)     # 光と影は筆の跡でまじわる
al_ = srgb(np.clip(al[..., :3] / np.maximum(cov, 1e-3)[..., None], 0, 1)); warm, cool = hx('#fff6d8'), hx('#8f86c4'); ao = ss(.10, .85, sky)[..., None]
lit = al_ * warm * .98 + .02; shd = al_ * (cool * .80 + .20 * np.array([.55, .75, .7])) * (.62 + .45 * ao); img = shd * (1 - sh[..., None]) + lit * sh[..., None]; img *= (.80 + .22 * ao); img *= 1 + .055 * fbm(40 * S, 9 * S, 4, 5)[..., None]
z = de[..., 0] / np.maximum(cov, 1e-3); z = np.where(cov < .5, 400, z); far = ss(24, 130, z); img = img * (1 - far[..., None] * .62) + hx('#cdeee2') * far[..., None] * .62
# 空と雲
yy, xx = np.mgrid[0:H, 0:W] / H; t = np.clip(yy / .62, 0, 1)[..., None]; skyc = hx('#58c8d8') * (1 - t) + hx('#d9f5e0') * t; w1 = fbm(150 * S, 70 * S, 6, 11); cl = np.zeros((H, W))
for cx, cy, r in ((1.02, .20, .16), (1.17, .165, .13), (.90, .235, .09), (.36, .10, .10), (.50, .13, .08), (1.24, .33, .10), (.66, .30, .08)): cl = np.maximum(cl, 1 - np.hypot((xx - cx) / 1.7, (yy - cy) * np.where(yy > cy, 1.9, 1.)) / r)
c = ss(.0, .16, cl + .20 * w1); cs = ss(-.1, .55, cl + .35 * fbm(60 * S, 40 * S, 5, 3) + (.22 - yy) * .8); cloud = hx('#bfd9e8') * (1 - cs[..., None]) + hx('#fffbe9') * cs[..., None]; skyc = skyc * (1 - c[..., None] * .95) + cloud * c[..., None] * .95; img = img * cov[..., None] + skyc * (1 - cov[..., None])
# ペン線: 向き・奥行き・色の変わり目
n = no[..., :3] / np.maximum(cov, 1e-3)[..., None]; g = lambda a: np.hypot(nd.sobel(a, 0), nd.sobel(a, 1)); en = sum(g(n[..., k]) for k in range(3)); lz = np.log(np.maximum(z, 1)); ez = g(lz); ec = sum(g(al_[..., k]) for k in range(3)); near = 1 - ss(18, 60, z) * .75
ink = np.clip(ss(1.1, 3.0, en) * .36 + ss(.05, .16, ez) * .75 + ss(.9, 2.3, ec) * .16, 0, 1) * near; ink = nd.gaussian_filter(ink, .45 * S) * (.72 + .42 * fbm(30 * S, 30 * S, 3, 8)); ink = np.clip(ink * 1.25, 0, .92); ink = (ink * (1 - .72 * ss(.10, .30, nd.gaussian_filter(ink, 7 * S))))[..., None]; dark = np.clip(img * np.array([.40, .27, .34]), 0, 1) * .75 + hx('#4a2a33') * .25; img = img * (1 - ink) + dark * ink
# 仕上げ: にじむ光と、わずかな紙目
b = np.stack([nd.gaussian_filter(np.clip(img[..., k] - .72, 0, 1), 9 * S) for k in range(3)], -1); img = img + b * .22 * np.array([1, .9, .6]); L = img.mean(-1, keepdims=True); img = L + (img - L) * 1.04; img = np.clip(img, 0, 1); img = img + (ss(0, 1, img) - img) * .18; img *= 1 + .012 * rng.normal(size=(H, W, 1)); Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).save(OUT + '/' + sys.argv[2])
