// 登場人物: 背景とおなじ筆づかいで、毎フレーム描く。原点は足もと、右向き

// ---- 人物用の画材 ----
const mixC = (() => { const m = new Map(), h6 = c => hex(c.length === 4 ? '#' + [...c.slice(1)].map(v => v + v).join('') : c); return (a, b, t) => { const k = a + b + t; let v = m.get(k); if (!v) { const p = h6(a), q = h6(b); v = '#' + p.map((x, i) => Math.round(lerp(x, q[i], t)).toString(16).padStart(2, '0')).join(''); m.set(k, v); } return v; }; })();
// 筆あとのむら。部品の座標にはりつくので、動いてもちらつかない
const brushTile = (() => { const [c, g] = mk(128, 128, 2), r = rng(17); g.fillStyle = '#808080'; g.fillRect(0, 0, 128, 128); for (let i = 0; i < 1500; i++) { const x = r() * 128, y = r() * 128, v = r() < .5 ? '#fff' : '#000', a = .1 + r() * .16, w = 3 + r() * 6, t = -.7 + (r() - .5) * .9; for (const ox of [-128, 0, 128]) for (const oy of [-128, 0, 128]) if (Math.abs(x + ox - 64) < 76 && Math.abs(y + oy - 64) < 76) dab(g, x + ox, y + oy, w, w * .24, t, v, a); } return c; })();
const patFor = new WeakMap();
// 褪せさせる: 彩度と明度を落とし、土の色に寄せる
const aged = (() => { const m = new Map(); return c => { if (c === '#fff' || c === '#ffffff' || c === '#ffc9bd') return c; let v = m.get(c); if (!v) { const [r, G, b] = hex(mixC(c, '#d8d2d0', .07)), l = r * .3 + G * .59 + b * .11; v = '#' + [[r, 1], [G, .95], [b, .87]].map(([x, k]) => Math.round(clamp(lerp(x, l, .06) * .98 * k, 0, 255)).toString(16).padStart(2, '0')).join(''); m.set(c, v); } return v; }; })();
// 角ばった形: 辺はまっすぐ、角だけわずかに落とす
const facet = pts => box(g => { const n = pts.length, m = (a, b) => [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]; g.moveTo(...m(pts[n - 1], pts[0])); for (let i = 0; i < n; i++) { const p = pts[i], q = pts[(i + 1) % n], o = pts[(i + n - 1) % n], r = Math.min(3, Math.hypot(p[0] - q[0], p[1] - q[1]) * .16, Math.hypot(p[0] - o[0], p[1] - o[1]) * .16); g.arcTo(p[0], p[1], q[0], q[1], r); } g.closePath(); }, pts);
const chip = (x, y, rx, ry, a = 0) => { const p = []; for (let i = 0; i < 8; i++) { const u = i * TAU / 8 + .3, k = i % 2 ? 1.02 : .94, X = Math.cos(u) * rx * k, Y = Math.sin(u) * ry * k; p.push([x + X * Math.cos(a) - Y * Math.sin(a), y + X * Math.sin(a) + Y * Math.cos(a)]); } return poly(p); };
function brushFill(g) { let p = patFor.get(g); if (!p) { p = g.createPattern(brushTile, 'repeat'); p.setTransform(new DOMMatrix().scale(.5)); patFor.set(g, p); } return p; }
const shadow = () => { }; // 影は world.js が落とす

// 部品をひとつ塗る: 光→影のグラデーション、筆あと、回りこむ影、光のふち、抑揚のある線
function inked(g, path, fill, shade, lw = 2) {
  fill = aged(fill); shade = shade && aged(shade);
  const [a, b, c, d] = path.b, w = c - a, k = d - b, s = Math.min(w, k), deep = mixC(shade || mixC(fill, '#2f2440', .55), '#1c1530', .15), lite = mixC(fill, '#f3e3bd', .26);
  const q = g.createLinearGradient(a + w * .1, b, c - w * .1, d); q.addColorStop(0, lite); q.addColorStop(.36, fill); q.addColorStop(.72, mixC(fill, deep, .42)); q.addColorStop(1, deep);
  g.beginPath(); path(g); g.fillStyle = q; g.fill();
  if (s > 5) {
    g.save(); g.clip(); const al = g.globalAlpha;
    g.globalCompositeOperation = 'overlay'; g.globalAlpha = al * .55; g.fillStyle = brushFill(g); g.fillRect(a - 3, b - 3, w + 6, k + 6); g.globalCompositeOperation = 'source-over';
    // 陰の面は斜めの彫り線で
    const e = clamp(s * .16, 1.2, 12), gap = clamp(s / 11, 1.7, 6); g.strokeStyle = mixC(deep, '#140e24', .4); g.save(); g.translate(-e * .6, -e * .5); g.globalAlpha = al * .3; g.lineWidth = e * 2; g.beginPath(); path(g); g.stroke(); g.restore();
    if (s > 9) { g.globalAlpha = al * .34; g.lineWidth = gap * .3; g.beginPath(); for (let i = 0, n = Math.min(26, (w + k) * .5 / gap); i < n; i++) { const x = c + k * .3 - i * gap * 1.15, l = k * (.62 - i / n * .4); g.moveTo(x, d - l); g.lineTo(x - l * .62, d); } g.stroke(); }
    g.save(); g.translate(e * .2 + .5, e * .24 + .5); g.globalAlpha = al * .5; g.strokeStyle = mixC(lite, '#fff0d0', .3); g.lineWidth = Math.max(.7, e * .16); g.beginPath(); path(g); g.stroke(); g.restore();
    g.restore();
  }
  g.beginPath(); path(g); g.strokeStyle = mixC(deep, '#241c33', .62); g.lineWidth = lw * .72; g.stroke();
}
const ln = (g, pts, lw, col) => { g.strokeStyle = col[0] === '#' ? aged(col) : col; g.lineWidth = lw; g.beginPath(); pts.forEach((p, i) => i ? g.lineTo(...p) : g.moveTo(...p)); g.stroke(); };
// ひも・枝・触手: 縁と光をもつ線
const rope = (g, pts, lw, col, deep = mixC(col, '#4a2f63', .45), taper = .35) => {
  const n = pts.length, L = [], M = []; pts.forEach((p, i) => { const a = pts[Math.max(0, i - 1)], b = pts[Math.min(n - 1, i + 1)], d = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, k = (lw / 2 + .6) * (1 - taper * i / (n - 1)), x = -(b[1] - a[1]) / d * k, y = (b[0] - a[0]) / d * k; L.push([p[0] + x, p[1] + y]); M.unshift([p[0] - x, p[1] - y]); });
  inked(g, poly([...L, ...M]), col, deep, 1.5);
};
// 角のある点
const dot = (g, x, y, rx, ry, a, c, al = 1) => { if (al < 1) return dab(g, x, y, rx, ry, a, c, al); g.fillStyle = aged(c); g.beginPath(); for (let i = 0; i < 5; i++) { const u = i * TAU / 5 + a + .4; g.lineTo(x + Math.cos(u) * rx * 1.08, y + Math.sin(u) * ry * 1.08); } g.fill(); };
// 消えかけ: 描いたものを (x0,y0)→(x1,y1) に向かって透かす
function vanish(g, x0, y0, x1, y1, k) { const q = g.createLinearGradient(x0, y0, x1, y1); q.addColorStop(0, 'rgba(0,0,0,0)'); q.addColorStop(.5, `rgba(0,0,0,${k * .38})`); q.addColorStop(1, `rgba(0,0,0,${k})`); g.save(); g.globalCompositeOperation = 'destination-out'; g.fillStyle = q; g.fillRect(-400, -500, 800, 700); g.restore(); }
// 欠片: ほどけた色が風にのって薄れていく
function flakes(g, t, n, [x, y, w, h], [dx, dy], cols, r = 2.2) { g.save(); const al = g.globalAlpha; for (let i = 0; i < n; i++) { const p = (t * (.16 + (i * 7 % 5) * .02) + i * .618) % 1, u = (i * .377) % 1, v = (i * .731) % 1, a = i + t * (1 + i % 3 * .4), k = r * (.6 + (i % 4) * .22) * (1 - p * .45); g.globalAlpha = al * Math.min(1, p * 7) * Math.pow(1 - p, 1.3) * .9; g.fillStyle = aged(cols[i % cols.length]); g.save(); g.translate(x + u * w + dx * p + Math.sin(a) * 4, y + v * h + dy * p + Math.cos(a * .7) * 3); g.rotate(a); g.scale(1, .35 + Math.abs(Math.sin(a * .9)) * .65); g.beginPath(); g.moveTo(-k, -k * .3); g.lineTo(k * .2, -k * .8); g.lineTo(k, k * .2); g.lineTo(-k * .3, k * .7); g.fill(); g.restore(); } g.restore(); }
const trim = (g, pts, lw = 3, col = '#f6cd62') => { ln(g, pts, lw + 1.5, '#5a3540'); ln(g, pts, lw, col); ln(g, pts.map(p => [p[0], p[1] - lw * .22]), lw * .28, '#fff3b8'); };
// 角を落とした石
const gem = (g, x, y, r, col) => { const q = (k, c, d = 0) => { g.fillStyle = c; g.beginPath(); for (let i = 0; i < 6; i++) { const a = i * TAU / 6 + .52; g.lineTo(x + d + Math.cos(a) * r * k, y + d + Math.sin(a) * r * k); } g.fill(); }; const c = aged(col); q(1.25, INK); q(1, mixC(c, '#1c1530', .5)); q(.66, c, -r * .14); g.fillStyle = mixC(c, '#fff2d8', .5); g.beginPath(); g.moveTo(x - r * .6, y - r * .1); g.lineTo(x - r * .1, y - r * .65); g.lineTo(x - r * .1, y - r * .3); g.fill(); };
// 菱形の鋲飾り
const posy = (g, x, y, r, col) => { const d = (k, c) => { g.fillStyle = c; g.beginPath(); g.moveTo(x, y - r * k); g.lineTo(x + r * .7 * k, y); g.lineTo(x, y + r * k); g.lineTo(x - r * .7 * k, y); g.fill(); }; d(1.15, INK); d(.85, mixC(col, '#4a3a5c', .45)); d(.45, mixC(col, '#fff2cc', .35)); };
const twinkle = (g, x, y, r, col = '#ffe89a') => { g.fillStyle = aged(col); g.beginPath(); g.moveTo(x, y - r * .8); g.lineTo(x + r * .28, y); g.lineTo(x, y + r * .8); g.lineTo(x - r * .28, y); g.fill(); };
const blinkAt = t => (t % 3.4) < .12;
// 人の目: 細く、伏し目がち。白い映りこみは入れない
function eye(g, x, y, w, k, iris, shut) {
  if (shut) { ln(g, [[x - w, y], [x, y + 1], [x + w, y]], 1.3, INK); return; }
  g.beginPath(); g.moveTo(x - w, y + .3); g.quadraticCurveTo(x - w * .1, y - k * .62, x + w, y - k * .12); g.quadraticCurveTo(x + w * .2, y + k * .42, x - w, y + .3); g.fillStyle = '#e9dcc6'; g.fill();
  g.save(); g.clip(); dab(g, x + w * .12, y - k * .04, w * .46, k * .46, 0, mixC(iris, '#1d1533', .55)); dab(g, x + w * .14, y, w * .22, k * .26, 0, '#150f26'); g.restore();
  ln(g, [[x - w * 1.1, y + .4], [x - w * .1, y - k * .5], [x + w * 1.15, y - k * .14]], Math.min(1.8, w * .42), INK);
}
// 異形の目: 暗い眼窩の奥で細く光る
function ember(g, x, y, w, k, col, tilt = 0) {
  g.save(); g.translate(x, y); g.rotate(tilt); dab(g, 0, 0, w * 1.35, k * 1.3, 0, '#120c22', .85);
  const p = (a, b) => { g.beginPath(); g.moveTo(-a, 0); g.quadraticCurveTo(0, -b, a, 0); g.quadraticCurveTo(0, b * .75, -a, 0); g.fill(); };
  g.fillStyle = mixC(col, '#5a1430', .45); p(w * 1.12, k * 1.1); g.fillStyle = col; p(w * .95, k * .8); g.fillStyle = mixC(col, '#ffffff', .55); p(w * .6, k * .42); dab(g, 0, 0, Math.max(.7, w * .1), k * .5, 0, '#120c22'); g.restore();
}

