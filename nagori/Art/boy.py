"""決まった主人公 (麻の服・ペンの目) を骨つきで作り、動きを付ける。
boy.py [動き名...]  -> OUT/boy.pkl {parts, bones, clips}、確認用のコマ並べ boy_sheet.png"""
import os
from heroes import *
import heroes_cast as HC_, motion as M, time
class Boy(Hero):
    tag = 'Torso'
    def grid(s, G, Co, close=False, th=0, inner=.62):
        if s.log is not None: s.log.append((s.kind, s.tag, G, close))
        super().grid(G, s.wash(G, Co), close, th, inner)
    def wash(s, G, Co):   # 手で塗った色むら
        Co = np.broadcast_to(C(Co) if isinstance(Co, str) else Co, G.shape)
        if s.kind != 'Body' or s.log is None: return Co
        x, y, z = G[..., 0], G[..., 1], G[..., 2]; n = np.sin(x * 41 + 3 * np.sin(z * 23)) * np.sin(z * 37 + 2 * np.sin(y * 31 + x * 17)) + .6 * np.sin(x * 90 - z * 75 + 2 * np.sin(z * 50)); return np.clip(Co * (1 + .10 * n[..., None]) + .025 * np.maximum(n, 0)[..., None], 0, 1)
    def ink(s, g, pts, w=.0030, col=None, tw=0, n=None, jit=1., off=.0018):
        """布の面 g の上に線を引く。pts=[(縦0..1, 横0..1)]、tw>0 なら少しずらして二度なぞる"""
        G, close = g; m, k = G.shape[:2]; p = np.array(pts, float); d = np.concatenate([[0], np.cumsum(np.hypot(np.diff(p[:, 0]) * 1.0, np.diff(p[:, 1]) * 2.0))]); d /= d[-1]; n = n or max(10, int(len(p) * 6)); n = max(n, 10); rg = s.rg
        for pas in range(1 + (tw > 0)):
            t = np.linspace(0, 1, n) if pas == 0 else np.linspace(rg.uniform(0, .12), rg.uniform(.86, 1), n); q = PchipInterpolator(d, p)(t) if len(p) > 2 else p[0] + (p[1] - p[0]) * t[:, None]; f = rg.uniform(0, 9)
            u = np.clip(q[:, 0], 0, 1) * (m - 1); v = q[:, 1] * (k if close else k - 1); v = v % k if close else np.clip(v, 0, k - 1); C_ = np.concatenate([G, G[:, :1]], 1) if close else G
            sam = lambda u, v: (lambda i, j, a, b: (C_[i, j] * (1 - a) * (1 - b) + C_[np.minimum(i + 1, m - 1), j] * a * (1 - b) + C_[i, np.minimum(j + 1, C_.shape[1] - 1)] * (1 - a) * b + C_[np.minimum(i + 1, m - 1), np.minimum(j + 1, C_.shape[1] - 1)] * a * b))(np.minimum(u.astype(int), m - 1), np.minimum(v.astype(int), C_.shape[1] - 1), (u - np.minimum(u.astype(int), m - 1))[:, None], (v - np.minimum(v.astype(int), C_.shape[1] - 1))[:, None])
            P = sam(u, v); e = .35; du = sam(np.clip(u + e, 0, m - 1), v) - sam(np.clip(u - e, 0, m - 1), v); dv = sam(u, (v + e) % k if close else np.clip(v + e, 0, k - 1)) - sam(u, (v - e) % k if close else np.clip(v - e, 0, k - 1)); N = nm(np.cross(du, dv)); ce = np.stack([np.interp(u, np.arange(m), G.mean(1)[:, i]) for i in range(3)], 1)
            N *= np.sign(((P - ce) * N).sum(1).mean() + 1e-12) if close or np.ptp(G[..., 0]) > .1 else np.sign(-N[:, 1].mean() + 1e-12); T = nm(np.gradient(P, axis=0)); B = nm(np.cross(N, T)); L = np.linalg.norm(np.diff(P, axis=0), axis=1).sum(); tt = t * L
            P = P + B * (jit * (.0011 * np.sin(tt * 95 + f) + .0007 * np.sin(tt * 230 + 2 * f)) + (pas * tw))[:, None]; ww = w * (.55 + .45 * np.sin(np.clip(t * 1.0, 0, 1) * math.pi) ** .5) * (1 + .22 * np.sin(tt * 70 + f)) * (.62 if pas else 1); ww = ww * PEN; X = np.linspace(-.5, .5, 3)
            keep = s.log; s.log = None; Hero.grid(s, P[:, None] + B[:, None] * (X[None] * ww[:, None])[..., None] + N[:, None] * (off + .0003 * pas), C(col or INKC)); s.log = keep
    def hatch(s, g, t0, t1, a0, a1, n, w=.0021, col=None, slant=.05, cross=False):
        for i in range(n):
            f = (i + .5 + s.rg.uniform(-.25, .25)) / n; a = a0 + (a1 - a0) * f; q = s.rg.uniform(.0, .22) * (t1 - t0); s.ink(g, [(t0 + q, a - slant), (t1 - s.rg.uniform(0, .25) * (t1 - t0), a + slant)], w, col, n=12)
    def add(s, V, F, Co, N=None): super().add(V, F, Co, N); s.tags.setdefault(s.kind, []).append((s.tag, len(np.asarray(V).reshape(-1, 3))))
