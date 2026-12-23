// 仕上げ。1) 線になる場所をさがす  2) ペン線・水彩・斜線・紙で絵にする (Art/sketch.py と同じ考え方)
#ifndef NAGORI_FINISH
#define NAGORI_FINISH
Texture2D _FormA; SamplerState sampler_FormA;
Texture2D _FormB; SamplerState sampler_FormB;
Texture2D _FormC; SamplerState sampler_FormC;
Texture2D _EdgeTex; SamplerState sampler_EdgeTex;
Texture2D _Grain; SamplerState sampler_Grain;
float4 _PaintRes;                 // 幅, 高さ, 基準の大きさ(900px=1), 線の太さ
float4 _InkScroll, _SkyScroll;    // xy=景色 zw=少年 / xy=空
float _Boil, _Fade, _Hand;       // _Hand = 手描きの強さ 0..1
#define RES _PaintRes.xy
#define SZ _PaintRes.z
struct FinMid { float4 clip : SV_POSITION; float2 uv : TEXCOORD0; };

float3 Unpack3(float2 e) { e = e * 2.0 - 1.0; float3 n = float3(e.x, 1.0 - abs(e.x) - abs(e.y), e.y); if (n.y < 0.0) n.xz = (1.0 - abs(n.zx)) * float2(n.x >= 0.0 ? 1.0 : -1.0, n.z >= 0.0 ? 1.0 : -1.0); return normalize(n) * 0.5 + 0.5; }

float4 EdgeFrag(FinMid i) : SV_Target
{
    float2 px = 1.0 / RES, base = (floor(i.uv * RES) + 0.5) * px; float3 n[9], c[9]; float z[9]; float id = 0;
    for (int k = 0; k < 9; k++)
    {
        float2 u = base + float2(k % 3 - 1, k / 3 - 1) * px; float d = _FormC.SampleLevel(sampler_FormC, u, 0).r; float4 b = _FormB.SampleLevel(sampler_FormB, u, 0); bool on = d > 0.0;
        n[k] = on ? Unpack3(b.xy) : float3(0.5, 0.5, 0.5); c[k] = on ? _FormA.SampleLevel(sampler_FormA, u, 0).rgb : float3(0.98, 0.98, 0.98); z[k] = log(on ? d : 400.0); if (k == 4) id = b.a;
    }
    float3 nx = n[2] + 2.0 * n[5] + n[8] - n[0] - 2.0 * n[3] - n[6], ny = n[6] + 2.0 * n[7] + n[8] - n[0] - 2.0 * n[1] - n[2], cx = c[2] + 2.0 * c[5] + c[8] - c[0] - 2.0 * c[3] - c[6], cy = c[6] + 2.0 * c[7] + c[8] - c[0] - 2.0 * c[1] - c[2];
    float zx = z[2] + 2.0 * z[5] + z[8] - z[0] - 2.0 * z[3] - z[6], zy = z[6] + 2.0 * z[7] + z[8] - z[0] - 2.0 * z[1] - z[2];
    float en = dot(sqrt(nx * nx + ny * ny), float3(1, 1, 1)), ec = dot(sqrt(cx * cx + cy * cy), float3(1, 1, 1)), ez = length(float2(zx, zy)), nearK = 1.0 - smoothstep(16.0, 60.0, exp(z[4])) * 0.8, dry = 1.0 - step(0.2, id) * step(id, 0.3);
    float e = saturate(smoothstep(1.0, 2.8, en) * 0.55 + smoothstep(0.05, 0.16, ez) + smoothstep(0.8, 1.9, ec) * 0.55 * dry) * nearK, r = saturate(smoothstep(0.05, 0.16, ez) + smoothstep(0.8, 1.9, ec) * 0.8 * dry) * nearK; return float4(e, r, nearK, 1);
}

float4 G4(float2 u) { return _Grain.SampleLevel(sampler_Grain, u, 0); }
float N1(float2 p, float2 s, float ang, float2 seed, int oc) { float c = cos(ang), q = sin(ang); float2 u = float2(p.x * c + p.y * q, -p.x * q + p.y * c) / (s * SZ * 256.0) + seed; float a = 1, t = 0; for (int k = 0; k < oc; k++) { t += a * (G4(u).r - 0.5); u = u * 2.0 + 0.37; a *= 0.55; } return t * 4.6; }
float2 N2(float2 p, float s, float2 seed) { float2 u = p / (s * SZ * 256.0) + seed; return ((G4(u).rg - 0.5) + 0.55 * (G4(u * 2.0 + 0.37).ba - 0.5)) * 4.6; }
float Hatch(float2 p, float ang, float gap, float2 seed, float amt) { float u = p.x * cos(ang) + p.y * sin(ang) + N2(p, 48.0, seed).x * 2.6 * SZ, q = abs(frac(u / (gap * SZ)) - 0.5) * 2.0, w = saturate(amt) * 0.42 * clamp(0.8 + 0.35 * N2(p, 30.0, seed + 0.3).x, 0.2, 1.4); return smoothstep(w + 0.16, w - 0.06, q) * step(0.03, amt); }
float EdgeAt(float2 p) { return _EdgeTex.SampleLevel(sampler_EdgeTex, p / RES, 0).r; }

