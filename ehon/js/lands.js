// 土地: 絵の具と配置
const LW = 2400, LH = 1000;
const LANDS = {
  home: {
    name: '灯りの実の家', sub: 'ぼくらの帰るところ', seed: 3, ground: ['#f5eea0', '#b9d468', '#7fb95c', '#4c9160', '#2f6564'],
    sky: ['#7cc5d8', '#c9ead4', '#fff0c0'], hills: [RAMP.blue, RAMP.teal, RAMP.leaf], path: ['#fff0c6', '#ecc88f', '#c99468', '#936259'],
    flowers: ['#ff8f9a', '#ffffff', '#ffd25e', '#a996f0'], hedge: [RAMP.leaf, RAMP.teal], tint: ['rgba(255,236,170,.22)', 'rgba(70,60,150,.16)'], mote: '#fff6b0', song: 'home',
    props: r => [[P.house(), 1130, 560, 118, 'glow'], [P.tree(1, RAMP.leaf, 1, '#f2694f'), 640, 520, 24], [P.tree(2, RAMP.teal, .9), 420, 560, 24], [P.tree(3, RAMP.gold, .95), 1640, 520, 24], [P.tree(4, RAMP.leaf, 1.05), 1910, 550, 24], [P.lamp(1), 880, 640, 10, 'lamp'], [P.lamp(2), 1450, 650, 10, 'lamp'], [P.mushroom(7, RAMP.red, .5), 780, 560, 14], [P.mushroom(8, RAMP.gold, .36), 830, 575, 10], [P.bush(3, RAMP.leaf, 1, '#ff9fb0'), 1420, 560, 30], [P.bush(4, RAMP.teal, 1, '#ffffff'), 900, 540, 30], [P.sign(), 1850, 680, 14], [P.rock(5), 1730, 850, 34], [P.cup(2, RAMP.blue, .5), 1320, 600, 14]],
  },
  forest: {
    name: '茶こぼしの森', sub: 'だれかが飲みのこした午後', item: 'ひびわれティーカップ', seed: 11, ground: ['#f7e88f', '#c3c960', '#7aa552', '#467a5a', '#2c5059'],
    sky: ['#f6c27c', '#fbe3a4', '#f9f2c4'], hills: [RAMP.gold, RAMP.olive, RAMP.leaf], path: ['#ffe9b8', '#e3b478', '#b67d58', '#7d5054'],
    flowers: ['#ffffff', '#ff9d6b', '#f7cf4e', '#f28ba6'], hedge: [RAMP.leaf, RAMP.gold, RAMP.teal], tint: ['rgba(255,196,96,.28)', 'rgba(60,40,130,.2)'], mote: '#ffe08a', song: 'forest',
    ponds: [[860, 690, 170, 62, RAMP.tea], [1010, 750, 120, 42, RAMP.tea]], fall: [772, 262, 770, 690],
    props: r => [[P.teapot(), 1075, 545, 175, 'pot'], [P.mushroom(1, RAMP.red, 1.35), 420, 520, 30], [P.mushroom(2, RAMP.gold, .9), 540, 560, 22], [P.mushroom(3, RAMP.violet, 1.1), 1500, 540, 28], [P.mushroom(4, RAMP.red, .7), 1590, 590, 18], [P.tree(11, RAMP.gold, 1.05), 220, 520, 26], [P.tree(12, RAMP.leaf, 1.1), 1720, 510, 26], [P.tree(13, RAMP.teal, 1), 2160, 530, 26], [P.cup(1, RAMP.blue, 1.05), 1320, 660, 48], [P.cup(5, RAMP.pink, .75), 660, 850, 36], [P.cup(6, RAMP.teal, .7), 1960, 620, 34], [P.bush(12, RAMP.leaf, 1, '#fff'), 1240, 900, 36], [P.rock(12), 1640, 860, 38], [P.mushroom(5, RAMP.gold, .55), 330, 850, 14]],
    foes: [[560, 720, 'blot'], [650, 640, 'blot'], [1180, 800, 'blot'], [1240, 720, 'moth'], [1420, 780, 'nib'], [1700, 700, 'blot'], [1780, 760, 'moth'], [1850, 680, 'nib']], boss: 'crab',
  },
  cove: {
    name: '月すくいの入江', sub: '三日月が水あびにくる浜', item: '貝のオルゴール', seed: 21, ground: ['#d5efd8', '#86c3bd', '#4f8fa6', '#3a608f', '#2f3b70'],
    sky: ['#262a66', '#4a5ba0', '#c495bd'], hills: [RAMP.violet, RAMP.night, RAMP.blue], path: ['#fff4dc', '#dcccc9', '#a798b8', '#6b6596'],
    flowers: ['#fff3b0', '#ffb0d0', '#a8f4ef', '#d7c0ff'], hedge: [RAMP.night, RAMP.violet, RAMP.teal], tint: ['rgba(255,224,150,.16)', 'rgba(30,20,110,.3)'], mote: '#c8fff4', song: 'cove', stars: true,
    ponds: [[1130, 610, 330, 92, RAMP.blue], [420, 850, 150, 46, RAMP.blue], [1980, 590, 160, 50, RAMP.blue]],
    props: r => [[P.moon(), 1150, 590, 0, 'moon'], [P.shell(1, RAMP.pink, 1.2), 480, 560, 74], [P.shell(2, RAMP.violet, .7), 640, 610, 44], [P.coral(1, RAMP.red, 1.1), 780, 540, 24], [P.coral(2, RAMP.pink, .9), 1560, 560, 22], [P.coral(3, RAMP.gold, .7), 1500, 860, 18], [P.shell(3, RAMP.cream, .9), 1760, 600, 56], [P.tree(21, RAMP.violet, 1), 250, 540, 26, ''], [P.tree(22, RAMP.night, 1.1), 2180, 520, 26], [P.lamp(3, '#bdf7ec'), 720, 800, 10, 'lamp'], [P.lamp(4, '#bdf7ec'), 1660, 760, 10, 'lamp'], [P.rock(22, RAMP.night, 1), 900, 870, 36], [P.shell(4, RAMP.blue, .5), 1900, 860, 30], [P.mushroom(21, RAMP.blue, .8), 1640, 520, 20]],
    foes: [[600, 740, 'moth'], [690, 700, 'blot'], [980, 790, 'blot'], [1120, 830, 'nib'], [1330, 790, 'moth'], [1420, 750, 'blot'], [1700, 830, 'nib'], [1780, 720, 'blot'], [1850, 780, 'moth']], boss: 'jelly',
  },
  hill: {
    name: '時ねむりの丘', sub: '三時のまま夕焼けている', item: '止まった懐中時計', seed: 31, ground: ['#ffedb0', '#f3c679', '#dd9560', '#a9625e', '#6b4164'],
    sky: ['#7a5a9e', '#ee8f7d', '#ffdc94'], hills: [RAMP.violet, RAMP.pink, RAMP.sand], path: ['#fff7d9', '#f7dba4', '#d9a578', '#a26d6a'],
    flowers: ['#ff7f6b', '#fff5cc', '#7fc9c0', '#e58ac0'], hedge: [RAMP.olive, RAMP.gold, RAMP.red], tint: ['rgba(255,170,90,.3)', 'rgba(90,30,120,.22)'], mote: '#ffd9a0', song: 'hill',
    props: r => [[P.clock(), 1180, 560, 190, 'clock'], [P.mill(1), 560, 530, 46], [P.mill(2), 1700, 540, 46], [P.mill(3), 2080, 510, 46], [P.cog(1, RAMP.brass, 1), 760, 610, 48], [P.cog(2, RAMP.teal, .75), 860, 850, 36], [P.cog(3, RAMP.red, .9), 1520, 610, 44], [P.tree(31, RAMP.gold, 1), 260, 520, 26], [P.tree(32, RAMP.red, .95), 1890, 540, 26], [P.rock(31, RAMP.sand, 1.1, false), 1440, 860, 42], [P.bush(31, RAMP.olive, 1, '#ff7f6b'), 420, 860, 34], [P.cog(4, RAMP.brass, .6), 1960, 850, 28], [P.rock(33, RAMP.sand, .8, false), 960, 610, 30]],
    foes: [[560, 720, 'nib'], [680, 780, 'blot'], [980, 760, 'nib'], [1060, 830, 'moth'], [1300, 740, 'blot'], [1380, 700, 'nib'], [1650, 740, 'moth'], [1740, 800, 'blot'], [1820, 700, 'nib']], boss: 'owl',
  },
  root: {
    name: 'まっしろの頁', sub: 'まだ なにも書かれていない', item: 'ことのはの種', seed: 41, white: true, ground: ['#fdf0b4', '#c7dc83', '#86c081', '#549389', '#3f6186'],
    sky: ['#86bfe8', '#f8cfdc', '#fff4d6'], hills: [RAMP.blue, RAMP.pink, RAMP.teal], path: ['#fff', '#f7e6cf', '#d8b6ae', '#a08095'],
    flowers: ['#ff9fb6', '#ffffff', '#ffd66b', '#a9b8ff', '#ff8066'], hedge: [RAMP.pink, RAMP.leaf, RAMP.teal], tint: ['rgba(255,240,210,.25)', 'rgba(90,70,160,.14)'], mote: '#ffd6e6', song: 'root',
    props: r => [[P.booktree(), 1200, 570, 120, 'glow'], [P.tree(41, RAMP.pink, 1), 480, 530, 26], [P.tree(42, RAMP.leaf, 1.1), 780, 510, 26], [P.tree(43, RAMP.pink, 1.05), 1660, 520, 26], [P.tree(44, RAMP.teal, 1), 2060, 530, 26], [P.cup(41, RAMP.pink, .8), 640, 620, 38], [P.shell(41, RAMP.blue, .8), 1520, 600, 50], [P.cog(41, RAMP.brass, .8), 1840, 620, 38], [P.bush(41, RAMP.leaf, 1, '#ff9fb6'), 900, 880, 34], [P.bush(42, RAMP.teal, 1, '#fff'), 1500, 890, 34], [P.mushroom(41, RAMP.red, .8), 260, 570, 22]],
    foes: [[620, 740, 'blot'], [700, 800, 'moth'], [800, 700, 'nib'], [1000, 780, 'blot'], [1060, 840, 'nib'], [1330, 800, 'moth'], [1400, 720, 'blot'], [1460, 780, 'nib']], boss: 'blank',
  },
};
const pathY = x => 745 + Math.sin(x * .0042) * 62 + Math.sin(x * .011) * 16;
const rimY = x => 415 + Math.sin(x * .006) * 16 + Math.sin(x * .017) * 9;