PEN = float(os.environ.get('PEN', 1))   # ペンの太さ (体験版は遠目でも消えないよう太く)
INKC, WAVE = '#4a342e', '#4f86b0'
LN, IN, BR, RD, SK, RO = '#ecdfc4', '#6f8ca3', '#8a6242', '#b5604a', '#fbdcc0', '#b08a5a'
SKZ, SKL, SKF, SKR = .672, .165, .52, (.106, .086)
def skirt_at(a, T): w = T ** 1.15; r = SKF * SKL * w; return A(math.sin(a) * (SKR[0] + r), -math.cos(a) * (SKR[1] + r), SKZ - SKL * T * (1 - .10 * SKF * T))
def build():
    h = Boy('boy'); h.tags = {}; h.log = []; h.rg = random.Random(3); hc = '#8d6444'; P = {}
    h.tag = 'Head'; head(h, soft='d:pen', slim=.62, brow=tuple(C(hc) * .55), blush=.22, smile=.85); hair(h, hc, 12, HC_.B2, (-42, 5), (-60, 11), .012, .024, 1.1, .0, .07); lock(h, ((30, 84, .004), (70, 82, .022), (130, 74, .042), (160, 62, .046)), .030, hc); pose(h, {k: 0 for k in ('Face', 'Eye', 'Hair')}); h.tag = 'Neck'; neck(h)
    for sd, s in ((1, 'L'), (-1, 'R')):
        a = A(sd * .060, .0, .062); hip = A(sd * .054, 0, .575); h.tag = 'Leg.' + s; k, _ = leg(h, hip, a, (0, -1, 0), IN, (.076, .076, .066, .050), .8, .085, sd); h.tag = 'Foot.' + s; foot(h, a, sd * .10, BR, '#553a2c', top=.105); P['UpperLeg.' + s], P['LowerLeg.' + s], P['Foot.' + s] = hip, k, a
        d = nm(A(sd * .64, -.04, -.77)); s0 = A(sd * SHX, 0, SHZ); h.tag = 'Arm.' + s; el, wr = arm(h, sd, s0 + d * .3045, (0, 1, -.1), LN, (.050, .049, .052, .046), .9, .74, '#d8c7a2', .14); n = nm(A(-sd * .77, 0, -.64)); fd = nm(wr - el); h.tag = 'Hand.' + s; hand(h, wr, fd, n, SK, .14, -sd, .35); P.update({'UpperArm.' + s: s0, 'LowerArm.' + s: el, 'Hand.' + s: wr, 'fd' + s: fd, 'pn' + s: nm(n - fd * fd.dot(n))})
    h.tag = 'Torso'; torso(h, LN, 1.06, .60, .5); h.loft([(0, .004, .972), (0, .004, .945)], [(.050, .050), (.074, .060)], LN, 50, 8, .25, TAU - .25, th=.005); [h.ribbon([(-.010 * s_, -.080, .925 - .022 * k), (.010 * s_, -.081, .908 - .022 * k)], .005, BR, (0, -1, 0), .002, 6) for k in range(3) for s_ in (-1, 1)]; strap(h, .945, .705, .016, '#7a5638', k=1.15)
    h.belt(.676, .020, .108, .088, RO, dz=lambda a: .004 * np.sin(a * 2)); h.tag = 'Skirt'; tails(h, SKZ, *SKR, SKL, LN, .02, SKF, '#c9b48e', 8, .009, a1=TAU - .02); h.tag = 'Rope'; [h.tube([(.030, -.090, .674), (.034 + k * .012, -.108, .63), (.040 + k * .020, -.122, .585)], .0052, RO, 8) for k in (0, 1)]
    h.tag = 'Neck'; scarf(h, RD, .978, .056, .020); h.tag = 'Scarf'; [h.ribbon([(.008, -.082, .965), (.014 + k * .02, -.100, .935), (.010 + k * .045, -.104, .895)], (.016, .030, .036), RD, (0, -1, .1), .004, 14) for k in (0, 1)]
    decorate(h)
    h.kind = 'Oar'; h.tag = 'Oar'; d = A(0, 0, 1.); g = A(0, 0, 0); h.tube([g - d * .52, g + d * .24], .0115, '#a87a4c', 12, 14); h.loft([d * .20, d * .28, d * .38, d * .49, d * .52], [(.012, .012), (.034, .011), (.044, .009), (.036, .008), (.006, .002)], lambda T, A_: mixc(HC_.BASE(T, '#b98a58'), '#d9b98a', sm(.72, .74, T)), 26, 30, up=(0, -1, 0)); h.kind = 'Body'
    # 骨
    B = []; add = lambda n, p, a, b: B.append((n, p, np.array(a, float), np.array(b, float))); add('Hips', None, (0, .006, .610), (0, .006, .680)); add('Spine', 'Hips', (0, .006, .680), (0, .006, .760)); add('Chest', 'Spine', (0, .006, .760), (0, .006, .840)); add('UpperChest', 'Chest', (0, .006, .840), (0, .010, .950)); add('Neck', 'UpperChest', (0, .010, .950), (0, .012, 1.0)); add('Head', 'Neck', (0, .012, 1.0), (0, .012, 1.27))
    for sd, s in ((1, 'L'), (-1, 'R')):
        g = lambda k: P[k + '.' + s]; fd, pn = P['fd' + s], P['pn' + s]; add('Shoulder.' + s, 'UpperChest', (sd * .022, .004, .925), g('UpperArm')); add('UpperArm.' + s, 'Shoulder.' + s, g('UpperArm'), g('LowerArm')); add('LowerArm.' + s, 'UpperArm.' + s, g('LowerArm'), g('Hand')); w = g('Hand'); add('Hand.' + s, 'LowerArm.' + s, w, w + fd * .056); add('Fingers1.' + s, 'Hand.' + s, w + fd * .056, w + fd * .082); add('Fingers2.' + s, 'Fingers1.' + s, w + fd * .082, w + fd * .108)
        add('UpperLeg.' + s, 'Hips', g('UpperLeg'), g('LowerLeg')); add('LowerLeg.' + s, 'UpperLeg.' + s, g('LowerLeg'), g('Foot')); t = g('Foot') + A(sd * .008, -.080, -.040); add('Foot.' + s, 'LowerLeg.' + s, g('Foot'), t); add('Toe.' + s, 'Foot.' + s, t, t + A(sd * .004, -.045, 0))
    NC = 10; ch = []
    for i in range(NC): a = (i + .5) / NC * TAU; Q = [skirt_at(a, t) for t in (.0, .5, 1.)]; [add(f'Skirt{i}_{k}', 'Hips' if k == 0 else f'Skirt{i}_0', Q[k], Q[k + 1]) for k in (0, 1)]; ch.append((f'Skirt{i}', 'Hips', 2))
    Q = [A(.010, -.084, .962), A(.024, -.100, .930), A(.030, -.104, .895)]; [add(f'Scarf_{k}', 'UpperChest' if k == 0 else 'Scarf_0', Q[k], Q[k + 1]) for k in (0, 1)]; ch.append(('Scarf', 'UpperChest', 2)); return h, B, ch, NC
