// Art/export_demo.py が書き出した .bin を読む
const TYPES = { uint16: Uint16Array, uint8: Uint8Array, int8: Int8Array, uint32: Uint32Array, float32: Float32Array };
async function loadBin(url, onBytes) {
  const r = await fetch(url); if (!r.ok) throw new Error(url + ' ' + r.status);
  const parts = []; let n = 0; if (r.body) { const rd = r.body.getReader(); for (;;) { const { done, value } = await rd.read(); if (done) break; parts.push(value); n += value.length; onBytes(value.length); } } else { const b = new Uint8Array(await r.arrayBuffer()); parts.push(b); n = b.length; onBytes(n); }
  const all = new Uint8Array(n); let o = 0; for (const p of parts) { all.set(p, o); o += p.length; }
  const hl = new DataView(all.buffer).getUint32(0, true), head = JSON.parse(new TextDecoder().decode(all.subarray(4, 4 + hl))), base = 4 + hl;
  return { head, arr: ([off, len, t]) => new TYPES[t](all.buffer, base + off, len) };
}
function geo(bin, name) {
  const h = bin.head[name], g = new THREE.BufferGeometry(), at = (k, a, s, n) => g.setAttribute(k, new THREE.BufferAttribute(bin.arr(a), s, n));
  at('pos', h.pos, 4, true); at('col', h.col, 4, true); at('nor', h.nor, 4, true); at('sn', h.sn, 4, true); if (h.bi) { at('bi', h.bi, 4, false); at('bw', h.bw, 4, true); }
  g.setIndex(new THREE.BufferAttribute(bin.arr(h.idx), 1)); g.userData = { lo: h.lo, sc: h.sc }; return g;
}
function mesh(bin, name, def, id, tag = {}) {
  const g = geo(bin, name), m = Paint.mat(def, id); m.uniforms.lo.value.fromArray(g.userData.lo); m.uniforms.sc.value.fromArray(g.userData.sc);
  const o = new THREE.Mesh(g, m); o.frustumCulled = false; o.userData = { shadow: Paint.shadowOf(m), ...tag }; o.name = name; return o;
}