// ---- 主人公: 旅の色ぬり ----
function drawHero(g, h, t) {
  const walk = h.moving ? Math.sin(h.step) : 0, bob = h.moving ? Math.abs(Math.cos(h.step)) * 2.4 : Math.sin(t * 1.8) * .7, back = h.back, run = h.moving ? 1 : 0;
  g.save(); g.lineJoin = 'miter'; g.miterLimit = 3;
  if (h.roll > 0) { g.translate(0, -38); g.rotate((1 - h.roll / .36) * TAU); g.translate(0, 38); g.scale(1, .72); }
  const atk = h.atk > 0 ? 1 - h.atk / h.atkLen : 0; g.rotate(h.atk > 0 ? Math.sin(atk * Math.PI) * .15 : run * .07);
  const wv = (k, a = 1) => Math.sin(t * 3.6 + k) * a, flow = run * 14, paint = h.paint || '#3fb7c9';
  const COAT = '#74807f', CTD = '#343b4e', LEA = '#8a6247', LED = '#38252e', IRON = '#8d8f94', IRD = '#34364a', BRS = '#b8975a', RED = '#bb4034', RDD = '#4e1a2e', HAT = '#57506a', HTD = '#221d35', HAIR = '#cdc4b4', HRD = '#6b6170', SKIN = '#e2b791', SKD = '#8f5d58';
  const brush = () => {
    let a = back ? -2.05 : 1.02 + walk * .06, hx = 17, hy = -64 - bob;
    if (h.atk > 0) { const e = 1 - Math.pow(1 - atk, 3); a = h.combo % 2 ? lerp(1.9, -2.3, e) : lerp(-2.3, 1.9, e); hx = 13 + Math.cos(a) * 11; hy = -68 + Math.sin(a) * 11; }
    const sx = 9, sy = -92 - bob, ex = lerp(sx, hx, .5) - 2, ey = lerp(sy, hy, .5) + 6;
    rope(g, [[sx, sy], [ex, ey], [hx, hy]], 7, COAT, CTD);
    g.save(); g.translate(hx, hy); g.rotate(a);
    inked(g, poly([[-36, -1.8], [34, -2.4], [34, 2.4], [-36, 1.8]]), '#7d5a40', '#33222b', 1.5); ln(g, [[-34, -.6], [32, -.9]], .7, '#c39a6c');
    inked(g, poly([[-41, 0], [-37, -3.4], [-32, -2.6], [-32, 2.6], [-37, 3.4]]), IRON, IRD, 1.3);
    for (let i = 0; i < 7; i++) ln(g, [[-6 + i * 2.6, -2.6], [-4.4 + i * 2.6, 2.6]], 1.3, i % 3 ? '#4a3038' : '#c9b48c');
    inked(g, poly([[31, -4], [35, -6.4], [45, -5.4], [45, 5.4], [35, 6.4], [31, 4]]), IRON, IRD, 1.6); for (const x of [36, 41]) ln(g, [[x, -5.8], [x, 5.8]], 1.1, '#2c2d40'); ln(g, [[33, -3.4], [44, -3.6]], .8, '#e4dfcf');
    const f = wv(3, 1) + (h.atk > 0 ? (h.combo % 2 ? 3 : -3) : 0);
    inked(g, poly([[45, -5.4], [55, -8.4], [64, -6 + f * .5], [73, -2 + f], [83, 1.4 + f * 1.5], [71, 4 + f], [66, 7.4 + f * .6], [55, 8], [45, 5.4]]), '#c9b99b', '#5d4c50', 1.5);
    inked(g, poly([[58, -7.6], [64, -6 + f * .5], [73, -2 + f], [83, 1.4 + f * 1.5], [71, 4 + f], [66, 7.4 + f * .6], [59, 7.8], [63, 3], [57, 0], [62, -3.4]]), mixC(paint, '#38405a', .25), mixC(paint, '#1c1838', .68), 1.1);
    for (let i = -3; i < 4; i++) ln(g, [[46, i * 1.4], [57, i * 2.1], [68 - Math.abs(i) * 2, i * 1.4 + f * .8]], .7, i % 2 ? '#4d3f48' : '#efe4cb'); g.restore();
    inked(g, poly([[hx - 4.4, hy - 3.4], [hx + 2.6, hy - 5], [hx + 5.4, hy - .6], [hx + 2.4, hy + 4.4], [hx - 3.8, hy + 3.4]]), LEA, LED, 1.5); for (const i of [-1.6, 1]) ln(g, [[hx + i, hy - 3], [hx + i + 1.2, hy + 2.4]], .8, '#2b1b26');
    // 肩当て: 鉄板三枚
    for (const i of [2, 1, 0]) inked(g, poly([[sx - 8 + i, sy - 5 + i * 4.4], [sx + 3, sy - 8 + i * 4.6], [sx + 10 - i * .6, sy - 2 + i * 4.6], [sx + 9 - i, sy + 4 + i * 4.2], [sx - 6 + i, sy + 3 + i * 4.2]]), IRON, IRD, 1.4); dab(g, sx + 5, sy - 1, 1, 1, 0, '#d8c8a0');
  };
  // 裾の裂けた長外套（うしろ身頃）
  inked(g, poly([[-10, -98 - bob], [9, -99 - bob], [15, -62], [18, -26], [11, -18 + wv(0)], [8, -27], [1 - flow * .5, -13 + wv(.4)], [-5 - flow * .6, -24], [-15 - flow, -10 + wv(.8, 1.4)], [-18 - flow, -22 + wv(1)], [-29 - flow * 1.2, -15 + wv(1.5, 2)], [-22 - flow * .6, -46], [-14, -72]]), mixC(COAT, CTD, .3), CTD, 1.9);
  for (const [a, b] of [[-6, -13], [2, -3], [-10, -21]]) ln(g, [[a, -84], [a - 2 - flow * .3, -52], [b - flow * .8, -22]], 1.1, 'rgba(20,18,34,.55)');
  // 風になぶられる布
  { const y = -95 - bob, e = -38 - flow * 1.1; inked(g, poly([[-3, y - 4], [-18, y - 6 + wv(0, 1.6)], [e + 6, y + 1 + wv(1, 3)], [e - 6, y - 1 + wv(1.4, 4)], [e + 1, y + 6 + wv(1.4, 4)], [e - 8, y + 11 + wv(1.6, 4)], [e + 7, y + 11 + wv(1, 3)], [-17, y + 5 + wv(0, 1.6)], [-3, y + 5]]), RED, RDD, 1.7); ln(g, [[-7, y], [-19, y - .6 + wv(0, 1.6)], [e + 4, y + 6 + wv(1, 3)]], 1, 'rgba(45,12,30,.6)'); }
  vanish(g, -6, -58, -34 - flow * 1.1, -6, .92); vanish(g, -24, -96, -50 - flow * 1.2, -94, .8);
  flakes(g, t, 13, [-34 - flow, -40, 26, 28], [-34 - flow, -26], ['#8f9a98', '#66706f', '#c9b99b', mixC(paint, '#c9c4c4', .35)], 2.3); flakes(g, t + 3, 7, [-46 - flow, -98, 14, 10], [-28 - flow, -16], ['#a8473c', '#c98a78'], 2.1);
  if (back) brush();
  // 脚
  for (const k of [-1, 1]) {
    const o = walk * k * 11, u = Math.max(0, walk * k) * 6, x = k * 5.5 + o, kx = lerp(k * 4.5, x, .5) + 2 + u * .6;
    rope(g, [[k * 4.5, -56 - bob], [kx, -33 - u * .5], [x - .5, -12 - u]], 7, '#5c5560', '#25212f');
    inked(g, poly([[x - 5.4, -28 - u], [x + 5.4, -29.6 - u], [x + 4.6, -10 - u], [x + 13, -4.6 - u], [x + 14.6, .2 - u], [x - 6, .4 - u], [x - 4.8, -11 - u]]), LEA, LED, 1.6); ln(g, [[x - 6, .2 - u], [x + 14.6, 0 - u]], 2, '#1f1620');
    for (const y of [-23, -17, -11]) ln(g, [[x - 5, y - u], [x + 4.8, y - 1 - u]], 1.6, '#2f2029'); inked(g, poly([[kx - 4.6, -37 - u * .6], [kx + 3, -40 - u * .6], [kx + 6, -34 - u * .6], [kx + 1, -27 - u * .6], [kx - 4, -30 - u * .6]]), IRON, IRD, 1.3);
  }
  g.translate(0, -bob);
  if (!back) { const a = -walk * 7; rope(g, [[-9, -91], [-14 + a * .4, -78], [-11 + a, -63]], 6.4, mixC(COAT, CTD, .25), CTD); inked(g, poly([[-15 + a, -65], [-9 + a, -66], [-7 + a, -60], [-11 + a, -56], [-15 + a, -59]]), LEA, LED, 1.3); }
  // 上衣と前垂れ
  const sw = wv(2, .7) - walk * 1.6;
  inked(g, poly([[-10, -99], [9, -99], [12, -84], [9, -66], [13 + sw, -45], [15 + sw, -33], [9 + sw, -36], [6 + sw, -30], [1 + sw, -41], [-5 + sw, -30], [-9 + sw, -37], [-15 + sw, -32], [-13, -48], [-9, -66], [-12, -84]]), COAT, CTD, 1.8);
  if (!back) {
    inked(g, poly([[0, -98], [8, -98], [9, -80], [5, -66], [-1, -66], [-2, -82]]), '#77604e', '#33262e', 1.3); for (const y of [-92, -85, -78, -71]) ln(g, [[0, y], [6.6, y - 1.6]], 1.1, '#2a1e28'); ln(g, [[-10, -96], [-1, -80], [8, -66]], 3.4, '#2a1c26'); ln(g, [[-10, -96], [-1, -80], [8, -66]], 1.9, LEA);
    inked(g, poly([[2 + sw * .5, -64], [9 + sw * .5, -64], [10 + sw, -42], [6 + sw, -36], [2 + sw, -43]]), mixC(LEA, LED, .2), LED, 1.3); for (const [x, y, c] of [[5, -55, '#8c4a42'], [7, -48, '#a08a4c'], [4, -47, '#4c727a']]) inked(g, poly([[x + sw - 1.6, y], [x + sw + .4, y - 1.8], [x + sw + 1.8, y + .4], [x + sw, y + 2]]), c, null, .5);
  } else { ln(g, [[0, -96], [0, -66], [1 + sw, -42]], 1.4, '#1f2230'); inked(g, poly([[-13, -89], [9, -78], [7, -73], [-15, -83]]), '#a5946f', '#4a3a3c', 1.4); for (const x of [-9, 2]) ln(g, [[x, -89 + (x + 13) * .5], [x - 1.6, -82 + (x + 13) * .5]], 1.8, '#3a2730'); }
  inked(g, poly([[-10.4, -69.5], [10.4, -69.5], [10.6, -63.6], [-10.6, -63.6]]), LEA, LED, 1.4); inked(g, poly([[2.4, -70.6], [7.6, -70.6], [7.6, -62.6], [2.4, -62.6]]), BRS, '#4d3a30', 1.2);
  for (const [x, c] of [[-9, '#8c4a42'], [-4.6, '#a08a4c']]) { inked(g, poly([[x - 2, -62], [x + 2, -62], [x + 2.4, -53], [x - 2.4, -53]]), c, null, 1.1); ln(g, [[x - 1.6, -62.6], [x + 1.6, -62.6]], 1.8, '#2f2029'); }
  // 立てた襟巻き
  inked(g, poly([[-12, -97], [-9, -105], [0, -101], [10, -105], [13, -98], [7, -91], [2, -88], [-8, -92]]), RED, RDD, 1.6); for (const d of [0, 3.4]) ln(g, [[-9, -99 + d], [2, -94.6 + d * .8], [11, -100 + d]], .9, 'rgba(45,12,30,.65)');
  // 頭
  if (!back) { const f = run * 9; inked(g, poly([[-7, -117], [-13, -112], [-18 - f, -99 + wv(1)], [-21 - f * 1.5, -84 + wv(1.6, 2)], [-16 - f * 1.2, -88 + wv(1.6, 2)], [-11 - f * .5, -98], [-5, -106]]), HAIR, HRD, 1.4); ln(g, [[-9, -113], [-14 - f * .7, -101], [-18 - f * 1.4, -88 + wv(1.6, 2)]], .9, '#e0cfa6'); for (const d of [0, 2]) ln(g, [[-15 - f * .4, -108 + d], [-10, -106 + d]], 1.4, '#4a1c2e'); }
  inked(g, poly([[-9, -106], [-10, -119], [0, -125], [11, -121], [11, -110], [6, -101], [-4, -101]]), HAIR, HRD, 1.4);
  if (back) { for (let i = -2; i < 3; i++) ln(g, [[i * 2, -121], [i * 3.4, -110], [i * 1.6, -102]], .9, i % 2 ? '#56403c' : '#e0cfa6'); inked(g, poly([[-3, -104], [3, -104], [4 + wv(1), -86], [-1 + wv(1.5, 2), -72], [-4 + wv(1), -87]]), HAIR, HRD, 1.4); for (const y of [-103, -100.6]) ln(g, [[-3, y], [3, y]], 1.5, '#4a1c2e'); }
  else {
    inked(g, poly([[-5, -108], [-4, -118], [10.6, -119], [11.4, -113], [14, -108], [11.6, -106.6], [11.6, -103.4], [8, -98.6], [2.4, -99.4], [-3, -103.6]]), SKIN, SKD, 1.3);
    g.fillStyle = 'rgba(70,35,55,.34)'; g.beginPath(); poly([[-5, -108], [1, -107], [4.6, -103], [7, -98.6], [2.4, -99.4], [-3, -103.6]])(g); g.fill(); // こけた頬
    const shut = blinkAt(t) || h.hurt > 0; eye(g, 3.4, -110.6, 2.7, 2.7, '#5f7f80', shut); eye(g, 10, -110.6, 1.7, 2.5, '#5f7f80', shut); ln(g, [[0, -113], [6.4, -112]], 1.5, '#3d2b2c'); ln(g, [[8.6, -112], [11.8, -113]], 1.4, '#3d2b2c');
    ln(g, [[8, -112], [9.2, -107.4], [7.6, -106.8]], .8, '#7a4a48'); ln(g, [[6, -103.6], [10.6, -103.8]], 1, '#5c2f36'); ln(g, [[.4, -109], [2, -103.4]], .9, '#8c4a42');
    g.save(); g.beginPath(); poly([[-6, -108], [-5, -120], [11, -120], [14, -108]])(g); g.clip(); const sh = g.createLinearGradient(0, -118, 0, -106); sh.addColorStop(0, 'rgba(24,14,34,.8)'); sh.addColorStop(1, 'rgba(24,14,34,.05)'); g.fillStyle = sh; g.fillRect(-12, -124, 34, 20); g.restore();
    inked(g, poly([[-8, -118], [-3, -118], [-3.4, -108], [-6.4, -101], [-9, -108]]), HAIR, HRD, 1.1);
  }
  // 折れた三角帽
  const tip = wv(4, 1.4) - run * 3;
  inked(g, poly([[-11, -118], [-8, -131], [-3, -141], [-9, -148], [-23, -150 + tip], [-30, -143 + tip], [-27, -152 + tip], [-12, -158 + tip * .4], [2, -153], [9, -138], [13, -118], [0, -115]]), HAT, HTD, 1.8);
  for (const p of [[[-6, -124], [0, -136], [-1, -146]], [[4, -122], [5, -136], [0, -150]], [[-10, -151], [-3, -148], [4, -143]], [[-22, -151 + tip], [-13, -154 + tip * .4]]]) ln(g, p, 1.1, 'rgba(15,10,28,.6)'); ln(g, [[-7, -129], [-1.6, -140.6], [-8, -147]], .9, '#a79bb0');
  inked(g, poly([[-1, -135], [5, -136], [6, -129], [0, -128]]), '#7d5c4c', '#3a2630', 1); for (const [a, b] of [[-2, -132], [2, -137], [7, -132], [3, -127]]) ln(g, [[a - 1, b], [a + 1, b + 1]], .9, '#cdb98f');
  inked(g, poly([[-30, -113], [-13, -120], [0, -117], [14, -120.6], [29, -115], [31, -112], [14, -112.6], [0, -110.6], [-14, -111.4], [-24, -108.6]]), mixC(HAT, HTD, .15), HTD, 1.8); ln(g, [[-28, -112.6], [-13, -117.4], [0, -114.6], [14, -118], [28, -114]], .8, '#9d92a8');
  ln(g, [[-10.6, -121], [1, -118.4], [12.4, -122]], 4.2, '#1f1620'); ln(g, [[-10.6, -121], [1, -118.4], [12.4, -122]], 2.6, LEA); inked(g, poly([[5, -124], [9, -124.6], [9.4, -118.6], [5.4, -118]]), BRS, '#4d3a30', 1);
  inked(g, poly([[-9, -121], [-17, -132], [-28, -140], [-22, -128], [-12, -118]]), '#6f6a60', '#2f2c3a', 1.1); ln(g, [[-10, -120], [-26, -138]], .8, '#c9bfa4');
  if (!back) { g.translate(0, bob); brush(); }
  g.restore();
}

