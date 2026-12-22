// 登場人物: 毎フレーム線と面で描く。原点は足もと、右向き
function inked(g, path, fill, shade, lw = 2.2) {
  g.beginPath(); path(g); g.fillStyle = fill; g.fill();
  if (shade) { g.save(); g.clip(); g.translate(-5, -5); g.beginPath(); g.rect(-400, -400, 800, 800); path(g); g.fillStyle = shade; g.fill('evenodd'); g.restore(); }
  g.beginPath(); path(g); g.strokeStyle = INK; g.lineWidth = lw; g.stroke();
}
const ln = (g, pts, lw, col) => { g.strokeStyle = col; g.lineWidth = lw; g.beginPath(); smooth(g, pts, false); g.stroke(); };
const shadow = (g, w) => { g.fillStyle = 'rgba(40,22,75,.3)'; g.beginPath(); g.ellipse(2, 1, w, w * .3, 0, 0, TAU); g.fill(); };
const blinkAt = t => (t % 3.4) < .12;

// 主人公: 垂れ帽子の色ぬり見習い
function drawHero(g, h, t) {
  const walk = h.moving ? Math.sin(h.step) : 0, bob = h.moving ? Math.abs(Math.cos(h.step)) * 3 : Math.sin(t * 2.4) * 1.1;
  shadow(g, 21);
  g.save();
  if (h.roll > 0) { g.translate(0, -26); g.rotate((1 - h.roll / .36) * TAU); g.translate(0, 26); g.scale(1, .88); }
  const atk = h.atk > 0 ? 1 - h.atk / h.atkLen : 0, back = h.back;
  const lean = h.atk > 0 ? Math.sin(atk * Math.PI) * .16 : h.moving ? .06 : 0;
  g.rotate(lean);
  // マフラーの尾
  const w1 = Math.sin(t * 6) * 5, wd = h.moving ? 20 : 6;
  inked(g, q => { q.moveTo(-5, -43 - bob); q.bezierCurveTo(-20, -46 - bob, -24 - wd * .5, -34 + w1, -30 - wd, -32 - w1 * .8); q.lineTo(-26 - wd, -22 - w1 * .8); q.bezierCurveTo(-20 - wd * .4, -26 + w1, -14, -32 - bob, -4, -34 - bob); q.closePath(); }, '#f0604f', '#b83c54');
  const weapon = () => {
    // 大筆
    let a = back ? -2.2 : .95 + walk * .15, hx = 13, hy = -26 - bob;
    if (h.atk > 0) { const e = 1 - Math.pow(1 - atk, 3); a = h.combo % 2 ? lerp(1.9, -2.3, e) : lerp(-2.3, 1.9, e); hx = 12 + Math.cos(a) * 9; hy = -28 + Math.sin(a) * 9; }
    g.save(); g.translate(hx, hy); g.rotate(a);
    inked(g, poly([[-13, -2.6], [32, -2.6], [32, 2.6], [-13, 2.6]]), '#a8683f', '#74413a', 1.8);
    inked(g, poly([[30, -5], [40, -6], [40, 6], [30, 5]]), '#f4c95c', '#b9803c', 1.8);
    const c = h.paint || '#4db6c4';
    inked(g, shape([[39, -6], [49, -11], [58, -6], [70, 1], [58, 7], [48, 9], [39, 6]]), '#fff0d2', null, 1.8);
    inked(g, shape([[52, -9], [60, -5], [71, 1], [58, 7], [51, 8], [55, 1]]), c, null, 1.4);
    dab(g, 58, -3, 4, 1.6, .3, '#fff', .7);
    g.restore();
    dab(g, hx, hy, 5.6, 5.2, 0, INK); dab(g, hx, hy, 4.2, 3.9, 0, '#ffd9b5');
  };
  if (back) weapon();
  // 足
  for (const k of [-1, 1]) { const o = walk * k * 8, u = Math.max(0, walk * k) * 5; inked(g, shape([[k * 6 - 6 + o, -13 - u], [k * 6 + 5 + o, -13 - u], [k * 6 + 11 + o, -3 - u], [k * 6 + 7 + o, 1 - u], [k * 6 - 6 + o, 1 - u]]), '#8a4f44', '#5a3144'); }
  g.translate(0, -bob);
  // 上着
  inked(g, shape([[-9, -42], [9, -42], [15, -26], [20, -11], [9, -8], [0, -11], [-9, -8], [-20, -11], [-15, -26]]), '#3f9aa0', '#27617f');
  ln(g, [[-18, -14], [-8, -11], [0, -14], [9, -11], [18, -14]], 2.6, '#f7d776');
  if (!back) { inked(g, shape([[-4, -40], [7, -40], [9, -24], [4, -14], [-3, -16]]), '#fff1d3', '#dbb99f', 1.4); ln(g, [[-13, -25], [0, -22], [15, -25]], 4.4, '#7a4a3f'); dab(g, 3, -23, 3.4, 3.2, 0, '#f4c95c'); }
  inked(g, shape([[-13, -44], [0, -47], [14, -44], [12, -36], [0, -34], [-12, -36]]), '#f0604f', '#b83c54');
  // 後ろ髪・顔
  inked(g, shape([[-17, -52], [-18, -66], [0, -76], [18, -66], [18, -52], [10, -45], [-10, -45]]), '#f6dfa4', '#d3a06f');
  if (!back) {
    inked(g, shape([[-10, -51], [-10, -64], [4, -70], [18, -64], [18, -52], [10, -45], [0, -45]]), '#ffe3c6', '#eeb094', 1.6);
    if (blinkAt(t) || h.hurt > 0) { ln(g, [[1, -57], [4, -55.5], [7, -57]], 2, INK); ln(g, [[11, -57], [14, -55.5], [16, -57]], 2, INK); }
    else for (const x of [4, 13.5]) { dab(g, x, -57, 2.7, 4.3, 0, INK); dab(g, x + .3, -55.8, 1.7, 2.2, 0, '#2f7d8c'); dab(g, x - .8, -58.7, 1.1, 1.3, 0, '#fff'); }
    dab(g, 0, -51, 3, 1.8, 0, '#ff8d7e', .7); dab(g, 15.5, -51, 2.4, 1.7, 0, '#ff8d7e', .7);
    ln(g, [[7, -50.6], [9, -49.4], [11, -50.6]], 1.4, '#a6404a');
    inked(g, shape([[-15, -48], [-17, -62], [-8, -72], [8, -71], [18, -67], [12, -63], [5, -62], [-2, -65], [-6, -58], [-8, -50]]), '#f6dfa4', '#d3a06f', 1.6);
  }
  // 帽子
  const sw = Math.sin(t * 3) * 3 - (h.moving ? 6 : 0);
  inked(g, shape([[-15, -70], [-12, -88], [2, -100], [-10, -112], [-26, -112 + sw * .3], [-40, -98 + sw], [-37, -93 + sw], [-24, -100 + sw * .3], [-16, -96], [16, -84], [18, -70], [0, -64]]), '#7d58a8', '#4a3580');
  ln(g, [[-14, -76], [0, -72], [17, -76]], 5, '#f7d776'); ln(g, [[-14, -78.6], [0, -74.8], [17, -78.6]], 1.1, INK);
  inked(g, shape([[-30, -67], [-15, -73], [0, -69], [16, -73], [30, -66], [16, -61], [0, -62], [-16, -60]]), '#9a72c2', '#5b4295');
  dab(g, -39, -92 + sw, 6, 6, 0, INK); dab(g, -39, -92 + sw, 4.6, 4.6, 0, '#ffd95f'); dab(g, -40.4, -93.6 + sw, 1.6, 1.3, 0, '#fff');
  inked(g, shape([[12, -78], [18, -94], [30, -104], [30, -92], [20, -80]]), '#8ccf6d', '#3f8a5b', 1.6); ln(g, [[14, -79], [21, -90], [28, -101]], 1.2, INK);
  if (!back) weapon();
  g.restore();
}

