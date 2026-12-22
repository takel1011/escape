// 風景の小物。原点は足もと(接地点)
const RAMP = {
  leaf: ['#f3ee8e', '#a9cf57', '#4f9d54', '#25665a', '#1b3a4e'],
  teal: ['#d8f2b0', '#7cc99a', '#35927f', '#215c6c', '#1f3151'],
  gold: ['#fff0a3', '#f6c04f', '#dd8436', '#9c4a3b', '#57294a'],
  pink: ['#fff0e6', '#f9bfc4', '#e5809f', '#a24d86', '#54306a'],
  bark: ['#eccb97', '#bf8c5d', '#86573f', '#543440', '#331f38'],
  red: ['#ffd3a0', '#f47b50', '#cf3f43', '#872a4c', '#451d42'],
  cream: ['#fffbe9', '#f6e4bd', '#d9b98c', '#a07b78', '#5f4a66'],
  blue: ['#e2fbf4', '#8fd6dc', '#4495bb', '#2f5a94', '#2b2f62'],
  violet: ['#f6e0f4', '#c3a0dc', '#8463b5', '#523e8b', '#2d2556'],
  stone: ['#efe6cf', '#c0b6a6', '#8b869a', '#5b5677', '#372f52'],
  brass: ['#fff6bd', '#efc457', '#bd8438', '#7c4c3c', '#432a40'],
  sand: ['#fff1c4', '#f2c987', '#dc9a66', '#a9645c', '#623e5c'],
  paper: ['#ffffff', '#fbf3df', '#e6d6bd', '#b9a3a4', '#756480'],
  tea: ['#ffdf8f', '#e89c42', '#b95d2c', '#7c3430', '#451f34'],
  night: ['#9fd8d6', '#4f94a8', '#336488', '#2a4170', '#1f264f'],
  olive: ['#f4e79a', '#c4b655', '#86883f', '#535c44', '#2f364a'],
};
function spr(w, h, ax, ay, fn) {
  const [c, g] = mk(w, h); g.translate(ax, ay); fn(g);
  return { c, ax, ay, w, h };
}
const P = {
  tree(seed, ramp = RAMP.leaf, s = 1, fruit) {
    const r = rng(seed), W = 300 * s, H = 340 * s;
    return spr(W, H, W / 2, H - 14, g => {
      g.scale(s, s);
      const b = (r() - .5) * 46;
      const trunk = shape([[-34, 4], [-19, -14], [-15 + b * .3, -70], [-20 + b, -150], [14 + b, -160], [15 + b * .3, -76], [20, -18], [40, 5], [10, 1], [0, 8], [-12, 1]]);
      vol(g, r, trunk, [-40, -165, 90, 175], RAMP.bark, { ang: 1.5, size: 6, round: .1 });
      for (let i = 0; i < 5; i++) inkLine(g, [[-10 + i * 5, -8 - i * 5], [-8 + i * 4 + b * .3, -60], [-10 + i * 5 + b * .7, -110]], 1, INK, .3);
      dab(g, 2 + b * .3, -62, 6, 9, .2, '#2f1c33'); inkLine(g, [[-6 + b * .3, -58], [2 + b * .3, -74], [10 + b * .3, -60]], 2, '#d9a878', .7);
      const cs = [[-72, -150, 56, 42], [70, -146, 58, 42], [-34, -128, 50, 34], [36, -126, 48, 34], [-44, -212, 60, 48], [44, -210, 60, 48], [0, -256, 62, 46], [0, -178, 66, 48]];
      for (const [x, y, a, c] of cs) clump(g, r, x + b + r() * 10, y + r() * 10, a, c, ramp, 6.5);
      if (fruit) for (let i = 0; i < 11; i++) {
        const x = b + (r() - .5) * 190, y = -135 - r() * 110;
        dab(g, x + 1, y + 1, 7, 7.5, 0, INK, .6); dab(g, x, y, 6, 6.5, 0, fruit); dab(g, x - 2, y - 2, 2, 1.6, 0, '#fff', .8);
      }
    });
  },
  bush(seed, ramp = RAMP.leaf, s = 1, fl) {
    const r = rng(seed), W = 150 * s, H = 96 * s;
    return spr(W, H, W / 2, H - 10, g => {
      g.scale(s, s);
      clump(g, r, -34, -22, 32, 25, ramp); clump(g, r, 34, -22, 33, 24, ramp); clump(g, r, 0, -36, 40, 32, ramp);
      if (fl) for (let i = 0; i < 13; i++) {
        const x = (r() - .5) * 100, y = -12 - r() * 42;
        for (let k = 0; k < 5; k++) dab(g, x + Math.cos(k * 1.26) * 3.4, y + Math.sin(k * 1.26) * 3, 2.8, 2.2, k, fl);
        dab(g, x, y, 1.8, 1.6, 0, '#fff3b0');
      }
    });
  },
  mushroom(seed, ramp = RAMP.red, s = 1) {
    const r = rng(seed), W = 190 * s, H = 210 * s;
    return spr(W, H, W / 2, H - 12, g => {
      g.scale(s, s);
      const b = (r() - .5) * 26;
      vol(g, r, shape([[-20, 2], [-13, -30], [-14 + b, -104], [14 + b, -104], [16, -34], [24, 2], [0, 8]]), [-26, -110, 54, 118], RAMP.cream, { ang: 1.5, size: 6 });
      dab(g, b, -98, 62, 17, 0, INK, .85); dab(g, b, -99, 59, 14, 0, '#d9a98c');
      for (let i = -9; i < 10; i++) inkLine(g, [[b + i * 2, -101], [b + i * 6, -88 + Math.abs(i) * .7]], 1, '#7c4650', .7);
      vol(g, r, shape([[b - 84, -90], [b - 74, -134], [b - 30, -178], [b + 22, -184], [b + 70, -146], [b + 86, -92], [b + 40, -106], [b, -110], [b - 42, -106]]), [b - 86, -190, 172, 100], ramp, { size: 9 });
      for (const [x, y, a] of [[-40, -132, 11], [-8, -160, 9], [22, -130, 13], [54, -118, 7], [40, -160, 5], [-62, -108, 5]]) {
        dab(g, b + x + 1, y + 1.5, a, a * .7, .1, '#7b2b48', .5); dab(g, b + x, y, a, a * .68, .1, '#fff3d6'); 
      }
      tuft(g, r, -20, 4, 16, RAMP.leaf); tuft(g, r, 22, 5, 14, RAMP.leaf);
    });
  },
  rock(seed, ramp = RAMP.stone, s = 1, moss = true) {
    const r = rng(seed), W = 140 * s, H = 100 * s;
    return spr(W, H, W / 2, H - 10, g => {
      g.scale(s, s);
      vol(g, r, shape([[-56, 2], [-54, -34], [-22, -74], [18, -66], [50, -40], [60, 0], [20, 8], [-24, 8]]), [-60, -76, 122, 86], ramp, { size: 9, round: .3 });
      inkLine(g, [[-20, -62], [-8, -36], [-20, -12]], 1.6, INK, .5); inkLine(g, [[-8, -36], [16, -26]], 1.4, INK, .4);
      if (moss) for (let i = 0; i < 70; i++) dab(g, -42 + r() * 66, -46 - r() * 18 + Math.abs(i % 9) * .8, 5, 2.4, r(), tone(RAMP.leaf, r() * .7), .85);
    });
  },
  sign() {
    const r = rng(5);
    return spr(90, 100, 45, 92, g => {
      vol(g, r, poly([[-5, 2], [-4, -56], [4, -56], [5, 2]]), [-6, -58, 12, 60], RAMP.bark, { ang: 1.5, size: 4 });
      vol(g, r, shape([[-34, -44], [-36, -76], [0, -80], [26, -78], [42, -60], [26, -42], [0, -42]]), [-36, -82, 78, 42], RAMP.cream, { ang: 0, size: 6, round: 0 });
      inkLine(g, [[-22, -66], [-6, -68], [16, -65]], 2, '#7a4a44'); inkLine(g, [[-22, -55], [0, -56], [10, -54]], 2, '#7a4a44');
      tuft(g, r, -8, 3, 16, RAMP.leaf); tuft(g, r, 8, 4, 13, RAMP.leaf);
    });
  },
  lamp(seed = 1, col = '#ffd56b') {
    const r = rng(seed);
    return spr(90, 170, 40, 160, g => {
      inkLine(g, [[0, 0], [-6, -60], [2, -124], [26, -142], [36, -118]], 9, INK, 1);
      inkLine(g, [[0, 0], [-6, -60], [2, -124], [26, -142], [36, -118]], 5, '#8d6446', 1);
      inkLine(g, [[-1, -8], [-8, -60], [0, -120]], 1.4, '#e2b27c', .8);
      glow(g, 36, -100, 40, 'rgba(255,190,90,.8)');
      vol(g, r, oval(36, -100, 13, 17), [22, -118, 28, 36], ['#ffffff', '#fff2a8', col, '#e48a3c', '#a34c3a'], { size: 4 });
      inkLine(g, [[26, -114], [36, -120], [46, -114]], 5, '#5d3b45', 1);
      tuft(g, r, 0, 4, 18, RAMP.leaf);
    });
  },
  // 我が家: 灯りの実がなる大樹
  house() {
    const r = rng(77);
    return spr(700, 720, 350, 690, g => {
      const br = [[-260, -330], [-190, -470], [250, -350], [200, -480], [20, -560]];
      for (const [x, y] of br) { inkLine(g, [[0, -200], [x * .35, -290], [x, y]], 46, INK, 1); inkLine(g, [[0, -200], [x * .35, -290], [x, y]], 40, '#7c5145', 1); inkLine(g, [[-6, -205], [x * .35 - 6, -298], [x - 4, y - 6]], 8, '#c4905f', .7); }
      for (const [x, y, a, b] of [[-240, -390, 100, 72], [235, -400, 104, 72], [-150, -500, 112, 80], [150, -505, 112, 80], [0, -580, 128, 84], [0, -450, 130, 70]]) {
        clump(g, r, x, y, a, b, RAMP.leaf, 8); clump(g, r, x - a * .5, y + b * .4, a * .5, b * .45, RAMP.leaf, 7); clump(g, r, x + a * .5, y + b * .45, a * .5, b * .42, RAMP.teal, 7);
      }
      vol(g, r, shape([[-190, 6], [-120, -34], [-96, -120], [-104, -230], [-84, -330], [-30, -384], [40, -380], [88, -326], [104, -220], [98, -120], [126, -36], [196, 8], [120, 2], [80, 14], [0, 6], [-80, 14], [-120, 2]]), [-196, -390, 394, 406], RAMP.bark, { ang: 1.5, size: 11, round: .35 });
      for (let i = 0; i < 16; i++) { const x = -92 + i * 12.5; inkLine(g, [[x * 1.35, -14], [x, -110], [x * .97 + r() * 8, -220], [x * .8, -320]], 1.4, INK, .28); }
      // 葉の屋根
      vol(g, r, shape([[-150, -286], [-96, -372], [-20, -436], [60, -424], [122, -352], [152, -280], [96, -300], [48, -284], [0, -302], [-50, -284], [-98, -302]]), [-152, -440, 306, 160], RAMP.red, { size: 10 });
      for (let k = 0; k < 5; k++) for (let i = -4; i <= 4; i++) { const x = i * 26 * (1 - k * .13) + (k % 2) * 13, y = -306 - k * 23 + Math.abs(i) * 1.5; inkLine(g, [[x - 12, y - 6], [x, y + 5], [x + 12, y - 6]], 1.5, INK, .5); }
      vol(g, r, poly([[62, -372], [60, -444], [96, -444], [94, -350]]), [58, -446, 40, 96], RAMP.stone, { size: 6 });
      vol(g, r, oval(78, -446, 25, 8), [52, -456, 52, 18], RAMP.red, { size: 5 });
      // 扉
      vol(g, r, shape([[-42, 4], [-46, -70], [-28, -116], [0, -128], [28, -116], [46, -70], [42, 4], [0, 8]]), [-48, -130, 96, 138], RAMP.stone, { size: 7 });
      vol(g, r, shape([[-31, 2], [-34, -64], [-20, -102], [0, -110], [20, -102], [34, -64], [31, 2], [0, 5]]), [-35, -112, 70, 116], RAMP.teal, { size: 6, ang: 1.5, round: .1 });
      for (const x of [-14, 0, 14]) inkLine(g, [[x, -2], [x, -98]], 1.2, INK, .5);
      dab(g, 20, -48, 4.4, 4.4, 0, '#ffd76a'); g.lineWidth = 1.5; g.strokeStyle = INK; g.stroke();
      const win = (x, y, a) => {
        dab(g, x, y, a + 8, a + 8, 0, INK); dab(g, x, y, a + 6, a + 6, 0, '#c9925c');
        const q = g.createRadialGradient(x, y, 1, x, y, a); q.addColorStop(0, '#fffbd0'); q.addColorStop(1, '#f9a63f');
        g.fillStyle = q; g.beginPath(); g.arc(x, y, a, 0, TAU); g.fill();
        inkLine(g, [[x - a, y], [x + a, y]], 3, '#6d4039', 1); inkLine(g, [[x, y - a], [x, y + a]], 3, '#6d4039', 1); glow(g, x, y, a * 2.8, 'rgba(255,170,70,.45)');
        for (let i = 0; i < 26; i++) dab(g, x + (r() - .5) * a * 2.6, y + a + 5 + r() * 9, 4, 2.6, r() * 3, i % 4 ? tone(RAMP.leaf, r()) : '#ff9fb0');
      };
      win(-62, -182, 19); win(56, -212, 23); win(-8, -262, 14);
      // 灯りの実
      for (const [x, y, l] of [[-280, -330, 60], [-200, -330, 90], [-140, -380, 66], [160, -380, 70], [215, -340, 96], [285, -350, 50], [-240, -420, 50], [250, -440, 40], [-60, -470, 40], [40, -500, 40]]) {
        inkLine(g, [[x, y], [x + 2, y + l]], 2, '#4c3a3e', .9); glow(g, x + 2, y + l + 12, 44, 'rgba(255,180,80,.75)');
        vol(g, r, oval(x + 2, y + l + 12, 11, 14), [x - 10, y + l - 3, 24, 30], ['#ffffff', '#fff6b8', '#ffd067', '#f09a42', '#b9583c'], { size: 4 });
        dab(g, x - 2, y + l - 2, 7, 3, -.5, '#58964d'); dab(g, x + 7, y + l - 2, 7, 3, .5, '#3e7c4d');
      }
      for (let i = 0; i < 26; i++) tuft(g, r, -185 + r() * 120 + (i % 2) * 250, 4 + r() * 12, 18, RAMP.leaf);
      for (let i = 0; i < 14; i++) flower(g, r, -170 + r() * 100 + (i % 2) * 240, 12 + r() * 10, 7, ['#ff8f9a', '#fff', '#ffd25e'][i % 3]);
    });
  },
  // 埋もれた巨大ティーポット
  teapot() {
    const r = rng(31);
    return spr(640, 520, 330, 490, g => {
      const hd = [[150, -300], [250, -330], [282, -230], [240, -140], [160, -110]];
      inkLine(g, hd, 50, INK, 1); inkLine(g, hd, 43, '#d98d86', 1); inkLine(g, hd.map(p => [p[0] - 4, p[1] - 8]), 13, '#ffe5cf', .8);
      vol(g, r, shape([[-150, -120], [-210, -150], [-236, -240], [-286, -286], [-306, -270], [-318, -290], [-268, -324], [-214, -300], [-180, -236], [-140, -220]]), [-320, -326, 184, 210], RAMP.pink, { size: 9 });
      vol(g, r, shape([[-150, 6], [-196, -90], [-190, -230], [-120, -330], [0, -350], [120, -330], [194, -230], [200, -90], [156, 8], [60, 0], [0, 12], [-70, 0]]), [-198, -350, 400, 362], RAMP.cream, { size: 14, round: .75 });
      // 絵付け
      g.save(); g.beginPath(); shape([[-150, 6], [-196, -90], [-190, -230], [-120, -330], [0, -350], [120, -330], [194, -230], [200, -90], [156, 8]])(g); g.clip();
      for (let i = 0; i < 15; i++) { const x = -190 + i * 27.5, y = -262 + Math.pow((i - 7) / 7, 2) * -26; vol(g, r, oval(x, y, 14, 17), [x - 14, y - 17, 28, 34], i % 2 ? RAMP.pink : RAMP.blue, { size: 5, lw: 1.4 }); }
      for (const dy of [-26, 26]) inkLine(g, [[-200, -300 + dy], [-90, -266 + dy], [0, -260 + dy], [90, -266 + dy], [200, -300 + dy]], 5, '#cf6f7e', .8);
      for (const [x, y, s] of [[-105, -150, 1], [104, -120, 1.15], [120, -190, .6]]) for (let k = 0; k < 6; k++) { const a = k * TAU / 6; dab(g, x + Math.cos(a) * 21 * s, y + Math.sin(a) * 19 * s, 15 * s, 9 * s, a, k % 2 ? '#e4798f' : '#f3a6a9', .85); dab(g, x, y, 9 * s, 8 * s, 0, '#f4c04f'); }
      g.restore();
      inkLine(g, [[60, -345], [78, -290], [58, -250], [84, -200]], 2, INK, .55); inkLine(g, [[78, -290], [104, -276]], 1.6, INK, .5);
      vol(g, r, shape([[-124, -326], [-96, -376], [0, -404], [96, -376], [124, -326], [60, -340], [0, -344], [-60, -340]]), [-126, -406, 252, 82], RAMP.pink, { size: 10 });
      vol(g, r, oval(0, -418, 24, 21), [-24, -440, 48, 42], RAMP.brass, { size: 6 });
      // 扉と窓: だれかが住んでいる
      vol(g, r, shape([[-34, 6], [-38, -60], [0, -96], [38, -60], [34, 6], [0, 10]]), [-38, -98, 76, 108], RAMP.bark, { size: 6, ang: 1.5, round: 0 }); dab(g, 18, -36, 4, 4, 0, '#ffd76a');
      for (const [x, y] of [[-46, -186], [42, -180]]) { dab(g, x, y, 23, 26, 0, INK); dab(g, x, y, 20, 23, 0, '#a5654c'); dab(g, x, y, 15, 18, 0, '#ffcf62'); dab(g, x - 3, y - 4, 7, 8, 0, '#fff7c4'); inkLine(g, [[x, y - 18], [x, y + 18]], 2.4, '#6d4039', 1); inkLine(g, [[x - 15, y], [x + 15, y]], 2.4, '#6d4039', 1); glow(g, x, y, 52, 'rgba(255,170,60,.4)'); }
      // つた
      for (const pts of [[[-90, -374], [-140, -300], [-176, -200], [-160, -80], [-180, 0]], [[90, -376], [150, -300], [176, -180], [160, -60], [176, 0]]]) {
        inkLine(g, pts, 5, '#4a5540', 1);
        for (let i = 0; i < 100; i++) { const k = r() * (pts.length - 1), j = k | 0, f = k - j; dab(g, lerp(pts[j][0], pts[j + 1][0], f) + (r() - .5) * 34, lerp(pts[j][1], pts[j + 1][1], f) + (r() - .5) * 24, 7, 4, r() * 3, tone(RAMP.leaf, r() * .95)); }
      }
      clump(g, r, -170, -8, 54, 28, RAMP.leaf, 6); clump(g, r, 176, -8, 58, 28, RAMP.teal, 6);
    });
  },
  cup(seed, ramp = RAMP.blue, s = 1) {
    const r = rng(seed), W = 170 * s, H = 120 * s;
    return spr(W, H, W / 2, H - 12, g => {
      g.scale(s, s);
      vol(g, r, oval(0, -4, 66, 15), [-66, -19, 132, 30], RAMP.cream, { size: 6 });
      const h = [[40, -66], [72, -70], [70, -38], [36, -26]]; inkLine(g, h, 13, INK, 1); inkLine(g, h, 9, tone(ramp, .4), 1);
      vol(g, r, shape([[-26, -4], [-46, -36], [-52, -82], [0, -76], [52, -82], [46, -36], [26, -4], [0, 0]]), [-54, -84, 108, 86], ramp, { size: 7 });
      dab(g, 0, -78, 51, 14, 0, INK); dab(g, 0, -78, 48, 12, 0, '#fff1d8'); dab(g, 0, -76, 42, 9, 0, '#c56a31'); dab(g, -10, -78, 20, 3, 0, '#ffc86f');
      for (let i = -3; i < 4; i++) dab(g, i * 12, -44 + Math.abs(i) * -1.5, 4, 6, 0, '#fff6df', .9);
    });
  },
  // 浅瀬に落ちた三日月
  moon() {
    const r = rng(41);
    return spr(560, 560, 290, 520, g => {
      glow(g, -10, -250, 270, 'rgba(255,226,140,.5)');
      const m = q => { q.arc(0, -240, 235, 1.0, 5.15); q.bezierCurveTo(-40, -400, -92, -110, 127, -42); q.closePath(); };
      vol(g, r, m, [-236, -476, 366, 472], ['#fffef0', '#fff0ae', '#f3c767', '#c08a63', '#6d5478'], { size: 15, round: .3 });
      g.save(); g.beginPath(); m(g); g.clip();
      for (const [x, y, a] of [[-170, -260, 26], [-140, -170, 18], [-120, -360, 20], [-60, -90, 22], [-190, -330, 11], [-96, -128, 9]]) { dab(g, x, y, a, a * .8, .3, '#b98a62', .5); dab(g, x + 3, y + 4, a * .85, a * .66, .3, '#ffe9a6', .8); }
      g.restore();
      // 眠る顔
      inkLine(g, [[-112, -266], [-96, -256], [-78, -264]], 3.4, '#6b4358', .9); inkLine(g, [[-104, -258], [-107, -249]], 2, '#6b4358', .9); inkLine(g, [[-93, -257], [-92, -247]], 2, '#6b4358', .9);
      dab(g, -118, -232, 17, 10, .2, '#f39a83', .5); inkLine(g, [[-88, -206], [-76, -200], [-66, -208]], 3, '#8a4a58', .9);
      // はしごと小さな扉
      vol(g, r, shape([[-166, -92], [-168, -132], [-146, -152], [-122, -132], [-124, -88]]), [-170, -154, 50, 68], RAMP.violet, { size: 5 }); dab(g, -132, -112, 3, 3, 0, '#fff2a8');
      for (const x of [-160, -128]) inkLine(g, [[x + 10, -90], [x - 4, 8]], 4, '#69475a', 1); for (let i = 0; i < 6; i++) inkLine(g, [[-151 - i * 2, -80 + i * 15], [-119 - i * 2, -80 + i * 15]], 3.4, '#8d6472', 1);
      for (const [x, l] of [[34, 60], [14, 110]]) { inkLine(g, [[x, -455], [x, -455 + l]], 1.6, '#fff0b8', .8); star(g, x, -443 + l, 13, '#fff2a0'); }
      clump(g, r, -90, -2, 66, 20, RAMP.night, 6); clump(g, r, 90, -8, 60, 24, RAMP.violet, 6);
    });
  },
  shell(seed, ramp = RAMP.pink, s = 1) {
    const r = rng(seed), W = 210 * s, H = 180 * s;
    return spr(W, H, W / 2, H - 14, g => {
      g.scale(s, s);
      vol(g, r, shape([[-80, 4], [-92, -50], [-62, -116], [0, -150], [62, -118], [88, -50], [76, 6], [0, 12]]), [-92, -152, 182, 164], ramp, { size: 10 });
      const p = []; for (let i = 0; i < 40; i++) { const a = i * .36 - .5, d = 78 * Math.pow(.945, i); p.push([-4 + Math.cos(a) * d, -64 + Math.sin(a) * d * .9]); }
      inkLine(g, p, 5, INK, .75); inkLine(g, p.map(q => [q[0] - 2, q[1] - 3]), 2, '#fff3e0', .8);
      for (let i = 0; i < 9; i++) { const a = 3 + i * .4; inkLine(g, [[Math.cos(a) * 62 - 4, -64 + Math.sin(a) * 58], [Math.cos(a) * 82, -62 + Math.sin(a) * 80]], 1.6, INK, .35); }
      for (let i = 0; i < 40; i++) dab(g, -70 + r() * 140, r() * 12 - 2, 5, 3, 0, tone(RAMP.night, r()));
    });
  },
  coral(seed, ramp = RAMP.red, s = 1) {
    const r = rng(seed), W = 170 * s, H = 180 * s;
    return spr(W, H, W / 2, H - 12, g => {
      g.scale(s, s); const L = [];
      const grow = (x, y, a, l, w) => { const X = x + Math.cos(a) * l, Y = y + Math.sin(a) * l; L.push([x, y, X, Y, w]); if (w > 5) { grow(X, Y, a - .3 - r() * .4, l * .8, w * .72); grow(X, Y, a + .3 + r() * .4, l * .8, w * .72); } };
      grow(0, 4, -1.57, 46, 17);
      for (const [k, dw, dx] of [[INK, 5, 0], [tone(ramp, .55), 0, 0], [tone(ramp, .18), -9, -2]]) for (const [x, y, X, Y, w] of L) if (w + dw > 1) { g.strokeStyle = k; g.lineWidth = Math.max(1.5, w + dw); g.beginPath(); g.moveTo(x + dx, y); g.lineTo(X + dx, Y); g.stroke(); }
      for (const [, , X, Y, w] of L) if (w < 6.5) dab(g, X, Y, 4.5, 4.5, 0, tone(ramp, .05));
    });
  },
  // 砂に沈んだ懐中時計
  clock() {
    const r = rng(51);
    return spr(600, 560, 300, 500, g => {
      g.save(); g.beginPath(); g.rect(-300, -520, 600, 524); g.clip();
      g.rotate(-.16);
      vol(g, r, q => { q.arc(0, -430, 44, 0, TAU); q.arc(0, -430, 25, 0, TAU, true); }, [-46, -476, 92, 92], RAMP.brass, { size: 8 });
      vol(g, r, poly([[-26, -400], [-30, -354], [30, -354], [26, -400]]), [-30, -400, 60, 48], RAMP.brass, { size: 6 });
      vol(g, r, oval(0, -165, 212, 208), [-212, -373, 424, 416], RAMP.brass, { size: 15 });
      vol(g, r, oval(0, -165, 178, 174), [-178, -339, 356, 348], RAMP.paper, { size: 14 });
      const N = ['Ⅻ', 'Ⅰ', 'Ⅱ', 'Ⅲ', 'Ⅳ', 'Ⅴ', 'Ⅵ', 'Ⅶ', 'Ⅷ', 'Ⅸ', 'Ⅹ', 'Ⅺ'];
      g.fillStyle = '#4b2f4a'; g.font = '700 34px serif'; g.textAlign = 'center'; g.textBaseline = 'middle';
      for (let i = 0; i < 12; i++) { const a = i * TAU / 12 - TAU / 4; g.save(); g.translate(Math.cos(a) * 143, -165 + Math.sin(a) * 139); g.rotate(a + TAU / 4); g.fillText(N[i], 0, 0); g.restore(); }
      gear(g, r, 44, -120, 48, 12, RAMP.red); gear(g, r, -48, -190, 36, 10, RAMP.teal); gear(g, r, 30, -218, 25, 9, RAMP.brass);
      inkLine(g, [[0, -165], [94, -165]], 11, INK, 1); inkLine(g, [[0, -165], [0, -300]], 7, INK, 1); vol(g, r, oval(0, -165, 14, 14), [-14, -179, 28, 28], RAMP.brass, { size: 5 });
      inkLine(g, [[-20, -335], [10, -290], [-14, -262], [20, -232]], 1.8, INK, .5); g.globalAlpha = .28; g.fillStyle = '#fff'; g.beginPath(); g.ellipse(-70, -262, 70, 26, -.7, 0, TAU); g.fill(); g.globalAlpha = 1;
      g.restore();
      for (let i = 0; i < 420; i++) { const x = (r() - .5) * 470; dab(g, x, -26 + Math.pow(x / 235, 2) * 26 + r() * 34 - Math.sin(x * .03) * 9, 17, 5, 0, tone(RAMP.sand, .12 + r() * .45), .9); }
      for (let i = 0; i < 9; i++) tuft(g, r, -200 + r() * 400, 8 + r() * 8, 24, RAMP.olive);
    });
  },
  mill(seed = 9) {
    const r = rng(seed);
    const s = spr(180, 260, 90, 246, g => {
      vol(g, r, shape([[-52, 4], [-42, -90], [-30, -174], [30, -174], [42, -90], [54, 4], [0, 10]]), [-54, -176, 108, 186], RAMP.cream, { size: 8, ang: 0 });
      vol(g, r, shape([[-44, -162], [-26, -200], [0, -236], [26, -200], [44, -162], [0, -170]]), [-44, -238, 88, 76], RAMP.blue, { size: 7 });
      vol(g, r, shape([[-17, 5], [-18, -34], [0, -52], [18, -34], [17, 5]]), [-18, -52, 36, 58], RAMP.red, { size: 5 });
      dab(g, 4, -104, 12, 14, 0, INK); dab(g, 4, -104, 9, 11, 0, '#ffc95c');
      for (const [x, y] of [[-26, -66], [24, -74], [-22, -134], [26, -30], [-32, -26]]) inkLine(g, [[x - 6, y], [x + 6, y + 1]], 2, '#8f6c70', .7);
      tuft(g, r, -46, 6, 20, RAMP.olive); tuft(g, r, 48, 6, 18, RAMP.olive);
    });
    s.spin = { y: -172, c: spr(210, 210, 105, 105, g => { for (let i = 0; i < 4; i++) { g.save(); g.rotate(i * TAU / 4); vol(g, r, shape([[4, -14], [12, -96], [44, -88], [30, -20]]), [4, -98, 40, 86], [RAMP.red, RAMP.gold, RAMP.teal, RAMP.pink][i], { size: 6 }); for (const y of [-40, -64]) inkLine(g, [[8, y], [36, y + 3]], 1.4, '#fff4da', .8); inkLine(g, [[0, 0], [6, -98]], 5, '#523447', 1); g.restore(); } dab(g, 0, 0, 9, 9, 0, INK); dab(g, 0, 0, 6, 6, 0, '#efc457'); }) };
    return s;
  },
  cog(seed, ramp = RAMP.brass, s = 1) {
    const r = rng(seed), W = 170 * s, H = 130 * s;
    return spr(W, H, W / 2, H - 16, g => {
      g.scale(s, s);
      g.save(); g.beginPath(); g.rect(-90, -130, 180, 130); g.clip(); g.rotate(.2); gear(g, r, 0, -38, 62, 12, ramp); g.restore();
      for (let i = 0; i < 70; i++) dab(g, -66 + r() * 132, -8 + r() * 14, 13, 4, 0, tone(RAMP.sand, .1 + r() * .5), .9);
      tuft(g, r, -44, 6, 22, RAMP.olive);
    });
  },
  // はじまりの樹: 本のページを葉にもつ
  booktree() {
    const r = rng(61);
    return spr(700, 700, 350, 660, g => {
      const br = [[-250, -400], [-150, -500], [0, -560], [160, -500], [250, -390]];
      for (const w of [[40, INK], [33, '#8d6a86'], [9, '#e7c6cf']]) for (const [x, y] of br) inkLine(g, [[0, -180], [x * .3, -330], [x, y]], w[0], w[1], 1);
      for (const [x, y, a, b] of [[-240, -430, 96, 66], [240, -420, 96, 66], [-140, -520, 104, 72], [140, -520, 104, 72], [0, -580, 118, 70], [-60, -440, 90, 54], [70, -440, 90, 54]]) clump(g, r, x, y, a, b, RAMP.pink, 8);
      vol(g, r, shape([[-180, 8], [-90, -40], [-52, -140], [-60, -270], [0, -320], [60, -270], [54, -140], [96, -40], [190, 8], [70, 0], [0, 14], [-70, 0]]), [-186, -322, 376, 336], ['#fff0ea', '#d9b4bf', '#9b7798', '#5f4a78', '#362c57'], { size: 11, ang: 1.5, round: .2 });
      // ひらいた本
      vol(g, r, shape([[-90, -96], [-88, -178], [-40, -194], [0, -176], [40, -194], [88, -178], [90, -96], [40, -110], [0, -92], [-40, -110]]), [-92, -196, 184, 104], RAMP.paper, { size: 8, round: .1 });
      inkLine(g, [[0, -176], [0, -92]], 2, INK, .8); for (const d of [-1, 1]) for (let i = 0; i < 5; i++) inkLine(g, [[d * 14, -164 + i * 13], [d * 42, -174 + i * 13], [d * 74, -164 + i * 13]], 1.8, '#80647c', .6);
      for (let i = 0; i < 70; i++) { const x = (r() - .5) * 600, y = -360 - r() * 270 + Math.abs(x) * .35; g.save(); g.translate(x, y); g.rotate(r() * 6); g.fillStyle = INK; g.fillRect(-9, -7, 18, 14); g.fillStyle = r() < .5 ? '#fffdf0' : '#ffe9c9'; g.fillRect(-8, -6, 16, 12); g.fillStyle = '#b391a5'; g.fillRect(-5, -3, 10, 1.3); g.fillRect(-5, 1, 7, 1.3); g.restore(); }
      for (let i = 0; i < 24; i++) flower(g, r, -190 + r() * 380, 8 + r() * 14, 7, ['#ff9fb6', '#fff', '#ffd66b', '#a9b8ff'][i % 4]);
    });
  },
};
function star(g, x, y, s, col) {
  g.beginPath(); for (let i = 0; i < 10; i++) { const a = i * TAU / 10 - TAU / 4, d = i % 2 ? s * .45 : s; g.lineTo(x + Math.cos(a) * d, y + Math.sin(a) * d); }
  g.closePath(); g.fillStyle = col; g.fill(); g.strokeStyle = INK; g.lineWidth = 1.5; g.stroke();
}
function gear(g, r, x, y, rad, n, ramp) {
  const p = q => { for (let i = 0; i < n * 4; i++) { const a = (i + .5) * TAU / (n * 4), d = i % 4 < 2 ? rad : rad * .8; q.lineTo(x + Math.cos(a) * d, y + Math.sin(a) * d); } q.closePath(); q.moveTo(x + rad * .3, y); q.arc(x, y, rad * .3, 0, TAU, true); };
  vol(g, r, p, [x - rad, y - rad, rad * 2, rad * 2], ramp, { size: rad * .16, lw: 1.8 });
  g.strokeStyle = INK; g.globalAlpha = .4; g.lineWidth = 1.5; g.beginPath(); g.arc(x, y, rad * .62, 0, TAU); g.stroke(); g.globalAlpha = 1;
}
