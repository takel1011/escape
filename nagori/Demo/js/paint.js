// 絵にする部分: 形→(色・日ざし・向き・奥行き)→ペン線→水彩。Art/sketch.py と同じ考え方をGPUで毎コマ行う
const Paint = (() => {
  const SUN = new THREE.Vector3(-.55, -.62, .85).normalize(), NEAR = .3, FAR = 420, BONES = 49;
  const U = {
    sun: { value: SUN }, time: { value: 0 }, shS: { value: null }, shD: { value: null }, mS: { value: new THREE.Matrix4() }, mD: { value: new THREE.Matrix4() },
    bone: { value: Array.from({ length: BONES * 2 }, () => new THREE.Vector4(0, 0, 0, 1)) }, hmap: { value: null }, hbox: { value: new THREE.Vector4() }, sea: { value: -9 }, wind: { value: 1 }, hero: { value: new THREE.Vector3() },
  };
  const VERT = `
precision highp float; precision highp int;
in vec4 pos; in vec4 col; in vec3 nor; in vec4 sn;
#ifdef SKIN
in vec4 bi; in vec4 bw; uniform vec4 bone[${BONES * 2}];
vec3 rot(vec4 q, vec3 v) { return v + 2. * cross(q.xyz, cross(q.xyz, v) + q.w * v); }
#endif
uniform mat4 modelMatrix, viewMatrix, projectionMatrix; uniform vec3 lo, sc, hero; uniform float time, wind;
out vec3 vW, vN, vS, vC; out float vA, vL, vB, vK;
void main() {
  vec3 p = lo + pos.xyz * sc, n = nor, s = sn.xyz;
#ifdef SKIN
  vec3 q = vec3(0.), a = vec3(0.), b = vec3(0.);
  for (int i = 0; i < 4; i++) { int k = int(bi[i] + .5) * 2; float w = bw[i]; if (w <= 0.) continue; q += w * (rot(bone[k], p) + bone[k + 1].xyz); a += w * rot(bone[k], n); b += w * rot(bone[k], s); }
  p = q; n = a; s = b;
#endif
  vec4 w = modelMatrix * vec4(p, 1.); mat3 m = mat3(modelMatrix);
#ifdef SWAY
  float g = col.a * wind; w.x += g * (.10 * sin(time * 1.3 + w.x * .55 + w.y * .4) + .035 * sin(time * 3.1 + w.y * 2.)); w.y += g * .05 * sin(time * 1.7 + w.x * .8);
  vec2 d = w.xy - hero.xy; float r = length(d); w.xy += d / (r + .01) * col.a * .16 * smoothstep(.55, .1, r) * step(abs(w.z - hero.z), .8);   // 足もとの草が分かれる
#endif
  vW = w.xyz; vN = m * n; vS = m * s; vC = col.rgb; vA = pos.w; vL = sn.w; vB = col.a; vK = p.z;
  gl_Position = projectionMatrix * viewMatrix * w;
}`;
  const NOISE = `float h1(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float vn(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h1(i), h1(i + vec2(1, 0)), f.x), mix(h1(i + vec2(0, 1)), h1(i + vec2(1, 1)), f.x), f.y); }
vec2 oct(vec3 n) { n /= abs(n.x) + abs(n.y) + abs(n.z); vec2 e = n.z >= 0. ? n.xy : (1. - abs(n.yx)) * vec2(n.x >= 0. ? 1. : -1., n.y >= 0. ? 1. : -1.); return e * .5 + .5; }
`;
  const FRAG = `
precision highp float; precision highp sampler2D;
in vec3 vW, vN, vS, vC; in float vA, vL, vB, vK; layout(location = 0) out vec4 o0; layout(location = 1) out vec4 o1;
uniform vec3 sun; uniform sampler2D shS, shD, hmap; uniform mat4 mS, mD; uniform float id, ghost, time, sea; uniform vec4 hbox;
${NOISE}
float look(sampler2D t, mat4 m, vec3 p, float px) { vec3 q = (m * vec4(p, 1.)).xyz * .5 + .5; if (q.x < 0. || q.y < 0. || q.x > 1. || q.y > 1.) return 1.; float s = 0.; for (int i = 0; i < 4; i++) s += step(q.z, texture(t, q.xy + px * (vec2(i & 1, i >> 1) - .5)).r); return s * .25; }
void main() {
  vec3 N = normalize(vN), S = normalize(vS), c = vC; float ao = vA, sh = 1.;
#ifdef WATER
  float h = texture(hmap, (vW.xy - hbox.xy) / hbox.zw).r, inb = step(hbox.x, vW.x) * step(vW.x, hbox.x + hbox.z) * step(hbox.y, vW.y) * step(vW.y, hbox.y + hbox.w), dp = mix(3., sea - h, inb); if (dp < -.02) discard;
  float far = smoothstep(14., 70., length(vW.xy - vec2(2., -8.)));
  float w = vn(vW.xy * vec2(.35, .9) + time * .12), l = abs(fract(vW.y * mix(1.15, .16, far) + (w * 1.5 + .35 * sin(vW.x * .5 + time * .5)) + time * .10) - .5) * 2., dash = smoothstep(.42, .62, vn(vW.xy * vec2(.8, 2.4) * mix(1., .14, far) + vec2(time * .25, 7.)));
  float st = smoothstep(.13, .04, l) * dash, fo = smoothstep(.07, .0, abs(dp - .10 - .06 * sin(time * .9 + vW.x * .7 + 3. * w))) + smoothstep(.05, .0, dp + .01) + .7 * smoothstep(.05, .0, abs(dp - .30 - .08 * sin(time * .7 + vW.x * .5 + 4. * w))) * dash;
  c = mix(vec3(.60, .87, .80), vec3(.27, .66, .76), smoothstep(.05, .9, dp)); c = mix(c, vec3(.20, .53, .70), smoothstep(.4, .75, w) * .5 * smoothstep(.3, 1., dp)); c = mix(c, vec3(.55, .83, .86), far * .6); c = mix(c, vec3(1., .99, .94), clamp(st * .85 + fo, 0., 1.));
  N = vec3(0., 0., 1.); S = N; sh = look(shS, mS, vW + vec3(0, 0, .03), .0005); o0 = vec4(c, .30 + .55 * sh); o1 = vec4(oct(N), .5, id); return;
#endif
  if (!gl_FrontFacing && vL < .5) { if (dot(S, N) > 0.) S = -S; N = -N; }
#ifdef SWAY
  if (dot(S, sun) < 0. && vL < .5) S = -S;
#endif
#ifdef SKIN
  S = normalize(S + sun * vB * 1.6);
#endif
  vec3 p = vW + N * .025 + sun * .03;
#ifdef GHOST
  S = normalize(S + sun * vB * 1.6); float k = vn(vec2(vW.x * 5. + vW.z * 3., vW.z * 34.)); if (k > ghost * 1.35 - .35 * smoothstep(.55, .0, vK) || (vK < .16 && k > vK * 4.)) discard; float lum = dot(c, vec3(.3, .55, .15)); c = mix(vec3(.36, .60, .80), vec3(.93, .98, 1.), lum * .95 + .12);
#endif
  if (vL < .5) sh = min(look(shS, mS, p, .00045), look(shD, mD, vW + sun * .035, .0016));
  float d = dot(S, sun), sn_ = vL > .5 ? max(d, 0.) : max(d, 0.) * sh, sky = vL > .5 ? .45 + .275 * (S.z + 1.) : ao;
#ifdef SKIN
  sky = .75 + .2 * S.z;
#endif
  o0 = vec4(c, clamp(sn_, 0., 1.)); o1 = vec4(oct(N), clamp((sky + sn_) * .5, 0., 1.), id);
}`;
  const SHF = `precision highp float; in vec3 vW, vN, vS, vC; in float vA, vL, vB, vK; out vec4 o; void main() {
#ifdef SKIN
  if (vL > .5) discard;
#endif
  o = vec4(1.); }`;
  const QV = `in vec3 position; void main() { gl_Position = vec4(position.xy, 0., 1.); }`;
  const COM = `precision highp float; precision highp sampler2D; uniform sampler2D t0, t1, td, te, tn; uniform vec2 res; uniform float S;
#define ss(a, b, x) smoothstep(a, b, x)
float vz(float d) { return ${(NEAR * FAR).toFixed(3)} / (${FAR.toFixed(1)} - d * ${(FAR - NEAR).toFixed(3)}); }
`;
  // 線になる場所: 向き・奥行き・色の変わり目
  const EDGE = COM + `out vec4 o; vec3 un(vec2 e) { e = e * 2. - 1.; vec3 n = vec3(e, 1. - abs(e.x) - abs(e.y)); if (n.z < 0.) n.xy = (1. - abs(n.yx)) * vec2(n.x >= 0. ? 1. : -1., n.y >= 0. ? 1. : -1.); return normalize(n) * .5 + .5; }
void main() {
  ivec2 p = ivec2(gl_FragCoord.xy), mx = ivec2(res) - 1; vec3 n[9], c[9]; float z[9]; float id = 0.;
  for (int i = 0; i < 9; i++) { ivec2 q = clamp(p + ivec2(i % 3 - 1, i / 3 - 1), ivec2(0), mx); float d = texelFetch(td, q, 0).r; vec4 g = texelFetch(t1, q, 0); bool bg = d >= .99999; n[i] = bg ? vec3(.5) : un(g.xy); c[i] = bg ? vec3(.98) : texelFetch(t0, q, 0).rgb; z[i] = log(bg ? 400. : vz(d)); if (i == 4) id = g.a; }
#define GX(a) (a[2] + 2. * a[5] + a[8] - a[0] - 2. * a[3] - a[6])
#define GY(a) (a[6] + 2. * a[7] + a[8] - a[0] - 2. * a[1] - a[2])
  vec3 nx = GX(n), ny = GY(n), cx = GX(c), cy = GY(c), a = sqrt(nx * nx + ny * ny), b = sqrt(cx * cx + cy * cy); float en = a.x + a.y + a.z, ec = b.x + b.y + b.z, ez = length(vec2(GX(z), GY(z))), zz = exp(z[4]), near = 1. - ss(16., 60., zz) * .8;
  float wat = step(.2, id) * step(id, .3), e = clamp(ss(1.0, 2.8, en) * .55 + ss(.05, .16, ez) + ss(.8, 1.9, ec) * .55 * (1. - wat), 0., 1.) * near, r = clamp(ss(.05, .16, ez) + ss(.8, 1.9, ec) * .8 * (1. - wat), 0., 1.) * near; o = vec4(e, r, near, 1.);
}`;
  const COMP = COM + `out vec4 o; uniform vec2 offW, offH, sky; uniform float boil, fade, hand;   // hand = 手描きの強さ 0..1
vec2 px0;
float N1(vec2 p, vec2 s, float ang, vec2 seed, int oc) { float c = cos(ang), q = sin(ang); vec2 u = vec2(p.x * c + p.y * q, -p.x * q + p.y * c) / (s * S * 256.) + seed; float a = 1., t = 0.; for (int k = 0; k < oc; k++) { t += a * (textureLod(tn, u, 0.).r - .5); u = u * 2. + .37; a *= .55; } return t * 4.6; }
vec2 N2(vec2 p, float s, vec2 seed) { vec2 u = p / (s * S * 256.) + seed; return ((textureLod(tn, u, 0.).rg - .5) + .55 * (textureLod(tn, u * 2. + .37, 0.).ba - .5)) * 4.6; }
const vec3 PAPER = vec3(.984, .949, .867), INK = vec3(.263, .188, .227);
float hatch(vec2 p, float ang, float gap, vec2 seed, float amt) { float u = p.x * cos(ang) + p.y * sin(ang) + N2(p, 48., seed).x * 2.6 * S, q = abs(fract(u / (gap * S)) - .5) * 2., w = clamp(amt, 0., 1.) * .42 * clamp(.8 + .35 * N2(p, 30., seed + .3).x, .2, 1.4); return ss(w + .16, w - .06, q) * step(.03, amt); }
float E(vec2 p) { return textureLod(te, p / res, 0.).r; }
void main() {
  vec2 f = gl_FragCoord.xy; float hero = step(.75, textureLod(t1, f / res, 0.).a); vec2 p = f - mix(offW, offH, hero), bs = vec2(boil * .173, boil * .311);
  float wb = mix(.3, 1., hand), soft = mix(.25, 1., hand);
  float busy = ss(.16, .40, textureLod(te, f / res, log2(max(S, .5) * 13.)).r), press = mix(.74, clamp(.72 + .42 * N1(p, vec2(34.), 0., vec2(.8, .1), 3), .15, 1.25), soft);
  vec2 w1 = f + N2(p, 38., vec2(.11, .7) + bs) * 1.5 * S * wb, w2 = f + N2(p, 38., vec2(.43, .2) + bs) * 1.7 * S * wb; float e = E(w1), k = .9 * S; float e2 = max(max(E(w1 + vec2(k, 0)), E(w1 - vec2(k, 0))), max(E(w1 + vec2(0, k)), E(w1 - vec2(0, k)))); e = max(e, e2 * .6 * step(.85, press)); e = min(1., (e * .6 + e2 * .4) * 1.35);
  float l2 = E(w2) * ss(.0, .9, N1(p, vec2(60.), 0., vec2(.9, .33) + bs, 2)) * .55 * hand, ink = clamp(max(e * press, l2) * (1. - .75 * busy) * (.80 + .25 * N1(p, vec2(2.2), 0., vec2(.4), 1)) * mix(.72, 1., hand), 0., .95);
  vec2 wc = (f + N2(p, 46., vec2(.31, .55)) * 2.1 * S * wb) / res; vec4 a = textureLod(t0, wc, 0.), g = textureLod(t1, wc, 0.); float d = textureLod(td, wc, 0.).r, d0 = textureLod(td, f / res, 0.).r; bool on = d < .99999; float z = on ? vz(d) : 400., far = ss(24., 95., z) * 1.3, near = 1. - ss(16., 60., z) * .8, id = g.a, gh = step(.4, id) * step(id, .6), wat = step(.2, id) * step(id, .3);
  float su = a.a, sk = g.z * 2., sh = ss(.18, .52, su + .10 * N1(p, vec2(20., 9.), -.5, vec2(.1), 3)), ao = mix(.38, 1., ss(.08, .85, sk)); vec3 C = a.rgb + (a.rgb - dot(a.rgb, vec3(1. / 3.))) * .10;
  vec3 lit = C * vec3(1., .98, .925) * 1.02 + .035, shd = C * mix(vec3(.702, .651, .839), vec3(.62, .78, .93), wat) * (.80 + .22 * ao), img = mix(shd, lit, sh); if (gh > .5) img = mix(C * .86, C * 1.04, sh);
  float pig = clamp(1. + soft * (.085 * N1(p, vec2(70., 45.), 0., vec2(.12, .6), 3) + .050 * N1(p, vec2(26., 3.2), .62, vec2(.5, .2), 3) + .030 * N1(p, vec2(2.), 0., vec2(.6), 1)), .6, 1.4); img = PAPER * (1. - (1. - img / PAPER) * pig);
  float eb = textureLod(te, f / res, log2(max(S, .4) * 5.2)).g, rim = clamp(eb * 1.5, 0., 1.) * (1. - .6 * busy); img *= 1. - .13 * rim;
  float gap = ss(.75, 1.25, N1(p, vec2(24., 11.), .6, vec2(.77, .3), 3)) * clamp(eb * 3.2, 0., 1.) * sh * (1. - .8 * busy) * (1. - gh); img = mix(img, PAPER, gap * .8 * hand); img = mix(img, vec3(.812, .918, .878), min(far * .60, .78));
  // クレヨンの空と、塗り残しの雲
  vec2 q = vec2(f.x, res.y - f.y) / res.y, Q = q + sky; float t = clamp(Q.y / .62, 0., 1.); vec3 sc = mix(vec3(.373, .765, .839), vec3(.847, .941, .875), t); sc = mix(PAPER, sc, clamp(.80 + .10 * (1. - soft) + .20 * soft * N1(p, vec2(60., 3.4), .35, vec2(.21, .4), 3), 0., 1.1)); float X = mod(Q.x, 2.4), cl = -1.;
  vec3 cs[8] = vec3[8](vec3(1.02, .20, .16), vec3(1.17, .165, .13), vec3(.90, .235, .09), vec3(.36, .10, .10), vec3(.50, .13, .08), vec3(1.74, .27, .12), vec3(1.90, .23, .10), vec3(2.16, .11, .07)); for (int i = 0; i < 8; i++) { float dy = Q.y - cs[i].y; cl = max(cl, 1. - length(vec2((X - cs[i].x) / 1.7, dy * (dy > 0. ? 1.9 : 1.))) / cs[i].z); }
  float cn = cl + .16 * N1((Q + 1.) * res.y, vec2(60.), 0., vec2(.11, .9), 4), cc = ss(.02, .10, cn), low = ss(.30, .75, cn + (Q.y - .20) * 2.2); sc = mix(sc, mix(PAPER, vec3(.663, .796, .878), low * .35), cc); float ci = ss(.0, .5, cc) * ss(1., .5, cc) * .32 * press;
  if (!on) { img = sc; ink = max(ink, ci); }
  float dk = on ? ss(.35, .95, 1. - sh) * max(0., 1. - far) * near * (1. - .65 * ss(.10, .30, textureLod(te, f / res, log2(max(S, .4) * 16.)).r)) * (1. - gh) * (1. - wat * .8) : 0.;
  float hh = clamp(hatch(p, -.62, 6.6, vec2(.51) + bs, dk * .85) * .34 + hatch(p, .75, 7.4, vec2(.61, .2) + bs, dk * ss(.62, .40, ao) * .7) * .22, 0., .55) * hand; img = mix(img, img * vec3(.353, .290, .471), hh);
  vec3 ic = mix(INK, vec3(.16, .36, .58), max(gh, wat * .8)); img = mix(img, img * .22 + ic * .78, ink * mix(1., .75, max(gh, wat)));
  img = clamp(img, 0., 1.) * (1. + .020 * N1(f, vec2(1.6), 0., vec2(.71), 2)); float L = dot(img, vec3(1. / 3.)); img = L + (img - L) * 1.06;
  vec2 v = abs(f / res - .5) * 2.; float ed = max(v.x, v.y * 1.0) + .018 * N1(f, vec2(40.), 0., vec2(.3), 3); img = mix(img, PAPER, ss(.965, .995, ed));   // 画用紙のふち
  float fd = ss(fade - .25, fade + .05, .5 + .28 * N1(f, vec2(120., 30.), .5, vec2(.2, .9), 3)); img = mix(img, PAPER, fade <= 0. ? 1. : fade >= 1.3 ? 0. : fd);
  o = vec4(clamp(img, 0., 1.), 1.);
}`;
  const mat = (def, id, extra = {}) => new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, defines: def, vertexShader: VERT, fragmentShader: FRAG, side: THREE.DoubleSide, uniforms: { ...U, lo: { value: new THREE.Vector3() }, sc: { value: new THREE.Vector3(1, 1, 1) }, id: { value: id }, ghost: { value: 1 }, ...extra } });
  const shadowOf = m => new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, defines: m.defines, vertexShader: VERT, fragmentShader: SHF, side: THREE.DoubleSide, uniforms: m.uniforms });
  let R, tG, tE, qs, qc, tri, W = 0, H = 0, sS, sD, cS, cD;
  const pass = (fs, u) => new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: QV, fragmentShader: fs, depthTest: false, depthWrite: false, uniforms: u });
  const V = { t0: { value: null }, t1: { value: null }, td: { value: null }, te: { value: null }, tn: { value: null }, res: { value: new THREE.Vector2() }, S: { value: 1 }, offW: { value: new THREE.Vector2() }, offH: { value: new THREE.Vector2() }, sky: { value: new THREE.Vector2() }, boil: { value: 0 }, hand: { value: .45 }, fade: { value: 0 } };
  function shadowCam(n, r) { const t = new THREE.WebGLRenderTarget(n, n, { depthTexture: new THREE.DepthTexture(n, n, THREE.UnsignedIntType), minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }); const c = new THREE.OrthographicCamera(-r, r, r, -r, 1, 90); c.up.set(0, 0, 1); return [t, c]; }
  function init(canvas) {
    R = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance' }); R.autoClear = true; R.setPixelRatio(1); R.setClearColor(0, 0);
    let s = 7; const rnd = () => (s = s * 16807 % 2147483647) / 2147483647, n = 256, d = new Uint8Array(n * n * 4); for (let i = 0; i < d.length; i++) d[i] = Math.max(0, Math.min(255, (Math.sqrt(-2 * Math.log(rnd() + 1e-9)) * Math.cos(6.2832 * rnd()) / 4.6 + .5) * 255));
    const t = new THREE.DataTexture(d, n, n); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; V.tn.value = t;
    [sS, cS] = shadowCam(2048, 19); [sD, cD] = shadowCam(512, 1.5); U.shS.value = sS.depthTexture; U.shD.value = sD.depthTexture;
    tri = new THREE.Scene(); const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3)); const m = new THREE.Mesh(g); m.frustumCulled = false; tri.add(m); tri.m = m; qs = pass(EDGE, V); qc = pass(COMP, V);
  }
  function size(w, h) {
    w = Math.max(16, Math.round(w)); h = Math.max(16, Math.round(h)); if (w === W && h === H) return; W = w; H = h; R.setSize(w, h, false); tG && (tG.dispose(), tG.depthTexture.dispose(), tE.dispose());
    tG = new THREE.WebGLMultipleRenderTargets(w, h, 2, { minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, depthTexture: new THREE.DepthTexture(w, h, THREE.UnsignedIntType) }); tG.depthTexture.minFilter = tG.depthTexture.magFilter = THREE.NearestFilter;
    tE = new THREE.WebGLRenderTarget(w, h, { generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, depthBuffer: false });
    V.t0.value = tG.texture[0]; V.t1.value = tG.texture[1]; V.td.value = tG.depthTexture; V.te.value = tE.texture; V.res.value.set(w, h); V.S.value = Math.max(w, h) / 900;
  }
  function shade(scene, target, cam, mtx, at, pick) {   // 太陽から見た奥行き
    cam.position.copy(at).addScaledVector(SUN, 45); cam.lookAt(at); cam.updateMatrixWorld(); const back = [];
    scene.traverse(o => { if (o.isMesh) { back.push([o, o.visible, o.material]); if (o.visible && pick(o)) o.material = o.userData.shadow; else o.visible = false; } });
    R.setRenderTarget(target); R.clear(); R.render(scene, cam); back.forEach(([o, v, m]) => { o.visible = v; o.material = m; }); mtx.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse);
  }
  const prev = { w: null, h: null }, P = new THREE.Vector3(); let pw = new THREE.Vector3(), first = true;
  const scr = (p, cam) => { P.copy(p).project(cam); return [(P.x * .5 + .5) * W, (P.y * .5 + .5) * H]; };
  function draw(scene, cam, focus, statics) {
    if (statics) shade(scene, sS, cS, U.mS.value, new THREE.Vector3(1, -4, 1), o => !o.userData.hero && !o.userData.noShadow);
    shade(scene, sD, cD, U.mD.value, new THREE.Vector3(focus.x, focus.y, focus.z + .7), o => o.userData.hero); U.hero.value.copy(focus);
    cam.updateMatrixWorld(); const a = scr(focus, cam);   // 紙の上の筆あとを、景色と人にくっつけて動かす
    if (first) first = false; else { cam.updateMatrixWorld(); const b = scr(pw, cam); const o = prev.w; V.offW.value.x += b[0] - o[0]; V.offW.value.y += b[1] - o[1]; V.offH.value.x += a[0] - o[0]; V.offH.value.y += a[1] - o[1]; } prev.w = a; pw.copy(focus);
    R.setRenderTarget(tG); R.clear(); R.render(scene, cam); tri.m.material = qs; R.setRenderTarget(tE); R.render(tri, cam); tri.m.material = qc; R.setRenderTarget(null); R.render(tri, cam);
  }
  return { U, V, SUN, NEAR, FAR, init, size, draw, mat, shadowOf, get R() { return R; }, jump() { first = true; } };
})();
