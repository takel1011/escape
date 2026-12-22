// ゲーム本体
const $ = id => document.getElementById(id);
const cv = $('view'), cx = cv.getContext('2d');
const calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
const KEY = 'iro-ehon-1';
let VW = 960, VH = 540, SC = 1, W = 0, H = 0;
let mode = 'load', scene = null, T = 0, shake = 0, stopT = 0, hitstop = 0;
let foes = [], shots = [], marks = [], parts = [], nums = [], reveals = [], motes = [], waves = [], treasure = null, boss = null;
let total = 0, left = 0, bossOut = false;
const cam = { x: 0, y: 0 };
const fresh = () => ({ lv: 1, xp: 0, items: [], placed: {}, cleared: [], seen: {}, skills: ['ring'], skill: 'ring', atk: 0, hp: 0, wind: 0 });
let sv = fresh();
const save = () => { try { localStorage.setItem(KEY, JSON.stringify(sv)); } catch { } };
const load = () => { try { return JSON.parse(localStorage.getItem(KEY)); } catch { return null; } };
const h = { x: 0, y: 0, dx: 1, dy: 0, flip: 1, hp: 100, ink: 0, step: 0, atk: 0, atkLen: .28, combo: 0, roll: 0, inv: 0, hurt: 0, buf: 0, cool: 0 };
const maxHp = () => 100 + (sv.lv - 1) * 12 + sv.hp, power = () => 10 + sv.lv * 3 + sv.atk, need = () => 40 + sv.lv * 34;

function resize() {
  W = innerWidth; H = innerHeight; const d = Math.min(devicePixelRatio || 1, 2);
  cv.width = W * d; cv.height = H * d;
  if (W >= H) { VH = 690; VW = VH * W / H; if (VW > 1500) { VW = 1500; VH = VW * H / W; } } else { VW = 460; VH = Math.min(1020, VW * H / W); VW = VH * W / H; }
  SC = cv.height / VH; if (mode === 'map') openMap();
}
addEventListener('resize', resize);

// ---- 入力 ----
const keys = {}, KM = { ArrowLeft: 'l', KeyA: 'l', ArrowRight: 'r', KeyD: 'r', ArrowUp: 'u', KeyW: 'u', ArrowDown: 'd', KeyS: 'd' };
const joy = { on: null, x: 0, y: 0 };
addEventListener('keydown', e => {
  if (mode === 'title' || mode === 'map') { if (e.code === 'Escape' && mode === 'map') enter('home'); return; }
  if (KM[e.code]) { keys[KM[e.code]] = 1; e.preventDefault(); }
  if (e.repeat) return;
  if (/^(KeyJ|KeyZ|Enter|KeyE)$/.test(e.code)) { e.preventDefault(); act(); }
  if (/^(KeyK|KeyX)$/.test(e.code)) skill();
  if (/^(KeyL|Space|ShiftLeft)$/.test(e.code)) { e.preventDefault(); talking ? act() : roll(); }
  if (e.code === 'KeyQ') cycle();
});
addEventListener('keyup', e => { if (KM[e.code]) keys[KM[e.code]] = 0; });
addEventListener('blur', () => { for (const k in keys) keys[k] = 0; });
addEventListener('pointerdown', e => { if (e.pointerType === 'touch' && !document.body.classList.contains('touch')) { document.body.classList.add('touch'); ui(); } Sound.start(); }, true);
if (matchMedia('(pointer:coarse)').matches) document.body.classList.add('touch');
cv.addEventListener('pointerdown', e => {
  if (mode !== 'play' || talking) return;
  if (e.pointerType === 'mouse') return act();
  if (e.clientX < W * .55 && joy.on === null) { joy.on = e.pointerId; joy.ox = e.clientX; joy.oy = e.clientY; cv.setPointerCapture(e.pointerId); $('stick').style.cssText = `left:${e.clientX - 60}px;top:${e.clientY - 60}px;bottom:auto`; }
});
cv.addEventListener('pointermove', e => { if (e.pointerId !== joy.on) return; const x = e.clientX - joy.ox, y = e.clientY - joy.oy, d = Math.hypot(x, y), k = Math.min(1, 46 / (d || 1)); joy.x = d < 9 ? 0 : x * k / 46; joy.y = d < 9 ? 0 : y * k / 46; $('stick').firstChild.style.transform = `translate(${x * k}px,${y * k}px)`; });
const joyEnd = e => { if (e.pointerId === joy.on) { joy.on = null; joy.x = joy.y = 0; $('stick').style.cssText = ''; $('stick').firstChild.style.transform = ''; } };
cv.addEventListener('pointerup', joyEnd); cv.addEventListener('pointercancel', joyEnd);
const press = (id, f) => $(id).addEventListener('pointerdown', e => { e.preventDefault(); f(); });
press('bAtk', () => act()); press('bRoll', () => roll());
let hold; $('bSkill').addEventListener('pointerdown', () => { hold = setTimeout(() => { hold = null; cycle(); }, 420); });
$('bSkill').addEventListener('pointerup', () => { if (hold) { clearTimeout(hold); hold = null; skill(); } });
$('skillKey').onclick = e => { cycle(); e.target.blur(); };
$('mute').onclick = e => { Sound.start(); e.target.textContent = Sound.toggle() ? '音 切' : '音 入'; e.target.blur(); };
$('toMap').onclick = e => { e.target.blur(); if (mode === 'play' && !talking) { if (!sv.items.length) return talk(STORY.home0.slice(0, 1)); goMap(); } };

// ---- 会話 ----
let talking = null;
function talk(lines, done) { talking = { lines, i: 0, n: 0, done }; $('talk').hidden = false; ui(); showLine(); }
function showLine() { const [w, s] = talking.lines[talking.i]; $('who').textContent = w; $('say').textContent = ''; talking.n = 0; talking.s = s; }
function nextLine() {
  if (talking.n < talking.s.length) { talking.n = 999; $('say').textContent = talking.s; return; }
  if (++talking.i < talking.lines.length) return showLine();
  const d = talking.done; talking = null; $('talk').hidden = true; ui(); d && d();
}
$('talk').onclick = nextLine;

function banner(a, b = '') { const e = $('banner'); e.children[0].textContent = a; e.children[1].textContent = b; e.classList.add('on'); clearTimeout(banner.t); banner.t = setTimeout(() => e.classList.remove('on'), 2600); }

// ---- 画面の切りかえ ----
function cover(f, msg = '絵の具を といています') { $('cover').firstElementChild.textContent = msg; $('cover').classList.add('on'); const prev = mode; mode = 'load'; setTimeout(() => { mode = prev; f(); $('cover').classList.remove('on'); }, 480); }
function enter(id, title) {
  if (mode === 'load') return;
  cover(() => {
    scene = null; const done = id === 'home' || sv.cleared.includes(id); scene = buildLand(id, done);
    foes = []; shots = []; marks = []; parts = []; nums = []; reveals = []; waves = []; treasure = boss = null; bossOut = done; stopT = 0; hitstop = 0;
    Object.assign(h, { x: id === 'home' ? 1130 : 150, y: id === 'home' ? 690 : pathY(150), dx: 1, dy: 0, flip: 1, hp: maxHp(), atk: 0, roll: 0, inv: 0, hurt: 0, moving: false, back: false });
    if (!done) { scene.L.foes.forEach(([x, y, k]) => spawn(k, x, y)); paintAt(h.x + 40, h.y, 230); }
    total = left = foes.length;
    motes = Array.from({ length: 46 }, () => ({ x: Math.random() * VW, y: Math.random() * VH, s: .8 + Math.random() * 2.6, p: Math.random() * 9 }));
    mode = title ? 'title' : 'play'; cam.hard = false; cam.ease = 0; cam.show = title || calm ? 0 : 2.6; camera(1); $('map').hidden = true; mode = title ? 'title' : 'play';
    if (!title) { Sound.play(scene.L.song); banner(scene.L.name, scene.L.sub); } ui();
  });
}
function goMap() { cover(() => { scene = null; openMap(); }, '頁を めくっています'); }