float4 FinishFrag(FinMid i) : SV_Target
{
    const float3 PAPER = float3(0.984, 0.949, 0.867), INK = float3(0.263, 0.188, 0.227);
    float2 uv = i.uv, f = uv * RES; float hero = step(0.75, _FormB.SampleLevel(sampler_FormB, uv, 0).a); float2 p = f - lerp(_InkScroll.xy, _InkScroll.zw, hero), bs = float2(_Boil * 0.173, _Boil * 0.311);
    // 線: ゆれ・筆圧・二度なぞり
    float wb = lerp(0.3, 1.0, _Hand), soft = lerp(0.25, 1.0, _Hand);
    float busy = smoothstep(0.16, 0.40, _EdgeTex.SampleLevel(sampler_EdgeTex, uv, log2(max(SZ, 0.5) * 13.0)).r), press = lerp(0.74, clamp(0.72 + 0.42 * N1(p, float2(34, 34), 0, float2(0.8, 0.1), 3), 0.15, 1.25), soft);
    float2 w1 = f + N2(p, 38.0, float2(0.11, 0.7) + bs) * 1.5 * SZ * wb, w2 = f + N2(p, 38.0, float2(0.43, 0.2) + bs) * 1.7 * SZ * wb; float k = 0.9 * SZ * _PaintRes.w, e = EdgeAt(w1);
    float e2 = max(max(EdgeAt(w1 + float2(k, 0)), EdgeAt(w1 - float2(k, 0))), max(EdgeAt(w1 + float2(0, k)), EdgeAt(w1 - float2(0, k)))); e = max(e, e2 * 0.6 * step(0.85, press)); e = min(1.0, (e * 0.6 + e2 * 0.4) * 1.35);
    float l2 = EdgeAt(w2) * smoothstep(0.0, 0.9, N1(p, float2(60, 60), 0, float2(0.9, 0.33) + bs, 2)) * 0.55 * _Hand, ink = clamp(max(e * press, l2) * (1.0 - 0.75 * busy) * (0.80 + 0.25 * N1(p, float2(2.2, 2.2), 0, float2(0.4, 0.4), 1)) * lerp(0.72, 1.0, _Hand), 0.0, 0.95);
    // 色: 線と少しずれた水彩
    float2 wc = (f + N2(p, 46.0, float2(0.31, 0.55)) * 2.1 * SZ * wb) / RES; float4 a = _FormA.SampleLevel(sampler_FormA, wc, 0), g = _FormB.SampleLevel(sampler_FormB, wc, 0); float z = _FormC.SampleLevel(sampler_FormC, wc, 0).r; bool on = z > 0.0; if (!on) z = 400.0;
    float farK = smoothstep(24.0, 95.0, z) * 1.3, nearK = 1.0 - smoothstep(16.0, 60.0, z) * 0.8, gh = step(0.4, g.a) * step(g.a, 0.6), wat = step(0.2, g.a) * step(g.a, 0.3);
    float sh = smoothstep(0.18, 0.52, a.a + 0.10 * N1(p, float2(20, 9), -0.5, float2(0.1, 0.1), 3)), ao = lerp(0.38, 1.0, smoothstep(0.08, 0.85, g.z * 2.0)); float3 C = a.rgb + (a.rgb - dot(a.rgb, float3(1, 1, 1) / 3.0)) * 0.10;
    float3 litK = C * float3(1, 0.98, 0.925) * 1.02 + 0.035, shd = C * lerp(float3(0.702, 0.651, 0.839), float3(0.62, 0.78, 0.93), wat) * (0.80 + 0.22 * ao), img = lerp(shd, litK, sh); if (gh > 0.5) img = lerp(C * 0.86, C * 1.04, sh);
    float pig = clamp(1.0 + soft * (0.085 * N1(p, float2(70, 45), 0, float2(0.12, 0.6), 3) + 0.050 * N1(p, float2(26, 3.2), 0.62, float2(0.5, 0.2), 3) + 0.030 * N1(p, float2(2, 2), 0, float2(0.6, 0.6), 1)), 0.6, 1.4); img = PAPER * (1.0 - (1.0 - img / PAPER) * pig);
    float eb = _EdgeTex.SampleLevel(sampler_EdgeTex, uv, log2(max(SZ, 0.4) * 5.2)).g, rim = saturate(eb * 1.5) * (1.0 - 0.6 * busy); img *= 1.0 - 0.13 * rim;
    float gap = smoothstep(0.75, 1.25, N1(p, float2(24, 11), 0.6, float2(0.77, 0.3), 3)) * saturate(eb * 3.2) * sh * (1.0 - 0.8 * busy) * (1.0 - gh); img = lerp(img, PAPER, gap * 0.8 * _Hand); img = lerp(img, float3(0.812, 0.918, 0.878), min(farK * 0.60, 0.78));
    // クレヨンの空と、塗り残しの雲
    float2 Q = float2(f.x, RES.y - f.y) / RES.y + _SkyScroll.xy; float t = saturate(Q.y / 0.62); float3 sc = lerp(float3(0.373, 0.765, 0.839), float3(0.847, 0.941, 0.875), t); sc = lerp(PAPER, sc, clamp(0.80 + 0.10 * (1.0 - soft) + 0.20 * soft * N1(p, float2(60, 3.4), 0.35, float2(0.21, 0.4), 3), 0.0, 1.1));
    float X = Q.x - 2.4 * floor(Q.x / 2.4), cl = -1.0; const float3 cs[8] = { float3(1.02, 0.20, 0.16), float3(1.17, 0.165, 0.13), float3(0.90, 0.235, 0.09), float3(0.36, 0.10, 0.10), float3(0.50, 0.13, 0.08), float3(1.74, 0.27, 0.12), float3(1.90, 0.23, 0.10), float3(2.16, 0.11, 0.07) };
    for (int j = 0; j < 8; j++) { float dy = Q.y - cs[j].y; cl = max(cl, 1.0 - length(float2((X - cs[j].x) / 1.7, dy * (dy > 0.0 ? 1.9 : 1.0))) / cs[j].z); }
    float cn = cl + 0.16 * N1((Q + 1.0) * RES.y, float2(60, 60), 0, float2(0.11, 0.9), 4), cc = smoothstep(0.02, 0.10, cn), low = smoothstep(0.30, 0.75, cn + (Q.y - 0.20) * 2.2); sc = lerp(sc, lerp(PAPER, float3(0.663, 0.796, 0.878), low * 0.35), cc); float ci = smoothstep(0.0, 0.5, cc) * smoothstep(1.0, 0.5, cc) * 0.32 * press;
    if (!on) { img = sc; ink = max(ink, ci); }
    // 斜線の影
    float dk = on ? smoothstep(0.35, 0.95, 1.0 - sh) * max(0.0, 1.0 - farK) * nearK * (1.0 - 0.65 * smoothstep(0.10, 0.30, _EdgeTex.SampleLevel(sampler_EdgeTex, uv, log2(max(SZ, 0.4) * 16.0)).r)) * (1.0 - gh) * (1.0 - wat * 0.8) : 0.0;
    float hh = clamp(Hatch(p, -0.62, 6.6, float2(0.51, 0.51) + bs, dk * 0.85) * 0.34 + Hatch(p, 0.75, 7.4, float2(0.61, 0.2) + bs, dk * smoothstep(0.62, 0.40, ao) * 0.7) * 0.22, 0.0, 0.55) * _Hand; img = lerp(img, img * float3(0.353, 0.290, 0.471), hh);
    float3 ic = lerp(INK, float3(0.16, 0.36, 0.58), max(gh, wat * 0.8)); img = lerp(img, img * 0.22 + ic * 0.78, ink * lerp(1.0, 0.75, max(gh, wat)));
    // 紙の地と、画用紙のふち
    img = saturate(img) * (1.0 + 0.020 * N1(f, float2(1.6, 1.6), 0, float2(0.71, 0.71), 2)); float L = dot(img, float3(1, 1, 1) / 3.0); img = L + (img - L) * 1.06;
    float2 v = abs(uv - 0.5) * 2.0; img = lerp(img, PAPER, smoothstep(0.965, 0.995, max(v.x, v.y) + 0.018 * N1(f, float2(40, 40), 0, float2(0.3, 0.3), 3)));
    float fd = smoothstep(_Fade - 0.25, _Fade + 0.05, 0.5 + 0.28 * N1(f, float2(120, 30), 0.5, float2(0.2, 0.9), 3)); img = lerp(img, PAPER, _Fade <= 0.0 ? 1.0 : _Fade >= 1.3 ? 0.0 : fd);
    return float4(saturate(img), 1);
}
#endif