def decorate(h):
    """服と体に、縫い目・しわ・斜線・模様をペンで描き込む"""
    log, R = h.log, h.rg; h.log = None; sel = lambda tag, m, kind='Body': [(G, c) for k, t, G, c in log if t == tag and k == kind and G.shape[0] == m]; U_ = R.uniform; f_ = lambda a: (a / TAU) % 1
    h.kind = 'Body'; h.tag = 'Torso'; g = sel('Torso', 60)[0]; tz = lambda z: (.968 - z) / .398
    for sd in (-1, 1):
        for i in range(5): a = sd * U_(.35, 1.5); t1 = tz(.688); h.ink(g, [(t1, f_(a) if a > 0 else a / TAU + 1), (t1 - .07, (a * 1.06) / TAU + (a < 0)), (t1 - U_(.13, .24), (a * 1.0 + .10 * sd) / TAU + (a < 0))], .0030)   # 帯に寄るしわ
        o = 0 if sd > 0 else 1; h.ink(g, [(.16, o + sd * 1.02 / TAU), (.27, o + sd * .80 / TAU), (.36, o + sd * .74 / TAU)], .0032, tw=.002); h.ink(g, [(.20, o + sd * 1.15 / TAU), (.33, o + sd * .98 / TAU), (.43, o + sd * 1.0 / TAU)], .0026); h.hatch(g, .34, .52, o + sd * 1.05 / TAU, o + sd * 1.65 / TAU, 9)
    pk = [(tz(.862), .36 / TAU), (tz(.862), .80 / TAU), (tz(.815), .80 / TAU), (tz(.800), .58 / TAU), (tz(.815), .36 / TAU), (tz(.862), .36 / TAU)]
    for a, b in zip(pk, pk[1:]): h.ink(g, [a, b], .0027, tw=.0016, n=12)   # 胸の物入れ
    h.ink(g, [(tz(.850), .38 / TAU), (tz(.850), .78 / TAU)], .0018); [h.ink(g, [(tz(.845 - .006 * i), (.44 + .05 * i) / TAU), (tz(.822 - .003 * i), (.42 + .05 * i) / TAU)], .0016, n=10) for i in range(3)]
    h.tag = 'Skirt'; g = sel('Skirt', 50)[0]; n = 22; h.ink(g, [(.955, .003), (.955, .997)], .0026, tw=.003, n=220); h.ink(g, [(.985, .003), (.985, .997)], .0034, n=220)
    for row, (t0, am, c, w) in enumerate(((.80, .062, WAVE, .0044), (.72, .040, '#86b6c4', .0030))): x = np.linspace(.004, .996, n * 8 + 1); h.ink(g, [(t0 + am * (1 - abs(math.sin(math.pi * (n * q + .5 * row)))) , q) for q in x], w, c, n=n * 24, jit=.5)   # 裾の波
    for i in range(22): a = (i + U_(.1, .9)) / 22; h.ink(g, [(.02, a), (U_(.12, .2), a + U_(-.006, .006)), (U_(.25, .52), a + U_(-.010, .010))], U_(.0022, .0034))
    [h.hatch(g, .30, .62, a, a + .07, 7) for a in (.20, .72)]
    for s, sd in (('L', 1), ('R', -1)):
        h.tag = 'Arm.' + s; g = sel(h.tag, 56)[0]; G = g[0]; na = np.array([G[28, j] - G[28].mean(0) for j in range(G.shape[1])]); un = np.argmin(na[:, 2]) / G.shape[1]; fr = np.argmin(na[:, 1]) / G.shape[1]
        h.ink(g, [(.862, 0), (.862, .5), (.862, .999)], .0032, tw=.0026, n=70); h.ink(g, [(.99, 0), (.99, .5), (.99, .999)], .0032, tw=.0024, n=70); h.ink(g, [(.20, un - .30), (.17, un - .5), (.20, un - .70)], .0032, tw=.0022, n=40)   # 袖ぐり
        for i in range(7): t = .46 + .035 * i + U_(-.01, .01); a = un + U_(-.30, .10); h.ink(g, [(t, a), (t + .018, a + .12), (t - .006, a + U_(.20, .30))], U_(.0022, .0032))
        for i in range(9): a = i / 9 + U_(0, .05); h.ink(g, [(.845, a), (U_(.76, .80), a + U_(-.02, .02))], .0024, n=10)
        h.hatch(g, .24, .42, un - .16, un + .16, 8); h.hatch(g, .62, .80, un - .16, un + .16, 8); [h.ink(g, [(.89 + .03 * k, fr + .1 * q), (.925 + .03 * k, fr + .1 * q + .03)], .0018, WAVE, n=10) for k in range(2) for q in range(-4, 5)]
        h.tag = 'Leg.' + s; g = sel(h.tag, 60)[0]; G = g[0]; na = G[25] - G[25].mean(0); ou = np.argmax(na[:, 0] * sd) / G.shape[1]; fr = np.argmin(na[:, 1]) / G.shape[1]; inn = ou + .5; sg = 1 if (ou - fr) % 1 < .5 else -1
        h.ink(g, [(.02, ou), (.5, ou), (.97, ou)], .0030, '#33485c', tw=.0036, n=60); h.ink(g, [(.13, fr + sg * .03), (.19, fr + sg * .10), (.23, ou - sg * .02)], .0032, '#33485c', tw=.002, n=24)
        for i in range(6): t = .44 + .035 * i; a = fr + U_(-.16, .02); h.ink(g, [(t, a), (t + .016, a + .09), (t - .004, a + U_(.15, .22))], U_(.0024, .0034), '#33485c')
        for i in range(14): a = i / 14 + U_(0, .04); h.ink(g, [(.985, a), (.93, a + U_(-.01, .01)), (U_(.80, .89), a + U_(-.02, .02))], U_(.0024, .0034), '#33485c')
        h.hatch(g, .30, .48, inn - .14, inn + .14, 9, .0024, '#33485c'); h.hatch(g, .62, .80, inn - .16, inn + .16, 9, .0024, '#33485c'); h.hatch(g, .56, .70, ou - .06, ou + .06, 5, .0024, '#33485c')
        h.tag = 'Foot.' + s; g = sel(h.tag, 20)[0]; h.ink(g, [(.03, 0), (.03, .5), (.03, .999)], .0036, tw=.003, n=50); [h.ink(g, [(.16 + .17 * k, q * .075), (.30 + .17 * k, -q * .075)], .0036, '#ead9b4', n=10) for k in range(4) for q in (-1, 1)]; [h.ink(g, [(.12 + .17 * k, .10 * q), (.13 + .17 * k, .10 * q + .008)], .0040, n=10) for k in range(5) for q in (-1, 1)]; h.hatch(g, .2, .8, .60, .74, 6); g = sel(h.tag, 30)[0]; [h.ink(g, [(t, .30), (t + .02, .5), (t, .70)], .0030, n=20) for t in (.62, .66)]
    h.tag = 'Neck'; g = sel('Neck', 91)[0]; [h.ink(g, [(q0, b), (q0 + .14, b + .05), (q0 + U_(.22, .34), b + .02)], U_(.0026, .0036), '#6e2f28', n=36) for q0, b in ((U_(0, .7), U_(.05, .62)) for _ in range(20))]
    h.tag = 'Scarf'; [([h.ink(g, [(.05, .3), (.95, .35)], .0024, '#6e2f28'), h.ink(g, [(.80, .02), (.80, .98)], .0036, '#f3dcb8', n=14), h.ink(g, [(.88, .02), (.88, .98)], .0026, '#f3dcb8', n=14)]) for g in sel('Scarf', 14)]
    h.tag = 'Head'; h.kind = 'Eye'; dk = tuple(C('#8d6444') * .30)
    for g in sel('Head', 16, 'Hair') if PEN < 1.5 else []:   # 髪の毛筋
        for q in range(R.choice((1, 2, 2, 3))): a = .25 + U_(-.16, .16); h.ink(g, [(U_(.05, .25), a), (.5, a + U_(-.03, .03)), (U_(.70, .93), .25)], U_(.0014, .0026), dk, n=16, jit=.4, off=.0010)
    h.kind = 'Body'; h.log = None