// 住人たち
function drawNpc(g, kind, t) {
  const b = Math.sin(t * 2) * 1.5; shadow(g, 25);
  const eyes = (x, y, d) => blinkAt(t + x) ? [0, d].forEach(k => ln(g, [[x + k - 3, y], [x + k, y + 1.5], [x + k + 3, y]], 2, INK)) : [0, d].forEach(k => { dab(g, x + k, y, 2.8, 4, 0, INK); dab(g, x + k - .8, y - 1.5, 1, 1.2, 0, '#fff'); });
  if (kind === 'ranta') { // 灯りの精
    g.translate(0, -16 + Math.sin(t * 2) * 5);
    glow(g, 0, -30, 80, 'rgba(255,190,90,.55)');
    ln(g, [[-10, -62], [0, -76], [10, -62]], 4, INK);
    inked(g, shape([[-20, -8], [-27, -32], [-18, -58], [18, -58], [27, -32], [20, -8], [0, -3]]), '#ffe58a', '#f3a24a');
    inked(g, shape([[-20, -55], [-10, -67], [10, -67], [20, -55], [0, -51]]), '#6f8f5a', '#3e5f55'); inked(g, shape([[-17, -8], [0, -12], [17, -8], [11, 1], [-11, 1]]), '#6f8f5a', '#3e5f55');
    eyes(-7, -33, 14); dab(g, -14, -25, 4, 2.4, 0, '#ff8a6b', .7); dab(g, 14, -25, 4, 2.4, 0, '#ff8a6b', .7); ln(g, [[-4, -25], [0, -22], [4, -25]], 1.8, '#a5483f');
    for (const s of [-1, 1]) inked(g, shape([[s * 25, -36], [s * 42, -48 + b * 4], [s * 50, -38 + b * 3], [s * 38, -28]]), '#a7dd84', '#5ba46a', 1.6);
  } else if (kind === 'polka') { // きのこ帽の茶商人
    inked(g, shape([[-20, 0], [-23, -26], [-13, -44], [13, -44], [23, -26], [20, 0], [0, 4]]), '#c65a52', '#7e3150');
    inked(g, shape([[-9, 0], [-10, -34], [10, -34], [9, 0]]), '#fff0d2', '#dfb99c', 1.6);
    inked(g, oval(0, -54 + b, 18, 16), '#ffe6cb', '#ecb08f'); eyes(-6, -54 + b, 13); dab(g, -11, -47 + b, 3.6, 2, 0, '#ff8a7a', .8); dab(g, 12, -47 + b, 3.6, 2, 0, '#ff8a7a', .8);
    ln(g, [[-7, -45 + b], [-2, -47 + b], [1, -45 + b], [4, -47 + b], [9, -45 + b]], 3, '#8d5b4b');
    inked(g, shape([[-42, -60 + b], [-34, -84 + b], [0, -102 + b], [36, -84 + b], [44, -60 + b], [20, -66 + b], [-18, -66 + b]]), '#f2b04a', '#c06a3f'); for (const [x, y, r] of [[-20, -78, 6], [4, -90, 6.5], [24, -76, 5]]) dab(g, x, y + b, r, r * .75, 0, '#fff4d6');
    inked(g, shape([[20, -22], [22, -34], [38, -34], [40, -22], [30, -16]]), '#74b9c5', '#3f7599', 1.8); ln(g, [[28, -40 + b], [32, -48], [28, -56 - b]], 2, 'rgba(255,255,255,.8)');
  } else if (kind === 'katarina') { // かたつむりの詩人
    inked(g, shape([[-44, 1], [-30, -9], [6, -10], [12, -40], [30, -46], [34, -26], [30, -4], [18, 2]]), '#ffd9cf', '#cf93b0');
    inked(g, oval(-14, -34, 30, 29), '#8f79d6', '#50429a'); const p = []; for (let i = 0; i < 18; i++) { const a = i * .55, d = 22 * Math.pow(.9, i); p.push([-14 + Math.cos(a) * d, -34 + Math.sin(a) * d]); } ln(g, p, 3, '#ffe49b');
    for (const x of [16, 27]) { ln(g, [[x, -42], [x + 1, -56], [x + 3 + b, -66]], 5, INK); ln(g, [[x, -42], [x + 1, -56], [x + 3 + b, -66]], 2.4, '#ffd9cf'); dab(g, x + 3 + b, -68, 4.6, 5, 0, INK); dab(g, x + 2 + b, -69.6, 1.6, 1.8, 0, '#fff'); }
    dab(g, 21, -27, 3.6, 2.2, 0, '#f27f92', .8); ln(g, [[25, -31], [28, -29], [31, -32]], 1.8, '#8c3a56'); inked(g, shape([[2, -66], [10, -64], [16, -60], [10, -54], [4, -57]]), '#ffe49b', '#d59a5b', 1.6); inked(g, shape([[27, -62], [21, -57], [15, -60], [22, -66]]), '#ffe49b', '#d59a5b', 1.6);
  } else { // 時計なおしの狐
    inked(g, shape([[-16, -8], [-40, -14], [-54, -36 + b * 2], [-46, -52 + b * 2], [-34, -34], [-16, -24]]), '#f08e4b', '#b4503f'); inked(g, shape([[-54, -36 + b * 2], [-46, -52 + b * 2], [-41, -42 + b * 2], [-45, -32 + b * 2]]), '#fff4dc', null, 1.6);
    inked(g, shape([[-19, 0], [-20, -28], [-11, -44], [12, -44], [20, -28], [20, 0], [0, 4]]), '#4c7f8c', '#2f4a72'); ln(g, [[-14, -22], [0, -18], [16, -22]], 3.6, '#f4c95c');
    for (const s of [-1, 1]) inked(g, shape([[s * 7, -70 + b], [s * 16, -92 + b], [s * 22, -66 + b]]), '#f08e4b', '#b4503f');
    inked(g, shape([[-22, -62 + b], [-12, -74 + b], [12, -74 + b], [23, -62 + b], [12, -48 + b], [2, -42 + b], [-10, -48 + b]]), '#f59c57', '#c4603f'); inked(g, shape([[-12, -52 + b], [2, -58 + b], [14, -52 + b], [2, -43 + b]]), '#fff4dc', null, 1.2); dab(g, 3, -51 + b, 3, 2.3, 0, INK); eyes(-7, -61 + b, 16);
    g.strokeStyle = '#f4c95c'; g.lineWidth = 2.6; g.beginPath(); g.arc(9, -61 + b, 8, 0, TAU); g.stroke();
    ln(g, [[22, -12], [30, -30], [36, -50]], 5, '#8d5b4b'); g.save(); g.translate(37, -54); g.rotate(t * .6); gear(g, rng(1), 0, 0, 11, 7, RAMP.brass); g.restore();
  }
}

