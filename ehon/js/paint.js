// 画材: 水彩・ガッシュ風に描くための筆の道具箱
const PS = 1.4; // 背景・小物を描きためる解像度
const TAU = Math.PI * 2;
const INK = '#3a2436';

function rng(seed) {
  let a = seed * 2654435761 >>> 0;
  return () => {
    a = a + 0x6D2B79F5 | 0;
    let t = Math.imul(a ^ a >>> 15, 1 | a);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
    return ((t ^ t >>> 14) >>> 0) / 4294967296;
  };
}
const lerp = (a, b, t) => a + (b - a) * t;
const clamp = (v, a, b) => v < a ? a : v > b ? b : v;
const hex = c => [1, 3, 5].map(i => parseInt(c.slice(i, i + 2), 16));
const rampCache = new Map();
// 明→暗の色見本(ramp)から t(0..1) の色を取り出す
function tone(ramp, t) {
  t = Math.round(clamp(t, 0, 1) * 40);
  let list = rampCache.get(ramp);
  if (!list) {
    const cs = ramp.map(hex);
    list = [];
    for (let i = 0; i <= 40; i++) {
      const p = i / 40 * (cs.length - 1), k = Math.min(cs.length - 2, p | 0), f = p - k;
      list.push('rgb(' + cs[k].map((v, j) => Math.round(lerp(v, cs[k + 1][j], f))).join() + ')');
    }
    rampCache.set(ramp, list);
  }
  return list[t];
}
// なめらかな濃淡のむら
function noise2(seed) {
  const r = rng(seed), g = Array.from({ length: 1024 }, r);
  const at = (x, y) => g[(x * 57 + y * 131) & 1023];
  return (x, y) => {
    const ix = Math.floor(x), iy = Math.floor(y);
    let fx = x - ix, fy = y - iy;
    fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy);
    return lerp(lerp(at(ix, iy), at(ix + 1, iy), fx), lerp(at(ix, iy + 1), at(ix + 1, iy + 1), fx), fy);
  };
}
function mk(w, h, s = PS) {
  const c = document.createElement('canvas');
  c.width = Math.ceil(w * s); c.height = Math.ceil(h * s);
  const g = c.getContext('2d');
  g.scale(s, s); g.lineCap = g.lineJoin = 'round';
  return [c, g];
}
function dab(g, x, y, rx, ry, a, col, al = 1) {
  g.globalAlpha = al; g.fillStyle = col;
  g.beginPath(); g.ellipse(x, y, rx, ry, a, 0, TAU); g.fill();
  g.globalAlpha = 1;
}
// 点列をなめらかに結ぶ
function smooth(g, p, closed = true) {
  const n = p.length;
  if (closed) {
    g.moveTo((p[n - 1][0] + p[0][0]) / 2, (p[n - 1][1] + p[0][1]) / 2);
    for (let i = 0; i < n; i++) {
      const q = p[(i + 1) % n];
      g.quadraticCurveTo(p[i][0], p[i][1], (p[i][0] + q[0]) / 2, (p[i][1] + q[1]) / 2);
    }
    g.closePath();
  } else {
    g.moveTo(...p[0]);
    for (let i = 1; i < n - 1; i++)
      g.quadraticCurveTo(p[i][0], p[i][1], (p[i][0] + p[i + 1][0]) / 2, (p[i][1] + p[i + 1][1]) / 2);
    g.lineTo(...p[n - 1]);
  }
}
// 形には外接枠 b を持たせ、陰影の向きを決めるのに使う
const box = (f, pts) => { let a = 1e9, b = 1e9, c = -1e9, d = -1e9; for (const [x, y] of pts) { a = Math.min(a, x); b = Math.min(b, y); c = Math.max(c, x); d = Math.max(d, y); } f.b = [a, b, c, d]; return f; };
const oval = (x, y, rx, ry, a = 0) => box(g => g.ellipse(x, y, rx, ry, a, 0, TAU), [[x - rx, y - ry], [x + rx, y + ry]]);
const shape = pts => box(g => smooth(g, pts), pts);
const poly = pts => box(g => { pts.forEach((p, i) => i ? g.lineTo(...p) : g.moveTo(...p)); g.closePath(); }, pts);