// ---- 住人たち ----
function drawNpc(g, kind, t) {
  const b = Math.sin(t * 2) * 1.5, sh = blinkAt(t);
  g.lineJoin = 'miter'; g.miterLimit = 3;
  if (kind === 'ranta') { // 灯りの番: 鉄枠の灯籠
    g.translate(0, -20 + Math.sin(t * 1.6) * 4); const f = Math.sin(t * 9) * 1.6; glow(g, 0, -36, 80, 'rgba(255,170,70,.42)');
    for (const s of [-1, 1]) for (const [k, y] of [[1, 0], [.7, 13]]) { g.save(); g.translate(s * 17, -48 + y); g.rotate(s * (Math.sin(t * 5) * .14 - .3 + y * .05)); g.scale(s * k, k); inked(g, poly([[0, 1], [13, -9], [27, -12], [46, -24], [38, -8], [40, -2], [27, 0], [22, 6], [10, 6]]), '#8b8a5e', '#3a3a34', 1.4); ln(g, [[1, 1], [20, -5], [43, -21]], 1.1, '#d0c794'); for (const x of [13, 21, 29]) ln(g, [[x, -4 - (x - 13) * .3], [x + 6, -10 - (x - 13) * .4]], .8, '#3a3a34'); g.restore(); }
    vanish(g, 24, -50, 74, -62, .85); vanish(g, -24, -50, -74, -62, .85); flakes(g, t, 9, [-14, -70, 28, 30], [10, -48], ['#ffcf73', '#e9a24a', '#fff2c4'], 1.5);
    rope(g, [[-6, -82], [-8, -92], [0, -98], [8, -92], [6, -82]], 2.4, '#8d8f94', '#34364a');
    inked(g, poly([[-19, -14], [-24, -62], [24, -62], [19, -14]]), '#4a3630', '#1e1520', 1.8); inked(g, poly([[-14, -17], [-18, -59], [18, -59], [14, -17]]), '#e9a24a', '#8c3f28', 1.2);
    g.fillStyle = '#ffcf73'; g.beginPath(); poly([[-7, -18], [-9, -31], [-3 + f * .5, -40], [f, -55], [5, -41], [9, -30], [7, -18]])(g); g.fill(); g.fillStyle = '#fff2c4'; g.beginPath(); poly([[-3.4, -18], [-4, -28], [f * .5, -39], [4, -28], [3.4, -18]])(g); g.fill();
    for (const x of [-1, 0, 1]) rope(g, [[x * 17, -14], [x * 21.5, -62]], x ? 2.6 : 1.8, '#77787d', '#2b2c3c'); rope(g, [[-20, -38], [20, -38]], 1.6, '#77787d', '#2b2c3c');
    inked(g, poly([[-31, -60], [-13, -78], [-5, -84], [5, -84], [13, -78], [31, -60], [24, -58], [-24, -58]]), '#5f6b58', '#262c33', 1.8); for (const x of [-10, 0, 10]) ln(g, [[x * .4, -82], [x * 1.9, -60]], 1, '#262c33'); ln(g, [[-28, -61], [-12, -77]], .9, '#b5b894');
    inked(g, poly([[-23, -15], [23, -15], [17, -5], [6, -2], [0, 5], [-6, -2], [-17, -5]]), '#5f6b58', '#262c33', 1.7); for (const x of [-10, 10]) { ln(g, [[x, -3], [x + wv2(t, x), 8]], 1.1, '#2b2c3c'); inked(g, poly([[x - 2.4 + wv2(t, x), 8], [x + 2.4 + wv2(t, x), 8], [x + 1.6 + wv2(t, x), 18], [x - 1.6 + wv2(t, x), 18]]), '#c9b892', '#6a5148', .9); }
  } else if (kind === 'polka') { // 笠の茶売り
    inked(g, poly([[-34, -92], [-14, -97], [-11, -40], [-32, -36]]), '#7d5a40', '#33222b', 1.7); for (const y of [-80, -66, -52]) ln(g, [[-33, y + 2], [-12, y - 2]], 1.4, '#33222b'); for (const x of [-27, -20]) ln(g, [[x, -93], [x + 1.4, -38]], .8, '#b58d62'); // 背負い棚
    for (const x of [-7, 8]) inked(g, poly([[x - 5, -8], [x + 4, -8], [x + 10, -1], [x + 9, 1], [x - 6, 1]]), '#5d4438', '#241820', 1.5);
    inked(g, poly([[-13, -92], [12, -92], [18, -58], [22, -9], [14, -4], [9, -10], [3, -3], [-4, -10], [-10, -3], [-19, -8], [-17, -56]]), '#7a4a42', '#2f1a28', 1.9); for (const [a, b] of [[-8, -13], [9, 14], [0, 0]]) ln(g, [[a, -58], [b, -9]], 1.2, 'rgba(25,10,22,.6)');
    inked(g, poly([[-12, -90], [2, -72], [12, -91], [15, -84], [4, -60], [-1, -60], [-15, -82]]), '#a5946f', '#4a3a3c', 1.4); inked(g, poly([[-16, -62], [17, -62], [18, -54], [-17, -54]]), '#4c5247', '#20222c', 1.4); inked(g, poly([[-4, -54], [7, -54], [9, -28], [2, -23], [-5, -29]]), '#8f8263', '#40353a', 1.2); ln(g, [[1, -48], [2, -30]], 1, '#40353a');
    g.save(); g.translate(0, b); inked(g, poly([[-11, -106], [12, -107], [14, -98], [17, -94], [13, -91], [10, -82], [-4, -81], [-11, -91]]), '#c99f7c', '#6d443f', 1.4); eye(g, 0, -98, 3, 2.6, '#6d5a3a', sh); eye(g, 9.6, -98, 2.3, 2.6, '#6d5a3a', sh); ln(g, [[-5, -101.6], [4, -99.6]], 2.4, '#b8b0a2'); ln(g, [[7, -99.6], [13, -101.6]], 2.2, '#b8b0a2'); for (const y of [-94.6, -92.6]) ln(g, [[-6, y], [-1, y + 1.6]], .8, '#6d443f');
    inked(g, poly([[-9, -91], [3, -92], [8, -90], [14, -92], [12, -78], [7, -66], [4, -55], [0, -67], [-6, -77]]), '#aaa396', '#4f4a55', 1.3); for (const x of [-4, 1, 5, 9]) ln(g, [[x, -89], [x * .6 + 1.4, -76], [3, -62]], .8, '#4f4a55');
    g.fillStyle = 'rgba(24,14,34,.5)'; g.beginPath(); poly([[-12, -108], [15, -108], [15, -97], [-12, -101]])(g); g.fill();
    inked(g, poly([[-45, -98], [-24, -115], [-6, -131], [2, -137], [9, -129], [27, -113], [47, -96], [28, -102], [2, -104], [-26, -103]]), '#a47a4c', '#472c30', 1.9); for (let i = -5; i < 6; i++) ln(g, [[1 + i * .8, -133], [1 + i * 8.2, -101 + Math.abs(i) * .5]], .9, i % 2 ? '#472c30' : '#d3ae78'); for (const p of [[[-24, -112], [-15, -116], [-12, -109], [-21, -106]], [[14, -120], [21, -114], [17, -110], [10, -113]], [[29, -107], [36, -103], [28, -103.6]]]) inked(g, poly(p), '#c9bb98', '#6a5148', .8); g.restore();
    rope(g, [[12, -88], [22, -74], [31, -68]], 6, '#7a4a42', '#2f1a28'); inked(g, poly([[28, -72], [34, -72], [35, -66], [29, -65]]), '#c99f7c', '#6d443f', 1.2); inked(g, poly([[27, -83], [43, -83], [40, -70], [30, -70]]), '#5c6b6c', '#23293a', 1.5); ln(g, [[28, -82], [42, -82]], 2, '#6a3f2a'); for (const k of [0, 1]) ln(g, [[32 + k * 6, -87], [34 + k * 6 + wv2(t, k) * 1.6, -96], [31 + k * 6 - wv2(t, k) * 1.6, -106]], 1.4, 'rgba(235,228,215,.5)');
  } else if (kind === 'katarina') { // かたつむりの詩人
    inked(g, facet([[-56, 1], [-42, -6], [-20, -13], [8, -13], [13, -36], [17, -52], [30, -57], [40, -48], [41, -32], [36, -10], [30, 1], [0, 3]]), '#cdb3bd', '#6f5a8c', 2); for (let i = 0; i < 9; i++) dot(g, -44 + i * 9, -3 + (i % 2), 3, 1.4, 0, '#fff0e6', .6); for (let i = 0; i < 5; i++) ln(g, [[17 + i, -14 - i * 7], [26, -11 - i * 7.5], [35, -14 - i * 7]], .9, 'rgba(170,90,150,.4)');
    inked(g, chip(-14, -42, 37, 36), '#8b84a0', '#3a3552', 1.9); for (let i = 0; i < 9; i++) { const a = i * TAU / 9 + .2; ln(g, [[-14 + Math.cos(a) * 12, -42 + Math.sin(a) * 12], [-14 + Math.cos(a + .16) * 24, -42 + Math.sin(a + .16) * 24], [-14 + Math.cos(a + .1) * 34, -42 + Math.sin(a + .1) * 33]], .9, 'rgba(50,42,72,.5)'); } flakes(g, t, 8, [-48, -70, 26, 50], [-24, -26], ['#b9b2c8', '#e3dccf'], 2); const p = []; for (let i = 0; i < 17; i++) { const a = i * .68 - .4, d = 28 * Math.pow(.885, i); p.push([-14 + Math.cos(a) * d, -42 + Math.sin(a) * d]); } ln(g, p, 3, '#3a3552'); trim(g, p, 1.8); for (const [x, y, r] of [[-36, -56, 3.6], [-26, -70, 2.8], [4, -66, 3], [-40, -34, 2.6], [10, -28, 2.6]]) twinkle(g, x, y, r, '#fff3bd');
    inked(g, facet([[9, -24], [24, -31], [42, -25], [41, -17], [25, -20], [11, -14]]), '#4f8fae', '#28456f', 1.6); for (let i = 0; i < 5; i++) dot(g, 14 + i * 6, -20 - Math.sin(i / 4 * 3.1) * 4, 2.6, 2.8, 0, '#fff6e6'); gem(g, 27, -21, 3, '#ff8fae'); // レースのえり
    for (const x of [20, 34]) { rope(g, [[x, -52], [x + 1, -64], [x + 3 + b, -73]], 4, '#cdb3bd', '#6f5a8c'); { const X = x + 3 + b; inked(g, chip(X, -77, 4.6, 5), '#33284f', '#140f26', 1.4); ln(g, [[X - 2.6, -75.6], [X, -74.6], [X + 2.8, -75.8]], 1, '#a99ad0'); inked(g, facet([[X - 5.4, -77], [X - 4, -82.6], [X + 1, -84], [X + 5.4, -80], [X + 5.2, -77.4], [X, -78.6]]), '#e3b3b8', '#94648f', 1.2); } }
    ln(g, [[28, -39], [33, -39.6], [38, -38.6]], 1.2, '#7c4263');
    inked(g, facet([[12, -57], [20, -64], [30, -65], [41, -59], [33, -54], [20, -53]]), '#4a4a78', '#211d47', 1.6); inked(g, facet([[18, -60], [22, -70], [30, -71], [35, -62], [27, -59]]), '#4a4a78', '#211d47', 1.6); trim(g, [[19, -61], [27, -59.6], [35, -62.4]], 2); posy(g, 19, -63, 5, '#fff3df', '#f2c353');
    inked(g, facet([[36, -19], [57, -26], [61, -13], [41, -6]]), '#fffaf0', '#cbb2b4', 1.4); for (let i = 0; i < 3; i++) ln(g, [[42 + i, -18 + i * 3.4], [55 + i, -22 + i * 3.4]], .9, '#8d7387'); g.save(); g.translate(50, -20); g.rotate(-.5 + Math.sin(t * 5) * .08); inked(g, facet([[0, 0], [3, -11], [11, -24], [14, -15], [6, -3]]), '#a6e8e3', '#4a86a8', 1.2); ln(g, [[0, 1], [12, -21]], .9, '#fff'); g.restore();
  } else { // 時計なおしの老狐
    const w = b * 1.6; inked(g, poly([[-8, -34], [-24, -30], [-42, -36], [-56, -54 + w], [-68, -58 + w], [-60, -44 + w], [-62, -34 + w], [-48, -20], [-30, -12], [-10, -18]]), '#a8673f', '#45252e', 1.8); inked(g, poly([[-56, -54 + w], [-68, -58 + w], [-60, -44 + w], [-62, -34 + w], [-52, -36 + w], [-54, -44 + w]]), '#c4b597', '#6a5148', 1.2); for (const i of [0, 1, 2]) ln(g, [[-46 + i * 9, -31 + i], [-38 + i * 9, -21 + i]], 1, '#45252e');
    for (const x of [-6, 8]) { rope(g, [[x, -34], [x - 2, -18], [x, -5]], 6, '#5c5560', '#25212f'); inked(g, poly([[x - 5, -7], [x + 4, -7], [x + 11, -1], [x + 10, 1], [x - 5, 1]]), '#6d4f3c', '#291b24', 1.5); }
    inked(g, poly([[-12, -92], [11, -92], [15, -62], [17, -24], [11, -17], [7, -27], [1, -21], [-4, -28], [-11, -14], [-19, -18], [-15, -60]]), '#4f6266', '#1e2635', 1.9); inked(g, poly([[-2, -91], [7, -91], [8, -54], [-1, -54]]), '#94866a', '#453a40', 1.3); for (const y of [-84, -75, -66]) inked(g, poly([[1.4, y], [4.6, y], [4.6, y + 3.4], [1.4, y + 3.4]]), '#b8975a', '#4d3a30', .8);
    inked(g, poly([[-14, -60], [15, -60], [16, -53], [-15, -53]]), '#6d4f3c', '#291b24', 1.4); for (const [x, l, c] of [[-10, 15, '#8d8f94'], [-5, 11, '#b8975a'], [10, 17, '#8d8f94']]) { ln(g, [[x, -56], [x, -56 + l]], 3.6, '#1f1620'); ln(g, [[x, -56], [x, -56 + l]], 2, c); } inked(g, poly([[-13, -94], [0, -90], [12, -94], [15, -87], [3, -80], [-14, -87]]), '#7a4a42', '#2f1a28', 1.4);
    g.save(); g.translate(0, b);
    for (const [x, d] of [[-11, -4], [3, 1]]) { inked(g, poly([[x, -112], [x + d, -136], [x + 9 + d * .4, -118], [x + 9, -109]]), '#a8673f', '#45252e', 1.5); inked(g, poly([[x + 2.4, -114], [x + 1 + d, -128], [x + 6.6, -115]]), '#3b2730', '#1f1620', .8); }
    inked(g, poly([[-13, -108], [-7, -117], [7, -117], [14, -109], [30, -98], [30, -94], [16, -90], [4, -87], [-8, -91], [-17, -97], [-13, -100]]), '#b57546', '#55302f', 1.6); inked(g, poly([[-17, -97], [-8, -101], [3, -98], [14, -101], [29, -96], [16, -90], [4, -87], [-8, -91]]), '#c4b597', '#6a5148', 1.1); inked(g, poly([[26, -101], [32, -99], [30, -94.6], [27, -96]]), '#2b1d28', '#120c1a', 1); ln(g, [[28, -94.6], [18, -92.6], [10, -94]], 1.1, '#3a2028'); for (const i of [0, 1]) ln(g, [[17, -95 + i * 1.6], [7, -92 + i * 4]], .7, '#4f3a3c');
    eye(g, -1, -106, 3.2, 2.8, '#a8782f', sh); eye(g, 11, -105, 2.8, 2.8, '#a8782f', sh); ln(g, [[-6, -110], [3, -107.6]], 1.8, '#45252e'); ln(g, [[8, -108], [15, -108]], 1.7, '#45252e'); g.strokeStyle = '#1f1620'; g.lineWidth = 3; g.beginPath(); g.arc(11, -105, 5.6, 0, TAU); g.stroke(); g.strokeStyle = '#a98a4e'; g.lineWidth = 1.5; g.stroke(); ln(g, [[8, -100], [2, -88], [4, -74]], .8, '#a98a4e'); g.restore();
    rope(g, [[27, -1], [31, -108]], 3, '#7d5a40', '#33222b'); rope(g, [[10, -88], [22, -78], [29, -70]], 6, '#4f6266', '#1e2635'); inked(g, poly([[25, -74], [32, -74], [34, -68], [28, -65], [24, -69]]), '#a8673f', '#45252e', 1.3); g.save(); g.translate(31, -114); g.rotate(t * .4); inked(g, cogPath(13, 8), '#8f8468', '#38313a', 1.6); inked(g, poly([[-4, -4], [4, -4], [4, 4], [-4, 4]]), '#4a3630', '#1e1520', 1.1); g.restore();
  }
}
const wv2 = (t, k) => Math.sin(t * 3.4 + k);
const cogPath = (rad, n) => box(q => { for (let i = 0; i < n * 4; i++) { const a = (i + .5) * TAU / (n * 4), d = i % 4 < 2 ? rad : rad * .78; q.lineTo(Math.cos(a) * d, Math.sin(a) * d); } q.closePath(); }, [[-rad, -rad], [rad, rad]]);