def weights(h, B, V, kind, NC):
    I = {b[0]: i for i, b in enumerate(B)}; hd = {b[0]: b[2] for b in B}; tl = {b[0]: b[3] for b in B}; W = np.zeros((len(V), len(B))); p0 = 0
    def seq(v, pts, bones, soft):   # 折れ線に沿った長さで骨を割り当てる
        best = np.full(len(v), 1e9); s_ = np.zeros(len(v)); L = 0; J = []
        for i in range(len(pts) - 1):
            d = pts[i + 1] - pts[i]; l = np.linalg.norm(d); t = (v - pts[i]) @ d / l; t = np.clip(t, -9 if i == 0 else 0, 9 if i == len(pts) - 2 else l); r = np.linalg.norm(v - pts[i] - t[:, None] * d / l, axis=1); m = r < best; best[m] = r[m]; s_[m] = L + t[m]; L += l; J.append(L)
        w = np.ones((len(v), len(bones))); 
        for k in range(len(bones) - 1): c = ([0] + J)[k + (len(pts) - len(bones))] if False else J[k]; u = sm(c - soft[k], c + soft[k], s_); w[:, k] *= 1 - u; w[:, k + 1:] *= u[:, None]
        return w, s_
    for tag, n in h.tags[kind]:
        v = V[p0:p0 + n]; w = np.zeros((n, len(B))); s = tag[-1]
        if tag == 'Head': w[:, I['Head']] = 1
        elif tag == 'Neck': u = sm(.955, 1.0, v[:, 2]) if kind == 'Skin' else sm(.95, 1.05, v[:, 2]) * .5; w[:, I['Neck']] = u; w[:, I['UpperChest']] = 1 - u
        elif tag == 'Torso':
            z = v[:, 2]; e = (.680, .760, .840); u = [sm(c - .035, c + .035, z) for c in e]; w[:, I['Hips']] = 1 - u[0]; w[:, I['Spine']] = u[0] * (1 - u[1]); w[:, I['Chest']] = u[1] * (1 - u[2]); w[:, I['UpperChest']] = u[2]
            for q, sg in (('L', 1), ('R', -1)): m = sm(.055, .115, v[:, 0] * sg) * sm(.84, .90, z) * .75; w *= (1 - m)[:, None]; w[:, I['Shoulder.' + q]] += m * .6; w[:, I['UpperArm.' + q]] += m * .4
        elif tag.startswith('Arm'): s0 = hd['UpperArm.' + s]; q, _ = seq(v, [s0 - (hd['LowerArm.' + s] - s0) * .3, s0, hd['LowerArm.' + s], hd['Hand.' + s]], ['Shoulder', 'UpperArm', 'LowerArm'], (.034, .034)); [w.__setitem__((slice(None), I[f'{b}.{s}']), q[:, k]) for k, b in enumerate(('Shoulder', 'UpperArm', 'LowerArm'))]
        elif tag.startswith('Hand'):
            f = tl['Hand.' + s] - hd['Hand.' + s]; l = np.linalg.norm(f); f = f / l; x = (v - hd['Hand.' + s]) @ f; u1, u2 = sm(l - .006, l + .006, x), sm(l + .020, l + .032, x)
            if n in THUMB: u1 = u2 = 0 * x
            w[:, I['Hand.' + s]] = 1 - u1; w[:, I['Fingers1.' + s]] = u1 * (1 - u2); w[:, I['Fingers2.' + s]] = u1 * u2
        elif tag.startswith('Leg'):
            k = hd['LowerLeg.' + s]; q, _ = seq(v, [hd['UpperLeg.' + s], k, hd['Foot.' + s]], ['UpperLeg', 'LowerLeg'], (.045,)); u = sm(.605, .535, v[:, 2]); w[:, I['Hips']] = 1 - u; w[:, I['UpperLeg.' + s]] = q[:, 0] * u; w[:, I['LowerLeg.' + s]] = q[:, 1] * u
        elif tag.startswith('Foot'): u = sm(.075, .125, v[:, 2]); t = sm(-.062, -.090, v[:, 1]) * (1 - u); w[:, I['LowerLeg.' + s]] = u; w[:, I['Toe.' + s]] = t; w[:, I['Foot.' + s]] = 1 - u - t
        elif tag in ('Skirt', 'Rope'):
            a = np.arctan2(v[:, 0], -v[:, 1]) % TAU; T = np.clip((SKZ - v[:, 2]) / (SKL * .95), 0, 1); c = a / TAU * NC - .5; i0 = np.floor(c).astype(int); f = c - i0; f = f * f * (3 - 2 * f); u = sm(.35, .65, T); top = 1 - sm(.0, .22, T)
            for i, g in ((i0 % NC, 1 - f), ((i0 + 1) % NC, f)):
                for j in range(n): w[j, I[f'Skirt{i[j]}_0']] += g[j] * (1 - u[j]); w[j, I[f'Skirt{i[j]}_1']] += g[j] * u[j]
            w *= (1 - top)[:, None]; w[:, I['Hips']] += top
        elif tag == 'Scarf': u = sm(.940, .920, v[:, 2]); w[:, I['Scarf_0']] = 1 - u; w[:, I['Scarf_1']] = u
        W[p0:p0 + n] = w; p0 += n
    return W / np.maximum(W.sum(1, keepdims=True), 1e-9)