// 立体: 形を塗り、左上からの光で筆あとを重ね、インクの線で囲む
function vol(g, r, path, [x, y, w, h], ramp, o = {}) {
  const { size = 7, ang = null, ink = INK, lw = 2, dens = 1, round = .5, flat = 2.4 } = o;
  g.save();
  g.beginPath(); path(g); g.fillStyle = tone(ramp, .5); g.fill(); g.clip();
  const n = Math.min(5000, w * h / (size * size) * 2.4 * dens);
  for (let i = 0; i < n; i++) {
    const u = r(), v = r(), cx = u * 2 - .75, cy = v * 2 - .7;
    const t = lerp(u * .5 + v * .5, (cx * cx + cy * cy) * .62, round) + (r() - .5) * .3;
    dab(g, x + u * w, y + v * h, size * (.6 + r()) * flat / 2, size * (.25 + r() * .35),
      ang === null ? Math.atan2(v - .4, u - .4) + Math.PI / 2 + (r() - .5) * .6 : ang + (r() - .5) * .4, tone(ramp, t), .5);
  }
  g.restore();
  if (ink) {
    g.strokeStyle = ink; g.lineWidth = lw; g.globalAlpha = .82;
    g.beginPath(); path(g); g.stroke();
    g.save(); g.translate(.8, .9); g.globalAlpha = .3; g.lineWidth = lw * 1.5; g.beginPath(); path(g); g.stroke(); g.restore();
    g.globalAlpha = 1;
  }
}
// 葉むら: 暗い葉から明るい葉へ重ねていく
function clump(g, r, x, y, rx, ry, ramp, leaf = 5) {
  const n = rx * ry / (leaf * leaf) * 5.2;
  for (let i = 0; i < n * .3; i++) {
    const a = r() * TAU, d = .75 + r() * .3;
    dab(g, x + Math.cos(a) * rx * d, y + Math.sin(a) * ry * d, leaf * 1.25, leaf * .75, r() * 3, tone(ramp, 1), .9);
  }
  dab(g, x, y, rx * .92, ry * .92, 0, tone(ramp, .85));
  for (let i = 0; i < n; i++) {
    const k = i / n, a = r() * TAU, d = Math.sqrt(r());
    const dx = Math.cos(a) * d, dy = Math.sin(a) * d;
    if (dx * .5 + dy > 1.15 - k * 1.1) continue;
    dab(g, x + dx * rx * (1 - k * .12) - k * rx * .06, y + dy * ry * (1 - k * .12) - k * ry * .1,
      leaf * (.7 + r() * .7), leaf * (.35 + r() * .25), r() * 3.2,
      tone(ramp, .78 - k * .72 + dy * .22 + dx * .1 + (r() - .5) * .22), .92);
  }
}
function inkLine(g, pts, lw = 2, col = INK, al = .8) {
  g.globalAlpha = al; g.strokeStyle = col; g.lineWidth = lw;
  g.beginPath(); smooth(g, pts, false); g.stroke(); g.globalAlpha = 1;
}
function glow(g, x, y, rad, col, al = 1) {
  const q = g.createRadialGradient(x, y, 0, x, y, rad);
  q.addColorStop(0, col); q.addColorStop(1, col.replace(/[\d.]+\)$/, '0)'));
  g.save(); g.globalCompositeOperation = 'lighter'; g.globalAlpha = al; g.fillStyle = q;
  g.fillRect(x - rad, y - rad, rad * 2, rad * 2); g.restore();
}
function tuft(g, r, x, y, s, ramp) {
  for (let i = 0; i < 6; i++) {
    const a = (i - 2.5) * .22 + (r() - .5) * .2, h = s * (.6 + r() * .6);
    g.strokeStyle = tone(ramp, r() * .8); g.lineWidth = 1.2 + r() * 1.3;
    g.beginPath(); g.moveTo(x + (i - 2.5) * s * .12, y);
    g.quadraticCurveTo(x + a * h * .5, y - h * .7, x + a * h * 1.5, y - h); g.stroke();
  }
}
function flower(g, r, x, y, s, col, core = '#ffe9a0') {
  g.strokeStyle = '#4d6b3a'; g.lineWidth = 1.2;
  g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + 2, y - s, x, y - s * 2); g.stroke();
  const o = r() * 2;
  for (let i = 0; i < 5; i++) {
    const a = o + i * TAU / 5;
    dab(g, x + Math.cos(a) * s * .55, y - s * 2 + Math.sin(a) * s * .42, s * .5, s * .34, a, col);
  }
  dab(g, x, y - s * 2, s * .3, s * .26, 0, core);
}
// 色を忘れた姿: 彩度を抜き、紙の色をかぶせる
function faded(src, k = 1) {
  const c = document.createElement('canvas');
  c.width = src.width; c.height = src.height;
  const g = c.getContext('2d');
  g.drawImage(src, 0, 0);
  g.globalCompositeOperation = 'saturation'; g.globalAlpha = .8 + .15 * k; g.fillStyle = '#808080'; g.fillRect(0, 0, c.width, c.height);
  g.globalCompositeOperation = 'source-over'; g.globalAlpha = .3 + k * .22; g.fillStyle = '#efe6d2'; g.fillRect(0, 0, c.width, c.height);
  g.globalCompositeOperation = 'destination-in'; g.globalAlpha = 1; g.drawImage(src, 0, 0);
  return c;
}
function grain(g, w, h, r, n = 5000) {
  for (let i = 0; i < n; i++) dab(g, r() * w, r() * h, .5 + r() * 1.6, .5 + r(), r() * 3, r() < .5 ? '#fff4d8' : '#3b2540', .07);
}
