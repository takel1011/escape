// 音: 竪琴と笛を、その場で合成して鳴らす
const Sound = (() => {
  let ac, out, wet, timer, next = 0, step = 0, song = null, muted = false;
  const S = {
    // root(Hz), bpm, scale, 旋律(8分音符 / . は休符 / - はのばす), 和音の根
    title: [293.7, 66, [0, 2, 4, 5, 7, 9, 11], '4-5-7---6-5-4---2-4-5-7-9---8---', [0, 5, 3, 4]],
    home: [261.6, 84, [0, 2, 4, 5, 7, 9, 11], '2-4-7-6-5-4-2---3-5-4-2-1-.-0---', [0, 3, 5, 4]],
    forest: [293.7, 104, [0, 2, 3, 5, 7, 9, 10], '4.457-6-54-3.2-.4.457-9-87-6---.', [0, 3, 6, 4]],
    cove: [220, 60, [0, 2, 4, 6, 7, 9, 11], '7---9-8-6---4---5---8-7-4-------', [0, 1, 5, 4]],
    hill: [246.9, 92, [0, 2, 3, 5, 7, 8, 10], '7-6-4---5-4-2---3-4-5-7-6---4-.-', [0, 5, 3, 6]],
    root: [261.6, 72, [0, 2, 4, 5, 7, 9, 11], '4---7---9-8-7---5---8---7-5-4---', [0, 4, 5, 3]],
    boss: [220, 138, [0, 2, 3, 5, 7, 8, 11], '7.7.8.7.4.4.5-4-7.7.9.8.7-6-7---', [0, 0, 5, 4]],
  };
  const hz = (s, d) => s[0] * Math.pow(2, (s[2][((d % 7) + 7) % 7] + 12 * Math.floor(d / 7)) / 12);
  function tone_(f, t, len, type, vol, a = .008, rev = .4) {
    const o = ac.createOscillator(), g = ac.createGain();
    o.type = type; o.frequency.value = f;
    g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(vol, t + a); g.gain.exponentialRampToValueAtTime(.0004, t + len);
    o.connect(g); g.connect(out); const w = ac.createGain(); w.gain.value = rev; g.connect(w); w.connect(wet);
    o.start(t); o.stop(t + len + .05);
    return o;
  }
  function tick() {
    if (!song || ac.state !== 'running') return;
    const s = S[song], d = 30 / s[1];
    if (next < ac.currentTime) next = ac.currentTime + .05;
    while (next < ac.currentTime + .25) {
      const i = step % 32, bar = i >> 3, rt = s[4][bar], loop = Math.floor(step / 32);
      const c = s[3][i];
      if (c >= '0' && !(loop % 4 === 3 && i < 16)) { let n = 1; while (s[3][i + n] === '-') n++; const f = hz(s, +c); const o = tone_(f, next, n * d * 1.25, 'triangle', .11, .04, .6); if (n > 2) { const v = ac.createOscillator(), vg = ac.createGain(); v.frequency.value = 5; vg.gain.value = f * .006; v.connect(vg); vg.connect(o.frequency); v.start(next + d); v.stop(next + n * d * 1.3); } tone_(f * 2, next, .3, 'sine', .025); }
      const arp = [0, 4, 7, 9, 11, 9, 7, 4][i % 8]; tone_(hz(s, rt + arp - 7), next, 1.1, 'sine', .06); tone_(hz(s, rt + arp - 7) * 3, next, .12, 'sine', .012);
      if (i % 8 === 0) tone_(hz(s, rt - 14), next, d * 7, 'triangle', .12, .03, .2);
      if (song === 'boss' && i % 2 === 0) tone_(i % 8 === 4 ? 160 : 70, next, .14, 'triangle', .2, .002, .1);
      if ((song === 'forest' || song === 'hill') && i % 4 === 2) tone_(1900, next, .04, 'triangle', .02);
      next += d; step++;
    }
  }
  const fx = {
    swing: t => { const o = tone_(520, t, .13, 'triangle', .08); o.frequency.exponentialRampToValueAtTime(190, t + .12); },
    hit: t => { const o = tone_(300, t, .16, 'square', .07); o.frequency.exponentialRampToValueAtTime(80, t + .14); tone_(980, t, .1, 'triangle', .08); },
    hurt: t => { const o = tone_(260, t, .3, 'sawtooth', .07); o.frequency.exponentialRampToValueAtTime(90, t + .28); },
    bloom: t => [0, 4, 7, 12, 16, 19].forEach((n, i) => tone_(523 * 2 ** (n / 12), t + i * .06, .7, 'sine', .07)),
    level: t => [0, 4, 7, 12, 11, 12].forEach((n, i) => tone_(392 * 2 ** (n / 12), t + i * .11, .6, 'triangle', .11)),
    talk: t => tone_(500 + Math.random() * 180, t, .06, 'triangle', .035), ui: t => { tone_(780, t, .1, 'sine', .07); tone_(1170, t + .06, .14, 'sine', .06); },
    slam: t => { const o = tone_(120, t, .5, 'triangle', .3); o.frequency.exponentialRampToValueAtTime(34, t + .4); }, skill: t => [0, 7, 12, 19, 24].forEach((n, i) => tone_(330 * 2 ** (n / 12), t + i * .035, .6, 'triangle', .08)), pick: t => { tone_(990, t, .1, 'sine', .05); tone_(1480, t + .05, .15, 'sine', .05); },
  };
  return {
    start() {
      if (ac) return ac.resume();
      const A = window.AudioContext || window.webkitAudioContext; if (!A) return;
      ac = new A(); out = ac.createGain(); out.gain.value = muted ? 0 : .8; out.connect(ac.destination);
      wet = ac.createGain(); const d = ac.createDelay(1), fb = ac.createGain(), lp = ac.createBiquadFilter();
      d.delayTime.value = .27; fb.gain.value = .42; lp.frequency.value = 2200; wet.connect(d); d.connect(lp); lp.connect(fb); fb.connect(d); lp.connect(out);
      timer = setInterval(tick, 60);
      document.addEventListener('visibilitychange', () => document.hidden ? ac.suspend() : ac.resume());
    },
    play(n) { if (n !== song) { song = n; step = 0; if (ac) next = ac.currentTime + .3; } },
    fx(n) { if (ac && ac.state === 'running') fx[n](ac.currentTime); },
    toggle() { muted = !muted; if (out) out.gain.value = muted ? 0 : .8; return muted; },
  };
})();
