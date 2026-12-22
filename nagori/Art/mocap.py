"""CMUモーション(BVH)の読み込みと、歩き・走りの繰り返しの切り出し"""
import numpy as np, os, sys
SRC = os.environ.get('NAGORI_SRC', '/tmp/claude-0/s/793846099825/scratchpad/tools')
C = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)     # Y上 -> Z上 (正面は-Y)
def rx(a, ax):
    c, s = np.cos(a), np.sin(a); R = np.zeros(a.shape + (3, 3)); i, j, k = {'X': (0, 1, 2), 'Y': (1, 2, 0), 'Z': (2, 0, 1)}[ax]; R[..., i, i] = 1; R[..., j, j] = c; R[..., k, k] = c; R[..., j, k] = -s; R[..., k, j] = s; return R
def load(name, step=4):
    """-> 名前, 親, 世界回転 (F,J,3,3), 世界位置 (F,J,3), 1秒あたりのコマ数。0コマ目はT字の姿勢"""
    N, P, O, Ch, st, cur = [], [], [], [], [], None; L = open(f'{SRC}/cmu/data/{name.split('_')[0].zfill(3)}/{name}.bvh').read().split('\n'); i = 0
    while not L[i].startswith('MOTION'):
        t = L[i].split()
        if t and t[0] in ('ROOT', 'JOINT'): N.append(t[1]); P.append(st[-1] if st else -1); cur = len(N) - 1; O.append(None); Ch.append(None)
        elif t and t[0] == 'End': cur = None
        elif t and t[0] == '{': st.append(cur)
        elif t and t[0] == '}': st.pop()
        elif t and t[0] == 'OFFSET' and cur is not None: O[cur] = np.array(t[1:4], float)
        elif t and t[0] == 'CHANNELS': Ch[cur] = t[2:]
        i += 1
    ft = float(L[i + 2].split()[-1]); D = np.array([l.split() for l in L[i + 3:] if l.strip()], float); D = np.concatenate([D[:1], D[1::step]]); F = len(D); R = np.zeros((F, len(N), 3, 3)); X = np.zeros((F, len(N), 3)); k = 0
    for j in range(len(N)):
        r = np.broadcast_to(np.eye(3), (F, 3, 3)); tr = np.tile(O[j], (F, 1))
        for c in Ch[j]:
            v = D[:, k]; k += 1
            if c[1:] == 'position': tr[:, 'XYZ'.index(c[0])] = v if P[j] < 0 else v + O[j]['XYZ'.index(c[0])]
            else: r = r @ rx(np.radians(v), c[0])
        if P[j] < 0: R[:, j], X[:, j] = r, tr
        else: R[:, j] = R[:, P[j]] @ r; X[:, j] = X[:, P[j]] + (R[:, P[j]] @ tr[..., None])[..., 0]
    return N, P, C @ R @ C.T, X @ C.T, 1 / (ft * step)
if __name__ == '__main__':
    from PIL import Image, ImageDraw
    rows = [a.split(':') for a in sys.argv[2:]]; n = 14; im = Image.new('RGB', (n * 115 + 90, len(rows) * 150), 'white'); d = ImageDraw.Draw(im)
    for r, (nm, a, b) in enumerate(rows):
        N, P, R, X, fps = load(nm); a, b = float(a), float(b) or (len(X) - 2) / fps; ix = np.linspace(a * fps + 1, min(b * fps, len(X) - 1), n).astype(int); s = 110 / 32; h = X[0][N.index('Head')][2]
        v = np.linalg.norm(X[ix[-1], 0, :2] - X[ix[0], 0, :2]) / max((ix[-1] - ix[0]) / fps, .01); d.text((2, r * 150 + 5), f'{nm}\n{len(X) / fps:.1f}s\nv{v / 17.8:.2f}\n{a:.1f}-{b:.1f}', fill='black')
        tr = X[ix[-1], 0, :2] - X[ix[0], 0, :2]; tr = tr / np.linalg.norm(tr) if v > 6 else np.array([.9, -.44])
        for q, f in enumerate(ix):
            for j, p in enumerate(P):
                if p < 0 or 'Finger' in N[j] or 'Thumb' in N[j] or 'Index' in N[j]: continue
                f2 = lambda k: (90 + q * 115 + 55 + (X[f, k, :2] - X[f, 0, :2]) @ tr * s, r * 150 + 140 - X[f, k, 2] * s); d.line([f2(p), f2(j)], fill='#c33' if 'Left' in N[j] else '#2255bb' if 'Right' in N[j] else '#333', width=2)
    im.save(sys.argv[1])
