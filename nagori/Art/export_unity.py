"""Unity版の実行時に使う小さなデータ (動き・地面の高さ) を Demo/data から切り出す。形の .bytes は Demo/data の .bin と同じ中身"""
import json, struct, os, shutil
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); D, U = H + '/../Demo/data/', H + '/../Unity/Assets/Nagori/Data/'
def rd(n): b = open(D + n + '.bin', 'rb').read(); l = struct.unpack('<I', b[:4])[0]; h = json.loads(b[4:4 + l]); return h, lambda a: np.frombuffer(b, a[2], a[1], 4 + l + a[0])
for n in ('land', 'boy', 'ghosts'): shutil.copy(D + n + '.bin', U + n + '.bytes')
lh, la = rd('land'); bh, ba = rd('boy'); out, blobs, o = {}, [], 0
def put(a):
    global o; b = np.ascontiguousarray(a, np.float32).tobytes(); r = [o, a.size, 'float32']; blobs.append(b); o += len(b); return r
out['height'] = {**lh['height'], 'a': put(la(lh['height']['a']))}; out['bones'] = bh['bones']; out['head'] = bh['head']; out['clips'] = {k: {**c, 'a': put(ba(c['a']))} for k, c in bh['clips'].items()}
j = json.dumps(out, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); open(U + 'motion.bytes', 'wb').write(struct.pack('<I', len(j)) + j + b''.join(blobs)); print(os.path.getsize(U + 'motion.bytes') / 1e6, 'MB', bh['head'][0], {k: (c['f'], c['speed'], c['loop']) for k, c in bh['clips'].items()})