// ---- 戦い ----
let uid = 0;
const ST = { blot: [34, 9, 24, 9], moth: [24, 8, 22, 11], nib: [48, 13, 26, 14], crab: [430, 16, 66, 120], jelly: [430, 16, 66, 120], owl: [450, 17, 62, 130], blank: [620, 18, 84, 300] };
function spawn(kind, x, y) {
  const d = sv.cleared.length, [hp, dmg, rad, xp] = ST[kind], isB = kind in BOSSES;
  const e = { id: ++uid, kind, x, y, hx: x, hy: y, z: 0, hp: hp * (isB ? 2.3 : 1.5) * (1 + d * .6), dmg: dmg * 1.5 * (1 + d * .32), rad, xp: xp * (1 + d * .35), st: 'idle', tm: .5 + Math.random(), vx: 0, vy: 0, kx: 0, ky: 0, flash: 0, flip: -1, boss: isB, pat: 0 };
  e.max = e.hp; foes.push(e); return e;
}
const foeDist = (e, x, y) => Math.hypot(e.x - x, (e.y - y) * 1.35);
function hitFoe(e, dmg, x, y, kb = 210) {
  if (e.hp <= 0) return;
  dmg = Math.round(dmg * (.88 + Math.random() * .24)); e.hp -= dmg; e.flash = .12; h.ink = Math.min(100, h.ink + (7 + sv.wind * 4));
  const d = Math.hypot(e.x - x, e.y - y) || 1; if (!e.boss) { e.kx = (e.x - x) / d * kb; e.ky = (e.y - y) / d * kb * .7; if (e.st !== 'go') { e.st = 'rest'; e.tm = .35; } }
  nums.push({ x: e.x + (Math.random() - .5) * 20, y: e.y - (e.z || 0) - e.rad * 1.6, s: dmg, t: .8, c: '#fff6df' }); burst(e.x, e.y - 24, 9); hitstop = .05; Sound.fx('hit');
  if (e.hp <= 0) killFoe(e);
}
function killFoe(e) {
  burst(e.x, e.y - 20, e.boss ? 90 : 26, 1.6); gain(e.xp);
  if (e.boss) return bossDown(e);
  paintAt(e.x, e.y, 300); Sound.fx('bloom');
  if (e.minion) return;
  left--; if (Math.random() < .4) parts.push({ kind: 'heal', x: e.x, y: e.y, t: 9 });
  if (left <= 0 && !bossOut) { bossOut = true; setTimeout(callBoss, 1100); } ui();
}
function callBoss() {
  if (!scene || mode !== 'play') return; if (talking) return setTimeout(callBoss, 300);
  const x = clamp(h.x + (h.x > 1300 ? -330 : 330), 200, 2200); boss = spawn(scene.L.boss, x, clamp(pathY(x), 640, 860)); boss.st = 'drop'; boss.z = 620; boss.tm = 1;
  Sound.play('boss'); banner(BOSSES[boss.kind], 'わすれられた ぬし'); $('bossName').textContent = BOSSES[boss.kind]; ui();
}
function bossDown(e) {
  shake = calm ? 0 : 14; hitstop = .25; shots = []; marks = []; foes.forEach(f => { if (f !== e && f.hp > 0) { f.hp = 0; burst(f.x, f.y - 20, 20); } });
  boss = null; if (!calm) { cam.show = 3; cam.hard = true; } Sound.play(scene.L.song); Sound.fx('level'); paintAt(e.x, e.y, 2700, 900); treasure = { x: clamp(e.x, 120, 2280), y: clamp(e.y, 620, 880), t: 0 }; ui();
}
function finish() {
  const id = scene.id, first = !sv.cleared.includes(id); treasure = null; if (!first) return; sv.cleared.push(id);
  const slot = +Object.keys(sv.placed).find(k => sv.placed[k] === id), aff = SLOTS[slot][0];
  if (aff === 'sun') sv.atk += 4; else if (aff === 'water') sv.hp += 30; else sv.wind++;
  let L = STORY.got[id].concat(id === 'root' ? [] : [['', `土地の祝福「${AFF[aff][0]}」\n${AFF[aff][1]}`]]);
  const give = { forest: ['tea', 'cove', 'hill'], cove: ['moon'], hill: ['stop'] }[id];
  if (give) { sv.skills.push(give[0]); sv.skill = give[0]; sv.items.push(...give.slice(1)); }
  if (['cove', 'hill'].every(k => sv.cleared.includes(k)) && !sv.items.includes('root')) { sv.items.push('root'); L = L.concat(STORY.got.seed); }
  h.hp = maxHp(); save(); Sound.fx('bloom'); talk(L, () => { if (id === 'root') { banner('おしまい', 'あそんでくれて ありがとう'); } else banner('色が もどった', '「地図」で つぎの頁へ'); });
}
function gain(x) { sv.xp += x; while (sv.xp >= need()) { sv.xp -= need(); sv.lv++; h.hp = maxHp(); nums.push({ x: h.x, y: h.y - 110, s: 'レベルアップ', t: 1.6, c: '#ffe07a' }); Sound.fx('level'); burst(h.x, h.y - 40, 40); } save(); }
function hurt(d, x, y) {
  if (h.inv > 0 || h.roll > 0 || talking || h.hp <= 0) return;
  d = Math.round(d); h.hp -= d; h.inv = .95; h.hurt = .3; const a = Math.atan2(h.y - y, h.x - x); h.kx = Math.cos(a) * 260; h.ky = Math.sin(a) * 180;
  shake = calm ? 0 : 6; nums.push({ x: h.x, y: h.y - 90, s: d, t: .8, c: '#ff8a78' }); Sound.fx('hurt');
  if (h.hp <= 0) { h.hp = 0; mode = 'down'; setTimeout(() => cover(() => { mode = 'play'; h.hp = maxHp(); h.x = 150; h.y = pathY(150); h.inv = 2; h.kx = h.ky = 0; shots = []; marks = []; if (boss) { boss.hp = boss.max; boss.x = 700; boss.y = 760; boss.z = 0; boss.st = 'idle'; boss.tm = 2; } cam.show = 0; camera(1); ui(); }, 'ランタが 呼んでいる……'), 900); }
}
function near() { if (!scene) return null; const n = NPCS[scene.id]; if (n && Math.hypot(h.x - n[1], h.y - n[2]) < 95) return 'npc'; if (scene.id === 'home' && Math.hypot(h.x - 1850, h.y - 690) < 90) return 'sign'; return null; }
function act() {
  if (talking) return nextLine(); if (mode !== 'play' || h.hp <= 0) return;
  const n = near(); if (n && !foes.some(e => e.hp > 0 && foeDist(e, h.x, h.y) < 200)) { if (n === 'sign') return sv.items.length ? goMap() : talk([['', '「頁のはし」\nさきに、ランタと 話してみよう。']]); return chat(); }
  if (h.atk > 0) h.buf = .25; else swing();
}
function chat() {
  const id = scene.id; h.flip = NPCS[id][1] > h.x ? 1 : -1;
  if (id === 'home') { if (!sv.items.length) return talk(STORY.home0, () => { sv.items.push('forest'); save(); ui(); Sound.fx('bloom'); }); const c = sv.cleared.length; return talk(STORY[c === 0 ? 'home1' : c === 1 ? 'home2' : c === 2 ? 'home3' : c === 3 ? 'home4' : 'home5']); }
  talk(STORY[sv.cleared.includes(id) ? id + 'C' : id]);
}
const PAINTS = ['#4db6c4', '#f7b84b', '#ef6f7d', '#8b77d8'];
function swing() {
  if (h.roll > 0) return; h.combo = h.cool > 0 ? (h.combo + 1) % 3 : 0; h.atkLen = h.combo === 2 ? .36 : .26; h.atk = h.atkLen; h.cool = .6; h.done = new Set(); h.painted = false; h.paint = PAINTS[(Math.random() * 4) | 0]; Sound.fx('swing');
  let b = null, bd = 190; for (const e of foes) if (e.hp > 0) { const d = foeDist(e, h.x, h.y) - e.rad * .6; if (d < bd) { bd = d; b = e; } }
  if (b) { const a = Math.atan2(b.y - h.y, b.x - h.x); h.dx = Math.cos(a); h.dy = Math.sin(a); if (Math.abs(h.dx) > .15) h.flip = Math.sign(h.dx); h.back = h.dy < -.75; }
}
function roll() { if (mode !== 'play' || talking || h.roll > 0 || h.rcd > 0) return; h.roll = .36; h.rcd = .5; h.atk = 0; const m = move(); if (m[0] || m[1]) { const d = Math.hypot(...m); h.dx = m[0] / d; h.dy = m[1] / d; } Sound.fx('swing'); }
function cycle() { if (sv.skills.length < 2) return; sv.skill = sv.skills[(sv.skills.indexOf(sv.skill) + 1) % sv.skills.length]; banner(SKILLS[sv.skill], SKILL_NOTE[sv.skill]); Sound.fx('ui'); save(); ui(); }
function skill() {
  if (mode !== 'play' || talking || h.ink < 50 || h.roll > 0) return; h.ink -= 50; Sound.fx('skill'); h.inv = Math.max(h.inv, .5); const k = sv.skill;
  if (k === 'ring') { waves.push({ x: h.x, y: h.y, r: 10, max: 190, seen: new Set() }); paintAt(h.x, h.y, 210); }
  if (k === 'tea') { const v = Math.round(maxHp() * .45); h.hp = Math.min(maxHp(), h.hp + v); nums.push({ x: h.x, y: h.y - 100, s: '+' + v, t: 1, c: '#c9f59b' }); burst(h.x, h.y - 40, 30); }
  if (k === 'moon') for (const o of [-.22, 0, .22]) { const a = Math.atan2(h.dy, h.dx) + o; shots.push({ x: h.x, y: h.y, vx: Math.cos(a) * 520, vy: Math.sin(a) * 420, t: .9, mine: true, seen: new Set() }); }
  if (k === 'stop') { stopT = 4.2; waves.push({ x: h.x, y: h.y, r: 10, max: 420, seen: new Set(), soft: true }); }
}
function burst(x, y, n, k = 1) { for (let i = 0; i < n && parts.length < 420; i++) { const a = Math.random() * TAU, v = (50 + Math.random() * 190) * k; parts.push({ kind: 'dab', x, y, z: 0, vx: Math.cos(a) * v, vy: Math.sin(a) * v * .7 - 70, t: .5 + Math.random() * .7, s: 2 + Math.random() * 5, c: ['#4db6c4', '#f7b84b', '#ef6f7d', '#8b77d8', '#a9d86a', '#fff3d0'][i % 6] }); } }
// 色をぬりもどす
function paintAt(x, y, max, spd = 380) { if (scene.farF && reveals.length < 26) reveals.push({ x, y, r: max * .15, max, spd, end: 14, p: Array.from({ length: 18 }, () => .86 + Math.random() * .28) }); }
function runReveals(dt) {
  const g = scene.ng;
  for (const v of reveals) {
    if (v.r < v.max) v.r += v.spd * dt * (v.max > 1000 ? 1.8 : 1); else { v.end--; v.r += 100 * dt; }
    g.save(); g.setTransform(PS, 0, 0, PS, 0, 0); g.beginPath(); smooth(g, v.p.map((d, i) => [v.x + Math.cos(i * TAU / 18) * v.r * d, v.y + Math.sin(i * TAU / 18) * v.r * d * .66])); g.clip(); g.globalAlpha = v.r < v.max ? .3 : .12;
    const x0 = clamp(v.x - v.r * 1.2, 0, LW), x1 = clamp(v.x + v.r * 1.2, 0, LW), y0 = clamp(v.y - v.r * .8, 0, LH), y1 = clamp(v.y + v.r * .8, 0, LH), w = x1 - x0, q = y1 - y0;
    if (w > 1 && q > 1) g.drawImage(scene.color, x0 * PS, y0 * PS, w * PS, q * PS, x0, y0, w, q); g.restore();
    for (const p of scene.props) if (!p.lit && Math.hypot(p.x - v.x, (p.y - v.y) * 1.4) < v.r + (p.rad || 40) * .5) p.lit = true;
  }
  reveals = reveals.filter(v => v.end > 0);
}

