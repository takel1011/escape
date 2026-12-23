// 形の描画。色 / 日ざし / 向き / 空の見え方 / 種類 / 奥行き を3枚に書き出し、NagoriFinish が絵にする
#ifndef NAGORI_FORM
#define NAGORI_FORM
float4 _Bone[98];                 // 骨ごとに 回転, 移動 (Core.Motion.Palette)
float4x4 _PaintVP, _SunVPStatic, _SunVPHero, _ShadowVP;
float4 _PaintCam, _PaintFwd, _SunDir, _HeroPos, _LandBox;   // _LandBox = 高さ地図の x0,z0,幅,奥行き
float _PaintTime, _SeaLevel, _Wind;
float _Kind, _Show;               // _Kind: 0景色 .25海 .5人影 1少年 / _Show: 人影の濃さ
Texture2D _SunMapStatic; SamplerState sampler_SunMapStatic;
Texture2D _SunMapHero; SamplerState sampler_SunMapHero;
Texture2D _LandHeight; SamplerState sampler_LandHeight;

struct FormIn { float4 pos : POSITION; float3 nor : NORMAL; float4 col : COLOR; float4 sh : TEXCOORD0; float2 sky : TEXCOORD1; float4 bi : TEXCOORD2; float4 bw : TEXCOORD3; };
struct FormMid { float4 clip : SV_POSITION; float3 world : TEXCOORD0; float3 nor : TEXCOORD1; float4 sh : TEXCOORD2; float4 col : TEXCOORD3; float2 ex : TEXCOORD4; };
struct FormOut { float4 a : SV_Target0; float4 b : SV_Target1; float4 c : SV_Target2; };

float3 Turn(float4 q, float3 v) { return v + 2.0 * cross(q.xyz, cross(q.xyz, v) + q.w * v); }

FormMid FormCommon(FormIn v)
{
    FormMid o; float3 p = v.pos.xyz, n = v.nor, s = v.sh.xyz;
#if defined(NAGORI_SKIN)
    float3 q = 0, a = 0, b = 0;
    for (int i = 0; i < 4; i++) { int k = (int)(v.bi[i] + 0.5) * 2; float w = v.bw[i]; q += w * (Turn(_Bone[k], p) + _Bone[k + 1].xyz); a += w * Turn(_Bone[k], n); b += w * Turn(_Bone[k], s); }
    p = q; n = a; s = b;
#endif
    float3 w0 = mul(unity_ObjectToWorld, float4(p, 1)).xyz; float3x3 m = (float3x3)unity_ObjectToWorld;
#if defined(NAGORI_SWAY)
    float g = v.col.a * _Wind; w0.x += g * (0.10 * sin(_PaintTime * 1.3 + w0.x * 0.55 + w0.z * 0.4) + 0.035 * sin(_PaintTime * 3.1 + w0.z * 2.0)); w0.z += g * 0.05 * sin(_PaintTime * 1.7 + w0.x * 0.8);
    float2 d = w0.xz - _HeroPos.xz; float r = length(d); w0.xz += d / (r + 0.01) * v.col.a * 0.16 * smoothstep(0.55, 0.1, r) * step(abs(w0.y - _HeroPos.y), 0.8);   // 足もとの草が分かれる
#endif
    o.world = w0; o.nor = mul(m, n); o.sh = float4(mul(m, s), v.sh.w); o.col = v.col; o.ex = float2(v.sky.x, p.y); o.clip = 0; return o;
}

float Hash(float2 p) { p = frac(p * float2(123.34, 456.21)); p += dot(p, p + 45.32); return frac(p.x * p.y); }
float Soft(float2 p) { float2 i = floor(p), f = frac(p); f = f * f * (3.0 - 2.0 * f); return lerp(lerp(Hash(i), Hash(i + float2(1, 0)), f.x), lerp(Hash(i + float2(0, 1)), Hash(i + float2(1, 1)), f.x), f.y); }
float2 Pack(float3 n) { n /= abs(n.x) + abs(n.y) + abs(n.z); float2 e = n.y >= 0.0 ? n.xz : (1.0 - abs(n.zx)) * float2(n.x >= 0.0 ? 1.0 : -1.0, n.z >= 0.0 ? 1.0 : -1.0); return e * 0.5 + 0.5; }
float SunMap(Texture2D t, SamplerState ts, float4x4 m, float3 p, float px)
{
    float4 h = mul(m, float4(p, 1)); float3 q = float3(h.xy * 0.5 + 0.5, h.z); if (q.x < 0.0 || q.y < 0.0 || q.x > 1.0 || q.y > 1.0) return 1.0;
    float s = 0; for (int i = 0; i < 4; i++) s += step(q.z, t.SampleLevel(ts, q.xy + px * (float2(i % 2, i / 2) - 0.5), 0).r); return s * 0.25;
}

FormMid FormVert(FormIn v) { FormMid o = FormCommon(v); o.clip = mul(_PaintVP, float4(o.world, 1)); return o; }