// 「しみ」: 色を忘れさせる、にじんだインクたち
function drawFoe(g, e, t) {
  const f = e.flash > 0, C = (a, b) => f ? ['#fff', '#ffd9d0'] : [a, b], q = e.sq || 0;
  shadow(g, e.kind === 'moth' ? 15 : 22);
  g.save(); g.translate(0, -(e.z || 0)); g.scale(1 + q, 1 - q);
  if (e.kind === 'blot') {
    const w = Math.sin(t * 5 + e.id) * 2;
    inked(g, shape([[-26, -2], [-25, -20], [-15, -36 + w], [-4, -44], [3, -62 + w * 2], [9, -44], [18, -34 - w], [27, -18], [25, -1], [9, 3], [-9, 3]]), ...C('#5b4a8f', '#332a63')); dab(g, -12, -27, 6, 3.4, -.7, '#b9a8ee', .8);
    for (const x of [1, 15]) { dab(g, x, -20, 5.6, 7.4, 0, '#fff8e4'); dab(g, x + 1.6, -19, 2.4, 4, 0, INK); } ln(g, e.st === 'tell' ? [[3, -7], [8, -11], [13, -7]] : [[4, -9], [8, -7], [12, -9]], 2, '#fff8e4');
    if (e.st === 'tell') { ln(g, [[-5, -31], [5, -27]], 2.6, INK); ln(g, [[21, -31], [12, -27]], 2.6, INK); }
  } else if (e.kind === 'moth') { // 折り紙の蛾
    const w = Math.sin(t * 13 + e.id); g.translate(0, -48);
    for (const s of [-1, 1]) { g.save(); g.scale(s * (.55 + Math.abs(w) * .55), 1); inked(g, poly([[2, 2], [40, -26], [46, 4], [22, 8]]), ...C('#f7e9cf', '#c7a5ae')); inked(g, poly([[2, 4], [30, 12], [18, 30]]), ...C('#dc7a8c', '#97476f')); ln(g, [[4, 0], [20, -5], [40, -20]], 1.3, '#a3768a'); dab(g, 32, -7, 5, 5, 0, '#5b4a8f'); dab(g, 32, -7, 2, 2, 0, '#ffe08a'); g.restore(); }
    inked(g, shape([[-6, -10], [6, -10], [6, 12], [0, 22], [-6, 12]]), ...C('#6a5599', '#3b3068')); for (const x of [-3, 4]) dab(g, x, -5, 2.4, 3, 0, '#ffe58a'); ln(g, [[-2, -10], [-8, -22], [-14, -23]], 1.8, INK); ln(g, [[2, -10], [9, -22], [15, -22]], 1.8, INK);
  } else if (e.kind === 'nib') { // ペン先のはりねずみ
    const k = Math.sin(t * 12) * (e.st === 'go' ? 4 : 1);
    for (let i = 0; i < 8; i++) { const a = -2.95 + i * .27, d = 44 + (i % 2) * 5; g.save(); g.translate(-6, -17); g.rotate(a); inked(g, poly([[16, -5], [d - 10, -6], [d, 0], [d - 10, 6], [16, 5]]), ...C('#e9c66b', '#a86f42'), 1.7); ln(g, [[d - 14, 0], [d - 3, 0]], 1.4, INK); g.restore(); }
    inked(g, shape([[-28, -2], [-27, -23], [-8, -34], [14, -27], [33, -11], [26, -1], [0, 3]]), ...C('#8a5a78', '#54315d')); inked(g, shape([[12, -24], [24, -20], [36, -10], [26, -2], [12, -4]]), ...C('#ffe2c4', '#dca58e'), 1.6); dab(g, 36, -11, 3.6, 3, 0, INK); dab(g, 21, -15, 2.4, 3.6, 0, INK); dab(g, 20.4, -16.4, .9, 1, 0, '#fff');
    for (const x of [-15, 14]) inked(g, oval(x + k, 0, 6, 4), ...C('#6d4560', '#44274f'), 1.6);
  } else drawBoss(g, e, t, C);
  g.restore();
}
function drawBoss(g, e, t, C) {
  const b = Math.sin(t * 3) * 3, mad = e.st === 'tell';
  if (e.kind === 'crab') { // ぽっと蟹: ポットを背負ったやどかり
    for (const s of [-1, 1]) for (let i = 0; i < 3; i++) { const k = Math.sin(t * 8 + i * 2) * 4; ln(g, [[s * 30, -22], [s * (62 + i * 11), -36 + k], [s * (72 + i * 13), 2]], 13, INK); ln(g, [[s * 30, -22], [s * (62 + i * 11), -36 + k], [s * (72 + i * 13), 0]], 8, C('#e8694f', '#b03b4c')[0]); }
    g.save(); g.translate(-8, b);
    ln(g, [[-68, -76], [-112, -92], [-118, -132]], 24, INK); ln(g, [[-68, -76], [-112, -92], [-118, -132]], 18, '#9ccfd6'); ln(g, [[60, -110], [108, -120], [96, -60], [58, -52]], 17, INK); ln(g, [[60, -110], [108, -120], [96, -60], [58, -52]], 11, '#9ccfd6');
    inked(g, shape([[-64, -20], [-86, -70], [-66, -132], [0, -152], [66, -132], [86, -70], [64, -20], [0, -12]]), ...C('#bfe5e2', '#6a9bb8'), 3); for (let i = 0; i < 9; i++) dab(g, -64 + i * 16, -108 - Math.sin(i / 8 * 3.14) * 12, 6, 8, 0, i % 2 ? '#f08a95' : '#f8d36d');
    inked(g, shape([[-54, -132], [-34, -158], [0, -168], [34, -158], [54, -132], [0, -142]]), ...C('#f08a95', '#a84f78'), 3); inked(g, oval(0, -174, 11, 10), '#f4c95c', '#b9803c'); g.restore();
    inked(g, shape([[-40, -8], [-46, -36], [-20, -54], [26, -54], [50, -34], [44, -6], [0, 2]]), ...C('#f47d58', '#b9404d'), 3);
    for (const x of [-10, 22]) { ln(g, [[x, -48], [x + 2, -66 + b]], 8, INK); dab(g, x + 2, -70 + b, 11, 12, 0, INK); dab(g, x + 2, -70 + b, 8.6, 9.6, 0, '#fff8e4'); dab(g, x + 5, -69 + b, 4, 6, 0, INK); if (mad) ln(g, [[x - 8, -82 + b], [x + 10, -78 + b]], 4, INK); }
    ln(g, mad ? [[-6, -20], [6, -27], [20, -20]] : [[-6, -25], [6, -18], [20, -25]], 3, INK);
    for (const s of [-1, 1]) { g.save(); g.translate(s * 66, -40 - (mad ? 30 : b * 2)); g.scale(s, 1); inked(g, shape([[-14, 10], [-10, -18], [16, -34], [34, -24], [18, -14], [36, -4], [22, 16], [0, 20]]), ...C('#f47d58', '#b9404d'), 3); g.restore(); }
  } else if (e.kind === 'jelly') { // 夜宵くらげ
    g.translate(0, -46 + b * 2); glow(g, 0, -80, 150, 'rgba(120,220,255,.4)');
    for (let i = 0; i < 7; i++) { const x = -54 + i * 18, s = Math.sin(t * 3 + i) * 12; ln(g, [[x, -46], [x + s, -14], [x - s, 14], [x + s * .7, 38]], i % 2 ? 9 : 6, INK); ln(g, [[x, -46], [x + s, -14], [x - s, 14], [x + s * .7, 38]], i % 2 ? 5 : 3, i % 2 ? '#ffa8cf' : '#a6f1f0'); }
    inked(g, shape([[-84, -48], [-88, -96], [-52, -152], [0, -168], [52, -152], [88, -96], [84, -48], [56, -58], [28, -44], [0, -56], [-28, -44], [-56, -58]]), ...C('#7e8ee6', '#4b439e'), 3);
    dab(g, -34, -128, 26, 13, -.7, '#dff6ff', .65); for (const [x, y, s] of [[26, -132, 8], [-54, -84, 7], [58, -92, 9], [2, -146, 6]]) star(g, x, y, s, '#ffe98f');
    for (const x of [-20, 22]) { dab(g, x, -86, 11, mad ? 7 : 13, 0, '#fff8e4'); dab(g, x + 2, -85, 5, mad ? 6 : 8, 0, INK); dab(g, x, -89, 2.2, 2.2, 0, '#fff'); } dab(g, -38, -70, 9, 5, 0, '#ff9ecb', .8); dab(g, 42, -70, 9, 5, 0, '#ff9ecb', .8); ln(g, [[-6, -68], [1, mad ? -74 : -63], [9, -68]], 3, INK);
  } else if (e.kind === 'owl') { // ねじまき梟
    const w = mad ? 1.1 : .25 + Math.sin(t * 5) * .15;
    for (const s of [-1, 1]) { g.save(); g.translate(s * 52, -98); g.scale(s, 1); g.rotate(-w * .7); for (let i = 3; i--;) inked(g, shape([[0, -14], [52 + i * 14, 8 + i * 17], [62 + i * 9, 32 + i * 16], [30, 42 + i * 12], [0, 34]]), ...C(['#f2b85a', '#d9785a', '#94517a'][i], ['#b86f45', '#94435a', '#5b3364'][i]), 2.6); g.restore(); }
    inked(g, shape([[-50, -8], [-64, -70], [-58, -136], [-62, -172], [-28, -156], [28, -156], [62, -172], [58, -136], [64, -70], [50, -8], [0, 4]]), ...C('#b5684f', '#6d3757'), 3);
    inked(g, oval(0, -52, 38, 42), ...C('#ffeccb', '#dcae8c'), 2.6); for (let i = 0; i < 12; i++) { const a = i * TAU / 12; ln(g, [[Math.cos(a) * 28, -52 + Math.sin(a) * 31], [Math.cos(a) * 33, -52 + Math.sin(a) * 36]], 2.6, INK); } ln(g, [[0, -52], [Math.cos(t * 2) * 25, -52 + Math.sin(t * 2) * 27]], 3, '#b93e4d'); ln(g, [[0, -52], [0, -70]], 4, INK);
    for (const s of [-1, 1]) { g.save(); g.translate(s * 25, -122); g.rotate(t * s * (mad ? 5 : 1)); gear(g, rng(2), 0, 0, 27, 10, RAMP.brass); g.restore(); dab(g, s * 25, -122, 15, 15, 0, INK); dab(g, s * 25, -122, 12.5, 12.5, 0, mad ? '#ff8b62' : '#fff3b4'); dab(g, s * 25 + 2, -121, 5.6, 7, 0, INK); dab(g, s * 25 - 2, -126, 2.4, 2.4, 0, '#fff'); }
    inked(g, poly([[-8, -112], [8, -112], [0, -94]]), '#f4c95c', '#b9803c'); for (const s of [-1, 1]) ln(g, [[s * 14, 4], [s * 22, -6], [s * 32, 4]], 6, '#f4c95c');
    g.save(); g.translate(0, -172); g.scale(Math.cos(t * 3), 1); inked(g, q => { q.rect(-3, -14, 6, 22); q.ellipse(-12, -24, 11, 9, 0, 0, TAU); q.ellipse(12, -24, 11, 9, 0, 0, TAU); }, '#efc457', null, 2.4); g.restore();
  } else { // ワスレンボウ: まっしろな、さびしがりや
    const pts = []; for (let i = 0; i < 26; i++) { const a = i * TAU / 26, d = 1 + (i % 2) * .11 + Math.sin(t * 2 + i) * .025; pts.push([Math.cos(a) * 104 * d, -96 + Math.sin(a) * (Math.sin(a) > 0 ? 92 : 104) * d]); }
    for (const s of [-1, 1]) inked(g, shape([[s * 44, -184], [s * 66, -232 + b], [s * 96, -240 + b * 2], [s * 92, -196], [s * 74, -164]]), ...C('#f4efe6', '#b9b0c8'), 3);
    inked(g, shape(pts), ...C('#fffdf6', '#c8bfd3'), 3);
    for (let i = 0; i < 16; i++) { const a = i * 2.4, d = 28 + i * 4; ln(g, [[Math.cos(a) * d - 8, -92 + Math.sin(a) * d], [Math.cos(a) * d, -87 + Math.sin(a) * d], [Math.cos(a) * d + 8, -92 + Math.sin(a) * d]], 2, '#b7abc4'); }
    inked(g, shape([[-46, -86], [-42, -138], [0, -154], [44, -138], [48, -86], [20, -62], [-18, -62]]), ...C('#4a3f6b', '#2b2450'), 3);
    for (const x of [-20, 22]) { dab(g, x, -108, 9, mad ? 6 : 13, 0, '#fff'); if (!mad) { dab(g, x, -80 + (t * 20 + x) % 22, 3, 4.6, 0, '#9fe0f5'); } } ln(g, mad ? [[-12, -76], [0, -84], [12, -76]] : [[-9, -79], [0, -83], [9, -79]], 3, '#fff');
    for (const s of [-1, 1]) inked(g, oval(s * 92, -54 - (mad ? 50 : b), 24, 30, s * .3), ...C('#fffdf6', '#c8bfd3'), 3); for (const s of [-1, 1]) inked(g, oval(s * 42, -5, 30, 15), ...C('#fffdf6', '#c8bfd3'), 3);
  }
}