function move() { if (cam.hard) return [0, 0]; let x = (keys.r || 0) - (keys.l || 0) + joy.x, y = (keys.d || 0) - (keys.u || 0) + joy.y; const d = Math.hypot(x, y); return d > 1 ? [x / d, y / d] : [x, y]; }
function collide(o, pad = 14) {
  for (const p of scene.props) if (p.rad) push(o, p.x, p.y, p.rad + pad, p.rad * .3 + pad * .6);
  for (const [x, y, a, b] of scene.L.ponds || []) push(o, x, y, a + pad, b + pad * .6);
  o.x = clamp(o.x, 30, LW - 30); o.y = clamp(o.y, rimY(o.x) + 40, 945);
}
function push(o, x, y, a, b) { const u = (o.x - x) / a, v = (o.y - y) / b, d = Math.hypot(u, v); if (d < 1) { if (d < .01) { o.y = y + b; return; } o.x = x + u / d * a; o.y = y + v / d * b; } }

function update(dt) {
  if (talking) { if (talking.n < talking.s.length) { const p = talking.n | 0; talking.n += dt * 34; if ((talking.n | 0) > p) { $('say').textContent = talking.s.slice(0, talking.n | 0); if ((talking.n | 0) % 3 === 0) Sound.fx('talk'); } } }
  if (reveals.length) runReveals(dt);
  for (const p of scene.props) if (p.lit && p.col < 1) p.col = Math.min(1, p.col + dt * 1.8);
  const goal = scene.farF ? (sv.cleared.includes(scene.id) || treasure ? 1 : (total - left) / total * .55) : 1; scene.hue += (goal - scene.hue) * Math.min(1, dt * 1.6);
  updateParts(dt); shake = Math.max(0, shake - dt * 26);
  if (mode !== 'play' || talking) { h.moving = false; camera(dt * 4, dt); return; }
  if (hitstop > 0) { hitstop -= dt; return; }
  for (const k of ['inv', 'hurt', 'cool', 'buf', 'rcd']) h[k] = Math.max(0, (h[k] || 0) - dt);
  // 主人公
  const [mx, my] = move(); h.moving = !!(mx || my) && h.atk <= 0;
  if (h.roll > 0) { h.roll -= dt; h.x += h.dx * 430 * dt; h.y += h.dy * 330 * dt; }
  else if (h.atk > 0) {
    h.atk -= dt; const p = 1 - h.atk / h.atkLen; h.x += h.dx * 70 * dt; h.y += h.dy * 50 * dt;
    if (p > .22 && !h.painted) { h.painted = true; if (scene.farF) paintAt(h.x + h.dx * 62, h.y + h.dy * 44, 78, 500); }
    if (p > .2 && p < .85) for (const e of foes) if (e.hp > 0 && !h.done.has(e) && (e.z || 0) < 90) { const d = foeDist(e, h.x, h.y); if (d < 92 + e.rad * .8 + (h.combo === 2 ? 18 : 0) && ((e.x - h.x) * h.dx + (e.y - h.y) * h.dy > -e.rad * .7)) { h.done.add(e); hitFoe(e, power() * (h.combo === 2 ? 1.7 : 1), h.x, h.y, h.combo === 2 ? 380 : 190); } }
    if (h.atk <= 0 && h.buf > 0) { h.buf = 0; swing(); }
  } else if (h.moving) { h.x += mx * 205 * dt; h.y += my * 160 * dt; const d = Math.hypot(mx, my); h.dx = mx / d; h.dy = my / d; if (Math.abs(mx) > .15) h.flip = Math.sign(mx); h.back = my < -.4 && Math.abs(mx) < .75; h.step += dt * 12; }
  h.x += (h.kx || 0) * dt; h.y += (h.ky || 0) * dt; h.kx = (h.kx || 0) * Math.exp(-dt * 7); h.ky = (h.ky || 0) * Math.exp(-dt * 7);
  collide(h); const np = NPCS[scene.id]; if (np) push(h, np[1], np[2], 36, 20);
  stopT = Math.max(0, stopT - dt);
  for (const e of foes) { e.flash = Math.max(0, e.flash - dt); if (e.hp > 0) { if (stopT <= 0 || e.st === 'drop') foeAI(e, dt * (e.boss || stopT <= 0 ? 1 : 0)); e.x += e.kx * dt; e.y += e.ky * dt; e.kx *= Math.exp(-dt * 7); e.ky *= Math.exp(-dt * 7); if ((e.z || 0) < 5) collide(e, e.rad * .5); } }
  foes = foes.filter(e => e.hp > 0);
  for (const s of shots) { if (!s.mine && stopT > 0) continue; s.t -= dt; s.x += s.vx * dt; s.y += s.vy * dt; if (s.mine) { for (const e of foes) if (!s.seen.has(e) && foeDist(e, s.x, s.y) < e.rad + 32) { s.seen.add(e); hitFoe(e, power() * 1.5, s.x, s.y); } } else if (Math.hypot(s.x - h.x, (s.y - h.y) * 1.3) < 23) { hurt(s.d, s.x, s.y); s.t = 0; } }
  shots = shots.filter(s => s.t > 0);
  for (const m of marks) { if (stopT > 0) break; m.t -= dt; if (m.t <= 0) { burst(m.x, m.y - 6, 12); if (Math.hypot((h.x - m.x) / m.r, (h.y - m.y) / (m.r * .6)) < 1) hurt(m.d, m.x, m.y); } } marks = marks.filter(m => m.t > 0);
  for (const w of waves) { w.r += 620 * dt; if (!w.soft) for (const e of foes) if (!w.seen.has(e) && foeDist(e, w.x, w.y) < w.r + e.rad * .5) { w.seen.add(e); hitFoe(e, power() * 2.3, w.x, w.y, 420); } } waves = waves.filter(w => w.r < w.max);
  if (treasure) { treasure.t += dt; if (treasure.t > 1.4 && Math.hypot(h.x - treasure.x, h.y - treasure.y) < 56) finish(); }
  camera(dt * 5, dt); hudTick();
}
function foeAI(e, dt) {
  const dx = h.x - e.x, dy = h.y - e.y, d = Math.hypot(dx, dy) || 1, a = Math.atan2(dy, dx); e.tm -= dt;
  if (e.st !== 'go' && Math.abs(dx) > 8) e.flip = Math.sign(dx);
  e.sq = e.st === 'tell' ? .13 + Math.sin(T * 40) * .02 : e.sq * .85 || 0;
  if (e.boss) return bossAI(e, dt, a, d);
  const go = (v, k = 1) => { e.x += Math.cos(a) * v * k * dt; e.y += Math.sin(a) * v * k * .8 * dt; };
  if (e.st === 'idle') {
    if (d > 340) { e.x += Math.sin(T * .7 + e.id) * 16 * dt; if (e.kind === 'blot') e.z = Math.abs(Math.sin(T * 3 + e.id)) * 5; return; }
    if (e.kind === 'moth') { go(d > 190 ? 85 : -60); e.x += Math.cos(T * 1.6 + e.id) * 55 * dt; e.y += Math.sin(T * 2.1 + e.id) * 38 * dt; if (e.tm <= 0) { e.st = 'tell'; e.tm = .5; } }
    else { go(e.kind === 'blot' ? 74 : 52); e.z = e.kind === 'blot' ? Math.abs(Math.sin(T * 6 + e.id)) * 13 : 0; if (e.tm <= 0 && d < (e.kind === 'blot' ? 105 : 250)) { e.st = 'tell'; e.tm = e.kind === 'blot' ? .48 : .65; e.z = 0; } }
  } else if (e.st === 'tell') {
    if (e.tm <= 0) { if (e.kind === 'moth') { shots.push({ x: e.x, y: e.y, vx: Math.cos(a) * 215, vy: Math.sin(a) * 180, t: 3, d: e.dmg }); e.st = 'rest'; e.tm = 1.6; } else { e.st = 'go'; e.tm = e.kind === 'blot' ? .34 : .75; e.vx = Math.cos(a) * 370; e.vy = Math.sin(a) * 280; } }
  } else if (e.st === 'go') {
    e.x += e.vx * dt; e.y += e.vy * dt; if (e.kind === 'blot') e.z = Math.sin(clamp(e.tm / .34, 0, 1) * Math.PI) * 26; if (foeDist(e, h.x, h.y) < e.rad + 15) hurt(e.dmg, e.x, e.y); if (e.tm <= 0) { e.st = 'rest'; e.tm = .95; e.z = 0; }
  } else if (e.tm <= 0) { e.st = 'idle'; e.tm = .3 + Math.random() * .6; }
}
const PATS = { crab: ['dash', 'slam', 'rain'], jelly: ['ring', 'rain', 'summon', 'slam'], owl: ['dash', 'ring', 'rain', 'dash'], blank: ['slam', 'ring', 'summon', 'dash', 'rain'] };
function bossAI(e, dt, a, d) {
  const mad = e.hp < e.max * .5, k = mad ? .75 : 1;
  if (e.st === 'drop') { e.z = Math.max(0, e.z - 900 * dt); if (e.z <= 0) { slam(e, 0); e.st = 'idle'; e.tm = 1.1; } return; }
  if (e.st === 'idle') { if (d > 110) { e.x += Math.cos(a) * 66 * dt; e.y += Math.sin(a) * 50 * dt; } if (e.tm <= 0) { e.act = PATS[e.kind][e.pat++ % PATS[e.kind].length]; e.st = 'tell'; e.tm = .8 * k; e.tx = h.x; e.ty = h.y; e.a = a; if (e.act === 'slam') marks.push({ x: h.x, y: h.y, r: 118, t: (.8 + .6) * k, T: 1.4 * k, d: 0 }); } }
  else if (e.st === 'tell') {
    if (e.tm > 0) return; const n = sv.cleared.length;
    if (e.act === 'dash') { e.st = 'go'; e.tm = .62; e.vx = Math.cos(e.a) * 640; e.vy = Math.sin(e.a) * 480; return; }
    if (e.act === 'slam') { e.st = 'jump'; e.tm = e.jt = .6 * k; e.sx = e.x; e.sy = e.y; return; }
    if (e.act === 'ring') for (let r = 0; r < (mad ? 2 : 1); r++) for (let i = 0; i < 12; i++) { const b = i * TAU / 12 + r * .26, v = 185 - r * 55; shots.push({ x: e.x, y: e.y - 6, vx: Math.cos(b) * v, vy: Math.sin(b) * v * .8, t: 3.4, d: e.dmg * .8 }); }
    if (e.act === 'rain') for (let i = 0; i < (mad ? 10 : 7); i++) { const s = i ? 210 : 0, t = 1 + i * .1; marks.push({ x: h.x + (Math.random() - .5) * 2 * s, y: clamp(h.y + (Math.random() - .5) * 1.4 * s, 480, 940), r: 54, t, T: t, d: e.dmg, rain: true }); }
    if (e.act === 'summon') { if (foes.length < 5) for (const s of [-1, 1]) { const m = spawn(n > 1 && s > 0 ? 'moth' : 'blot', e.x + s * 110, e.y + 30); m.minion = true; m.hp = m.max *= .7; } }
    e.st = 'rest'; e.tm = 1.3 * k;
  } else if (e.st === 'go') { e.x += e.vx * dt; e.y += e.vy * dt; if (foeDist(e, h.x, h.y) < e.rad + 18) hurt(e.dmg, e.x, e.y); if (e.tm <= 0) { e.st = 'rest'; e.tm = 1.4 * k; } }
  else if (e.st === 'jump') { const p = clamp(1 - e.tm / e.jt, 0, 1); e.x = lerp(e.sx, e.tx, p); e.y = lerp(e.sy, e.ty, p); e.z = Math.sin(p * Math.PI) * 230; if (p >= 1) { e.z = 0; slam(e, e.dmg * 1.15); e.st = 'rest'; e.tm = 1.5 * k; } }
  else if (e.tm <= 0) { e.st = 'idle'; e.tm = 1.1 * k; }
}
function slam(e, d) { shake = calm ? 0 : 12; Sound.fx('slam'); burst(e.x, e.y, 30, 1.4); e.sq = .25; if (d && Math.hypot((h.x - e.x) / 122, (h.y - e.y) / 76) < 1) hurt(d, e.x, e.y); }
function updateParts(dt) {
  for (const p of parts) { p.t -= dt; if (p.kind === 'heal') { if (Math.hypot(p.x - h.x, p.y - h.y) < 42 && h.hp > 0) { p.t = 0; const v = Math.round(maxHp() * .14); h.hp = Math.min(maxHp(), h.hp + v); nums.push({ x: h.x, y: h.y - 95, s: '+' + v, t: .8, c: '#c9f59b' }); Sound.fx('pick'); } } else { p.x += p.vx * dt; p.y += p.vy * dt; p.vy += 260 * dt; p.vx *= .98; } }
  parts = parts.filter(p => p.t > 0); for (const n of nums) { n.t -= dt; n.y -= 38 * dt; } nums = nums.filter(n => n.t > 0);
}
function camera(k, dt = 0) {
  // 土地に入った時と色がもどった時は、景色をひと目見わたす
  if (cam.show > 0) { cam.show -= dt; if (!cam.hard && dt && (joy.x || joy.y || keys.l || keys.r || keys.u || keys.d)) cam.show = 0; if (cam.show <= 0) { cam.hard = false; cam.ease = 1.5; } }
  if (cam.ease > 0) { cam.ease -= dt; k *= .5; }
  const see = cam.show > 0;
  const tx = clamp((mode === 'title' ? 1130 + (calm ? 0 : Math.sin(T * .12) * 160) : see ? 1150 : h.x + h.dx * 40) - VW / 2, 0, LW - VW), ty = VH > LH ? (LH - VH) / 2 : clamp((mode === 'title' ? 300 : see ? 300 : h.y - 20) - VH * (see || mode === 'title' ? .5 : .7), -70, LH - VH); k = Math.min(1, k); cam.x += (tx - cam.x) * k; cam.y += (ty - cam.y) * k;
}

