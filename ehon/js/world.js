// とびだす絵本: 描いた絵を3D空間に立てる (three.js)
// ゲーム座標 (x, y) は、3Dでは (x, 高さ, y * ZS)
const World = (() => {
  const ZS = 1.7, FOV = 44, TAN = Math.tan(FOV * Math.PI / 360), low = matchMedia('(pointer:coarse)').matches;
  const T3 = THREE, V = (x, y, z) => new T3.Vector3(x, y, z);
  let gl, sc, cam3, sun, rt, post, postCam, postMat, root = null, S = null, ratio = 1, slow = 0, tier = 0;
  const U = { time: { value: 0 }, mask: { value: null }, fogC: { value: new T3.Color() }, k: { value: .35 }, hue: { value: 1 } };
  const view = { x: 1130, y: 560, d: 900, e: .38, yaw: 0, up: .177, look: { x: 0, y: 0 } };
  const refl = (v, m) => { v = Math.abs(v) % (2 * m); return v > m ? 2 * m - v : v; };

  const GLSL = `
    uniform float k,hue,time; uniform vec3 fogC; uniform sampler2D mask;
    vec3 forget(vec3 c){ float l=dot(c,vec3(.3,.59,.11)); return mix(mix(vec3(l),c,.14),vec3(.937,.902,.824),.26+k*.24); }
    vec3 air(vec3 c,float d){ return mix(c,mix(forget(fogC),fogC,hue),smoothstep(1500.,4600.,d)*.42); }`;

  function init(canvas) {
    gl = new T3.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance' });
    gl.outputEncoding = T3.LinearEncoding; gl.shadowMap.enabled = true; gl.shadowMap.type = T3.PCFSoftShadowMap; gl.info.autoReset = false;
    cam3 = new T3.PerspectiveCamera(FOV, 1, 60, 9000); sc = new T3.Scene();
    sc.add(new T3.AmbientLight(new T3.Color(.7, .66, .82), 1));
    sun = new T3.DirectionalLight(new T3.Color(.46, .48, .32), 1); sun.castShadow = true;
    sun.shadow.mapSize.setScalar(low ? 1024 : 2048); const c = sun.shadow.camera; c.left = -1050; c.right = 1050; c.top = 900; c.bottom = -900; c.near = 100; c.far = 3600; sun.shadow.bias = -.0006; sun.shadow.radius = 3;
    sc.add(sun, sun.target);
    // ミニチュアのようなピントのぼけと、光のにじみ
    postCam = new T3.OrthographicCamera(-1, 1, 1, -1, 0, 1); post = new T3.Scene();
    postMat = new T3.ShaderMaterial({
      uniforms: { a: { value: null }, z: { value: null }, px: { value: new T3.Vector2() }, edge: { value: new T3.Vector2() }, f: { value: 900 }, q: { value: low ? 8 : 18 } }, depthTest: false, depthWrite: false,
      vertexShader: 'varying vec2 v; void main(){ v=uv; gl_Position=vec4(position.xy,0.,1.); }',
      fragmentShader: `varying vec2 v; uniform sampler2D a,z; uniform vec2 px,edge; uniform float f,q;
        float dz(vec2 u){ float n=texture2D(z,u).x*2.-1.; return 2.*60.*9000./(9060.-n*8940.); }
        float coc(float d){ return d<f ? smoothstep(.22,.6,1.-d/f) : smoothstep(.45,2.6,d/f-1.)*.75; }
        // 輪郭の段差を、縁に沿ってならす (FXAA)
        vec3 even(vec2 u){ vec3 L=vec3(.3,.59,.11), m=texture2D(a,u).rgb; vec2 p=px*edge; float nw=dot(min(texture2D(a,u+vec2(-1.,-1.)*p).rgb,1.),L), ne=dot(min(texture2D(a,u+vec2(1.,-1.)*p).rgb,1.),L), sw=dot(min(texture2D(a,u+vec2(-1.,1.)*p).rgb,1.),L), se=dot(min(texture2D(a,u+p).rgb,1.),L), k=dot(min(m,1.),L);
          float lo=min(k,min(min(nw,ne),min(sw,se))), hi=max(k,max(max(nw,ne),max(sw,se))); if(hi-lo<max(.04,hi*.1)) return m; vec2 r=vec2(-((nw+ne)-(sw+se)),(nw+sw)-(ne+se)); float q=1./(min(abs(r.x),abs(r.y))+max((nw+ne+sw+se)*.03125,.0078)); r=clamp(r*q,-8.,8.)*p;
          vec3 A=.5*(texture2D(a,u+r*(1./3.-.5)).rgb+texture2D(a,u+r*(2./3.-.5)).rgb), B=A*.5+.25*(texture2D(a,u-r*.5).rgb+texture2D(a,u+r*.5).rgb); float b=dot(min(B,1.),L); return b<lo||b>hi?A:B; }
        void main(){ float d=dz(v), c=coc(d); vec3 s=even(v), sum=s, glow=vec3(0.); float w=1., an=2.4*fract(sin(dot(gl_FragCoord.xy,vec2(12.9,78.2)))*43758.5);
          for(int i=0;i<18;i++){ if(float(i)>=q) break; float r=sqrt((float(i)+.5)/q), t=float(i)*2.39996+an; vec2 o=vec2(cos(t),sin(t))*r;
            vec2 u=v+o*px*c*7.; vec3 t1=texture2D(a,u).rgb; float m=c>.02?step(.02,coc(dz(u))+.01):0.; sum+=t1*m; w+=m;
            vec3 g=texture2D(a,v+o*px*26.).rgb; glow+=max(g-.8,0.); }
          vec3 o=sum/w+glow/q*.75; vec2 e=v-.5; o*=1.-dot(e,e)*.36; float l=dot(o,vec3(.3,.59,.11)); o=mix(mix(vec3(.96,.97,1.06),vec3(1.05,1.,.93),clamp(l,0.,1.))*l,o,.62); o=mix(o,vec3(.9,.87,.86),.09); gl_FragColor=vec4(o,1.); }`,
    });
    post.add(new T3.Mesh(new T3.PlaneGeometry(2, 2), postMat));
  }
  function size(w, h) {
    if (!gl) return; ratio = Math.min(devicePixelRatio || 1, [low ? 1.4 : 1.6, 1.1, .8][tier]); gl.setPixelRatio(ratio); gl.setSize(w, h, false);
    rt && (rt.depthTexture.dispose(), rt.dispose()); const W = Math.round(w * ratio), H = Math.round(h * ratio);
    rt = new T3.WebGLRenderTarget(W, H); rt.depthTexture = new T3.DepthTexture(W, H, T3.UnsignedIntType);
    postMat.uniforms.a.value = rt.texture; postMat.uniforms.z.value = rt.depthTexture; postMat.uniforms.px.value.set(ratio / W, ratio / H); postMat.uniforms.edge.value.set(1 / ratio, 1 / ratio); cam3.aspect = w / h; cam3.updateProjectionMatrix();
  }
  function tex(c, mip = true) { const t = new T3.CanvasTexture(c); t.wrapS = t.wrapT = T3.MirroredRepeatWrapping; t.anisotropy = 8; if (!mip) { t.generateMipmaps = false; t.minFilter = T3.LinearFilter; t.wrapS = t.wrapT = T3.ClampToEdgeWrapping; } return t; }

  // ---- 地形: 道は平ら、草地はうねり、奥は高く、水辺はくぼむ ----
  let nz, land;
  function height(x, y) {
    if (!land) return 0; const X = refl(x, LW), Y = y > LH ? 2 * LH - y : y, sm = t => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };
    let v = ((nz(X * .0052 + 3, Y * .009) - .4) * 74 + (nz(X * .016, Y * .024) - .5) * 14) * sm((Math.abs(Y - pathY(X)) - 36) / 120);
    v += sm((rimY(X) + 105 - Y) / 170) * 46 + sm((y - 960) / 200) * 26;
    for (const [a, b, c, d] of land.ponds || []) { const q = Math.hypot((X - a) / c, (Y - b) / d); v = lerp(-11, v, sm((q - 1.02) / .5)); }
    return v;
  }
  function groundMesh() {
    const x0 = -1100, x1 = 3500, y0 = 320, y1 = 1420, nx = 184, ny = 64, g = new T3.PlaneGeometry(1, 1, nx, ny), p = g.attributes.position, uv = g.attributes.uv;
    for (let i = 0; i < p.count; i++) { const x = lerp(x0, x1, uv.getX(i)), y = lerp(y1, y0, uv.getY(i)); p.setXYZ(i, x, height(x, y), y * ZS); uv.setXY(i, x / LW, 1 - y / LH); }
    g.computeVertexNormals();
    const m = new T3.MeshLambertMaterial({ map: tex(S.color) });
    m.onBeforeCompile = s => { Object.assign(s.uniforms, U); s.vertexShader = s.vertexShader.replace('void main() {', 'varying float vD; void main() {').replace('#include <project_vertex>', '#include <project_vertex>\nvD=-mvPosition.z;');
      s.fragmentShader = s.fragmentShader.replace('void main() {', GLSL + 'varying float vD; void main() {').replace('#include <map_fragment>', 'vec3 tc=texture2D(map,vUv).rgb; diffuseColor.rgb*=mix(forget(tc),tc,texture2D(mask,vUv).a);').replace('#include <dithering_fragment>', 'gl_FragColor.rgb=air(gl_FragColor.rgb,vD);'); };
    const o = new T3.Mesh(g, m); o.receiveShadow = true; o.frustumCulled = false; return o;
  }

  // ---- 絵をふくらませる: 輪郭からの距離で厚みをつけたレリーフ ----
  const relief = new WeakMap();
  function puff(s, fat = .17) {
    if (relief.has(s)) return relief.get(s);
    const nx = clamp(Math.round(s.w / 9), 12, 60), ny = clamp(Math.round(s.h / 9), 12, 60), W = nx + 1, H = ny + 1, c = document.createElement('canvas'); c.width = W; c.height = H;
    const q = c.getContext('2d'); q.drawImage(s.c, 0, 0, W, H); const a = q.getImageData(0, 0, W, H).data, D = new Float32Array(W * H), cw = s.w / nx;
    const at = (x, y) => x < 0 || y < 0 || x >= W || y >= H ? 0 : D[y * W + x];
    for (let i = 0; i < W * H; i++) D[i] = a[i * 4 + 3] > 110 ? 1e4 : 0;
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) if (D[y * W + x]) D[y * W + x] = Math.min(D[y * W + x], at(x - 1, y) + 1, y === H - 1 ? 1e4 : at(x, y - 1) + 1, at(x - 1, y - 1) + 1.4, at(x + 1, y - 1) + 1.4);
    for (let y = H; y--;) for (let x = W; x--;) if (D[y * W + x]) D[y * W + x] = Math.min(D[y * W + x], at(x + 1, y) + 1, y === H - 1 ? 1e4 : at(x, y + 1) + 1, y === H - 1 ? 1e4 : at(x + 1, y + 1) + 1.4, y === H - 1 ? 1e4 : at(x - 1, y + 1) + 1.4);
    const R = Math.min(s.w, s.h) * .27, cap = Math.min(s.w, s.h) * fat; let Z = D.map(d => { const t = 1 - Math.min(1, d * cw / R); return cap * Math.sqrt(1 - t * t); });
    for (let k = 0; k < 2; k++) Z = Z.map((v, i) => { const x = i % W, y = i / W | 0, g = (a, b) => Z[clamp(b, 0, H - 1) * W + clamp(a, 0, W - 1)]; return (v * 2 + g(x - 1, y) + g(x + 1, y) + g(x, y - 1) + g(x, y + 1)) / 6; });
    const g = new T3.PlaneGeometry(s.w, s.h, nx, ny), p = g.attributes.position; for (let i = 0; i < p.count; i++) p.setXYZ(i, p.getX(i) + s.w / 2 - s.ax, p.getY(i) - s.h / 2 + s.ay, Z[i]);
    g.computeVertexNormals(); const r = { g, t: tex(s.c), cap }; relief.set(s, r); return r;
  }
  const VS = `uniform float time,sway,lift; uniform vec2 base; uniform sampler2D mask; varying vec2 u; varying vec3 n; varying float d,m;
    void main(){ u=uv; n=normalize(mat3(modelMatrix)*normal); m=texture2D(mask,base).a; vec4 w=modelMatrix*vec4(position,1.); float t=max(position.y,0.); w.x+=sin(time*1.3+base.x*40.+position.x*.012)*t*t*sway; vec4 p=viewMatrix*w; d=-p.z; gl_Position=projectionMatrix*p; if(lift>0.){ vec4 q=projectionMatrix*vec4(p.xy,p.z+lift,1.); gl_Position.z=q.z/q.w*gl_Position.w; } }`;
  const FS = GLSL + `uniform sampler2D map; uniform float al,lit,round,side; uniform vec2 px; varying vec2 u; varying vec3 n; varying float d,m;
    void main(){ vec4 c=texture2D(map,u); float halo=lit<.5&&round>0.?(texture2D(map,u,4.).a*.6+texture2D(map,u,5.).a*.5)*.17*al:0.; if(max(c.a,halo)<(lit<.5?.015:.25)) discard;
      vec3 k2=mix(forget(c.rgb),c.rgb,m); float s=dot(normalize(n),normalize(vec3(-.62,.62,.48))); k2*=mix(vec3(1.),mix(vec3(.62,.6,.82),vec3(1.16,1.12,1.),smoothstep(-.35,.95,s)),lit);
      if(lit<.5&&round>0.){ vec2 e=px*round; float bx=texture2D(map,u+vec2(e.x,0.),3.).a-texture2D(map,u-vec2(e.x,0.),3.).a, by=texture2D(map,u+vec2(0.,e.y),3.).a-texture2D(map,u-vec2(0.,e.y),3.).a;
        float l=dot(vec2(-bx*side,-by),normalize(vec2(-.62,.7))); k2*=mix(vec3(1.),vec3(.7,.66,.9),clamp(-l,0.,1.)*.5); k2=k2*1.16+vec3(.018,.015,.022); k2+=vec3(1.,.93,.8)*clamp(l,0.,1.)*.26*c.a; }
      // 人物のまわりに、消えのこる淡い光
      float a=c.a*al, A=a+halo*(1.-a); vec3 r=(air(k2,d)*a+vec3(1.25,1.2,1.08)*halo*(1.-a))/max(A,.001); gl_FragColor=vec4(r,A); }`;
  function paper(t, x, y, o = {}) { return new T3.ShaderMaterial({ uniforms: { ...U, map: { value: t }, al: { value: 1 }, round: { value: 0 }, side: { value: 1 }, px: { value: new T3.Vector2() }, lit: { value: o.lit ?? 1 }, sway: { value: o.sway || 0 }, lift: { value: o.lift || 0 }, base: { value: new T3.Vector2(x / LW, 1 - y / LH) } }, vertexShader: VS, fragmentShader: FS, transparent: true, side: T3.DoubleSide }); }
  const depthMat = t => new T3.MeshDepthMaterial({ depthPacking: T3.RGBADepthPacking, map: t, alphaTest: .5, side: T3.DoubleSide });
  function stand(s, x, y, o = {}) {
    const r = puff(s, o.fat), m = new T3.Mesh(r.g, paper(r.t, x, Math.min(y, LH), o)), k = o.k || 1;
    m.position.set(x, height(x, y) - 5, y * ZS - Math.max(0, r.cap * k - (o.rad || 0) * .5) * (o.rad ? 1 : 0)); m.scale.set(k * (o.flip || 1), k, k); m.renderOrder = 3;
    if (o.cast !== false) { m.castShadow = true; m.customDepthMaterial = depthMat(r.t); } root.add(m); return m;
  }

  // ---- 遠景: 空・雲・三重の丘を、それぞれ離して立てる ----
  function farLayer(c, w, top, z, sclX, order, drift = 0) {
    const h = 600 * sclX, t = tex(c); t.repeat.set(w / (1700 * sclX), 1);
    const m = new T3.ShaderMaterial({ uniforms: { ...U, map: { value: t }, rep: { value: w / (1700 * sclX) }, drift: { value: drift } }, transparent: true, depthWrite: order > -4, fog: false,
      vertexShader: 'uniform float rep,drift,time; varying vec2 u; void main(){ u=vec2(uv.x*rep+time*drift,uv.y); gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
      fragmentShader: GLSL + 'uniform sampler2D map; varying vec2 u; void main(){ vec4 c=texture2D(map,u); if(c.a<.05) discard; gl_FragColor=vec4(mix(forget(c.rgb),c.rgb,hue),c.a); }' });
    const o = new T3.Mesh(new T3.PlaneGeometry(w, h), m); o.position.set(LW / 2, top - h / 2, z); o.renderOrder = order; o.frustumCulled = false; root.add(o); return o;
  }

  // ---- 草花: 風にゆれる小さな切り絵を何千枚も植える ----
  function meadow() {
    const L = S.L, r = rng(L.seed + 70), n = noise2(L.seed + 5), n2 = noise2(L.seed + 9), [c, g] = mk(8 * 48, 48, 2);
    for (let i = 0; i < 8; i++) { const x = i * 48 + 24; if (i < 4) { tuft(g, r, x, 47, 30, L.ground); tuft(g, r, x + 4, 47, 22, L.ground); } else { flower(g, r, x - 9, 47, 8, L.flowers[(i - 4) % L.flowers.length]); flower(g, r, x + 9, 47, 10.5, L.flowers[(i - 4) % L.flowers.length]); tuft(g, r, x, 47, 15, L.ground); } }
    const P_ = [], B = [], Q = [], I = []; let k = 0;
    for (let i = 0; i < (low ? 5200 : 9000); i++) {
      const x = -700 + r() * 3800, X = refl(x, LW), y = rimY(X) - 10 + r() * 700, Y = Math.min(y, 2 * LH - y); if (Math.abs(Y - pathY(X)) < 58 || inPond(L, X, Y, 1.14)) continue;
      if (n(X * .008, Y * .014) + r() * .25 < .5) continue; const fl = r() < .24, cell = fl ? 4 + Math.floor(n2(X * .006, Y * .01) * 9) % 4 : r() * 4 | 0, s = fl ? 26 + r() * 12 : 24 + r() * 22, h0 = height(x, y) - 1;
      for (const [a, b] of [[-.5, 0], [.5, 0], [.5, 1], [-.5, 1]]) { P_.push(x + a * s, h0 + b * s, y * ZS); Q.push((cell + a * .96 + .5) / 8, b * .97 + .02); B.push(X / LW, 1 - Y / LH, b); } I.push(k, k + 1, k + 2, k, k + 2, k + 3); k += 4;
    }
    const q = new T3.BufferGeometry(); q.setAttribute('position', new T3.Float32BufferAttribute(P_, 3)); q.setAttribute('uv', new T3.Float32BufferAttribute(Q, 2)); q.setAttribute('base', new T3.Float32BufferAttribute(B, 3)); q.setIndex(I);
    const m = new T3.ShaderMaterial({ uniforms: { ...U, map: { value: tex(c) } }, transparent: true, side: T3.DoubleSide,
      vertexShader: 'attribute vec3 base; uniform float time; uniform sampler2D mask; varying vec2 u; varying float d,m; void main(){ u=uv; m=texture2D(mask,base.xy).a; vec3 q=position; q.x+=base.z*(sin(time*1.9+position.x*.012+position.z*.008)*5.+sin(time*4.+position.x*.05)*1.3); vec4 p=modelViewMatrix*vec4(q,1.); d=-p.z; gl_Position=projectionMatrix*p; }',
      fragmentShader: GLSL + 'uniform sampler2D map; varying vec2 u; varying float d,m; void main(){ vec4 c=texture2D(map,u); if(c.a<.35) discard; gl_FragColor=vec4(air(mix(forget(c.rgb),c.rgb,m),d),c.a); }' });
    const o = new T3.Mesh(q, m); o.renderOrder = 2; o.frustumCulled = false; root.add(o);
  }
  function water([x, y, a, b]) {
    const m = new T3.ShaderMaterial({ uniforms: { ...U, base: { value: new T3.Vector2(x / LW, 1 - y / LH) }, r: { value: new T3.Vector2(a, b * ZS) } }, transparent: true, depthWrite: false,
      vertexShader: 'uniform sampler2D mask; uniform vec2 base; varying vec2 p; varying float m; void main(){ p=position.xy; m=texture2D(mask,base).a; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
      fragmentShader: GLSL + `uniform vec2 r; varying vec2 p; varying float m; void main(){ float d=length(p/r); vec2 q=p; q.x+=sin(q.y*.05+time)*9.; float w=sin(q.y*.17+sin(q.x*.021+time*.7)*2.4-time*1.1)*sin(q.x*.033-time*.5+q.y*.04);
        float g=smoothstep(.72,.98,w); float e=smoothstep(.06,.0,abs(d-.93+sin(atan(p.y,p.x)*7.+time)*.012)); vec3 c=mix(vec3(1.,.98,.88),fogC,.3); float s=smoothstep(.2,1.,-p.y/r.y*.5+.5)*.2; gl_FragColor=vec4(mix(forget(c),c,m),(g*.6+e*.5+s)*smoothstep(1.,.96,d)); }` });
    const o = new T3.Mesh(new T3.PlaneGeometry(a * 2, b * 2 * ZS), m); o.rotation.x = -Math.PI / 2; o.position.set(x, -5, y * ZS); o.renderOrder = 1; root.add(o);
  }
  function teaFall(p) {
    const s = V(p.x - 302, height(p.x, p.y) + 268, p.y * ZS - 30), e = V(p.x - 322, -8, 690 * ZS), c = new T3.CatmullRomCurve3([s, V(s.x - 18, s.y - 12, lerp(s.z, e.z, .35)), V(e.x, s.y - 80, lerp(s.z, e.z, .72)), V(e.x, s.y * .4, lerp(s.z, e.z, .95)), e]);
    const m = new T3.ShaderMaterial({ uniforms: { ...U, base: { value: new T3.Vector2(p.x / LW, 1 - p.y / LH) } }, vertexShader: 'uniform sampler2D mask; uniform vec2 base; varying vec2 u; varying vec3 n; varying float m; void main(){ u=uv; n=normalMatrix*normal; m=texture2D(mask,base).a; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
      fragmentShader: GLSL + 'varying vec2 u; varying vec3 n; varying float m; void main(){ float s=sin(u.y*25.1)*.5+.5; float f=smoothstep(.55,1.,sin(u.x*24.-time*9.+floor(u.y*9.)*2.1)); vec3 c=mix(vec3(.55,.24,.17),vec3(.93,.56,.24),clamp(normalize(n).x*-.6+.55,0.,1.)); c=mix(c,vec3(1.,.86,.58),f*.65); gl_FragColor=vec4(mix(forget(c),c,m),1.); }' });
    const o = new T3.Mesh(new T3.TubeGeometry(c, 40, 11, 10), m); o.castShadow = true; root.add(o);
  }

  // ---- 光のにじみと地面のしるし ----
  let glowT, discT, blobT; const glows = [], pool = [];
  function statics() {
    if (glowT) return; const f = (st, n = 128) => { const [c, g] = mk(n, n, 1), q = g.createRadialGradient(n / 2, n / 2, 0, n / 2, n / 2, n / 2); st.forEach(([o, k]) => q.addColorStop(o, k)); g.fillStyle = q; g.fillRect(0, 0, n, n); return tex(c, false); };
    glowT = f([[0, 'rgba(255,205,120,.75)'], [.2, 'rgba(255,190,100,.46)'], [.4, 'rgba(255,178,88,.22)'], [.6, 'rgba(255,168,78,.09)'], [.8, 'rgba(255,160,70,.025)'], [1, 'rgba(255,150,60,0)']]); blobT = f([[0, 'rgba(40,18,80,.55)'], [.55, 'rgba(40,18,80,.32)'], [1, 'rgba(40,18,80,0)']]);
    discT = f([[0, '#fff'], [.97, '#fff'], [1, 'rgba(255,255,255,0)']], 256); ringT = {};
  }
  let ringT; const ring = w => ringT[w] ||= (() => { const [c, g] = mk(256, 256, 1); g.strokeStyle = '#fff'; g.lineWidth = w; g.beginPath(); g.arc(128, 128, 126 - w / 2, 0, TAU); g.stroke(); return tex(c, false); })();
  function lamp(x, h, z, r, prop) { const m = new T3.Mesh(new T3.PlaneGeometry(r * 2, r * 2), new T3.MeshBasicMaterial({ map: glowT, transparent: true, blending: T3.AdditiveBlending, depthWrite: false })); m.position.set(x, h, z); m.renderOrder = 4; root.add(m); glows.push({ m, prop, p: x }); }
  let used = 0;
  function decal(kind, x, y, rx, ry, col = '#ffffff', op = 1, rot = 0, lift = 2) {
    let m = pool[used++]; if (!m) { m = new T3.Mesh(new T3.PlaneGeometry(2, 2).rotateX(-Math.PI / 2), new T3.MeshBasicMaterial({ transparent: true, depthTest: false, depthWrite: false })); m.renderOrder = 2.5; pool.push(m); sc.add(m); }
    const t = kind === 'blob' ? blobT : kind === 'disc' ? discT : kind === 'bar' ? null : ring(kind); if (m.material.map !== t) { m.material.map = t; m.material.needsUpdate = true; }
    m.visible = true; m.material.color.set(col); m.material.opacity = op; m.position.set(x, height(x, y) + lift, y * ZS); m.scale.set(rx, 1, ry * ZS); m.rotation.y = rot;
  }

  // ---- 登場人物: 毎フレーム描いた絵を立てる ----
  const cast = new Map();
  function actor(key, w, h, ax, ay, x, y, z, flip, draw, o = {}) {
    let a = cast.get(key);
    if (!a) {
      const s = o.res || 2, [c, g] = mk(w, h, s), t = tex(c), geo = new T3.PlaneGeometry(w, h).translate(w / 2 - ax, ay - h / 2, 0), m = new T3.Mesh(geo, paper(t, 0, 0, { lit: 0, lift: 100 }));
      m.material.uniforms.mask = { value: white() }; m.material.uniforms.round.value = o.noShadow || o.still ? 0 : 7; m.material.uniforms.px.value.set(1 / w, 1 / h); m.renderOrder = 3; m.castShadow = !o.noShadow; m.customDepthMaterial = depthMat(t); sc.add(m); a = { c, g, t, m, s }; cast.set(key, a);
    }
    a.seen = true; const { g, m } = a; a.n = (a.n || 0) + 1; if (!a.done || (!o.still && (!o.slow || a.n % 2))) { g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, a.c.width, a.c.height); g.setTransform(a.s, 0, 0, a.s, ax * a.s, ay * a.s); g.globalAlpha = 1; draw(g); a.t.needsUpdate = true; a.done = true; }
    m.position.set(x, height(x, y) + z - 1, y * ZS + (o.front || 0)); m.rotation.set(-.1, view.yaw, o.rot || 0); const k = o.k || 1; m.scale.set(flip * k, k, k); m.material.uniforms.al.value = o.al ?? 1; m.material.uniforms.side.value = flip; return m;
  }
  let whiteT; const white = () => whiteT ||= (() => { const [c, g] = mk(4, 4, 1); g.fillRect(0, 0, 4, 4); return tex(c, false); })();
  const drop = m => { m.geometry.dispose(); const t = m.material.uniforms?.map?.value || m.material.map; if (t && t !== glowT) t.dispose(); m.material.dispose(); if (m.customDepthMaterial) m.customDepthMaterial.dispose(); };

  function build(s) {
    statics(); S = s; land = s.L; nz = noise2(s.L.seed + 200); glows.length = 0; if (root) { sc.remove(root); root.traverse(o => o.isMesh && drop(o)); } for (const a of cast.values()) { sc.remove(a.m); drop(a.m); } cast.clear(); root = new T3.Group(); sc.add(root);
    if (U.mask.value) U.mask.value.dispose(); const mt = tex(s.mask, false); mt.wrapS = mt.wrapT = T3.MirroredRepeatWrapping; U.mask.value = mt; U.k.value = s.L.white ? 1 : .35;
    const fc = hex(s.L.sky[1]); U.fogC.value.setRGB(...fc.map(v => v / 255)); gl.setClearColor(U.fogC.value);
    root.add(groundMesh()); const F = s.far; farLayer(F[0], 14000, 2700, -1500, 5.6, -5); farLayer(F[1], 9800, 1600, -1000, 2.7, -4, .0012); farLayer(F[2], 8600, 1110, -480, 2.2, -3); farLayer(F[3], 7200, 860, -40, 1.75, -2); farLayer(F[4], 6000, 640, 330, 1.35, -1);
    meadow(); (s.L.ponds || []).forEach(water);
    for (const p of s.props) {
      const live = p.leaf; p.m = stand(p.s, p.x, p.y, { rad: p.rad, sway: live ? .00009 : 0, fat: p.tag === 'glow' ? .12 : undefined });
      const m = p.m.position, L = (a, b, r) => lamp(p.x + a, m.y + b, m.z + Math.max(70, puff(p.s).cap + 24), r, p);
      if (p.s.spin) { const q = p.s.spin, k = stand(q.c, p.x, p.y, { fat: .05 }); k.position.set(p.x, m.y - q.y, m.z + 42); p.spin = k; }
      if (p.tag === 'lamp') L(36, 100, 95); if (p.tag === 'moon') L(-60, 240, 360); if (p.tag === 'pot') { L(-46, 186, 70); L(42, 180, 70); teaFall(p); }
      if (p.tag === 'glow' && s.id === 'home') for (const [a, b] of [[-278, 258], [-198, 228], [-138, 302], [162, 298], [217, 232], [287, 288], [-62, 182], [56, 212]]) L(a, b, 66);
    }
    // 生け垣と、その奥・両わきの木立
    const r = rng(s.L.seed + 90), B = Array.from({ length: 5 }, (_, i) => P.bush(s.L.seed * 7 + i, s.L.hedge[i % s.L.hedge.length], 1.25)), W = s.props.filter(p => p.leaf && p.rad).map(p => p.s);
    for (let x = -950; x < 3350; x += 66 + r() * 34) for (const d of [0, 1]) stand(B[(nz(x * .006, d) * 4.99) | 0], x + d * 40, rimY(refl(x, LW)) - d * 26 + r() * 6, { k: .85 + r() * .5 + d * .2, cast: false, flip: r() < .5 ? -1 : 1, sway: .00012 });
    if (W.length) { for (let i = 0; i < 15; i++) stand(W[i % W.length], -800 + i * 285 + r() * 130, 338 + r() * 30, { k: .72 + r() * .35, cast: false, flip: i % 2 ? 1 : -1, sway: .00009 }); for (let i = 0; i < 12; i++) stand(W[(i * 3 + 1) % W.length], i % 2 ? -110 - r() * 560 : LW + 110 + r() * 560, 500 + i * 42, { k: .9 + r() * .3, sway: .00009 }); }
  }

  // ---- カメラ ----
  function look(t, k, dt) {
    for (const q of ['x', 'y', 'd', 'e', 'yaw', 'up']) view[q] += (t[q] - view[q]) * Math.min(1, k); const y = view.yaw + view.look.x, e = clamp(view.e + view.look.y, .13, .75);
    const h0 = height(view.x, view.y) * .35, z = view.y * ZS, c = cam3.position; c.set(view.x + Math.sin(y) * Math.cos(e) * view.d, h0 + Math.sin(e) * view.d, z + Math.cos(y) * Math.cos(e) * view.d);
    cam3.lookAt(view.x, h0 + view.up * view.d, z);
    if (shake) { c.x += (Math.random() - .5) * shake; c.y += (Math.random() - .5) * shake; }
    cam3.updateMatrixWorld(); sun.target.position.set(view.x, 0, z - 60); sun.position.set(view.x - 640, 1650, z - 60 - 620);
  }
  const pv = new T3.Vector3();
  function proj(x, y, h) { pv.set(x, height(x, y) + h, y * ZS).applyMatrix4(cam3.matrixWorldInverse); const s = VH / (2 * TAN * -pv.z); return [VW / 2 + pv.x * s, VH / 2 - pv.y * s, pv.z < -60 ? s : 0]; }
  function begin() { used = 0; for (const a of cast.values()) a.seen = false; }
  function render(dt) {
    for (let i = used; i < pool.length; i++) pool[i].visible = false; for (const [k, a] of cast) if (!a.seen) { sc.remove(a.m); drop(a.m); cast.delete(k); }
    U.time.value = T; U.hue.value = S.hue; if (S.maskDirty) { U.mask.value.needsUpdate = true; S.maskDirty = false; }
    for (const g of glows) { g.m.material.opacity = g.prop.col * (g.prop.tag === 'moon' ? .5 : .85) * (.88 + Math.sin(T * 3 + g.p) * .12); g.m.rotation.y = view.yaw; }
    for (const p of S.props) { p.m.material.uniforms.al.value = p.al ?? 1; if (p.spin) { p.spin.rotation.z = -(T * .5 * p.col + p.x); } }
    postMat.uniforms.f.value = view.d; gl.setRenderTarget(rt); gl.render(sc, cam3); gl.setRenderTarget(null); gl.render(post, postCam); gl.info.reset();
    // 重い端末では自動で軽くする
    if (dt > .03) slow++; else slow = Math.max(0, slow - .5); if (slow > 70 && tier < 2) { tier++; slow = 0; postMat.uniforms.q.value = 8; size(innerWidth, innerHeight); if (tier === 2) gl.shadowMap.autoUpdate = true, sun.shadow.mapSize.setScalar(512), sun.shadow.map && (sun.shadow.map.dispose(), sun.shadow.map = null); }
  }
  return { raw: () => ({ sc, U, GLSL }), shot: c => { gl.setRenderTarget(null); gl.render(sc, c); gl.info.reset(); }, init, size, build, look, proj, begin, actor, decal, render, height, view, ZS };
})();