THUMB = set()
def posed(boy, clip, f):
    """clip の f コマ目の形。{種類: (V, F, 色, 向き)}"""
    c = boy['clips'][clip]; D, X, hd = c['D'][f], c['X'][f], boy['head']; out = {}
    for k, (V, F, Co, N, W) in boy['parts'].items():
        if k == 'Oar': R, t = c['oar'][0][f], c['oar'][1][f]; out[k] = (V @ R.T + t, F, Co, N); continue
        R = np.einsum('vb,bij->vij', W, D); t = W @ (X - np.einsum('bij,bj->bi', D, hd)); n = np.einsum('vij,vj->vi', R, N); out[k] = (np.einsum('vij,vj->vi', R, V) + t, F, Co, n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-9) * (np.linalg.norm(N, axis=1, keepdims=True) > .1))
    return out
def main(want):
    h, B, ch, NC = build(); fin = {}; import heroes_cast; raw = {k: np.concatenate(p[0]) for k, p in h.parts.items()}; THUMB.update({n for n in ()})
    # 親指は手の3番目以降に足される最後の筒
    for k, l in h.tags.items():
        hs = [i for i, (t, _) in enumerate(l) if t.startswith('Hand')]
        for i in hs:
            if i + 1 >= len(l) or l[i + 1][0] != l[i][0]: THUMB.add(l[i][1]); l[i - 1] = l[i - 1]
    fin = HC_.finish(h); parts = {k: (*fin[k], weights(h, B, raw[k], k, NC) if k != 'Oar' else None) for k in fin}; feet = {s: np.concatenate([V[W[:, [b[0] for b in B].index('Foot.' + s)] + W[:, [b[0] for b in B].index('Toe.' + s)] > .5] for k, (V, F, Co, N, W) in parts.items() if W is not None])[::5] for s in 'LR'}
    caps = [(f'UpperLeg.{s}', .102, .098, 'Skirt') for s in 'LR'] + [('UpperChest', .098, .098, 'Scarf'), ('Chest', .096, .098, 'Scarf')]; M.setup(B, ch, feet, caps); I = M.I; hd = M.head; clips = {}
    def curl(a):
        for s in 'LR': fd = nm(M.tail[I['Hand.' + s]] - hd[I['Hand.' + s]]); d = 1 if s == 'L' else -1; pn = nm(A(-d * .77, 0, -.64)); ax = nm(np.cross(fd, pn)); M.CURL['Fingers1.' + s] = M.axang(ax, a); M.CURL['Fingers2.' + s] = M.axang(ax, a * 1.25)
    def clear(D, a=.12):   # 服のぶん、腕を外へ
        for s, sg in (('L', -1), ('R', 1)):
            for b, k in (('UpperArm', 1), ('LowerArm', .8), ('Hand', .8)): D[:, I[f'{b}.{s}']] = M.axang((0, 1, 0), sg * a * k) @ D[:, I[f'{b}.{s}']]
    def finish(name, D, H, cyc, vel=0., each=False, two=False):
        H = M.ground(D, H, each); D2, X = M.fk(D, H)
        if two:   # 両手で櫂を持つ
            kn = lambda s: np.einsum('fij,j->fi', D2[:, I['Hand.' + s]], M.tail[I['Hand.' + s]] - hd[I['Hand.' + s]]) * .9 + np.einsum('fij,j->fi', D2[:, I['Hand.' + s]], nm(A((-1 if s == 'L' else 1) * .77, 0, -.64))) * .016
            s_ = M.smooth(X[:, I['Hand.R']] - X[:, I['Hand.L']], 7); el = X[:, I['Hand.R']] - X[:, I['LowerArm.R']]; ax = nm(M.smooth(nm(nm(s_) * .5 + nm(M.smooth(el, 5)) * .7), 5)); g = X[:, I['Hand.R']] + kn('R'); M.ik(D2, X, 'UpperArm.L', 'LowerArm.L', 'Hand.L', g - ax * .20 - kn('L')); D2, X = M.fk(D2, H); up = nm(np.cross(ax, np.gradient(M.smooth(ax, 5), axis=0) + [1e-4, 0, 0])); Mx = np.stack([nm(np.cross(up, ax)), up, ax], -1)
            for i in range(1, len(Mx)):
                if Mx[i, :, 0] @ Mx[i - 1, :, 0] < 0: Mx[i, :, :2] *= -1
            oar = (M.ortho(M.smooth(Mx, 9)), g + ax * .22)
        else: R0 = M.axang((0, 1, 0), .92) @ M.axang((1, 0, 0), -.06); Dc = D2[:, I['UpperChest']]; oar = (Dc @ R0, X[:, I['UpperChest']] + np.einsum('fij,j->fi', Dc, A(-.02, .128, -.075)))   # 背中に斜めがけ
        t = time.time(); D2, X = M.sim(D2, X, cyc, vel); clips[name] = dict(D=D2, X=X, oar=oar, speed=float(vel), loop=cyc); print(name, len(D2), 'コマ 速さ', round(float(vel), 2), f'{time.time() - t:.0f}s', flush=True)
    def cyc(name, src, lo, hi, fast): D, H, fps = M.retarget(src, 0, 0, 'travel'); D, H, v, e = M.loop(D, H, int(lo * fps), int(hi * fps)); D, H = M.resample(D, H, fps, len(D) / fps / fast, True); clear(D); print(name, 'つなぎ目の差', round(e, 3)); finish(name, D, H, True, v * fps * fast)
    on = lambda n: not want or n in want; curl(.42)
    if on('Walk'): cyc('Walk', '07_01', .8, 1.35, 1.10)
    if on('Run'): cyc('Run', '16_35', .55, .95, 1.14)
    if on('Idle'):
        D, H, fps = M.retarget('77_02', 1.0, 7.4); D, H = M.resample(D, H, fps); m, w = len(D), 20; D0 = D.copy(); H[:, :2] -= H[:, :2].mean(0)
        for k in range(w): t = (k + 1) / (w + 1); t = t * t * (3 - 2 * t); D[m - w + k] = M.ortho(D0[m - w + k] * (1 - t) + D0[k] * t); H[m - w + k] = H[m - w + k] * (1 - t) + H[k] * t
        D, H = D[w:], H[w:]; clear(D); D[:, I['Head']] = M.axang((1, 0, 0), -.30) @ D[:, I['Head']]; D[:, I['Neck']] = M.axang((1, 0, 0), -.14) @ D[:, I['Neck']]; finish('Idle', D, H, True)
    if on('Kneel'): D, H, fps = M.retarget('111_17', .1, 4.4); D, H = M.resample(D, H, fps); clear(D); finish('Kneel', D, H, False, 0, True)
    curl(1.15)
    for n, a, b, dur in (('Attack1', .55, 2.05, .85), ('Attack2', 3.3, 4.4, .75), ('Attack3', 7.0, 8.4, 1.0)):
        if on(n): D, H, fps = M.retarget('02_07', a, b); D, H = M.resample(D, H, fps, dur); H[:, :2] -= H[0, :2]; clear(D, .06); finish(n, D, H, False, 0, True, True)
    boy = dict(parts=parts, bones=B, head=hd, tail=M.tail, clips=clips); pickle.dump(boy, open(OUT + ('/boy_demo.pkl' if PEN > 1.5 else '/boy.pkl'), 'wb')); return boy