// ---- 描画 ----
const [glowC] = (() => { const [c, g] = mk(128, 128, 1); const q = g.createRadialGradient(64, 64, 0, 64, 64, 64); q.addColorStop(0, 'rgba(255,205,120,.75)'); q.addColorStop(.4, 'rgba(255,170,80,.25)'); q.addColorStop(1, 'rgba(255,150,60,0)'); g.fillStyle = q; g.fillRect(0, 0, 128, 128); return [c]; })();
function light(g, x, y, r, al) { g.save(); g.globalCompositeOperation = 'lighter'; g.globalAlpha = al * (.88 + Math.sin(T * 3 + x) * .12); g.drawImage(glowC, x - r, y - r, r * 2, r * 2); g.restore(); }
function drawProp(g, p) {
  const s = p.s, x = p.x - s.ax, y = p.y - s.ay; if (x > cam.x + VW || x + s.w < cam.x || y > cam.y + VH || y + s.h < cam.y) return;
  const hid = h.y < p.y - 4 && p.y - h.y < s.h * .75 && Math.abs(h.x - p.x) < s.w * .36 && mode !== 'title'; p.al = lerp(p.al ?? 1, hid ? .4 : 1, .12);
  if (p.f && p.col < 1) { g.globalAlpha = p.al; g.drawImage(p.f, x, y, s.w, s.h); } if (p.col > 0) { g.globalAlpha = p.al * p.col; g.drawImage(s.c, x, y, s.w, s.h); } g.globalAlpha = 1;
  if (s.spin) { g.save(); g.translate(p.x, p.y + s.spin.y); g.rotate(T * .5 * p.col + p.x); s.spin.f ??= faded(s.spin.c.c, .35); g.globalAlpha = p.al; g.drawImage(p.col > .5 ? s.spin.c.c : s.spin.f, -105, -105, 210, 210); g.restore(); }
  if (p.col > .3) { if (p.tag === 'lamp') light(g, p.x + 36, p.y - 100, 90, p.col); if (p.tag === 'glow' && scene.id === 'home') for (const [a, b] of [[-278, -258], [-198, -228], [-138, -302], [162, -298], [217, -232], [287, -288], [-62, -182], [56, -212]]) light(g, p.x + a, p.y + b, 62, .9); if (p.tag === 'moon') light(g, p.x - 60, p.y - 240, 330, .42 * p.col); if (p.tag === 'pot') { light(g, p.x - 46, p.y - 186, 60, p.col); light(g, p.x + 42, p.y - 180, 60, p.col); } }
  if (p.tag === 'pot') { // 注ぎ口から落ちつづけるお茶
    const c = p.col > .5 ? ['#7c3430', '#c9702f', '#ffc56c'] : ['#8c827c', '#bdb2a2', '#e6dcc8'], X = p.x - 312, Y = p.y - 272, E = 688;
    for (const [i, w] of [[0, 22], [1, 17], [2, 5]]) { g.strokeStyle = c[i]; g.lineWidth = w; g.beginPath(); g.moveTo(X + 10, Y); g.quadraticCurveTo(X - 14, Y + 20, X - 12 + (i === 2 ? -3 : 0), Y + 110); g.lineTo(X - 10, E); g.stroke(); }
    g.fillStyle = '#ffe6ae'; for (let i = 0; i < 9; i++) { const k = (T * 1.3 + i / 9) % 1; g.globalAlpha = .7; g.fillRect(X - 17 + (i * 7) % 13, Y + 60 + k * (E - Y - 70), 2.2, 24); } for (let i = 0; i < 4; i++) { const k = (T * .8 + i / 4) % 1; g.globalAlpha = 1 - k; g.strokeStyle = '#ffe6ae'; g.lineWidth = 2; g.beginPath(); g.ellipse(X - 10, E, 12 + k * 60, 4 + k * 18, 0, 0, TAU); g.stroke(); } g.globalAlpha = 1;
  }
}
function drawSwoosh(g) {
  if (h.atk <= 0) return; const p = 1 - h.atk / h.atkLen, e = 1 - (1 - p) ** 3, a = Math.atan2(h.dy * .8, h.dx), s = h.combo % 2 ? -1 : 1, R = h.combo === 2 ? 88 : 72;
  g.save(); g.translate(h.x, h.y - 28); g.scale(1, .82); g.globalAlpha = Math.min(1, (1 - p) * 2.4);
  for (let i = 0; i < 9; i++) { const st = a - s * 2.1 + s * i * .03, en = a - s * 2.1 + s * e * (3.9 - i * .1); g.strokeStyle = i === 1 ? '#fffbe6' : i > 6 ? INK : h.paint; g.lineWidth = i === 0 ? 13 : 3.5; g.globalAlpha = Math.min(1, (1 - p) * 2.4) * (i ? .8 : .55); g.beginPath(); g.arc(0, 0, R - 14 + i * 4, st + (en - st) * Math.max(0, p * 1.3 - .3), en, s < 0); g.stroke(); }
  g.restore();
}
function draw() {
  const g = cx; g.setTransform(SC, 0, 0, SC, 0, 0); g.lineCap = g.lineJoin = 'round';
  const sx = (Math.random() - .5) * shake, sy = (Math.random() - .5) * shake, L = scene.L;
  const fx = -cam.x * (1700 - VW) / (LW - VW), fy = -(cam.y + 70) * .6 - 10; g.fillStyle = L.ground[2]; g.fillRect(0, 0, VW, VH);
  g.drawImage(scene.far, fx, fy, 1700, 600); if (scene.farF && scene.hue < .99) { g.globalAlpha = 1 - scene.hue; g.drawImage(scene.farF, fx, fy, 1700, 600); g.globalAlpha = 1; }
  g.translate(-cam.x + sx, -cam.y + sy);
  const y0 = Math.max(0, cam.y), y1 = Math.min(LH, cam.y + VH); g.drawImage(scene.now, cam.x * PS, y0 * PS, VW * PS, (y1 - y0) * PS, cam.x, y0, VW, y1 - y0);
  // 予兆
  for (const m of marks) { const k = 1 - m.t / m.T; g.fillStyle = 'rgba(70,35,110,.3)'; g.strokeStyle = 'rgba(255,246,223,.9)'; g.lineWidth = 3; g.beginPath(); g.ellipse(m.x, m.y, m.r, m.r * .6, 0, 0, TAU); g.fill(); g.stroke(); g.fillStyle = 'rgba(70,35,110,.45)'; g.beginPath(); g.ellipse(m.x, m.y, m.r * k, m.r * .6 * k, 0, 0, TAU); g.fill(); }
  if (boss && boss.st === 'tell' && boss.act === 'dash') { g.save(); g.translate(boss.x, boss.y); g.strokeStyle = 'rgba(255,110,90,.45)'; g.lineWidth = 64; g.beginPath(); g.moveTo(0, 0); g.lineTo(Math.cos(boss.a) * 400, Math.sin(boss.a) * 300); g.stroke(); g.restore(); }
  for (const w of waves) for (let i = 0; i < 5; i++) { g.strokeStyle = [...PAINTS, '#fffbe6'][i]; g.globalAlpha = 1 - w.r / w.max * .8; g.lineWidth = 9; g.beginPath(); g.ellipse(w.x, w.y, Math.max(1, w.r - i * 9), Math.max(1, w.r - i * 9) * .68, 0, 0, TAU); g.stroke(); g.globalAlpha = 1; }
  // 奥から手前へ
  const list = scene.props.map(p => [p.y, () => drawProp(g, p)]);
  const at = (o, f, fl = 1) => list.push([o.y, () => { g.save(); g.translate(o.x, o.y); g.scale(fl, 1); f(); g.restore(); }]);
  for (const e of foes) if (e.x > cam.x - 200 && e.x < cam.x + VW + 200) at(e, () => { if (stopT > 0) g.globalAlpha = .75; if (e.boss) g.scale(1.08, 1.08); drawFoe(g, e, stopT > 0 ? 0 : T); }, e.flip);
  if (mode !== 'title') { at(h, () => { if (h.inv > 0 && h.roll <= 0 && Math.sin(T * 40) > .3) g.globalAlpha = .45; if (h.hp <= 0) { g.translate(0, -8); g.rotate(-1.5); } drawHero(g, h, T); }, h.flip); list.push([h.y + 1, () => drawSwoosh(g)]); }
  const np = mode !== 'title' && NPCS[scene.id]; if (np) at({ x: np[1], y: np[2] }, () => drawNpc(g, np[0], T), np[1] < h.x ? 1 : -1);
  if (treasure) at(treasure, () => { const k = Math.min(1, treasure.t), b = Math.abs(Math.sin(T * 2)) * 8; g.scale(k, k); shadow(g, 18); light(g, 0, -30, 100, 1); g.save(); g.rotate(T * .4); for (let i = 0; i < 8; i++) { g.rotate(TAU / 8); g.fillStyle = 'rgba(255,240,170,.28)'; g.beginPath(); g.moveTo(0, -30); g.lineTo(-9, -100); g.lineTo(9, -100); g.fill(); } g.restore(); star(g, 0, -34 - b, 22, '#ffe07a'); star(g, 0, -34 - b, 10, '#fff8d0'); });
  for (const p of parts) if (p.kind === 'heal') at(p, () => { if (p.t < 2 && Math.sin(T * 20) > 0) return; shadow(g, 9); const b = Math.sin(T * 4) * 3; inked(g, oval(0, -14 + b, 9, 9), '#ff7f6b', '#c43d52'); dab(g, -3, -17 + b, 2.6, 2, 0, '#fff'); inked(g, shape([[0, -23 + b], [6, -32 + b], [14, -30 + b], [7, -23 + b]]), '#a9d86a', '#4d9a5a', 1.6); });
  list.sort((a, b) => a[0] - b[0]); for (const l of list) l[1]();
  for (const s of shots) { g.save(); g.translate(s.x, s.y - 26); if (s.mine) { g.rotate(Math.atan2(s.vy, s.vx)); light(g, 0, 0, 60, 1); inked(g, q => { q.arc(0, 0, 28, -1.4, 1.4); q.quadraticCurveTo(16, 0, 5, -27.6); q.closePath(); }, '#fff0a8', '#f0b34e'); } else { g.fillStyle = 'rgba(40,22,75,.25)'; g.beginPath(); g.ellipse(0, 26, 10, 4, 0, 0, TAU); g.fill(); inked(g, shape([[-11, 0], [-3, -11], [10, -6], [11, 6], [0, 11]]), '#7a5cc0', '#3d2b74'); dab(g, -3, -4, 3.4, 2.2, -.6, '#e0d2ff'); } g.restore(); }
  for (const p of parts) if (p.kind === 'dab') dab(g, p.x, p.y, p.s, p.s * .66, p.vx * .02, p.c, Math.min(1, p.t * 2.5));
  // 話しかけられるしるし
  if (mode === 'play' && !talking) { const n = near(), o = np && [np[1], np[2] - 122], s = scene.id === 'home' && sv.items.length && [1850, 582]; for (const [q, k] of [[o, 'npc'], [s, 'sign']]) if (q && (n === k || k === 'sign' || !sv.seen[scene.id])) { const b = Math.sin(T * 4) * 4; inked(g, shape([[q[0] - 20, q[1] - 15 + b], [q[0] + 20, q[1] - 15 + b], [q[0] + 22, q[1] + 8 + b], [q[0] + 5, q[1] + 11 + b], [q[0], q[1] + 21 + b], [q[0] - 5, q[1] + 11 + b], [q[0] - 22, q[1] + 8 + b]]), n === k ? '#f7cf5c' : '#fff6df', null); for (const i of [-8, 0, 8]) dab(g, q[0] + i, q[1] - 2 + b, 2.4, 2.4, 0, INK); } }
  g.textAlign = 'center'; g.lineJoin = 'round'; for (const n of nums) { g.font = `700 ${typeof n.s === 'number' ? 26 : 23}px "Kaisei Decol",serif`; g.globalAlpha = Math.min(1, n.t * 3); g.lineWidth = 6; g.strokeStyle = INK; g.strokeText(n.s, n.x, n.y); g.fillStyle = n.c; g.fillText(n.s, n.x, n.y); } g.globalAlpha = 1;
  // 光と空気
  g.setTransform(SC, 0, 0, SC, 0, 0); let q = g.createLinearGradient(0, 0, VW * .7, VH); q.addColorStop(0, L.tint[0]); q.addColorStop(.55, 'rgba(255,255,255,0)'); q.addColorStop(1, L.tint[1]); g.fillStyle = q; g.fillRect(0, 0, VW, VH);
  g.save(); g.globalCompositeOperation = 'lighter'; g.fillStyle = L.mote; for (let i = 0; i < 4 && !L.stars; i++) { const x = VW * (.1 + i * .22) - cam.x * .08 + Math.sin(T * .3 + i) * 18; g.globalAlpha = (.035 + .02 * Math.sin(T * .6 + i * 2)) * scene.hue; g.beginPath(); g.moveTo(x, -10); g.lineTo(x + 70 + i * 12, -10); g.lineTo(x - 130, VH); g.lineTo(x - 260, VH); g.fill(); }
  g.restore(); g.fillStyle = L.mote; for (const m of motes) { const x = ((m.x + T * 9 * m.s - cam.x * .5) % VW + VW) % VW, y = ((m.y - T * 7 * m.s + Math.sin(T + m.p) * 14 - cam.y * .5) % VH + VH) % VH; g.globalAlpha = (.35 + .4 * Math.sin(T * 1.7 + m.p)) * (.3 + .7 * scene.hue); if (g.globalAlpha > 0) { g.beginPath(); g.ellipse(x, y, m.s, m.s * (L.white ? .55 : 1), T + m.p, 0, TAU); g.fill(); } } g.globalAlpha = 1;
  if (stopT > 0) { g.fillStyle = 'rgba(255,220,140,.14)'; g.fillRect(0, 0, VW, VH); }
}