function paintFar(L) {
  const W = 1700, H = 600, r = rng(L.seed + 100), [c, g] = mk(W, H, 1.1);
  const q = g.createLinearGradient(0, 0, 0, H * .8); L.sky.forEach((k, i) => q.addColorStop(i / 2, k));
  g.fillStyle = q; g.fillRect(0, 0, W, H);
  const n = noise2(L.seed);
  for (let i = 0; i < 2600; i++) { const x = r() * W, y = r() * 400; dab(g, x, y, 34 + r() * 40, 5 + r() * 9, -.12, tone(L.sky, y / 400 + (n(x * .006, y * .012) - .5) * .5), .28); }
  if (L.stars) { for (let i = 0; i < 260; i++) dab(g, r() * W, r() * 300, .7 + r() * 1.5, .7 + r() * 1.5, 0, '#fff8d0', .5 + r() * .5); for (let i = 0; i < 9; i++) star(g, r() * W, 30 + r() * 180, 5 + r() * 4, '#ffeeb0'); }
  // 入道雲
  for (let k = 0; k < 7; k++) {
    const cx = k * 270 + r() * 120, cy = 150 + r() * 110, s = .7 + r() * .7, cr = L.stars ? ['#d3b6da', '#9d90c8', '#6f73b4', '#535a9c'] : ['#ffffff', '#fff3dc', tone(L.sky, .75).replace(/.*/, m => '#' + m.match(/\d+/g).map(v => (+v).toString(16).padStart(2, '0')).join('')), '#c9a9b8'];
    const puffs = Array.from({ length: 11 }, (_, i) => { const u = (i - 5) / 5.5; return [cx + u * 130 * s + (r() - .5) * 20, cy - (1 - u * u) * (26 + r() * 46) * s, (22 + (1 - u * u) * 26 + r() * 10) * s]; }).sort((p, q) => p[1] - q[1]);
    for (const [px, py, pr] of puffs) for (let i = 0; i < 90; i++) { const f = i / 90, a = r() * TAU, d = Math.sqrt(r()) * (1 - f * .35), x = px + Math.cos(a) * d * pr - f * pr * .25, y = Math.min(cy + 8 + r() * 5, py + Math.sin(a) * d * pr * .85 - f * pr * .28); dab(g, x, y, pr * .3, pr * .2, a, tone(cr, .95 - f * .8 + (y - py) / pr * .3), .5); }
  }
  // 遠い丘が三重に
  L.hills.forEach((ramp, k) => {
    const by = 268 + k * 50, f = x => by + Math.sin(x * (.0048 + k * .0016) + k * 2 + L.seed) * 42 + Math.sin(x * .014 + k) * 13;
    g.fillStyle = tone(ramp, .45); g.beginPath(); g.moveTo(0, H); for (let x = 0; x <= W; x += 10) g.lineTo(x, f(x)); g.lineTo(W, H); g.fill();
    for (let i = 0; i < 3600; i++) { const x = r() * W, d = r() * 130, y = f(x) + d + 2; dab(g, x, y, 13 + r() * 12, 2.5 + r() * 4, Math.cos(x * .0048 + k * 2 + L.seed) * .25, tone(ramp, .16 + d / 260 + r() * .24 + n(x * .01, y * .02) * .2), .5); }
    for (let i = 0; i < 26 + k * 10; i++) { const x = r() * W, s = 8 + k * 6 + r() * 8; clump(g, r, x, f(x) - s * .5, s * 1.1, s, ramp, 3.4); }
    // 奇妙な遠景: きのこ塔や渦巻き岩
    for (let i = 0; i < 3; i++) { const x = 160 + i * 540 + k * 170 + r() * 80, y = f(x) + 6, h = 50 + r() * 70; if (k < 2) { inkLine(g, [[x, y], [x + 7, y - h * .5], [x + 4, y - h]], 11, tone(ramp, .5), .95); dab(g, x + 4, y - h, 26, 13, -.1, tone(ramp, .62)); dab(g, x, y - h - 4, 21, 8, -.1, tone(ramp, .22), .85); } }
    const m = g.createLinearGradient(0, by - 40, 0, by + 130); m.addColorStop(0, 'rgba(255,255,255,0)'); m.addColorStop(1, L.sky[2]);
    g.globalAlpha = L.stars ? .1 : .32 - k * .08; g.fillStyle = m; g.fillRect(0, by - 40, W, 300); g.globalAlpha = 1;
  });
  grain(g, W, H, r, 6000);
  return c;
}
function paintGround(L, props) {
  const r = rng(L.seed), [c, g] = mk(LW, LH), n = noise2(L.seed + 5), n2 = noise2(L.seed + 9);
  g.save(); g.beginPath(); g.moveTo(0, LH); for (let x = 0; x <= LW; x += 12) g.lineTo(x, rimY(x)); g.lineTo(LW, LH); g.closePath(); g.clip();
  g.fillStyle = tone(L.ground, .42); g.fillRect(0, 0, LW, LH);
  const lit = (x, y) => .5 + (n(x * .0045, y * .009) - .5) * .85 + (n2(x * .02, y * .035) - .5) * .3 + (y - 700) / 2400;
  for (let i = 0; i < 15000; i++) { const x = r() * LW, y = 390 + r() * 620; dab(g, x, y, 12 + r() * 20, 3 + r() * 5, (r() - .5) * .5, tone(L.ground, lit(x, y) + (r() - .5) * .16), .5); }
  // 小道
  for (let i = 0; i < 6500; i++) { const x = r() * LW, d = (r() + r() - 1) * (1 + .35 * n2(x * .01, 3)), y = pathY(x) + d * 58; dab(g, x, y, 9 + r() * 17, 2.5 + r() * 4, Math.cos(x * .0042) * .25, tone(L.path, .12 + Math.abs(d) * .42 + (n2(x * .015, y * .03)) * .35), .62); }
  for (let i = 0; i < 130; i++) { const x = r() * LW, y = pathY(x) + (r() < .5 ? -1 : 1) * (38 + r() * 26), s = 3 + r() * 6; dab(g, x + 1, y + 2, s + 1, s * .6 + 1, 0, INK, .5); dab(g, x, y, s, s * .6, 0, tone(L.path, .3 + r() * .4)); dab(g, x - s * .25, y - s * .2, s * .5, s * .22, 0, '#fff', .5); }
  g.restore();
  // 水辺
  for (const [x, y, a, b, ramp] of L.ponds || []) {
    const p = Array.from({ length: 16 }, (_, i) => { const t = i * TAU / 16, d = 1 + (r() - .5) * .16; return [x + Math.cos(t) * a * d, y + Math.sin(t) * b * d]; });
    g.lineWidth = 17; g.strokeStyle = tone(L.path, .25); g.beginPath(); smooth(g, p); g.stroke(); g.lineWidth = 7; g.strokeStyle = tone(L.path, .75); g.stroke();
    g.save(); g.beginPath(); smooth(g, p); g.clip(); g.fillStyle = tone(ramp, .5); g.fillRect(x - a * 1.2, y - b * 1.2, a * 2.4, b * 2.4);
    for (let i = 0; i < a * 5; i++) { const u = r() * 2 - 1, v = r() * 2 - 1; dab(g, x + u * a * 1.1, y + v * b * 1.1, 12 + r() * 20, 1.5 + r() * 2.5, 0, tone(ramp, .55 - v * .3 + (r() - .5) * .35), .5); }
    for (let i = 0; i < a / 6; i++) dab(g, x + (r() * 2 - 1) * a * .8, y + (r() * 2 - 1) * b * .8, 9 + r() * 16, 1.1, 0, '#fffbe0', .75);
    g.restore();
  }
  // 草と花 (密集と余白をつくる)
  const spots = [];
  for (let i = 0; i < 1700; i++) { const x = r() * LW, y = rimY(x) + 12 + r() * 560; if (Math.abs(y - pathY(x)) < 54 || inPond(L, x, y, 1.1)) continue; if (n(x * .008, y * .014) > .42) spots.push([x, y]); }
  spots.sort((a, b) => a[1] - b[1]);
  for (const [x, y] of spots) { if (r() < .74) tuft(g, r, x, y, 11 + r() * 11, L.ground); else { const k = Math.floor(n2(x * .006, y * .01) * 9) % L.flowers.length; for (let j = 0; j < 3; j++) flower(g, r, x + (r() - .5) * 30, y + (r() - .5) * 12, 4 + r() * 3.4, L.flowers[k]); } }
  // 奥の茂み: 丘のへりを縁どる
  for (let x = -20; x < LW + 40; x += 34 + r() * 26) { const s = 26 + r() * 30; clump(g, r, x, rimY(x) - s * .3, s * 1.15, s, L.hedge[Math.floor(n(x * .008, 7) * L.hedge.length * .999)], 5.5); }
  // 小物の影
  for (const p of props) if (p.rad) { for (let i = 6; i--;) dab(g, p.x + p.rad * .3, p.y + 3, p.rad * (1 + i * .13), p.rad * (.26 + i * .035), 0, '#33205c', .085); }
  g.globalCompositeOperation = 'source-atop'; grain(g, LW, LH, r, 9000); g.globalCompositeOperation = 'source-over';
  return c;
}
const inPond = (L, x, y, k = 1) => (L.ponds || []).some(([a, b, c, d]) => ((x - a) / (c * k)) ** 2 + ((y - b) / (d * k)) ** 2 < 1);

function buildLand(id, done) {
  const L = LANDS[id], r = rng(L.seed + 50);
  const props = L.props(r).map(([s, x, y, rad, tag]) => ({ s, x, y, rad, tag }));
  // 手前の縁と両端を木立で額縁のように囲う
  for (let i = 0; i < 9; i++) props.push({ s: P.bush(L.seed * 9 + i, L.hedge[i % L.hedge.length], 1.3 + r() * .4, i % 2 ? L.flowers[i % L.flowers.length] : null), x: 90 + i * 280 + r() * 90, y: LH + 2 + r() * 20, rad: 0 });
  const k = L.white ? 1 : .35;
  if (!L.fadeCache) { L.fadeCache = 1; }
  for (const p of props) { if (!done) p.f = faded(p.s.c, k); p.col = done ? 1 : 0; }
  const color = paintGround(L, props), far = paintFar(L);
  const [now, ng] = mk(LW, LH);
  ng.setTransform(1, 0, 0, 1, 0, 0); ng.drawImage(done ? color : faded(color, k), 0, 0);
  return { id, L, props, color, far, farF: done ? null : faded(far, k), now, ng, hue: done ? 1 : 0 };
}
