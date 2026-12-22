// 主人公: 距離関数で彫った立体を一枚の皮にし、骨・IK・布の物理で動かす
// 体の座標: 足もとが原点、+Y が上、+Z が正面、右手は -X
const Hero3D = (() => {
  const T3 = THREE, V = (x = 0, y = 0, z = 0) => new T3.Vector3(x, y, z), Qt = () => new T3.Quaternion(), hyp = Math.hypot, UP = V(0, 1, 0), FW = V(0, 0, 1);
  const sm = (a, b, t) => { t = clamp((t - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); }, damp = (r, dt) => 1 - Math.exp(-r * dt), rgb = c => hex(c).map(v => v / 255);

  const FINE = matchMedia('(pointer:coarse)').matches ? 1.45 : 1.12;
  // ---- 彫刻の道具 ----
  const cone = (a, b, ra, rb, w = 0, f = 0) => { const X = b[0] - a[0], Y = b[1] - a[1], Z = b[2] - a[2], L = X * X + Y * Y + Z * Z; return (x, y, z) => { const p = x - a[0], q = y - a[1], r = z - a[2], h = clamp((p * X + q * Y + r * Z) / L, 0, 1); return hyp(p - X * h, q - Y * h, r - Z * h) - (ra + (rb - ra) * h) - (w ? w * Math.sin(h * f + p * .35 + r * .5) : 0); }; };
  const ell = (c, r) => (x, y, z) => { const p = x - c[0], q = y - c[1], s = z - c[2], k = hyp(p / r[0], q / r[1], s / r[2]), m = hyp(p / r[0] / r[0], q / r[1] / r[1], s / r[2] / r[2]); return m < 1e-6 ? -Math.min(...r) : k * (k - 1) / m; };
  const rbox = (c, h, r, a = 0) => { const C = Math.cos(a), S = Math.sin(a); return (x, y, z) => { const p = x - c[0], s = z - c[2], u = Math.abs(p * C - s * S) - h[0], v = Math.abs(y - c[1]) - h[1], w = Math.abs(p * S + s * C) - h[2]; return hyp(Math.max(u, 0), Math.max(v, 0), Math.max(w, 0)) + Math.min(0, Math.max(u, v, w)) - r; }; };
  const ring = (c, R, r, tx, tz, sq = 1) => (x, y, z) => { const p = x - c[0], s = (z - c[2]) * sq, q = y - c[1] - p * tx - s * tz; return hyp(hyp(p, s) - R, q) - r; };
  const smin = (a, b, k) => { if (k <= 0) return Math.min(a, b); const h = Math.max(k - Math.abs(a - b), 0) / k; return Math.min(a, b) - h * h * k * .25; };
  // 部品 = [形, 色, なめらかさ, 'sub'?]
  const field = P => (x, y, z) => { let d = 1e9; for (const p of P) { const e = p[0](x, y, z); d = p[3] ? -smin(-d, e, p[2]) : smin(d, e, p[2]); } return d; };
  const paintOf = (P, x, y, z) => { let b = 1e9, c = P[0][1]; for (const p of P) { if (p[3]) continue; const e = p[0](x, y, z) - (p[4] || 0); if (e < b) { b = e; c = p[1]; } } return typeof c === 'function' ? c(x, y, z) : c; };

  // 距離関数 → なめらかな網 (surface nets)
  function sculpt(P, lo, hi, s, weigh, out) {
    s *= FINE; const f = field(P), n = [0, 1, 2].map(i => Math.ceil((hi[i] - lo[i]) / s) + 2), [nx, ny, nz] = n, D = new Float32Array(nx * ny * nz), at = (i, j, k) => i + nx * (j + ny * k), B = 4;
    for (let k = 0; k < nz; k += B) for (let j = 0; j < ny; j += B) for (let i = 0; i < nx; i += B) {
      const c = f(lo[0] + (i + 1.5) * s, lo[1] + (j + 1.5) * s, lo[2] + (k + 1.5) * s), far = Math.abs(c) > s * 6.5;
      for (let c2 = k; c2 < Math.min(nz, k + B); c2++) for (let b = j; b < Math.min(ny, j + B); b++) for (let a = i; a < Math.min(nx, i + B); a++) D[at(a, b, c2)] = far ? c : f(lo[0] + a * s, lo[1] + b * s, lo[2] + c2 * s);
    }
    const id = new Int32Array(nx * ny * nz).fill(-1), base = out.p.length / 3; let m = 0;
    for (let k = 0; k < nz - 1; k++) for (let j = 0; j < ny - 1; j++) for (let i = 0; i < nx - 1; i++) {
      let neg = 0, X = 0, Y = 0, Z = 0, c = 0; const v = []; for (let q = 0; q < 8; q++) { const d = D[at(i + (q & 1), j + (q >> 1 & 1), k + (q >> 2))]; v.push(d); if (d < 0) neg++; } if (!neg || neg === 8) continue;
      for (let a = 0; a < 8; a++) for (const bit of [1, 2, 4]) { const b = a | bit; if (b === a || (v[a] < 0) === (v[b] < 0)) continue; const t = v[a] / (v[a] - v[b]); X += (a & 1) + (bit === 1 ? t : 0); Y += (a >> 1 & 1) + (bit === 2 ? t : 0); Z += (a >> 2) + (bit === 4 ? t : 0); c++; }
      let x = lo[0] + (i + X / c) * s, y = lo[1] + (j + Y / c) * s, z = lo[2] + (k + Z / c) * s; const h = s * .35, g = () => { const a = f(x + h, y, z) - f(x - h, y, z), b = f(x, y + h, z) - f(x, y - h, z), e = f(x, y, z + h) - f(x, y, z - h), l = hyp(a, b, e) || 1; return [a / l, b / l, e / l]; };
      let N = g(); const d = clamp(f(x, y, z), -s * .5, s * .5); x -= N[0] * d; y -= N[1] * d; z -= N[2] * d; N = g();
      id[at(i, j, k)] = base + m++; out.p.push(x, y, z); out.n.push(...N); const C = paintOf(P, x, y, z), ao = clamp(.5 + .5 * f(x + N[0] * 2.4, y + N[1] * 2.4, z + N[2] * 2.4) / 2.4, 0, 1); out.c.push(C[0], C[1], C[2]); out.e.push(ao, C[3] || 0); weigh(x, y, z, out);
    }
    for (let k = 1; k < nz - 1; k++) for (let j = 1; j < ny - 1; j++) for (let i = 1; i < nx - 1; i++) { const a = D[at(i, j, k)] < 0; for (const [q, u, v] of [[[1, 0, 0], [0, 1, 0], [0, 0, 1]], [[0, 1, 0], [0, 0, 1], [1, 0, 0]], [[0, 0, 1], [1, 0, 0], [0, 1, 0]]]) {
      if (a === D[at(i + q[0], j + q[1], k + q[2])] < 0) continue; const w = (g, h) => id[at(i - u[0] * g - v[0] * h, j - u[1] * g - v[1] * h, k - u[2] * g - v[2] * h)], A = w(1, 1), b = w(0, 1), c = w(0, 0), d = w(1, 0); if (Math.min(A, b, c, d) < 0) continue; a ? out.i.push(A, b, c, A, c, d) : out.i.push(A, c, b, A, d, c); } }
  }

  // ---- 骨 ----
  const J = { hips: [0, 62, 0], spine: [0, 71, 0], chest: [0, 82, -.5], neck: [0, 98, -1], head: [0, 103, 0], hat: [0, 134, -3], ua0: [-10.6, 93, -1], fa0: [-14.6, 75, -1.6], ha0: [-18, 57.5, .6], ua1: [10.6, 93, -1], fa1: [14.6, 75, -1.6], ha1: [18, 57.5, .6], th0: [-5, 60, 0], sh0: [-5.8, 33, .8], ft0: [-6.2, 7, -1], th1: [5, 60, 0], sh1: [5.8, 33, .8], ft1: [6.2, 7, -1], brush: [-18.6, 51.8, 1.8], tip: [-18.6, 51.8, 35] };
  const NM = Object.keys(J), ID = Object.fromEntries(NM.map((n, i) => [n, i])), RP = Object.fromEntries(NM.map(n => [n, V(...J[n])]));
  // 関節をはさんで重みをなだらかに渡す
  const chain = (bones, W) => (x, y, z, out) => { let a = 1; const w = []; bones.forEach((b, i) => { let q = 0; if (i < bones.length - 1) { const p = J[bones[i + 1]], o = J[b], X = p[0] - o[0], Y = p[1] - o[1], Z = p[2] - o[2], l = hyp(X, Y, Z), t = ((x - p[0]) * X + (y - p[1]) * Y + (z - p[2]) * Z) / l; q = Math.min(a, sm(-W[i], W[i], t)); } w.push([ID[b], a - q]); a = q; }); w.sort((p, q) => q[1] - p[1]); for (let i = 0; i < 4; i++) { out.si.push(w[i] ? w[i][0] : 0); out.sw.push(w[i] ? w[i][1] : 0); } const s = out.sw.slice(-4).reduce((p, q) => p + q, 0); for (let i = 1; i < 5; i++) out.sw[out.sw.length - i] /= s; };

  const K = { coat: rgb('#7c8a8c'), coatD: rgb('#56636b'), lea: rgb('#8f6446'), leaD: rgb('#58392f'), iron: rgb('#a3a6ad'), ironD: rgb('#6c6f7c'), brass: rgb('#d0a85c'), red: rgb('#bf4335'), redD: rgb('#8c2b2c'), hat: rgb('#625a7d'), hatD: rgb('#463f5e'), hair: rgb('#d8cdb8'), hairD: rgb('#a5988e'), skin: rgb('#e8bf9c'), skinD: rgb('#c4897a'), pants: rgb('#5d5668'), ink: rgb('#2a2032'), eye: rgb('#5f8c8e'), cloth: rgb('#cdbb95'), wood: rgb('#7f583c') };
  const mir = s => p => [p[0] * s, p[1], p[2]];

  function parts() {
    const out = { p: [], n: [], c: [], e: [], i: [], si: [], sw: [] };
    // 頭: 頬のこけた細面
    const face = (x, y, z) => { const c = y < 108 && Math.abs(x) > 3.4 ? K.skin.map((v, i) => lerp(v, K.skinD[i], .4)) : K.skin; return [...c, z > 2.5 && y > 102 ? .25 : 0]; };
    const H = [[ell([0, 111.4, -.4], [6, 7.6, 7]), face, 0], [ell([0, 106, 1.9], [4.3, 5, 4.9]), face, 3], [cone([0, 102.6, 5], [0, 103, 5.2], 1.5, 1.5), face, 1.8], [cone([-3.4, 112.9, 5.3], [3.4, 112.9, 5.3], .9, .9), face, 1.4], [ell([-2.8, 110.9, 7.4], [1.9, 1.15, 1.3]), 0, 1.1, 'sub'], [ell([2.8, 110.9, 7.4], [1.9, 1.15, 1.3]), 0, 1.1, 'sub'], [ell([-2.75, 110.95, 5.3], [1.6, 1, 1]), face, .3], [ell([2.75, 110.95, 5.3], [1.6, 1, 1]), face, .3], [ell([-5.4, 106.4, 5], [1.5, 2.6, 2.2]), 0, 2, 'sub'], [ell([5.4, 106.4, 5], [1.5, 2.6, 2.2]), 0, 2, 'sub'],
      [cone([0, 112.2, 6.5], [0, 108.2, 8.2], .6, .95), face, 1.2], [cone([-1.5, 104.5, 6], [1.5, 104.5, 6], .55, .55), face, .7], [ell([-6.1, 109.6, -.6], [.9, 2.1, 1.4]), face, .5], [ell([6.1, 109.6, -.6], [.9, 2.1, 1.4]), face, .5], [cone([0, 94, -1.4], [0, 104, -.4], 3.5, 3.2), face, 1.6]];
    sculpt(H, [-9, 95, -10], [9, 121, 11], .42, chain(['neck', 'head'], [3]), out);
    // 髪: 一房ずつ流す
    const hairC = (x, y, z) => { const v = .5 + .5 * Math.sin(Math.atan2(x, z + 9) * 26 + y * .22); return K.hairD.map((a, i) => lerp(a, K.hair[i], .35 + v * .65)); }, W = [[ell([0, 112.2, -1.9], [6.9, 7.4, 7]), hairC, 0], [ell([0, 107, 8.4], [5.4, 9, 7.4]), 0, 1, 'sub']];
    for (const s of [-1, 1]) for (const [a, b, c, r] of [[[4.6, 116.5, 4.6], [6.1, 110, 5], [5.4, 102, 5.6], 1.25], [[5.6, 116, 2.4], [7, 108.5, 2.2], [6.6, 99.5, 3.4], 1.5], [[6, 115, -1], [7.4, 107, -1.6], [6.4, 99, -.6], 1.7], [[5, 114, -5], [6, 106, -5.6], [4, 100, -6], 2]]) { const m = mir(s); W.push([cone(m(a), m(b), r * .8, r), hairC, .9], [cone(m(b), m(c), r, .18), hairC, .7]); }
    W.push([cone([1.5, 118, 5.4], [3.6, 113.4, 7.5], 1, .15), hairC, .5], [cone([-1, 118, 5.8], [-3.6, 113, 7.3], 1.1, .15), hairC, .5], [cone([0, 112, -7.4], [0, 104, -8.4], 3.6, 2.2), hairC, 2], [ring([0, 104.4, -8.4], 1.7, .8, 0, 0), K.redD, 0]);
    sculpt(W, [-10, 97, -13], [10, 121, 9.5], .5, chain(['neck', 'head'], [2]), out);
    // 帽子: 使いこまれて折れた三角帽
    const brim = (x, y, z) => { const r = hyp(x, z * .96), a = Math.atan2(x, z), R = 19.6 + Math.sin(a * 3 + .6) * .8 + Math.sin(a * 7) * .35, q = r / 20, yb = 116.9 + q * q * (Math.abs(x) / (r + .01) * 3.6 - 2.3) + Math.sin(a * 2 + 1) * q * 1.1; return Math.max(Math.abs(y - yb) - (.75 - q * .28), r - R) * .8 - .12; };
    const hc = (x, y, z) => { const v = Math.sin(y * .9 + Math.sin(x * .5) * 1.6 + z * .3) * .5 + .5; return K.hatD.map((a, i) => lerp(a, K.hat[i], .45 + v * .55)); };
    const T = [[brim, hc, 0], [cone([0, 116.5, -.3], [0, 125, -.8], 8, 6.5, .22, 9), hc, 1.6], [cone([0, 125, -.8], [.6, 134, -3], 6.5, 4.6, .3, 8), hc, 1.6], [cone([.6, 134, -3], [1.2, 141, -9], 4.6, 3.1, .25, 7), hc, 1.6], [cone([1.2, 141, -9], [.4, 141.6, -17], 3.1, 1.8, .15, 7), hc, 1.4], [cone([.4, 141.6, -17], [-.8, 137, -23.5], 1.8, .35), hc, 1], [(x, y, z) => Math.max(Math.abs(hyp(x, z + .4) - (8.05 - (y - 116.5) * .17)) - .45, Math.abs(y - 119.8 - x * .05) - 1.35), K.lea, .15], [rbox([3.4, 119.9, 7], [1.3, 1.5, .4], .25, -.42), K.brass, 0]];
    for (const s of [0, 1]) for (let i = 0; i < 5; i++) T.push([cone([7.6 + i * .9 + s * .4, 119 + i * 2.9 - s, -2 - i * 3 - s * 2], [8.5 + i * .9 + s * .4, 121.9 + i * 2.9 - s, -5 - i * 3 - s * 2], [.5, 1.1, 1.3, 1.1, .7][i], [1.1, 1.3, 1.1, .7, .12][i]), s ? rgb('#8f4a3c') : rgb('#8d9a86'), .4]);
    sculpt(T, [-21, 112, -27], [21, 146, 22], .62, chain(['head', 'hat'], [5]), out);
    // 胴: 外套の身頃、帯、たすき
    const B0 = [[ell([0, 86, -.6], [9.4, 12, 6.7])], [ell([0, 72, -.2], [7.2, 9, 5.5])], [ell([0, 62.5, 0], [8.4, 7.6, 6.4])], [cone([-4, 94.5, -1], [-10.4, 93.2, -1], 3.6, 4.1)], [cone([4, 94.5, -1], [10.4, 93.2, -1], 3.6, 4.1)]].map(p => [p[0], K.coat, 4.5]), bf = field(B0);
    const seam = (x, y, z) => { if (z > 0 && Math.abs(x) < .35 + (y - 70) * .02 && y > 70) return K.ink; if (z > 0 && Math.abs(Math.abs(x) - 1.7) < .45 && Math.abs((y - 73) % 5) < .75 && y > 72 && y < 93) return K.brass; const v = Math.sin(y * .7 + x * .8) * .5 + .5; return K.coatD.map((a, i) => lerp(a, K.coat[i], .5 + v * .5)); };
    const wrap = (n, o, w, t) => (x, y, z) => Math.max(bf(x, y, z) - t, Math.abs(x * n[0] + y * n[1] + z * n[2] - o) - w), nn = 1 / Math.SQRT2;
    const Bd = [...B0.map(p => [p[0], seam, p[2]]), [wrap([0, 1, 0], 67.6, 2, 1.15), K.lea, .25], [rbox([0, 67.6, 6.9], [2.4, 2.5, .5], .3), K.brass, 0], [rbox([0, 67.6, 7.2], [1.2, 1.3, .6], .1), K.leaD, 0], [(x, y, z) => z > -30 ? Math.max(bf(x, y, z) - 1, Math.abs((x + y) * nn - 57.5) - 1.35) : 9, K.leaD, .2],
      ...[-1, 1].flatMap(s => [[cone([s * 6, 97, 2.6], [s * 4.6, 88, 6.4], 1.5, 1.2), K.coatD, .7], [cone([s * 4.6, 88, 6.4], [s * 1.6, 73, 5.9], 1.2, .7), K.coatD, .7]]),
      [rbox([-7.6, 61.4, 4.4], [2.3, 3, 1.5], .8, -.7), K.lea, 0], [rbox([-8, 63.6, 4.8], [2.5, 1, 1.7], .5, -.7), K.leaD, 0], ...[[5.4, '#b8503f'], [7.4, '#c9a24a'], [9, '#4f94a0']].flatMap(([x, c], i) => [[cone([x, 64, 5.6 - i * 1.3], [x + .2, 59, 6 - i * 1.3], .85, 1), rgb(c), 0], [cone([x, 65, 5.6 - i * 1.3], [x, 65.6, 5.6 - i * 1.3], .7, .7), K.leaD, 0]]),
      [rbox([0, 82, -8.4], [6.2, 4.4, 1.6], 1.2), K.lea, 0], [cone([-8.4, 88, -8.6], [8.4, 88, -8.6], 2.3, 2.3, .2, 20), K.cloth, 0], [ring([-4.6, 88, -8.6], 0, 0, 0, 0), K.leaD, 0]].slice(0, -1);
    const red = (x, y, z) => { const v = Math.sin(y * 2.3 + Math.atan2(x, z) * 2.5) * .5 + .5; return K.redD.map((a, i) => lerp(a, K.red[i], .25 + v * .75)); };
    Bd.push([ring([0, 96.6, -.8], 6.7, 2.5, .05, -.1, 1.12), red, .5], [ring([0, 99.6, -.6], 5.8, 2.2, -.12, -.04, 1.1), red, .6], [ring([.5, 94.4, .6], 6.6, 1.8, .16, -.22, 1.2), red, .6], [ell([5.4, 97, -5.4], [2.6, 2.8, 2.4]), red, .8]);
    sculpt(Bd, [-17, 53, -14], [17, 104, 12], .62, chain(['hips', 'spine', 'chest'], [5, 6]), out);
    // 腕と手
    for (const s of [-1, 1]) {
      const m = mir(s), k = s < 0 ? 0 : 1, S = m([10.6, 93, -1]), E = m([14.6, 75, -1.6]), R = m([18, 57.5, .6]), L = (a, b, t) => a.map((v, i) => lerp(v, b[i], t)), slv = (x, y, z) => { const v = Math.sin(y * .95 + z * .7) * .5 + .5; return K.coatD.map((a, i) => lerp(a, K.coat[i], .45 + v * .55)); };
      const A = [[cone(S, E, 4.1, 3.2, .22, 13), slv, 0], [cone(E, L(E, R, .55), 3.3, 3, .2, 9), slv, 1.6], [cone(L(E, R, .42), L(E, R, .98), 3.15, 2.5), K.lea, .3], ...[.5, .66, .82].map(t => [cone(L(E, R, t), L(E, R, t + .05), 3.35 - t * .55, 3.3 - t * .55), K.leaD, .15]), [cone(L(E, R, .95), L(E, R, 1), 3, 2.9), K.leaD, .3]];
      const h = (x, y, z) => m([18.6 + x, 51.8 + y, 1.8 + z]);
      A.push([ell(h(.5, 2, -.2), [1.7, 3, 2.5]), K.lea, 1]); for (let f = 0; f < 4; f++) { const z = -2 + f * 1.35; A.push([cone(h(.9, .4, z), h(1.2, -1.9, z), .85, .8), K.lea, .35], [cone(h(1.2, -1.9, z), h(-.9, -2.2, z), .8, .72), K.lea, .2], [cone(h(-.9, -2.2, z), h(-1.7, -.5, z), .72, .62), K.leaD, .2]); } A.push([cone(h(-.2, 2, 2), h(-1.7, .8, 2.8), .95, .7), K.lea, .4]);
      if (!k) for (let i = 0; i < 4; i++) { const c = m([11.2 + i * .9, 93.6 - i * 3.5, -1]), w = 5.7 - i * .3, q = ell(c, [w, 5.6, w + .5]), u = ell(c, [w - .85, 4.75, w - .35]); A.push([(x, y, z) => Math.max(q(x, y, z), -u(x, y, z), c[1] - .6 - y - Math.abs(z + 1) * .16), (x, y, z) => y < c[1] + .35 - Math.abs(z + 1) * .16 ? K.brass : K.ironD.map(v => v * (.86 + .22 * Math.sin(z * 1.3 + y))), 0]); }
      else A.push([cone(m([8.6, 96.5, -1]), m([12.4, 93, -1]), 4.4, 4.7), K.coatD, .5]);
      const xs = [m([4.5, 0, 0])[0], m([25, 0, 0])[0]].sort((a, b) => a - b); sculpt(A, [xs[0], 46, -9], [xs[1], 101, 8], .5, chain(['ua' + k, 'fa' + k, 'ha' + k], [4.5, 2.2]), out);
      // 脚と編み上げ長靴
      const Hp = m([5, 61, 0]), Kn = m([5.8, 33, .8]), An = m([6.2, 7, -1]), C = [[cone(Hp, Kn, 5.4, 3.7, .2, 12), K.pants, 0], [cone(Kn, An, 3.8, 2.8), K.pants, 1.5], [cone(L(Kn, An, .12), L(Kn, An, .55), 4.15, 3.7, .14, 8), K.lea, .3], [cone(L(Kn, An, .55), An, 3.7, 3.1), K.lea, 1], [cone(L(Kn, An, .08), L(Kn, An, .17), 4.7, 4.5), K.leaD, .3], ...[.32, .5, .68, .86].map(t => [cone(L(Kn, An, t), L(Kn, An, t + .025), 4.45 - t * .95, 4.45 - t * .95), K.leaD, .15]), ...[.32, .5, .68].map(t => { const p = L(Kn, An, t); return [rbox([p[0] + s * 3.6, p[1], p[2] + 1.4], [.4, .9, .8], .2), K.brass, 0]; }),
        [cone(m([6.2, 4.6, -2.6]), m([6.8, 3.1, 7.6]), 3.3, 2.5), K.lea, 1.6], [cone(m([6.8, 2.9, 6]), m([7, 2.4, 10]), 2.7, 1.7), K.lea, 1], [(x, y, z) => Math.max(ell(m([6.6, .9, 2.8]), [3.7, 2.2, 9.4])(x, y, z), Math.abs(y - .9) - .9), K.ink, 0], [rbox(m([6.1, 1.5, -3.6]), [2, 1.5, 1.7], .5), K.ink, 0], [ell(m([5.8, 33.6, 3.6]), [3.2, 4.4, 1.9]), K.iron, 0], [rbox(m([5.8, 33.6, 1]), [3.8, .7, 3.6], .4), K.leaD, 0]];
      const xl = [m([-.6, 0, 0])[0], m([12.5, 0, 0])[0]].sort((a, b) => a - b); sculpt(C, [xl[0], -.6, -9], [xl[1], 68, 14], .58, chain(['th' + k, 'sh' + k, 'ft' + k], [5, 2.6]), out);
    }
    // 大筆 (握りが原点、穂先が +Z)
    const g = J.brush, at = (x, y, z) => [g[0] + x, g[1] + y, g[2] + z], wood = (x, y, z) => K.wood.map(v => v * (.86 + .2 * Math.sin(z * .9 + Math.sin(x * 3 + y * 2)))), hr = (x, y, z) => { const Z = z - g[2], v = .5 + .5 * Math.sin(Math.atan2(y - g[1], x - g[0]) * 13), t = Z > 47 + v * 5 ? 1 : 0; return [...K.cloth.map(c => c * (.7 + v * .42)), t]; };
    const G = [[cone(at(0, 0, -56), at(0, 0, 27), .95, 1.35, .08, 30), wood, 0], [cone(at(0, 0, -58), at(0, 0, -52), .6, 1.75), K.iron, .3], [cone(at(0, 0, 24), at(0, 0, 28), 1.7, 2.9), K.iron, .5], [cone(at(0, 0, 28), at(0, 0, 35), 2.9, 3.1), K.iron, .3], ...[27.6, 31, 34.6].map(z => [cone(at(0, 0, z), at(0, 0, z + .5), 3.35, 3.35), z === 31 ? K.ironD : K.brass, .1]), ...[-6, -3.6, 5, 7.4, 9.8].map(z => [cone(at(0, 0, z), at(0, 0, z + 1.2), 1.55, 1.55), z < 0 ? K.redD : K.leaD, .3]),
      [(x, y, z) => { const p = x - g[0], q = y - g[1], r = z - g[2], h = clamp((r - 33) / 27, 0, 1), a = Math.atan2(q, p), R = lerp(3, 5.1, Math.sin(Math.min(h * 1.9, 1) * 1.57)) * (1 - Math.pow(h, 2.6)) + .1, rr = R + Math.sin(a * 13 + h * 3) * .32 * (1 - h * .6); return Math.max(hyp(p, q) - rr, 33 - r, r - 60.5) * .75; }, hr, .2]];
    sculpt(G, [g[0] - 6.4, g[1] - 6.4, g[2] - 60], [g[0] + 6.4, g[1] + 6.4, g[2] + 62], .56, chain(['brush', 'tip'], [9]), out);
    return out;
  }

  // ---- 肌合い: 面ごとの陰、筆あと、縁の光 ----
  let grainT; const uni = { paint: { value: new T3.Color('#3fb7c9') }, blink: { value: 0 }, fade: { value: 1 }, hg: { value: null } };
  function skin(glsl, U, o) {
    return new T3.ShaderMaterial({ uniforms: { ...U, ...uni }, skinning: !!o.skin, side: o.line ? T3.BackSide : o.cloth ? T3.DoubleSide : T3.FrontSide, transparent: !!o.cloth,
      vertexShader: `${o.skin ? '#include <skinning_pars_vertex>' : ''}
        attribute vec3 color; attribute vec2 extra; ${o.cloth ? 'attribute vec3 rest;' : ''} varying vec3 vn,vc,vr,vv; varying vec2 ve; varying float d;
        void main(){ vec3 q=position, N=normal; vr=${o.cloth ? 'rest' : 'position'}; vc=color; ve=extra;
          ${o.skin ? '#include <skinbase_vertex>\n vec4 sv=vec4(q,1.); mat4 S=skinWeight.x*boneMatX+skinWeight.y*boneMatY+skinWeight.z*boneMatZ+skinWeight.w*boneMatW; q=(S*sv).xyz; N=mat3(S)*N;' : ''}
          vn=normalize(N); vec4 w=modelMatrix*vec4(q,1.); vv=normalize(cameraPosition-w.xyz); vec4 p=viewMatrix*w; ${o.line ? 'p.xyz+=normalize(mat3(viewMatrix)*vn)*(-p.z)*.00135;' : ''} d=-p.z; gl_Position=projectionMatrix*p; vec4 z=projectionMatrix*vec4(p.xy,p.z+22.,1.); gl_Position.z=z.z/z.w*gl_Position.w; }`,
      fragmentShader: glsl + `uniform vec3 paint; uniform float blink,fade; uniform sampler2D hg; varying vec3 vn,vc,vr,vv; varying vec2 ve; varying float d;
        void main(){ ${o.line ? 'gl_FragColor=vec4(air(mix(vec3(.16,.12,.2),vc*.42,.5),d),fade);' : `
          vec3 n=normalize(vn), a=abs(n); ${o.cloth ? 'if(dot(n,vv)<0.) n=-n;' : ''} float tx=texture2D(hg,vr.xy*.022).r*.4+texture2D(hg,vr.zy*.022).r*.4+texture2D(hg,vr.xy*.07+vr.z*.03).r*.2;
          vec3 c=mix(vc,paint*(.62+.55*vc.r),step(.5,ve.y)*${o.cloth ? '0.' : '1.'}); ${o.skin && !o.line ? `if(ve.y>.2&&ve.y<.3){ vec2 p=vec2(abs(vr.x),vr.y); float w=.09;
            float lid=111.5-pow(abs(p.x-2.7),2.)*.13, low=110.45+pow(abs(p.x-2.75),2.)*.12; float e=smoothstep(-w,w,lid-p.y)*smoothstep(-w,w,p.y-low)*smoothstep(1.75,1.55,abs(p.x-2.75));
            c=mix(c,vec3(.52,.3,.32),smoothstep(2.4,.6,length((p-vec2(2.7,110.9))*vec2(.8,1.25)))*.55);
            c=mix(c,vec3(.86,.8,.72),e); float ir=length(vec2(p.x-2.6,p.y-111.1)); c=mix(c,vec3(.3,.46,.48),e*smoothstep(.78,.66,ir)); c=mix(c,vec3(.07,.05,.1),e*smoothstep(.36,.27,ir)); c=mix(c,vec3(.13,.08,.13),smoothstep(.27,.12,abs(p.y-lid-.08))*smoothstep(2.1,1.7,abs(p.x-2.8)));
            float br=abs(p.y-113.2+abs(p.x-3.)*.2+(p.x-3.)*-.12); c=mix(c,vec3(.5,.44,.42),smoothstep(.55,.3,br)*smoothstep(2.3,1.7,abs(p.x-3.)));
            c=mix(c,vec3(.42,.2,.22),smoothstep(.2,.08,abs(p.y-104.75-p.x*p.x*-.03))*smoothstep(2.,1.6,p.x)); c=mix(c,vec3(.74,.46,.42),smoothstep(.55,.2,abs(p.y-104.2))*smoothstep(1.5,.9,p.x)*.6);
            float sc=abs(vr.x-3.1-(vr.y-107.)*.22); c=mix(c,vec3(.58,.24,.2),smoothstep(.28,.1,sc)*smoothstep(4.,3.4,abs(vr.y-108.2))); }` : ''} c*=.74+tx*.52; ${o.cloth ? 'float al=1.-smoothstep(.62,1.,ve.y+(tx-.5)*.55); if(al<.04) discard; c*=1.-.3*smoothstep(.9,1.,ve.x);' : 'float ao=ve.x;'}
          float l=dot(n,normalize(vec3(-.62,.7,.42)))+(tx-.5)*.34, s=smoothstep(-.12,.16,l)*.62+smoothstep(.42,.72,l)*.38;
          vec3 sh=mix(vec3(.47,.44,.66),vec3(.62,.58,.76),n.y*.5+.5); vec3 k2=c*mix(sh,vec3(1.2,1.15,1.02),s); ${o.cloth ? 'if(!gl_FrontFacing) k2*=.66;' : 'k2*=mix(vec3(.5,.42,.6),vec3(1.),smoothstep(.12,.92,ao));'}
          float h=smoothstep(.72,1.,texture2D(hg,vec2(vr.x+vr.y*.8+vr.z*.6,vr.y*.12)*.09).r); k2*=1.-h*(1.-s)*.3;
          float f=1.-max(dot(n,vv),0.); k2+=vec3(1.,.92,.76)*smoothstep(.62,.96,f)*smoothstep(-.35,.5,dot(n,normalize(vec3(-.6,.55,-.6))))*.42; k2=mix(vec3(dot(k2,vec3(.3,.59,.11))),k2,1.32)*1.04-.012; k2=mix(k2,vec3(1.,.82,.76),blink);
          gl_FragColor=vec4(air(k2,d),${o.cloth ? 'al*' : ''}fade);`} }` });
  }

  // ---- 布: 粒とばねの網 ----
  const cloths = [];
  function cloth(o) { // cols×rows, pin(j)->骨つき位置, o.rest(j,i)->体の座標
    const { cols: C, rows: R } = o, n = C * R, p = new Float32Array(n * 3), q = new Float32Array(n * 3), L = [], at = (j, i) => (i * C + j), rest = []; for (let i = 0; i < R; i++) for (let j = 0; j < C; j++) rest.push(o.rest(j, i));
    const link = (a, b, k) => L.push([a * 3, b * 3, hyp(rest[a][0] - rest[b][0], rest[a][1] - rest[b][1], rest[a][2] - rest[b][2]), k]), cut = o.cut || (() => false);
    for (let i = 0; i < R; i++) for (let j = 0; j < C; j++) { if (i) link(at(j, i - 1), at(j, i), 1); if (i > 1) link(at(j, i - 2), at(j, i), .25); if (j && !cut(j, i)) { link(at(j - 1, i), at(j, i), .7); if (i) link(at(j - 1, i - 1), at(j, i), .3), link(at(j, i - 1), at(j - 1, i), .3); } if (j > 1 && !cut(j, i) && !cut(j - 1, i)) link(at(j - 2, i), at(j, i), .12); }
    const g = new T3.BufferGeometry(), I = [], col = [], ex = []; for (let i = 0; i < R; i++) for (let j = 0; j < C; j++) { const c = o.col(j, i); col.push(...c); ex.push(o.edge ? o.edge(j, i) : Math.abs(j / (C - 1) * 2 - 1), o.fade(j, i)); if (i && j && !cut(j, i)) I.push(at(j - 1, i - 1), at(j - 1, i), at(j, i), at(j - 1, i - 1), at(j, i), at(j, i - 1)); }
    g.setAttribute('position', new T3.BufferAttribute(new Float32Array(n * 3), 3)); g.setAttribute('normal', new T3.BufferAttribute(new Float32Array(n * 3), 3)); g.setAttribute('color', new T3.Float32BufferAttribute(col, 3)); g.setAttribute('extra', new T3.Float32BufferAttribute(ex, 2)); g.setAttribute('rest', new T3.Float32BufferAttribute(rest.flat(), 3)); g.setIndex(I);
    const c = { ...o, n, p, q, L, rest: rest.map(r => V(...r)), g, fresh: true }; cloths.push(c); return c;
  }
  const _v = V();
  function stepCloth(c, dt, hit, floor, fw) {
    const { p, q, L, rest, C = c.cols } = c, g = 560 * dt * dt * c.w;
    if (c.fresh) { rest.forEach((r, i) => { _v.copy(r).sub(RP[c.bone]).applyMatrix4(M[c.bone]); p[i * 3] = q[i * 3] = _v.x; p[i * 3 + 1] = q[i * 3 + 1] = _v.y; p[i * 3 + 2] = q[i * 3 + 2] = _v.z; }); c.fresh = false; }
    for (let i = 0; i < c.n; i++) { const a = i * 3; if (i < C * c.pin) { _v.copy(rest[i]).sub(RP[c.bone]).applyMatrix4(M[c.bone]); p[a] = q[a] = _v.x; p[a + 1] = q[a + 1] = _v.y; p[a + 2] = q[a + 2] = _v.z; continue; }
      const u = (p[a] - q[a]) * c.drag, v = (p[a + 1] - q[a + 1]) * c.drag, w = (p[a + 2] - q[a + 2]) * c.drag, gu = Math.sin(T * 2.1 + p[a + 1] * .05 + p[a + 2] * .03) + Math.sin(T * 5.3 + p[a] * .09 + i) * .35, m = c.wind * dt * dt; q[a] = p[a]; q[a + 1] = p[a + 1]; q[a + 2] = p[a + 2]; p[a] += clamp(u, -9, 9) - (60 + gu * 90) * m; p[a + 1] += clamp(v, -9, 9) - g + gu * 26 * m; p[a + 2] += clamp(w, -9, 9) - (24 + gu * 34) * m; }
    if (c.hold) for (let i = C * c.pin; i < c.n; i++) { const a = i * 3, k = c.hold(Math.floor(i / C)); _v.copy(rest[i]).sub(RP[c.bone]).applyMatrix4(M[c.bone]); p[a] += (_v.x - p[a]) * k; p[a + 1] += (_v.y - p[a + 1]) * k * .4; p[a + 2] += (_v.z - p[a + 2]) * k; }
    const pin = C * c.pin * 3; for (let it = 0; it < (FINE > 1.3 ? 4 : 6); it++) {
      for (const [a, b, l, k] of L) { const x = p[b] - p[a], y = p[b + 1] - p[a + 1], z = p[b + 2] - p[a + 2], d = hyp(x, y, z) || 1, wa = a < pin ? 0 : 1, wb = b < pin ? 0 : 1; if (!(wa + wb)) continue; const s = (d - l) / d * (d > l ? Math.min(1, k * 1.2) : k * .7) / (wa + wb); p[a] += x * s * wa; p[a + 1] += y * s * wa; p[a + 2] += z * s * wa; p[b] -= x * s * wb; p[b + 1] -= y * s * wb; p[b + 2] -= z * s * wb; }
      if (it % 2) for (let a = pin; a < c.n * 3; a += 3) { for (const h of hit) { const X = h.b.x - h.a.x, Y = h.b.y - h.a.y, Z = h.b.z - h.a.z, t = clamp(((p[a] - h.a.x) * X + (p[a + 1] - h.a.y) * Y + (p[a + 2] - h.a.z) * Z) / (X * X + Y * Y + Z * Z || 1), 0, 1), x = p[a] - h.a.x - X * t, y = p[a + 1] - h.a.y - Y * t, z = p[a + 2] - h.a.z - Z * t, d = hyp(x, y, z) || 1, r = lerp(h.r, h.R ?? h.r, t) + c.fat; if (d < r) { const s = r / d - 1; p[a] += x * s; p[a + 1] += y * s; p[a + 2] += z * s; } } if (p[a + 1] < floor + 1) p[a + 1] = floor + 1; }
    }
  }
  function drawCloth(c, al) { const P = c.g.attributes.position.array; for (let i = 0; i < c.n * 3; i++) P[i] = c.q[i] + (c.p[i] - c.q[i]) * al; for (let i = 0; i < c.cols * c.pin; i++) { _v.copy(c.rest[i]).sub(RP[c.bone]).applyMatrix4(M[c.bone]); P[i * 3] = _v.x; P[i * 3 + 1] = _v.y; P[i * 3 + 2] = _v.z; } c.g.attributes.position.needsUpdate = true; c.g.computeVertexNormals(); }

  // ---- 組み立て ----
  let ready = false, bones, meshes = [], tail, trail, bits, sc; const M = Object.fromEntries(NM.map(n => [n, new T3.Matrix4()])), P3 = {}, Q = {}; for (const n of NM) { P3[n] = V(); Q[n] = Qt(); }
  function make() {
    const w = World.raw(); sc = w.sc; const [c, g] = mk(128, 128, 1); g.drawImage(brushTile, 0, 0, 128, 128); grainT = new T3.CanvasTexture(c); grainT.wrapS = grainT.wrapT = T3.RepeatWrapping; uni.hg.value = grainT;
    const o = parts(), geo = new T3.BufferGeometry(); for (const [k, a, n] of [['position', o.p, 3], ['normal', o.n, 3], ['color', o.c, 3], ['extra', o.e, 2], ['skinWeight', o.sw, 4]]) geo.setAttribute(k, new T3.Float32BufferAttribute(a, n)); geo.setAttribute('skinIndex', new T3.Uint16BufferAttribute(o.si, 4)); geo.setIndex(o.i);
    bones = NM.map(n => { const b = new T3.Bone(); b.matrixAutoUpdate = false; return b; }); const sk = new T3.Skeleton(bones, NM.map(n => new T3.Matrix4().makeTranslation(-J[n][0], -J[n][1], -J[n][2])));
    for (const line of [0, 1]) { const m = new T3.SkinnedMesh(geo, skin(w.GLSL, w.U, { skin: 1, line })); m.bindMode = 'detached'; m.bind(sk, new T3.Matrix4()); m.frustumCulled = false; m.renderOrder = 2.6; m.castShadow = !line; meshes.push(m); }
    // 外套の裾
    const C = 41, R = 13, len = j => { const a = Math.abs(j / (C - 1) * 2 - 1); return lerp(47, 36, a * a) + Math.sin(j * 1.9) * 2.4 + Math.sin(j * .83 + 1) * 2; };
    cloth({ cols: C, rows: R, bone: 'hips', pin: 2, w: 1, wind: .55, drag: .972, fat: .9, hold: i => .05 * Math.pow(1 - i / 12, 1.4) + .0035, cut: (j, i) => j === 21 && i > 4 || (j === 9 || j === 32) && i > 8, rest: (j, i) => { const a = lerp(.2, TAU - .2, j / (C - 1)), t = i / (R - 1), y = 67.4 - t * len(j), r = 1 + Math.pow(t, .8) * 1.1 + Math.sin(j * 1.25) * .06 * Math.min(1, t * 3); return [Math.sin(a) * 9 * r, y, Math.cos(a) * 7 * r]; }, col: (j, i) => { const v = .5 + .5 * Math.sin(j * 1.25); return K.coatD.map((a, q) => lerp(a * .9, K.coat[q], .3 + v * .6)); }, fade: (j, i) => i / (R - 1) * .97, edge: j => Math.max(Math.abs(j / (C - 1) * 2 - 1), Math.abs(j - 20.5) < 1 ? .97 : 0) });
    // 襟巻きの二本の尾
    for (const s of [0, 1]) cloth({ cols: 5, rows: 16, bone: 'chest', pin: 1, w: .42, wind: 5.2, drag: .985, fat: .7, rest: (j, i) => [4.4 + s * 2.6 + (j - 2) * .5, 97.5 - i * .9 - s - (j - 2) * 1.9, -6.6 - i * (s ? 2.6 : 3.3) - (j - 2) * .6], col: (j, i) => (j === 1 || j === 3 ? K.redD : K.red), fade: (j, i) => i / 15 * (j % 2 ? .93 : 1) });
    for (const c of cloths) { const m = new T3.Mesh(c.g, skin(w.GLSL, w.U, { cloth: 1 })); m.frustumCulled = false; m.castShadow = true; m.renderOrder = 2.7; meshes.push(m); }
    // うしろ髪
    tail = cloth({ cols: 1, rows: 10, bone: 'head', pin: 2, w: .8, wind: 1.4, drag: .97, fat: 2, rest: (j, i) => [0, 105.5 - i * 3.7, -8.4 - Math.min(i, 3) * .7], col: () => K.hair, fade: () => 0 }); const N = 8, tg = new T3.BufferGeometry(), TI = [], TC = [], TE = [], TR = []; for (let i = 0; i < 10; i++) for (let j = 0; j < N; j++) { const v = j % 2; TC.push(...(v ? K.hair : K.hairD)); TE.push(0, sm(5, 9, i) * .55); TR.push(j * 2, i * 3, 0); if (i) { const a = (i - 1) * N + j, b = (i - 1) * N + (j + 1) % N; TI.push(a, b, b + N, a, b + N, a + N); } }
    for (const [k, a, n] of [['position', TC.map(() => 0), 3], ['normal', TC.map(() => 0), 3], ['color', TC, 3], ['extra', TE, 2], ['rest', TR, 3]]) tg.setAttribute(k, new T3.Float32BufferAttribute(a, n)); tg.setIndex(TI); tail.tube = tg; const tm = new T3.Mesh(tg, skin(w.GLSL, w.U, { cloth: 1 })); tm.frustumCulled = false; tm.castShadow = true; tm.renderOrder = 2.7; meshes.push(tm);
    // 筆の軌跡
    const S = 72, rg = new T3.BufferGeometry(); rg.setAttribute('position', new T3.BufferAttribute(new Float32Array(S * 6), 3)); const uv = [], ri = []; for (let i = 0; i < S; i++) { uv.push(i / (S - 1), 0, i / (S - 1), 1); if (i) ri.push(i * 2 - 2, i * 2 - 1, i * 2, i * 2 - 1, i * 2 + 1, i * 2); } rg.setAttribute('uv', new T3.Float32BufferAttribute(uv, 2)); rg.setIndex(ri);
    trail = new T3.Mesh(rg, new T3.ShaderMaterial({ uniforms: { ...uni, k: { value: 0 } }, transparent: true, depthWrite: false, side: T3.DoubleSide, vertexShader: 'varying vec2 u; void main(){ u=uv; gl_Position=projectionMatrix*viewMatrix*vec4(position,1.); }', fragmentShader: 'uniform vec3 paint; uniform float k; uniform sampler2D hg; varying vec2 u; void main(){ float s=texture2D(hg,vec2(u.x*.35,u.y*1.7)).r, b=texture2D(hg,vec2(u.x*.12+.3,u.y*3.1)).r; float a=smoothstep(0.,.85,u.x-(b-.5)*.9)*smoothstep(0.,.16,u.y+(s-.5)*.3)*smoothstep(0.,.1,1.-u.y+(b-.5)*.2); vec3 c=mix(paint*.62,paint*1.12,s); c=mix(c,vec3(1.,.97,.9),smoothstep(.66,.8,b)*.55); gl_FragColor=vec4(c,a*k*.9); }' })); trail.frustumCulled = false; trail.renderOrder = 4; trail.pts = []; trail.S = S; meshes.push(trail);
    // ほどける欠片
    const bg = new T3.BufferGeometry(); bg.setAttribute('position', new T3.Float32BufferAttribute([-1, -.3, 0, .2, -.8, 0, 1, .2, 0, -.3, .7, 0], 3)); bg.setIndex([0, 1, 2, 0, 2, 3]); bits = new T3.InstancedMesh(bg, new T3.MeshBasicMaterial({ side: T3.DoubleSide }), 54); bits.frustumCulled = false; bits.renderOrder = 4; bits.a = Array.from({ length: 54 }, () => ({ t: 0, p: V(), v: V(), r: 0 })); for (let i = 0; i < 54; i++) bits.setColorAt(i, new T3.Color('#fff')); meshes.push(bits);
    sc.add(...meshes); ready = true;
  }

  // ---- 足の運び ----
  // 一歩 = 接地(地面と同じ速さで後ろへ) + 遊脚。鍵は [時刻, 前後, 高さ, つま先の傾き(+が下向き)]
  const SW = { run: [[0, -1, 0, .95], [.16, -1.22, 15, 1.3], [.36, -.72, 27, 1.2], [.56, .2, 25, .62], [.76, 1.12, 14, .02], [.9, 1.22, 4.5, -.16], [1, 1, 0, -.1]], walk: [[0, -1, 0, .72], [.18, -.86, 6.5, .8], [.42, -.2, 8, .42], [.66, .62, 4, -.08], [.86, 1.08, 3.4, -.3], [1, 1, 0, -.27]] };
  function key(K, u, c, m0, m1) { let i = 0; while (i < K.length - 2 && u > K[i + 1][0]) i++; const a = K[i], b = K[i + 1], h = b[0] - a[0], t = (u - a[0]) / h, ta = i ? (b[c] - K[i - 1][c]) / (b[0] - K[i - 1][0]) : m0, tb = i < K.length - 2 ? (K[i + 2][c] - a[c]) / (K[i + 2][0] - a[0]) : m1, t2 = t * t, t3 = t2 * t; return (2 * t3 - 3 * t2 + 1) * a[c] + (t3 - 2 * t2 + t) * h * ta + (3 * t2 - 2 * t3) * b[c] + (t3 - t2) * h * tb; }
  function step(kind, p, duty, reach, back, o) { // reach: 着地の前方距離, back: 離地の後方距離
    const R = kind === 'run', mid = (reach - back) / 2, half = (reach + back) / 2; let z, y = 0, a;
    if (p < duty) { const u = p / duty; z = lerp(reach, -back, u); a = R ? lerp(-.1, 0, sm(0, .16, u)) + .95 * Math.pow(sm(.42, 1.08, u) / sm(.42, 1.08, 1), 1.25) : lerp(-.27, 0, sm(0, .2, u)) + .72 * Math.pow(sm(.5, 1.06, u) / sm(.5, 1.06, 1), 1.3); }
    else { const u = (p - duty) / (1 - duty), v = -2 * (1 - duty) / duty; z = mid + half * key(SW[kind], u, 1, v, v); y = Math.max(0, key(SW[kind], u, 2, R ? 70 : 30, R ? -46 : -20)); a = key(SW[kind], u, 3, R ? 3 : 1.4, .3); }
    // つま先 (またはかかと) を軸に転がる分だけ、足首を持ち上げる
    const c = Math.cos(a), q = Math.sin(a), k = p < duty ? 1 : Math.max(0, 1 - y / 9); if (a > 0) { y += 5 * c + 7.5 * q - 5; z += (7.5 - 7.5 * c + 5 * q) * k; } else y += -4 * q; o.z = z; o.y = y; o.a = a; return o;
  }

  // ---- ポーズの計算 ----
  const e1 = new T3.Euler(), E = (x, y, z) => new T3.Quaternion().setFromEuler(e1.set(x, y, z, 'YXZ')), mA = new T3.Matrix4(), mB = new T3.Matrix4();
  const frame = (d, u, m) => { const y = d.clone().normalize(), x = V().crossVectors(y, u); if (x.lengthSq() < 1e-6) x.crossVectors(y, V(1, 0, .01)); x.normalize(); return m.makeBasis(x, y, V().crossVectors(x, y)); };
  const align = (d0, u0, d, u) => Qt().setFromRotationMatrix(frame(d, u, mA).multiply(frame(d0, u0, mB).transpose()));
  function limb(a, b, c, target, pole, bend) { // 二本の骨を target へ届かせる
    const S = P3[a], l1 = RP[a].distanceTo(RP[b]), l2 = RP[b].distanceTo(RP[c]), D = target.clone().sub(S), d = clamp(D.length(), Math.abs(l1 - l2) + 1, (l1 + l2) * .998); D.normalize(); const x = (l1 * l1 - l2 * l2 + d * d) / (2 * d), h = Math.sqrt(Math.max(0, l1 * l1 - x * x)), pl = pole.clone().addScaledVector(D, -pole.dot(D)).normalize();
    P3[b].copy(S).addScaledVector(D, x).addScaledVector(pl, h); P3[c].copy(S).addScaledVector(D, d); Q[a].copy(align(RP[b].clone().sub(RP[a]), bend, P3[b].clone().sub(S), pl)); Q[b].copy(align(RP[c].clone().sub(RP[b]), bend, P3[c].clone().sub(P3[b]), pl));
  }
  const child = (n, p, q) => { P3[n].copy(RP[n]).sub(RP[p]).applyQuaternion(Q[p]).add(P3[p]); Q[n].copy(Q[p]).multiply(q); };
  const S = { yaw: 0, sp: 0, ph: 0, lx: 0, ly: 0, turn: 0, px: null, acc: 0, land: 0, roll: 0, down: 0, spin: 0, hatA: 0, hatV: 0, tipA: V(), tipV: V(), foot: [V(-7, 0, 0), V(7, 0, 0)] }, cur = { g: V(-26, 61, 10), d: V(0, 1, 0), l: V(17, 60, 6), hold: 0, crouch: 0, hp: 0, ht: 0, cp: 0, ct: 0, cr: 0, hy: 0, hx: 0, st: 0, slide: 0 };
  let last = -1;

  function pose(h, dt) {
    if (S.px === null || hyp(h.x - S.px, h.y - S.py) > 130) { S.px = h.x; S.py = h.y; S.gy = World.height(h.x, h.y); S.yaw = Math.atan2(h.dx || 1, (h.dy || 0) * 1.3 + .35); for (const c of cloths) c.fresh = true; trail.pts.length = 0; }
    const ZS = World.ZS, vx = (h.x - S.px) / Math.max(dt, .001), vz = (h.y - S.py) * ZS / Math.max(dt, .001), v = hyp(vx, vz), atk = h.atk > 0, rolling = h.roll > 0, move = !atk && !rolling && h.moving; S.px = h.x; S.py = h.y;
    S.sp += ((move ? Math.min(v, 290) : 0) - S.sp) * damp(move ? 20 : 13, dt); const gw = sm(6, 58, S.sp), run = sm(112, 178, S.sp); // gw: 歩みの強さ, run: 歩き→走り
    // 向きはどこへでも、最短の弧でなめらかに
    let want = Math.atan2(h.dx, h.dy * ZS * .78); if (!move && !atk && !rolling && S.look !== undefined) want = S.look; if (move || atk || rolling) S.look = undefined; const df = Math.atan2(Math.sin(want - S.yaw), Math.cos(want - S.yaw)), w = df * damp(atk ? 26 : rolling ? 30 : 12.5, dt); S.yaw += w; S.turn += (clamp(w / Math.max(dt, .001) * .035, -.3, .3) * run - S.turn) * damp(8, dt);
    const duty = lerp(.62, .37, run), cyc = lerp(lerp(52, 90, clamp(S.sp / 95, 0, 1.25)), 137 + (S.sp - 205) * .4, run); if (gw < .02) S.ph = duty * .5; S.ph = (S.ph + S.sp * dt / cyc) % 1;
    const ph = S.ph * TAU, br = Math.sin(T * 1.7), idle = 1 - gw, sway = Math.sin(T * .55) * idle, tg = { g: V(-25.5 + sway * .3, 62 + br * .25, 9), d: V(-.05, 1, .05), l: V(14.6 + sway * .4, 59 + br * .4, 3), hold: 0, crouch: 1.4 + br * .35 * idle + gw * 1.3 + run * 2.6, hp: 0, ht: 0, cp: .03 + br * .018, ct: -.06, cr: 0, hy: Math.sin(T * .37) * .3 * sm(.2, .8, Math.sin(T * .21) * .5 + .5), hx: .07 + Math.sin(T * .6) * .03, st: 0, slide: 0 }; let rate = 11;
    // 移動中の構えの土台。振りは、遅れが出ないよう平滑化のあとで足す
    if (gw > .01) { tg.g.lerp(V(lerp(-22, -19.5, run), 61, lerp(5, 1, run)), gw); tg.d.lerp(V(-.24, lerp(.42, -.04, run), -1).normalize(), gw).normalize(); tg.l.lerp(V(lerp(15.5, 13.8, run), lerp(57.2, 74.5, run), lerp(3, 5, run)), gw); tg.hp = gw * lerp(.02, .09, run); tg.cp += gw * lerp(.03, .15 + clamp(S.sp - 205, 0, 80) * .0008, run); tg.ct *= 1 - gw; tg.hy *= 1 - gw * .8; tg.hx = lerp(tg.hx, .02, gw); tg.slide = 6 * gw; }
    if (h.cast > 0) { rate = 20; tg.g.set(-14, 98, 15); tg.d.set(.1, 1, .25).normalize(); tg.l.set(20, 88, 14); tg.cp = -.12; tg.hx = -.25; }
    let spin = 0; if (atk) {
      rate = 48; const p = 1 - h.atk / h.atkLen, u = 1 - Math.pow(1 - p, 2.6), c = h.combo; let a, ti; if (c === 0) { a = lerp(-2.15, 1.75, u); ti = lerp(.55, -.34, sm(0, .6, u)); } else if (c === 1) { a = lerp(2.1, -1.95, u); ti = lerp(-.38, .42, sm(.2, 1, u)); } else { a = lerp(-1.5, -.15, u); ti = lerp(.3, -.36, sm(0, .5, u)); spin = u * TAU; }
      tg.d.set(Math.sin(a), ti, Math.cos(a)).normalize(); tg.g.set(-3 + Math.sin(a) * 21, 73 + ti * 15, 5 + Math.cos(a) * 19); tg.hold = 1; tg.slide = 22; tg.ct = a * .3; tg.ht = a * .17; tg.cp = .2; tg.hp = .1; tg.crouch = c === 2 ? 13 : 8; tg.hy = -a * .28; tg.hx = -.05; tg.st = 1;
    } else if (h.cool > .2 && !move && !rolling) { rate = 8; tg.crouch = 5; tg.st = .8; tg.cp = .12; }
    if (h.hurt > 0) { rate = 24; tg.cp = -.32; tg.hx = -.3; tg.crouch = 6; }
    S.roll = rolling ? 1 - h.roll / .36 : 0; if (rolling) { rate = 34; tg.g.set(-15, 60, 12); tg.d.set(-.75, .1, -.6).normalize(); tg.l.set(12, 52, 15); tg.cp = .75; tg.hp = .3; tg.hx = .6; tg.crouch = 24; tg.slide = 8; }
    S.down += ((h.hp <= 0 ? 1 : 0) - S.down) * damp(7, dt); if (S.down > .05) { tg.crouch = 14; tg.cp = .3; tg.hx = .4; }
    const k = damp(rate, dt); for (const q in tg) { if (tg[q].isVector3) cur[q].lerp(tg[q], k); else cur[q] += (tg[q] - cur[q]) * k; } if (cur.d.lengthSq() < .05) cur.d.set(-.8, .3, .4);     // 歩みの振り: 右足が前なら左手が前、腰と肩は逆へねじれる
    S.gm = (S.gm || 0) + ((move ? 1 : 0) - (S.gm || 0)) * damp(move ? 14 : 18, dt); const am = gw * S.gm, sw = Math.cos(ph + .42), ms = ph - duty * Math.PI, over = Math.cos(ms), L = cur.l.clone(), G = cur.g.clone(), D = cur.d.clone(); S.lean = (S.lean || 0) + (clamp((S.sp - (S.osp || 0)) / Math.max(dt, .001) * .00022, -.16, .16) - (S.lean || 0)) * damp(9, dt); S.osp = S.sp;
    const wa = (sw + 1) / 2; L.x += am * lerp(-sw * 1.2, -sw * 4.2, run); L.y += am * lerp(Math.abs(sw) * 1.6 + sw * 1.2, sw * 9 + wa * 1.5, run); L.z += am * sw * lerp(12.5, 16, run); G.z -= am * sw * lerp(6, 7.5, run); G.y += am * lerp(.6, -sw * 1.6, run); D.y -= am * sw * lerp(.05, .075, run); D.x += am * sw * .04;
    const osc = { ht: am * sw * lerp(.1, .15, run), ct: -am * sw * lerp(.2, .33, run), roll: -am * over * lerp(.055, .045, run), x: -am * over * lerp(1.7, .9, run) }; const dir = D.normalize();
    // 体幹
    const bob = am * lerp(Math.cos(ms * 2) * 1.25 - .5, -Math.cos(ms * 2) * 2.2, run), Y0 = 62 - cur.crouch + bob; P3.hips.set(sway * 1.6 + osc.x, Y0, gw * 1.2 - cur.crouch * .18); Q.hips.copy(E(cur.hp + S.lean * .7, cur.ht + osc.ht, osc.roll - S.turn * .5 + sway * .03)); const tw = cur.ct + osc.ct, tt = tw + cur.ht + osc.ht, lp = cur.cp * .9 + cur.hp * .8 + S.lean * .9;
    child('spine', 'hips', E(cur.cp * .5 + S.lean * .3, tw * .45, S.turn * -.3 - sway * .02 - osc.roll * .7)); child('chest', 'spine', E(cur.cp * .5, tw * .55, -sway * .025 - osc.roll * .6)); child('neck', 'chest', E((cur.hx - lp) * .45, (cur.hy - tt * .92) * .4, 0)); child('head', 'neck', E((cur.hx - lp) * .55, (cur.hy - tt * .92) * .6, 0));
    S.hatV += (-S.hatA * 120 - S.hatV * 9 + (S.sp * .9 + 6 * Math.sin(T * 2.3)) * .22 - S.turn * 20) * dt; S.hatA += S.hatV * dt; S.hatA = clamp(S.hatA, -.7, .7); child('hat', 'head', E(S.hatA * .7, S.turn * .9, S.hatA * .25));
    // 筆と腕: 両手は柄を追いかける
    for (const n of ['ua0', 'ua1']) child(n, 'chest', Qt()); const body = Q.chest.clone().slerp(Qt(), atk ? .55 : .35), grip = G; grip.y += bob - (cur.crouch - 1.4) * .75; if (idle > .7 && !atk && !rolling && !(h.cast > 0) && S.down < .1) grip.y = lerp(grip.y, 58.5 + 1.5, .5);
    const hq = align(FW, UP, dir, P3.ua0.clone().sub(grip)), off = V().subVectors(RP.ha0, RP.brush).applyQuaternion(hq); limb('ua0', 'fa0', 'ha0', grip.clone().add(off), V(-.65, -.45, -.75), V(-.3, 0, -1)); Q.ha0.copy(hq); const gx = V().subVectors(RP.brush, RP.ha0).applyQuaternion(hq).add(P3.ha0); P3.brush.copy(gx).addScaledVector(dir, cur.slide); Q.brush.copy(hq);
    const lt = L; lt.y += bob - (cur.crouch - 1.4) * .6; const lq0 = align(UP.clone().negate(), FW, V(.12, -1, .25 + run * .9), V(-.5, .3, 1)), l2 = gx.clone().addScaledVector(dir, -15), hq2 = align(FW, UP, dir, P3.ua1.clone().sub(l2)), off2 = V(RP.ha1.x - (RP.ha1.x + .6), RP.ha1.y - 51.8, RP.ha1.z - 1.8).applyQuaternion(hq2); lt.lerp(l2.add(off2), cur.hold);
    limb('ua1', 'fa1', 'ha1', lt, V(.6, -.4, -.8), V(.3, 0, -1)); Q.ha1.copy(Q.fa1).slerp(hq2, cur.hold);
    // 穂先は遅れてしなる
    const td = dir.clone().applyAxisAngle(UP, S.yaw), ax = td.sub(S.tipA); S.tipV.addScaledVector(ax, dt * 900).multiplyScalar(Math.exp(-dt * 26)); S.tipA.addScaledVector(S.tipV, dt); const lag = S.tipA.clone().applyAxisAngle(UP, -S.yaw); if (lag.lengthSq() < .1 || !(lag.lengthSq() < 9)) { lag.copy(dir); S.tipA.copy(dir).applyAxisAngle(UP, S.yaw); S.tipV.set(0, 0, 0); } lag.normalize(); child('tip', 'brush', Qt()); Q.tip.copy(Qt().slerp(Qt().setFromUnitVectors(dir, lag), .75).multiply(Q.brush));
    // 脚: 接地した足は地面に残る
    const cy = Math.cos(S.yaw), sy = Math.sin(S.yaw); for (const n of [0, 1]) {
      const sd = n ? 1 : -1, q = (S.ph + (n ? .5 : 0)) % 1, F = V(sd * 8.2, 0, n ? 4 : -2.5), con = cyc * duty; F.lerp(V(sd * 9.5, 0, n ? 17 : -17), cur.st); if (rolling) F.set(sd * 6, 22, 14);
      const wk = step('walk', q, duty, con * .5, con * .5, {}), rn = step('run', q, duty, con * .41, con * .59, {}), gz = lerp(wk.z, rn.z, run), gyy = lerp(wk.y, rn.y, run), pit = am * lerp(wk.a, rn.a, run);
      const f = S.foot[n]; S.fo = S.fo || [V(-8, 0, 0), V(8, 0, 0)]; S.fo[n].lerp(F, damp(rolling ? 30 : 20, dt)); f.copy(S.fo[n]).lerp(V(sd * lerp(5.6, 3.6, run), gyy, gz), am); const wx = h.x + f.x * cy + f.z * sy, wz = h.y + (-f.x * sy + f.z * cy) / ZS, gy = clamp(World.height(wx, wz) - S.gy, -9, 9), A = f.clone(); A.y += gy + 7; A.z -= 1; S.toe = S.toe || []; S.toe[n] = { z: f.z, y: f.y, st: q < duty, need: 0 }; const th = 'th' + n; child(th, 'hips', Qt()); S.toe[n].need = P3[th].distanceTo(A); limb(th, 'sh' + n, 'ft' + n, A, V(sd * .1, 0, 1), FW); Q['ft' + n].copy(E(clamp(pit + (rolling ? .6 : 0), -.5, 1.4), sd * lerp(.16, .06, am), 0));
    }
    // 世界へ
    S.gy += (World.height(h.x, h.y) - S.gy) * damp(16, dt); const root = new T3.Matrix4().makeRotationY(S.yaw + spin).setPosition(h.x, S.gy, h.y * ZS);
    if (rolling || S.down > .01) { const pv = rolling ? 34 : 6, a = rolling ? S.roll * TAU : S.down * -1.5, lift = rolling ? -13 : S.down * 3; root.multiply(new T3.Matrix4().makeTranslation(0, pv + lift, 0)).multiply(new T3.Matrix4().makeRotationX(a)).multiply(new T3.Matrix4().makeTranslation(0, -pv, 0)); }
    const one = V(1, 1, 1); NM.forEach((n, i) => { M[n].compose(P3[n], Q[n], one).premultiply(root); bones[i].matrixWorld.copy(M[n]); }); S.v = v;
  }

  const pt = (n, x, y, z) => V(x, y, z).sub(RP[n]).applyMatrix4(M[n]);
  function draw(h) {
    if (!ready) make(); const now = T, dt = clamp(last < 0 ? .016 : now - last, 0, .05); last = now; for (const m of meshes) m.visible = true; h.cast = Math.max(0, (h.cast || 0) - dt);
    uni.paint.value.lerp(new T3.Color(h.paint || '#3fb7c9'), damp(18, dt)); uni.blink.value = h.inv > 0 && h.roll <= 0 ? (.5 + .5 * Math.sin(T * 34)) * .5 : 0; pose(h, dt);
    // 布
    const cap = (n, m, r, R, a = J[n], b = J[m]) => ({ a: pt(n, ...a), b: pt(m === n ? n : m, ...b), r, R }), legs = [cap('th0', 'sh0', 5.4, 4.4), cap('sh0', 'ft0', 4.6, 3.8), cap('th1', 'sh1', 5.4, 4.4), cap('sh1', 'ft1', 4.6, 3.8), { a: pt('hips', -3.6, 62, 0), b: pt('hips', 3.6, 62, 0), r: 6.6 }], trunk = [{ a: pt('chest', 0, 91, -2), b: pt('hips', 0, 64, -1), r: 9.8, R: 8.4 }, { a: pt('chest', -10, 93, -1), b: pt('chest', 10, 93, -1), r: 4.6 }, { a: pt('chest', -6, 86, -8), b: pt('chest', 6, 86, -8), r: 4 }];
    S.acc = Math.min(S.acc + dt, .05); const H = 1 / 75; while (S.acc >= H) { S.acc -= H; for (const c of cloths) stepCloth(c, H, c.bone === 'hips' ? legs : trunk, S.gy); } for (const c of cloths) if (c !== tail) drawCloth(c, S.acc / H);
    { const P = tail.tube.attributes.position.array, p = tail.p, N = 8, X = V(), Y = V(), D = V(); for (let i = 0; i < 10; i++) { const a = Math.max(0, i - 1) * 3, b = Math.min(9, i + 1) * 3; D.set(p[b] - p[a], p[b + 1] - p[a + 1], p[b + 2] - p[a + 2]).normalize(); X.crossVectors(D, FW).normalize(); Y.crossVectors(D, X); const r = [2, 2.7, 3, 2.9, 2.6, 2.3, 1.9, 1.4, .8, .12][i]; for (let j = 0; j < N; j++) { const u = j * TAU / N, q = r * (j % 2 ? 1 : .8); for (const [o, k] of [[0, 'x'], [1, 'y'], [2, 'z']]) P[(i * N + j) * 3 + o] = p[i * 3 + o] + (X[k] * Math.cos(u) + Y[k] * Math.sin(u)) * q; } } tail.tube.attributes.position.needsUpdate = true; tail.tube.computeVertexNormals(); }
    // 軌跡: 穂先の通り道を曲線でつなぐ
    const g = J.brush, tp = pt('tip', g[0], g[1], g[2] + 60), md = pt('tip', g[0], g[1], g[2] + 34), A = trail.pts; if (h.atk > 0) { if (trail.combo !== h.atkN) { A.length = 0; trail.combo = h.atkN; } A.push([tp, md]); if (A.length > 24) A.shift(); trail.k = 1; } else trail.k = Math.max(0, (trail.k || 0) - dt * 5.5); trail.material.uniforms.k.value = trail.k; trail.visible = trail.k > 0 && A.length > 2;
    if (trail.visible) { const c = [0, 1].map(q => new T3.CatmullRomCurve3(A.map(a => a[q]))), P = trail.geometry.attributes.position; for (let i = 0; i < trail.S; i++) for (const q of [0, 1]) { c[q].getPoint(i / (trail.S - 1), _v); P.setXYZ(i * 2 + q, _v.x, _v.y, _v.z); } P.needsUpdate = true; }
    // 裾と襟巻きから欠片が散る
    const mm = new T3.Matrix4(), one = V(); S.em = (S.em || 0) + dt * (7 + Math.min(S.v, 260) * .11); bits.a.forEach((b, i) => { if (b.t <= 0 && S.em > 1) { S.em -= 1; const c = cloths[i % 3], n = (c.n - 1 - Math.floor(Math.random() * c.cols * 2)) * 3; b.t = b.T = .9 + Math.random() * .9; b.p.set(c.p[n], c.p[n + 1], c.p[n + 2]); b.v.set(-26 - Math.random() * 26, 12 + Math.random() * 22, -8 + Math.random() * 10); b.r = Math.random() * 9; bits.setColorAt(i, new T3.Color(['#97a4a4', '#c0594a', '#c0594a'][i % 3]).lerp(new T3.Color(i % 5 ? '#e6dcc8' : h.paint || '#3fb7c9'), .4)); bits.instanceColor.needsUpdate = true; } b.t -= dt; b.p.addScaledVector(b.v, dt); const s = b.t > 0 ? 1.5 * Math.sin(Math.min(1, b.t / b.T) * 1.57) : 0; mm.compose(b.p, E(b.r + T * 2.3, b.r * 2 + T * 1.7, T), one.set(s, s, s)); bits.setMatrixAt(i, mm); }); bits.instanceMatrix.needsUpdate = true;
  }
  return { draw, warm: () => ready || make(), hide: () => meshes.forEach(m => { m.visible = false; }), face: a => { S.look = a; }, state: S, bones: P3, info: () => ({ verts: meshes[0]?.geometry.attributes.position.count }) };
})();