// ---- 地図 ----
let mapC = null, pick = null, bloom = null; const isles = {}, icons = {};
const MARK = { home: () => P.house(), forest: () => P.teapot(), cove: () => P.moon(), hill: () => P.clock(), root: () => P.booktree() };
function isle(id) {
  if (isles[id]) return isles[id]; const L = LANDS[id], r = rng(L.seed + 7);
  const s = spr(360, 320, 180, 235, g => {
    const pts = Array.from({ length: 14 }, (_, i) => { const a = i * TAU / 14, d = .88 + r() * .22; return [Math.cos(a) * 160 * d, 6 + Math.sin(a) * 62 * d]; });
    dab(g, 0, 18, 172, 66, 0, tone(RAMP.blue, .25), .5); vol(g, r, shape(pts.map(([x, y]) => [x, y + 13])), [-165, -50, 330, 135], RAMP.bark, { size: 8 }); vol(g, r, shape(pts), [-165, -62, 330, 135], L.ground, { size: 9, ang: 0 });
    for (let i = 0; i < 80; i++) { const x = (r() - .5) * 250; dab(g, x, 24 + Math.sin(x * .02) * 13 + (r() - .5) * 12, 9, 3, 0, tone(L.path, .2 + r() * .4), .8); }
    for (let i = 0; i < 9; i++) { const a = 3.3 + i * .33; clump(g, r, Math.cos(a) * 128, 2 + Math.sin(a) * 38, 24, 21, L.hedge[i % L.hedge.length], 4); }
    const m = MARK[id](), k = 205 / m.h; g.drawImage(m.c, -m.ax * k, 12 - m.ay * k, m.w * k, m.h * k);
    for (let i = 0; i < 6; i++) { const a = .35 + i * .5; clump(g, r, Math.cos(a) * 134, 8 + Math.sin(a) * 44, 17, 14, L.hedge[(i + 1) % L.hedge.length], 3.6); }
  }); s.f = faded(s.c, .8); return isles[id] = s;
}
function icon(id) { if (icons[id]) return icons[id]; const [c, g] = mk(50, 50, 2); if (id === 'root') { glow(g, 25, 25, 25, 'rgba(255,190,220,.9)'); inked(g, shape([[25, 5], [38, 24], [33, 42], [17, 42], [12, 24]]), '#f3a6bf', '#a2588f'); ln(g, [[25, 12], [23, 26], [26, 38]], 2, '#fff3e0'); } else { const s = id === 'forest' ? P.cup(1, RAMP.cream, 1) : id === 'cove' ? P.shell(1, RAMP.pink, .8) : isle('hill') && MARK.hill(), k = 48 / Math.max(s.w, s.h); g.drawImage(s.c, 25 - s.w * k / 2, 25 - s.h * k / 2, s.w * k, s.h * k); } return icons[id] = c; }
const page = () => { const m = Math.min(W, H) * .03; return [m, m, W - m * 2, H - m * 2 - (H > W ? 170 : 92)]; };
const slotXY = i => { const [x, y, w, k] = page(), [, u, v] = i < 0 ? [0, .5, .47] : SLOTS[i]; const n = W < H; return [x + w * (n ? .5 + (u - .5) * .86 : u), y + k * (n && i >= 0 && u === .5 ? (v < .5 ? .11 : .84) : v)]; };
function openMap() {
  mode = 'map'; Sound.play('title'); const r = rng(8), [c, g] = mk(W, H, Math.min(devicePixelRatio || 1, 2)); mapC = c;
  g.fillStyle = '#4b2f5a'; g.fillRect(0, 0, W, H); for (let i = 0; i < 2200; i++) dab(g, r() * W, r() * H, 60, 3, .05, tone(['#8a5a86', '#5b3866', '#38234e'], r()), .35);
  const [x, y, w, k] = page(), edge = shape([[x, y + 4], [x + w * .25, y - 3], [x + w * .5, y + 6], [x + w * .75, y - 3], [x + w, y + 4], [x + w + 3, y + k * .5], [x + w, y + k], [x + w * .75, y + k - 5], [x + w * .5, y + k + 5], [x + w * .25, y + k - 5], [x, y + k], [x - 3, y + k * .5]]);
  g.save(); g.translate(6, 9); g.fillStyle = 'rgba(25,10,40,.5)'; g.beginPath(); edge(g); g.fill(); g.restore(); vol(g, r, edge, [x - 6, y - 6, w + 12, k + 12], ['#fffdf0', '#fff4d8', '#f6e4bd', '#e6c896'], { size: 26, ang: 0, round: .3, lw: 3 });
  // 白紙にのこる鉛筆の下がき
  const pen = (p, a = .35, lw = 1.4) => inkLine(g, p, lw, '#8d7387', a); const u = Math.min(w, k);
  for (let i = 0; i < 46; i++) { const a = x + 20 + r() * (w - 60), b = y + 20 + r() * (k - 40), s = 6 + r() * 12; if (i % 3) pen([[a, b], [a + s * .5, b - s * .4], [a + s, b], [a + s * 1.5, b - s * .4], [a + s * 2, b]], .28); else { pen([[a, b], [a + s, b - s * 1.6], [a + s * 2, b]], .28); pen([[a + s, b - s * 1.6], [a + s * 1.25, b - s * .6]], .2); } }
  const [hx, hy] = slotXY(-1); SLOTS.forEach((_, i) => { const [a, b] = slotXY(i); g.setLineDash([2, 9]); pen([[hx, hy], [(hx + a) / 2 + 20, (hy + b) / 2 - 16], [a, b]], sv.placed[i] ? .9 : .4, 3); g.setLineDash([]); if (!sv.placed[i]) for (let j = 0; j < 3; j++) { g.strokeStyle = '#8d7387'; g.globalAlpha = .4; g.lineWidth = 1.5; g.beginPath(); g.ellipse(a + r() * 4, b + r() * 4, u * .115, u * .07, r() * .1, 0, TAU); g.stroke(); g.globalAlpha = 1; } });
  // 咲いた土地のまわりに色がにじむ
  const wash = (a, b, ramp) => { for (let i = 0; i < 260; i++) { const t = r() * TAU, d = Math.sqrt(r()) * u * .23; dab(g, a + Math.cos(t) * d * 1.25, b + Math.sin(t) * d * .8, 12 + r() * 22, 6 + r() * 10, r() * 3, tone(ramp, .1 + r() * .35), .1); } };
  wash(hx, hy, RAMP.leaf); for (const i in sv.placed) if (sv.cleared.includes(sv.placed[i])) wash(...slotXY(+i), LANDS[sv.placed[i]].ground);
  isle('home'); for (const i in sv.placed) isle(sv.placed[i]);
  const rest = sv.items.filter(k => !Object.values(sv.placed).includes(k)); if (!rest.includes(pick)) pick = rest[0] || null;
  const box = $('slots'); box.textContent = ''; const add = (i, cls, label, f, aria) => { const b = document.createElement('button'), [a, c2] = slotXY(i), s = document.createElement('span'); b.className = cls; b.style.left = a + 'px'; b.style.top = c2 + 'px'; s.textContent = label; b.append(s); b.onclick = f; b.setAttribute('aria-label', aria || label); box.append(b); };
  add(-1, '', '灯りの実の家', () => enter('home'));
  SLOTS.forEach(([aff], i) => { const id = sv.placed[i]; if (id) add(i, '', LANDS[id].name + (sv.cleared.includes(id) || W < H ? '' : '（色わすれ）'), () => { if (!bloom) enter(id); }); else add(i, 'free' + (pick ? ' can' : ''), AFF[aff][0], () => place(i), AFF[aff].join('、')); });
  const it = $('items'); it.textContent = ''; for (const id of rest) { const b = document.createElement('button'), c3 = document.createElement('canvas'); c3.width = c3.height = 100; c3.getContext('2d').drawImage(icon(id), 0, 0); b.append(c3, LANDS[id].item); b.setAttribute('aria-pressed', id === pick); b.onclick = () => { pick = id; Sound.fx('ui'); openMap(); }; it.append(b); }
  const todo = Object.values(sv.placed).some(k => !sv.cleared.includes(k)); $('mapMsg').textContent = pick ? 'わすれものを、白い頁のどこに置く？　日だまり＝筆の力　水べ＝体力　風の道＝わざ' : todo ? '色をわすれた土地を えらんで、でかけよう' : '行きたい土地を えらんでください';
  $('map').hidden = false; ui();
}
function place(i) { if (!pick || bloom) return; const id = pick; sv.placed[i] = id; pick = null; save(); isle(id); openMap(); bloom = { i, t: 0 }; Sound.fx('bloom'); banner(LANDS[id].name, LANDS[id].sub); }
function drawMap(dt) {
  const g = cx, s = cv.width / W; g.setTransform(s, 0, 0, s, 0, 0); g.drawImage(mapC, 0, 0, W, H); const u = Math.min(page()[2], page()[3]);
  const put = (i, id) => { const m = isle(id), [x, y] = slotXY(i); let k = u * (i < 0 ? .36 : W < H ? .29 : .285) / 300, al = 1; if (bloom && bloom.i === i) { const t = clamp(bloom.t / 1.5, 0, 1); k *= 1 + Math.sin(t * 9) * .18 * (1 - t); g.save(); g.beginPath(); smooth(g, Array.from({ length: 14 }, (_, j) => { const a = j * TAU / 14, d = t * u * .3 * (1 + .16 * Math.sin(j * 5 + bloom.t * 3)); return [x + Math.cos(a) * d, y - 12 + Math.sin(a) * d]; })); g.clip(); al = 1; } const b = Math.sin(T * 1.1 + i * 2) * 2.4; g.globalAlpha = al; g.drawImage(id === 'home' || sv.cleared.includes(id) ? m.c : m.f, x - m.ax * k, y - m.ay * k + b + u * .03, m.w * k, m.h * k); g.globalAlpha = 1; if (bloom && bloom.i === i) { g.restore(); for (let j = 0; j < 22; j++) { const a = j * 2.4, d = bloom.t * u * .22 * (1 + (j % 5) * .15), f = Math.max(0, 1 - bloom.t / 1.7); if (f) dab(g, x + Math.cos(a) * d, y + Math.sin(a) * d * .8, 7 * f + 1, 5 * f + 1, a, [...PAINTS, '#a9d86a'][j % 5], f); } } };
  const o = [[-1, 'home'], ...Object.entries(sv.placed).map(([i, k]) => [+i, k])].sort((a, b) => slotXY(a[0])[1] - slotXY(b[0])[1]); for (const [i, k] of o) put(i, k); if (bloom && (bloom.t += dt) > 1.8) bloom = null;
}