FormOut FormFrag(FormMid i)
{
    FormOut o; float3 sun = _SunDir.xyz, w = i.world, c = i.col.rgb; float leaf = i.sh.w, litK = 1, depth = dot(w - _PaintCam.xyz, _PaintFwd.xyz);
#if defined(NAGORI_WATER)
    float2 lu = (w.xz - _LandBox.xy) / _LandBox.zw; float h = _LandHeight.SampleLevel(sampler_LandHeight, lu, 0).r, inside = step(0.0, lu.x) * step(lu.x, 1.0) * step(0.0, lu.y) * step(lu.y, 1.0), dp = lerp(3.0, _SeaLevel - h, inside); if (dp < -0.02) discard;
    float farK = smoothstep(14.0, 70.0, length(w.xz - float2(2, -8))), t = _PaintTime, n = Soft(w.xz * float2(0.35, 0.9) + t * 0.12);
    float ln = abs(frac(w.z * lerp(1.15, 0.16, farK) + (n * 1.5 + 0.35 * sin(w.x * 0.5 + t * 0.5)) + t * 0.10) - 0.5) * 2.0, dash = smoothstep(0.42, 0.62, Soft(w.xz * float2(0.8, 2.4) * lerp(1.0, 0.14, farK) + float2(t * 0.25, 7)));
    float st = smoothstep(0.13, 0.04, ln) * dash, foam = smoothstep(0.07, 0.0, abs(dp - 0.10 - 0.06 * sin(t * 0.9 + w.x * 0.7 + 3.0 * n))) + smoothstep(0.05, 0.0, dp + 0.01) + 0.7 * smoothstep(0.05, 0.0, abs(dp - 0.30 - 0.08 * sin(t * 0.7 + w.x * 0.5 + 4.0 * n))) * dash;
    c = lerp(float3(0.60, 0.87, 0.80), float3(0.27, 0.66, 0.76), smoothstep(0.05, 0.9, dp)); c = lerp(c, float3(0.20, 0.53, 0.70), smoothstep(0.4, 0.75, n) * 0.5 * smoothstep(0.3, 1.0, dp)); c = lerp(c, float3(0.55, 0.83, 0.86), farK * 0.6); c = lerp(c, float3(1.0, 0.99, 0.94), saturate(st * 0.85 + foam));
    litK = SunMap(_SunMapStatic, sampler_SunMapStatic, _SunVPStatic, w + float3(0, 0.03, 0), 0.0005); o.a = float4(c, 0.30 + 0.55 * litK); o.b = float4(Pack(float3(0, 1, 0)), 0.5, _Kind); o.c = float4(depth, 0, 0, 1); return o;
#else
    float3 N = normalize(i.nor), S = normalize(i.sh.xyz), G = cross(ddx(w), ddy(w)); if (dot(G, _PaintCam.xyz - w) < 0.0) G = -G;
    if (dot(G, N) < 0.0 && leaf < 0.5) { if (dot(S, N) > 0.0) S = -S; N = -N; }   // 裏から見た面
  #if defined(NAGORI_SWAY)
    if (dot(S, sun) < 0.0 && leaf < 0.5) S = -S;
  #endif
  #if defined(NAGORI_SKIN) || defined(NAGORI_GHOST)
    S = normalize(S + sun * i.col.a * 1.6);   // 顔と髪は光のほうへ寄せて、影でつぶさない
  #endif
  #if defined(NAGORI_GHOST)
    float k = Soft(float2(w.x * 5.0 + w.y * 3.0, w.y * 34.0)); if (k > _Show * 1.35 - 0.35 * smoothstep(0.55, 0.0, i.ex.y) || (i.ex.y < 0.16 && k > i.ex.y * 4.0)) discard;
    float lum = dot(c, float3(0.3, 0.55, 0.15)); c = lerp(float3(0.36, 0.60, 0.80), float3(0.93, 0.98, 1.0), lum * 0.95 + 0.12);
  #endif
    if (leaf < 0.5) litK = min(SunMap(_SunMapStatic, sampler_SunMapStatic, _SunVPStatic, w + N * 0.025 + sun * 0.03, 0.00045), SunMap(_SunMapHero, sampler_SunMapHero, _SunVPHero, w + sun * 0.035, 0.0016));
    float d = max(dot(S, sun), 0.0), ray = leaf > 0.5 ? d : d * litK, sky = leaf > 0.5 ? 0.45 + 0.275 * (S.y + 1.0) : i.ex.x;
  #if defined(NAGORI_SKIN)
    sky = 0.75 + 0.2 * S.y;
  #endif
    o.a = float4(c, saturate(ray)); o.b = float4(Pack(N), saturate((sky + ray) * 0.5), _Kind); o.c = float4(depth, 0, 0, 1); return o;
#endif
}

// 太陽から見た奥行き。上下と奥行きの約束は環境で違うので、ここで自分でそろえる
FormMid SunVert(FormIn v)
{
    FormMid o = FormCommon(v); float4 q = mul(_ShadowVP, float4(o.world, 1)); o.ex.x = q.z;
#if UNITY_UV_STARTS_AT_TOP
    q.y = -q.y;
#endif
#if defined(UNITY_REVERSED_Z)
    q.z = 1.0 - q.z;
#elif !UNITY_UV_STARTS_AT_TOP
    q.z = q.z * 2.0 - 1.0;
#endif
    o.clip = q; return o;
}
float4 SunFrag(FormMid i) : SV_Target
{
#if defined(NAGORI_SKIN)
    if (i.sh.w > 0.5) discard;   // 細い髪の影で顔を汚さない
#endif
    return float4(i.ex.x, 0, 0, 1);
}

// 編集画面 (Sceneビュー) 用の簡単な見た目
FormMid PeekVert(FormIn v) { FormMid o = FormCommon(v); o.clip = mul(UNITY_MATRIX_VP, float4(o.world, 1)); return o; }
float4 PeekFrag(FormMid i) : SV_Target
{
#if defined(NAGORI_WATER)
    return float4(0.4, 0.75, 0.8, 1);
#else
    float3 c = i.col.rgb;
  #if defined(NAGORI_GHOST)
    c = lerp(float3(0.36, 0.60, 0.80), float3(0.93, 0.98, 1.0), dot(c, float3(0.3, 0.55, 0.15)));
  #endif
    return float4(c * (0.72 + 0.28 * abs(dot(normalize(i.sh.xyz), normalize(float3(-0.55, 0.85, -0.62))))), 1);
#endif
}
#endif