// ---- 「しみ」: 色を忘れさせる、にじんだインクたち ----
function drawFoe(g, e, t) {
  const f = e.flash > 0, C = (a, b) => f ? ['#ffffff', '#ffc9bd'] : [a, b], q = e.sq || 0, tell = e.st === 'tell';
  g.save(); g.lineJoin = 'miter'; g.miterLimit = 3; g.translate(0, -(e.z || 0)); g.scale(1 + q, 1 - q);
  if (e.kind === 'blot') { // しみぼう: 夜空をとじこめたインクのしずく
    const w = Math.sin(t * 5 + e.id) * 2;
    inked(g, poly([[-40, 1], [-27, -5], [-18, -2], [-8, -7], [10, -4], [24, -7], [41, 0], [22, 3], [9, 1], [-6, 5], [-22, 2]]), ...C('#4b4660', '#1b1730'), 1.5);
    for (const s of [-1, 1]) { const r = tell ? 16 : 0, X = 3 + s * 15; ln(g, [[X, -34], [X + s * 13, -44 - r + w], [X + s * 19, -24 - r * 2 + w]], 5, '#16122a'); for (const i of [-1, 0, 1]) ln(g, [[X + s * 19, -24 - r * 2 + w], [X + s * (22 + i * 3), -11 - r * 2 + w]], 1.8, '#16122a'); }
    inked(g, poly([[-24, -1], [-17, -20], [-20, -34], [-11, -47], [-13, -62 + w], [-4, -72], [-6, -92 + w * 2], [6, -76], [8, -64 + w], [15, -50], [14, -38], [22, -26], [21, -12], [28, 0], [14, -4], [6, 2], [-4, -4], [-13, 1]]), ...C('#5d5578', '#1b1730'), 2);
    if (!f) { for (const p of [[[-4, -84 + w * 2], [-3, -66], [-8, -50], [-7, -36]], [[6, -70], [8, -52], [4, -44]], [[-15, -26], [-12, -12], [-17, -3]], [[13, -28], [15, -14], [20, -3]]]) ln(g, p, 1.2, '#16122a'); ln(g, [[-10, -48], [-12, -61 + w], [-4, -71]], 1, '#a59bb5'); }
    if (!f) { vanish(g, 0, -26, 0, 6, .7); vanish(g, 0, -66, 0, -98, .6); flakes(g, t + e.id, 9, [-14, -88, 24, 60], [-16, -34], ['#5d5578', '#8f86a5', '#2b2542'], 2.3); }
    ember(g, -3, -42, 5, tell ? 4.4 : 2.6, '#d08a3a', .35); ember(g, 9, -42, 4.4, tell ? 4.4 : 2.6, '#d08a3a', -.35);
    if (tell) { g.fillStyle = '#0a0614'; g.beginPath(); poly([[-1, -33], [4, -35], [9, -32], [11, -20], [5, -8], [0, -18]])(g); g.fill(); for (const x of [1.6, 5, 8]) ln(g, [[x, -33], [x + .6, -24], [x, -15]], .9, '#6d6385'); }
  } else if (e.kind === 'moth') { // 折り紙の蛾: 千代紙のはね
    const w = Math.abs(Math.sin(t * 13 + e.id)); g.translate(0, -50);
    for (const s of [-1, 1]) {
      g.save(); g.scale(s * (.55 + w * .55), 1); inked(g, poly([[2, 4], [33, 13], [28, 26], [17, 38], [9, 24]]), ...C('#e0788e', '#7e3568'), 1.7); inked(g, poly([[2, 4], [17, 38], [9, 24]]), ...C('#b5557f', '#5d2a5c'), 1);
      inked(g, poly([[2, 1], [20, -23], [45, -33], [52, 1], [26, 11]]), ...C('#fbeed3', '#b78fa3'), 1.9);
      if (!f) { for (const p of [[[2, 1], [45, -33], [30, -4]], [[2, 1], [52, 1], [26, 11]]]) { g.fillStyle = 'rgba(190,120,150,.28)'; g.beginPath(); poly(p)(g); g.fill(); } ln(g, [[2, 1], [24, -14], [45, -33]], 1, '#a3768a'); ln(g, [[2, 1], [28, 1], [52, 1]], 1, '#a3768a'); for (const [x, y, r, c] of [[20, -12, 3.6, '#ef8a8f'], [43, -20, 3.2, '#5aa5b5'], [15, 4, 2.8, '#f2c353']]) posy(g, x, y, r, c, '#fff6d8'); dot(g, 36, -7, 8.4, 8.4, 0, INK); dot(g, 36, -7, 7.2, 7.2, 0, '#5a46a0'); dot(g, 36, -7, 5, 5, 0, '#f2c353'); dot(g, 36, -7, 3, 3, 0, '#2a1f55'); dot(g, 34.6, -8.6, 1.3, 1.3, 0, '#fff'); trim(g, [[45, -32], [49, -15], [51.6, 0]], 1.4); for (const x of [19, 24, 28]) dot(g, x, 21, 2, 2, 0, '#ffe3b0'); }
      g.restore();
    }
    inked(g, facet([[-6, 2], [6, 2], [5, 16], [0, 30], [-5, 16]]), ...C('#6d58a6', '#2c2358'), 1.6); for (const y of [9, 15, 21]) ln(g, [[-5 + y * .1, y], [0, y + 2], [5 - y * .1, y]], 1.3, '#f2c353'); for (let i = 0; i < 9; i++) dot(g, Math.cos(i * .7) * 7, -1 + Math.sin(i * .7) * 4, 3.4, 2.8, i, f ? '#fff' : tone(RAMP.cream, .1 + (i % 4) * .13));
    inked(g, chip(0, -9, 8.4, 7.6), ...C('#7a64b5', '#33286c'), 1.6); for (const s of [-1, 1]) { inked(g, chip(s * 5, -9, 3.6, 5, s * .35), '#9c3440', '#3a1230', 1.2); for (let i = 0; i < 6; i++) dot(g, s * 5 - 1.4 + (i % 2) * 2.2, -12 + (i >> 1) * 2.6, .6, .6, 0, '#e98a6a'); } for (const s of [-1, 1]) { ln(g, [[s * 2, -15], [s * 8, -27], [s * 17, -30]], 1.8, INK); for (let i = 1; i < 5; i++) ln(g, [[s * (3 + i * 3), -18 - i * 2.8], [s * (6 + i * 3.2), -15 - i * 2.4]], 1, INK); dot(g, s * 17, -30, 2, 2, 0, '#f2c353'); }
    if (!f) { vanish(g, 26, 0, 62, 0, .6); vanish(g, -26, 0, -62, 0, .6); flakes(g, t + e.id, 8, [-40, -20, 80, 40], [4, 34], ['#e6d9c0', '#c78f8f', '#b9b2c8'], 1.9); }
    if (tell) twinkle(g, 0, -9, 13 + Math.sin(t * 30) * 4, 'rgba(255,225,140,.6)');
  } else if (e.kind === 'nib') { // ペン先のはりねずみ
    const k = Math.sin(t * 12) * (e.st === 'go' ? 4 : 1), r = tell ? 5 : 0;
    for (let L = 0; L < 2; L++) for (let i = 0; i < 9; i++) { const a = -3.08 + i * .25 + L * .12, d = (L ? 45 : 54) + (i % 2) * 5 + r; g.save(); g.translate(-7, -17); g.rotate(a); inked(g, facet([[16, -3], [d - 18, -3.6], [d - 13, -6], [d - 7, -4.6], [d, 0], [d - 7, 4.6], [d - 13, 6], [d - 18, 3.6], [16, 3]]), ...C(L ? '#f2cb68' : '#c9d2dc', L ? '#93542f' : '#5d5f8c'), 1.4); if (!f) { ln(g, [[d - 11, 0], [d - 1, 0]], 1, INK); dot(g, d - 12, 0, 1.3, 1.3, 0, INK); dot(g, d - 2, 0, 2.4, 1.6, 0, '#4a3aa0'); } g.restore(); }
    for (const x of [-17, 13]) inked(g, facet([[x - 6 + k, -5], [x + 4 + k, -6], [x + 10 + k, 0], [x + k, 2.6], [x - 6 + k, 1]]), ...C('#7a4a63', '#3a2045'), 1.6);
    inked(g, facet([[-31, -4], [-30, -24], [-15, -36], [6, -34], [22, -26], [37, -12], [32, -2], [14, 1], [-14, 1]]), ...C('#94607f', '#472650'), 2); if (!f) { for (let i = 0; i < 22; i++) { const x = -26 + (i * 13) % 42, y = -8 - (i * 7) % 20; ln(g, [[x, y], [x - 3, y - 4], [x - 7, y - 5]], 1, i % 3 ? 'rgba(60,25,65,.45)' : 'rgba(240,195,205,.65)'); } }
    inked(g, facet([[9, -26], [22, -25], [33, -15], [40, -10], [33, -3], [18, -1], [8, -8]]), ...C('#ffe4c6', '#d18d83'), 1.5); inked(g, chip(9, -28, 5.4, 6, .3), ...C('#c98a93', '#7a4468'), 1.5); ember(g, 21, -17, 4.4, 3.4, '#e0562f', .28); inked(g, chip(39.6, -10.6, 3.6, 3.1), '#4a2b4f', '#23143a', 1.2); dot(g, 38.6, -12, 1.2, .9, 0, '#fff'); ln(g, [[37, -6.4], [29, -4.6], [20, -7]], 1.5, '#3a1f3a'); for (const x of [24, 28, 32]) { g.fillStyle = '#f3e6cc'; g.beginPath(); g.moveTo(x - 1.3, -5.6); g.lineTo(x + 1.3, -5.4); g.lineTo(x + .2, -1.6); g.fill(); }
  } else drawBoss(g, e, t, C, f);
  g.restore();
}
function drawBoss(g, e, t, C, f) {
  const b = Math.sin(t * 3) * 3, mad = e.st === 'tell';
  if (e.kind === 'crab') { g.scale(.95, 1.1); // ぽっと蟹
    for (const s of [-1, 1]) for (let i = 0; i < 3; i++) { const k = Math.sin(t * 8 + i * 2) * 4, X = s * (64 + i * 13); rope(g, [[s * 30, -22], [X, -46 + k], [s * (76 + i * 15), 3]], 10, C('#f07a55')[0], '#972f49', .82);  }
    g.save(); g.translate(-8, b);
    rope(g, [[60, -114], [102, -130], [116, -100], [96, -66], [58, -52]], 14, C('#a9dde0')[0], '#3f719b'); inked(g, facet([[-62, -54], [-90, -72], [-104, -100], [-110, -126], [-128, -146], [-106, -152], [-92, -134], [-84, -108], [-66, -96]]), ...C('#a9dde0', '#3f719b'), 2.6); trim(g, [[-127, -146], [-116, -147], [-106, -151]], 3);
    inked(g, facet([[-64, -20], [-88, -70], [-68, -132], [0, -154], [68, -132], [88, -70], [64, -20], [0, -12]]), ...C('#cdeee8', '#4b7fa8'), 3);
    if (!f) {
      for (let i = 0; i < 13; i++) { const u = i / 12, x = -72 + u * 144, y = -110 - Math.sin(u * 3.14) * 15; if (i % 2) posy(g, x, y, 6.6, '#ef7f8e'); else gem(g, x, y, 4.2, '#f6cd62'); } trim(g, [[-76, -98], [-40, -110], [0, -114], [40, -110], [76, -98]], 2.4); trim(g, [[-68, -124], [-36, -135], [0, -139], [36, -135], [68, -124]], 2.4);
      for (const s of [-1, 1]) { ln(g, [[s * 24, -72], [s * 44, -90], [s * 66, -84], [s * 58, -66], [s * 48, -74]], 2.6, '#4b8f8a'); for (const [x, y] of [[32, -80], [50, -91], [66, -78]]) dot(g, s * x, y, 6, 3, s * .7, '#5fae8a'); posy(g, s * 48, -76, 8, '#f3a0a6'); } ln(g, [[12, -148], [20, -132], [12, -120], [24, -104], [18, -92]], 1.8, '#3b4f78'); ln(g, [[20, -132], [32, -126]], 1.3, '#3b4f78'); dot(g, -48, -106, 9, 22, .45, '#fff', .5); dot(g, -58, -78, 4, 9, .3, '#fff', .45); for (let i = 0; i < 12; i++) dot(g, -54 + i * 3.4, -26 - (i % 3) * 4, 5, 2.6, i, tone(RAMP.leaf, (i % 5) / 6));
    }
    inked(g, facet([[-58, -130], [-38, -158], [0, -170], [38, -158], [58, -130], [30, -140], [0, -143], [-30, -140]]), ...C('#f28a98', '#8f3c70'), 2.6); trim(g, [[-54, -133], [-30, -143], [0, -146.6], [30, -143], [54, -133]], 3); for (const x of [-28, 0, 28]) if (!f) twinkle(g, x, -155 + Math.abs(x) * .16, 4.4, '#fff0c2'); gem(g, 0, -178, 10, '#f6cd62'); for (const k of [0, 1, 2]) ln(g, [[-122 + k * 7, -156], [-126 + k * 7 + Math.sin(t * 3 + k) * 5, -172], [-120 + k * 7 - Math.sin(t * 3 + k) * 5, -188]], 3, 'rgba(255,255,255,.5)'); g.restore();
    inked(g, facet([[-42, -8], [-50, -36], [-24, -55], [30, -55], [56, -34], [48, -6], [24, 1], [0, 3], [-22, 1]]), ...C('#f7825a', '#a53049'), 2.8); if (!f) { for (const [x, y, r] of [[-34, -34, 4], [-26, -44, 2.6], [42, -36, 4], [34, -46, 2.6], [-36, -20, 2.4], [45, -20, 2.6]]) dot(g, x, y, r, r * .8, 0, '#ffd09a', .85); for (const i of [0, 1, 2]) ln(g, [[-26 + i * 3, -7 + i * 3], [4, -3 + i * 3], [34 - i * 3, -7 + i * 3]], 1.2, '#a53049'); }
    for (const x of [-10, 22]) { rope(g, [[x, -48], [x + 2, -66 + b]], 6, C('#f7825a')[0], '#a53049'); inked(g, chip(x + 2, -72 + b, 9, 9.6), ...C('#7d2f45', '#2c1230'), 2); ember(g, x + 2, -72 + b, 6.6, mad ? 6.6 : 4, '#f0b23f', x < 0 ? .3 : -.3); }
    if (!f) flakes(g, t, 14, [-60, -168, 120, 60], [-30, -50], ['#b9c4c0', '#c78f8f', '#e6d9c0'], 3.2);
    { const o = mad ? 5 : 1; inked(g, facet([[-12, -26], [6, -32], [24, -26], [20, -8], [6, -4], [-8, -8]]), '#4b1a35', '#1d0d24', 1.8); for (const s of [-1, 1]) for (let i = 0; i < 4; i++) inked(g, facet([[6 + s * (15 - i), -25 + i * 5], [6 + s * (4 + o), -23 + i * 5], [6 + s * (2 + o), -20 + i * 5], [6 + s * (13 - i), -20 + i * 5]]), ...C('#e0a070', '#7d2f45'), 1.1); }
    for (const s of [-1, 1]) { g.save(); g.translate(s * 72, -42 - (mad ? 32 : b * 2)); g.scale(s * 1.08, 1.08); rope(g, [[-30, 14], [-18, 16], [-8, 6]], 9, C('#f07a55')[0], '#972f49'); inked(g, facet([[-16, 10], [-14, -18], [4, -38], [26, -42], [40, -28], [22, -22], [16, -14], [24, -8], [42, -10], [36, 10], [18, 22], [-4, 20]]), ...C('#f7825a', '#a53049'), 2.8); if (!f) { for (const [x, y] of [[24, -23], [18, -17], [24, -10], [31, -11]]) dot(g, x, y, 2.4, 2.2, 0, '#fff3da'); for (const [x, y, r] of [[-4, -10, 4], [4, -24, 3.2], [4, 4, 3], [16, 10, 2.4]]) dot(g, x, y, r, r * .8, 0, '#ffd09a', .85); } trim(g, [[-14, 12], [-4, 14], [4, 21]], 3.4); g.restore(); }
  } else if (e.kind === 'jelly') { // 夜宵くらげ
    g.translate(0, -46 + b * 2); g.scale(.82, 1.14); glow(g, 0, -80, 150, 'rgba(120,200,255,.35)');
    for (let i = 0; i < 11; i++) { const x = -64 + i * 12.8, s = Math.sin(t * 3 + i * .8) * 12, l = 24 + (i * 7) % 18; rope(g, [[x, -46], [x + s, -14], [x - s, 10], [x + s * .7, l]], i % 2 ? 3 : 4.6, C(i % 2 ? '#a6f1ee' : '#ffb0d6')[0], i % 2 ? '#4a86c0' : '#a04a9a', .75);  }
    for (const s of [-1, 0, 1]) { const q = Math.sin(t * 2.4 + s) * 7; inked(g, facet([[s * 26 - 12, -50], [s * 26 - 17 + q, -30], [s * 26 - 8 - q, -10], [s * 26 - 12 + q, 14], [s * 26 + 2 + q, 22], [s * 26 + 10 - q, 0], [s * 26 + 14 + q, -24], [s * 26 + 12, -50]]), ...C('#f3b8e6', '#6f4aa8'), 1.8); for (let i = 0; i < 4; i++) ln(g, [[s * 26 - 9 + q * .3, -42 + i * 13], [s * 26, -38 + i * 13], [s * 26 + 9 + q * .3, -42 + i * 13]], 1.2, 'rgba(255,240,255,.7)'); }
    inked(g, facet([[-88, -48], [-92, -98], [-56, -154], [0, -172], [56, -154], [92, -98], [88, -48], [66, -60], [44, -43], [22, -58], [0, -42], [-22, -58], [-44, -43], [-66, -60]]), ...C('#7788ea', '#33308a'), 3);
    if (!f) { g.save(); g.beginPath(); chip(0, -104, 78, 58)(g); g.clip(); for (const [x, y, a, c] of [[-30, -120, 40, '#b47ae0'], [38, -96, 38, '#4fc0e0'], [0, -146, 34, '#f08ac0'], [-52, -86, 26, '#5fd0d8']]) for (let i = 3; i--;) dot(g, x, y, a * (.45 + i * .27), a * (.28 + i * .17), .4, c, .13); g.restore(); for (let i = -3; i < 4; i++) ln(g, [[i * 7, -168 + i * i], [i * 21, -118], [i * 25, -58]], 1.3, 'rgba(225,235,255,.34)'); for (const [x, y, s] of [[26, -136, 8], [-58, -90, 7], [62, -98, 9], [2, -154, 6], [-34, -146, 4.6], [46, -122, 3.6], [-70, -68, 4], [74, -70, 4]]) twinkle(g, x, y, s * (1.1 + Math.sin(t * 3 + x) * .25), '#fff0a8'); ln(g, [[62, -98], [46, -122], [26, -136], [2, -154]], 1, 'rgba(255,240,170,.6)'); dot(g, -44, -132, 25, 10, -.8, '#f2fbff', .7); dot(g, -66, -106, 6, 4, -1, '#fff', .7); }
    trim(g, [[-86, -52], [-66, -64], [-44, -47], [-22, -62], [0, -46], [22, -62], [44, -47], [66, -64], [86, -52]], 3.4); for (let i = -3; i < 4; i++) gem(g, i * 22, i % 2 ? -43 : -58, 3.4, i % 2 ? '#ffb0d6' : '#a6f1ee');
    // 砕けた冠のなごり
    for (const [x, l, a] of [[-26, 16, -.4], [-11, 26, -.14], [5, 34, .06], [20, 20, .32]]) { g.save(); g.translate(x, -166 + Math.abs(x) * .22); g.rotate(a); inked(g, poly([[-3.4, 4], [3.4, 4], [1.4, -l * .6], [0, -l]]), ...C('#c9b27a', '#5d4a44'), 1.2); g.restore(); }
    if (!f) { vanish(g, 0, -44, 0, 40, .95); vanish(g, 0, -300, 0, -299, .16); flakes(g, t, 20, [-70, -30, 140, 50], [-14, 46], ['#d9c4d6', '#a9c4cf', '#8b84a0'], 2.6); flakes(g, t + 5, 9, [-40, -190, 80, 24], [18, -44], ['#e6d9b0', '#c9d4e0'], 2.4); }
    if (!f) { const r = 1 + Math.sin(t * 2.2) * .06 + (mad ? .22 : 0); for (const [k, a] of [[34, .16], [26, .2], [18, .3]]) dot(g, 0, -92, k * r, k * .9 * r, 0, mad ? '#ff7f8a' : '#9fe6f0', a); g.save(); g.translate(0, -92); for (let i = 0; i < 9; i++) { g.rotate(TAU / 9); ln(g, [[0, -9], [4, -20 * r], [-2, -33 * r]], 1.4, mad ? 'rgba(255,190,170,.75)' : 'rgba(210,250,255,.65)'); } g.restore(); ember(g, 0, -92, 19 * r, (mad ? 15 : 9) * r, mad ? '#ff8a5a' : '#8fe3ea', 0); }
  } else if (e.kind === 'owl') { g.scale(.86, 1.16); // ねじまき梟
    const w = mad ? 1.1 : .25 + Math.sin(t * 5) * .15;
    for (const s of [-1, 1]) { g.save(); g.translate(s * 52, -102); g.scale(s, 1); g.rotate(-w * .7); for (let L = 3; L--;) for (let i = 5; i--;) { g.save(); g.rotate(-.12 + i * .23 + L * .1); const d = 88 - (2 - L) * 21 - i * 4, c = [['#f7c262', '#a85c40'], ['#e0785a', '#8a3355'], ['#8f5a94', '#432a68']][L]; inked(g, facet([[4, -7], [d * .6, -10], [d, -2], [d * .92, 7], [d * .5, 9], [4, 7]]), ...C(...c), 1.8); if (!f) { ln(g, [[8, 0], [d * .92, 1]], 1.1, 'rgba(255,240,200,.7)'); for (const k of [.55, .7, .84]) ln(g, [[d * k, 0], [d * (k + .06), 6]], .9, 'rgba(70,25,60,.5)'); } g.restore(); } inked(g, chip(4, 0, 17, 16), ...C('#e9b34f', '#8f5534'), 2); gem(g, 4, 0, 6, '#4cb9b4'); g.restore(); }
    if (!f) { vanish(g, 70, -90, 150, -80, .9); vanish(g, -70, -90, -150, -80, .9); }
    for (const s of [-1, 1]) { for (const i of [-1, 0, 1]) rope(g, [[s * 22, -8], [s * 22 + i * 10, 4]], 5, '#f4c95c', '#93542f'); }
    inked(g, facet([[-52, -8], [-68, -70], [-60, -136], [-70, -184], [-40, -166], [0, -160], [40, -166], [70, -184], [60, -136], [68, -70], [52, -8], [0, 4]]), ...C('#c0725a', '#5a2a52'), 3);
    if (!f) { for (let y = 0; y < 7; y++) for (let x = -4; x <= 4; x++) { const X = x * 13 + (y % 2) * 6.5, Y = -96 + y * 13; if (Math.abs(X) > 57 || Math.hypot(X / 43, (Y + 52) / 47) < 1) continue; ln(g, [[X - 6, Y - 4], [X, Y + 3], [X + 6, Y - 4]], 1.5, y % 2 ? '#7d3b55' : '#e8a878'); } for (const s of [-1, 1]) { ln(g, [[s * 46, -164], [s * 58, -172], [s * 65, -180]], 3, '#f2c07a'); ln(g, [[s * 42, -158], [s * 53, -160], [s * 63, -170]], 2, '#7d3b55'); } }
    inked(g, chip(0, -52, 43, 47), ...C('#eab54e', '#824a36'), 2.6); inked(g, chip(0, -52, 36, 40), ...C('#fff3d9', '#d3a58c'), 1.8); for (let i = 0; i < 12; i++) { const a = i * TAU / 12, X = Math.cos(a), Y = Math.sin(a); if (i % 3) ln(g, [[X * 28, -52 + Y * 31], [X * 32, -52 + Y * 36]], 2.2, '#5a2a52'); else gem(g, X * 30, -52 + Y * 34, 3, '#d9534f'); gem(g, X * 39.6, -52 + Y * 43.6, 1.6, '#fff0b8'); } g.save(); g.translate(0, -36); g.rotate(t); inked(g, cogPath(12, 9), '#d99a58', '#7b4540', 1.3); g.restore(); ln(g, [[0, -52], [Math.cos(t * 2) * 25, -52 + Math.sin(t * 2) * 28]], 3, '#b93e4d'); ln(g, [[0, -52], [0, -74]], 4.4, INK); dot(g, 0, -76, 3.6, 4.6, 0, INK); gem(g, 0, -52, 4, '#f4c95c');
    for (const s of [-1, 1]) { for (let i = 0; i < 12; i++) { const a = i * TAU / 12; dot(g, s * 26 + Math.cos(a) * 28, -124 + Math.sin(a) * 26, 7, 3.4, a, f ? '#fff' : i % 2 ? '#ffe2b0' : '#e59a70'); } g.save(); g.translate(s * 26, -124); g.rotate(t * s * (mad ? 5 : 1)); inked(g, cogPath(27, 11), ...C('#f0c050', '#8a5034'), 2.2); g.restore(); dot(g, s * 26, -124, 18, 18, 0, '#1a1128'); ember(g, s * 26, -124, 14, mad ? 13 : 8, mad ? '#f0502f' : '#eaa63a', s * -.22); g.strokeStyle = 'rgba(110,55,40,.6)'; g.lineWidth = 1; g.beginPath(); g.arc(s * 26, -124, 19, 0, TAU); g.stroke(); inked(g, facet([[s * 58, -148], [s * 34, -146], [s * 9, -136], [s * 8, -142], [s * 28, -154], [s * 60, -160]]), ...C('#8a4a4a', '#371a3a'), 2); }
    inked(g, facet([[-9, -114], [0, -119], [9, -114], [5, -102], [0, -92], [-5, -102]]), '#f7c952', '#a35a35', 2); ln(g, [[-5, -106], [0, -104], [5, -106]], 1.2, '#a35a35'); trim(g, [[-36, -98], [0, -89], [36, -98]], 4, '#4c9aa0'); gem(g, 0, -87, 5, '#ef6f61');
    if (!f) { vanish(g, 0, -60, 0, 4, .4); for (const s of [-1, 1]) flakes(g, t + s, 11, [s * 100 - 26, -110, 52, 50], [s * 14, 74], ['#b9875f', '#8a5a62', '#d8c39a'], 4); }
    g.save(); g.translate(0, -166); g.scale(Math.cos(t * 1.2), 1); inked(g, box(q => { q.rect(-3.4, -16, 6.8, 24); }, [[-4, -16], [4, 8]]), '#f0c050', '#8a5034', 1.8); for (const s of [-1, 1]) { inked(g, chip(s * 14, -26, 13, 11), '#f0c050', '#8a5034', 2); dot(g, s * 14, -26, 6, 4.6, 0, INK); } gem(g, 0, -24, 4.4, '#d9534f'); g.restore();
  } else { // ワスレンボウ: まっしろな、さびしがりや
    for (const s of [-1, 1]) { const H = [[[s * 34, -176], [s * 62, -214], [s * 58, -252], [s * 84, -284 + b * .4]], [[s * 60, -216], [s * 92, -226], [s * 116, -252 + b * .4]], [[s * 59, -244], [s * 40, -266], [s * 42, -288 + b * .4]], [[s * 90, -226], [s * 112, -220], [s * 126, -228]]]; for (const i of [3, 2, 1, 0]) rope(g, H[i], [13, 9, 8, 6][i], C('#a89d9c')[0], '#4a4258', .82); if (!f) for (const [x, y, k] of [[62, -226, 0], [100, -238, 1], [48, -274, 2]]) { const q = Math.sin(t * 1.8 + k + s) * 3; ln(g, [[s * x, y], [s * x + q * .5, y + 16]], 1, '#5b4a6e'); inked(g, poly([[s * x - 7 + q, y + 15], [s * x + 7 + q, y + 16], [s * x + 5 + q, y + 34], [s * x - 1 + q, y + 30], [s * x - 7 + q, y + 35]]), '#e8d9bb', '#9a7d7c', 1.2); } }
    for (const s of [-1, 1]) { inked(g, poly([[s * 18, -26], [s * 58, -30], [s * 66, -6], [s * 74, 2], [s * 20, 3]]), ...C('#8f889a', '#38314a'), 2); for (const x of [30, 46, 62]) inked(g, poly([[s * x - 5, -3], [s * x + 5, -3], [s * (x + 6), 12]]), '#3a3342', '#15101f', 1.2); }
    inked(g, poly([[-66, -8], [-94, -58], [-92, -122], [-66, -172], [-34, -190], [0, -204], [34, -190], [66, -172], [92, -122], [94, -58], [66, -8], [0, -2]]), ...C('#8f889a', '#38314a'), 2.4);
    for (let L = 0; L < 7; L++) { const y = -28 - L * 25, half = [84, 92, 94, 90, 80, 62, 38][L], n = Math.round(half / 11); for (let i = -n; i <= n; i++) { const u = i / n, x = u * half, r = ((i * 7 + L * 5) % 5 + 5) % 5, l = 38 + r * 4, q = Math.sin(t * 1.6 + i + L) * 1.6; inked(g, poly([[x - 9, y - 18], [x + 9, y - 18], [x + 8 + u * 6, y + l * .3], [x + u * 13 + q, y + l * .62], [x - 7 + u * 6, y + l * .34]]), ...C(['#d2cbc4', '#bdb5b6', '#c9c0b6'][r % 3], '#6a6078'), 1.2); if (!f) ln(g, [[x, y - 13], [x + u * 9 + q, y + l * .46]], .8, '#7d7286'); } }
    if (!f) for (const [x, y, a] of [[-64, -70, .3], [58, -146, -.25], [66, -62, .5], [-54, -150, -.4], [8, -34, .1]]) { g.save(); g.translate(x, y); g.rotate(a); inked(g, poly([[-9, -14], [9, -15], [10, 11], [3, 14], [0, 10], [-9, 13]]), '#c9b892', '#6a5148', 1.2); for (const i of [-8, -3, 2]) ln(g, [[-6, i], [5, i - .4]], .9, '#5d4c50'); g.restore(); }
    if (!f) { vanish(g, 0, -120, 0, 8, .9); vanish(g, 54, -90, 104, -84, .55); vanish(g, -54, -90, -104, -84, .55); flakes(g, t, 26, [-92, -120, 184, 110], [-26, -46], ['#d2cbc4', '#bdb5b6', '#c9b892', '#9fb0ba'], 4.2); }
    // 骨の面
    inked(g, poly([[-40, -150], [-30, -178], [0, -188], [30, -178], [40, -150], [36, -112], [18, -84], [0, -66], [-18, -84], [-36, -112]]), '#1a1428', '#0a0614', 2); inked(g, poly([[-32, -150], [-24, -170], [0, -179], [24, -170], [32, -150], [26, -124], [13, -98], [0, -78], [-13, -98], [-26, -124]]), ...C('#d6cab4', '#6a5a62'), 2);
    if (!f) { ln(g, [[3, -179], [7, -164], [1, -154], [6, -142]], 1.5, '#3a2f3c'); ln(g, [[7, -164], [16, -158]], 1.1, '#3a2f3c'); for (const s of [-1, 1]) { ln(g, [[s * 24, -124], [s * 12, -116], [s * 8, -100]], 1.2, '#5d4c50'); for (const i of [0, 1]) ln(g, [[s * (15 + i * 5), -134], [s * (13 + i * 5), -122], [s * (11 + i * 4), -110]], 1.2, '#40566a'); } ln(g, [[-3, -118], [0, -126], [3, -118]], 1.6, '#3a2f3c'); }
    ember(g, -14, -142, 9, mad ? 8 : 4.4, mad ? '#e0684a' : '#a9c4cf', .3); ember(g, 14, -142, 9, mad ? 8 : 4.4, mad ? '#e0684a' : '#a9c4cf', -.3);
    if (mad) { g.fillStyle = '#0a0614'; g.beginPath(); poly([[-13, -108], [0, -104], [13, -108], [8, -92], [0, -80], [-8, -92]])(g); g.fill(); for (const x of [-7, -2.4, 2.4, 7]) ln(g, [[x, -106], [x * .8, -98]], 1.6, '#d6cab4'); } else ln(g, [[-10, -103], [0, -100], [10, -103]], 1.6, '#3a2f3c');
    for (const s of [-1, 1]) { const y = mad ? -118 : -40 + b; rope(g, [[s * 74, -132], [s * 106, mad ? -140 : -92], [s * 102, y]], 15, C('#a59da6')[0], '#4a4258'); for (const i of [-1, 0, 1]) { ln(g, [[s * 102, y], [s * 102 + i * 9, y + 17]], 7, '#15101f'); inked(g, poly([[s * 102 + i * 9 - 4, y + 13], [s * 102 + i * 9 + 4, y + 13], [s * 102 + i * 13 - s * 2, y + 37]]), '#3a3342', '#15101f', 1.2); } }
  }
}