// ---- 表示 ----
function ui() {
  const play = mode === 'play' || mode === 'down', touch = document.body.classList.contains('touch'); $('hud').hidden = !play; $('pad').hidden = !play || !touch || !!talking; $('skillKey').hidden = !play || touch || !!talking; $('boss').hidden = !play || !boss || !!talking; $('title').hidden = mode !== 'title';
  if (play && scene) { const c = sv.cleared.includes(scene.id); $('goal').textContent = scene.id === 'home' ? (sv.items.length ? '' : 'ランタに 話しかけよう') : c ? '' : treasure ? '光るものを ひろおう' : boss ? '' : left > 0 ? `のこりの しみ ${left}` : ''; $('skillKey').textContent = `K　${SKILLS[sv.skill]}`; $('bSkill').textContent = SKILLS[sv.skill]; hudTick(); }
}
let hudS = ''; function hudTick() { const n = near(), k = [sv.lv, h.hp, h.ink, boss && boss.hp, n, sv.skill].join(); if (k === hudS) return; hudS = k; $('lv').textContent = sv.lv; $('hp').style.width = Math.max(0, h.hp / maxHp() * 100) + '%'; $('ink').style.width = h.ink + '%'; if (boss) $('bossHp').style.width = Math.max(0, boss.hp / boss.max * 100) + '%'; $('bAtk').textContent = n === 'npc' ? 'はなす' : n === 'sign' ? '地図' : 'ぬる'; $('bSkill').disabled = $('skillKey').disabled = h.ink < 50; }
let last = 0; function frame(t) { const dt = Math.min(.04, (t - last) / 1000 || 0); last = t; T += dt; if (mode === 'map' && mapC) drawMap(dt); else if (scene) { update(dt); if (scene) draw(); } requestAnimationFrame(frame); }

$('new').onclick = () => { Sound.start(); sv = fresh(); save(); mode = 'play'; Object.assign(h, { x: 1130, y: 690, hp: maxHp(), ink: 0 }); ui(); Sound.play('home'); talk(STORY.open, () => banner('灯りの実の家', 'ランタに 話しかけてみよう')); };
$('cont').onclick = () => { Sound.start(); sv = Object.assign(fresh(), load()); mode = 'play'; h.hp = maxHp(); ui(); Sound.play('home'); banner('灯りの実の家', 'おかえりなさい'); };
const old = load(); if (old && old.items && old.items.length) { $('cont').hidden = false; $('title').querySelector('div').prepend($('cont')); } else $('cont').remove();
resize(); mode = 'start'; enter('home', true); requestAnimationFrame(frame);