def sheet(boy, rows, n=8, yaw=62, out='boy_sheet.png', dist=1.):
    from PIL import Image; reset(); W, Hh = 300, 330; studio(W, Hh, 8); mt = mat('v', .85); im = Image.new('RGB', (W * n, Hh * len(rows))); bpy.ops.mesh.primitive_plane_add(size=20); pl = bpy.context.object; paint(pl, hexc('#8f8a7c')); pl.data.materials.append(mt)
    for r, c in enumerate(rows):
        F = len(boy['clips'][c]['D']); lp = boy['clips'][c]['loop']
        for i in range(n):
            f = int(i * F / n) if lp else int(i * (F - 1) / (n - 1)); ob = []
            for k, (V, Fc, Co, _) in posed(boy, c, f).items(): o = mesh(k, V, Fc); paint(o, Co); o.data.materials.append(mt); ob.append(o)
            shoot('_' + out, (0, 0, .72), dist * (3.7 if not c.startswith('A') else 5.0), yaw, 5, 78); im.paste(Image.open(OUT + '/_' + out).convert('RGB'), (i * W, r * Hh)); [bpy.data.objects.remove(o) for o in ob]
    im.save(OUT + '/' + out)
if __name__ == '__main__':
    if 'pose' in sys.argv:   # boy.py pose 動き名 コマ 出力名 : 1コマを hero_出力名.pkl へ (home.py で描く)
        b = pickle.load(open(OUT + ('/boy_demo.pkl' if PEN > 1.5 else '/boy.pkl'), 'rb')); i = sys.argv.index('pose'); c, f, o = sys.argv[i + 1:i + 4]; pickle.dump(posed(b, c, int(f)), open(OUT + f'/hero_{o}.pkl', 'wb')); sys.exit()
    if 'sheet' in sys.argv: a = sys.argv; b = pickle.load(open(OUT + ('/boy_demo.pkl' if PEN > 1.5 else '/boy.pkl'), 'rb')); sheet(b, a[4:], 6, float(a[2]), a[3])   # boy.py sheet 向き 出力名 動き名...
    else: main([x for x in sys.argv[1:] if x[0].isupper()])
