using System;
using System.Collections.Generic;

namespace Nagori.Core
{
    /// <summary>少年の動き。骨ごとに回転(xyzw)と位置(xyz)の7数。切りかえは今の姿勢からなめらかに混ぜる</summary>
    public sealed class Motion
    {
        public sealed class Clip { public int Frames; public float Speed; public bool Loop; public float[] Data; }
        public const int Stride = 7;
        public readonly int Bones;
        public readonly Dictionary<string, Clip> Clips = new Dictionary<string, Clip>();
        public string Now { get; private set; } = "Idle";
        public float Time { get; private set; }
        /// <summary>シェーダーへ渡す値 (Unityの座標)。骨ごとに 回転4 + 移動3 + 空き1</summary>
        public readonly float[] Palette;

        readonly float[] head, cur, next, from, probe;
        readonly int[] legs;
        float mix = 1, length = .26f;
        bool blending;

        public Motion(BinFile f)
        {
            var names = (List<object>)f.Head["bones"]; var hd = (List<object>)f.Head["head"];
            Bones = names.Count; head = new float[Bones * 3];
            for (int b = 0; b < Bones; b++) { var h = BinFile.Floats(hd[b]); for (int k = 0; k < 3; k++) head[b * 3 + k] = h[k]; }
            foreach (var kv in f.Map("clips"))
            {
                var c = (Dictionary<string, object>)kv.Value;
                Clips[kv.Key] = new Clip { Frames = BinFile.Int(c["f"]), Speed = BinFile.Float(c["speed"]), Loop = (bool)c["loop"], Data = f.Array<float>(c["a"]) };
            }
            legs = new[] { names.IndexOf("UpperLeg.L"), names.IndexOf("UpperLeg.R"), names.IndexOf("LowerLeg.L"), names.IndexOf("LowerLeg.R") };
            cur = new float[Bones * Stride]; next = new float[Bones * Stride]; from = new float[Bones * Stride]; probe = new float[Bones * Stride]; Palette = new float[Bones * 8];
            Sample("Idle", 0, cur); Step(0, 1);
        }

        void Sample(string name, float t, float[] o)
        {
            Clip c = Clips[name]; int f = c.Frames;
            float k = c.Loop ? ((t % f) + f) % f : Math.Max(0, Math.Min(f - 1, t));
            int i = Math.Min((int)k, f - 1), j = c.Loop ? (i + 1) % f : Math.Min(i + 1, f - 1); float u = k - i; float[] a = c.Data; int n = Bones * Stride;
            for (int b = 0; b < Bones; b++) Blend(a, i * n + b * Stride, a, j * n + b * Stride, u, o, b * Stride);
        }

        static void Blend(float[] a, int p, float[] b, int q, float u, float[] o, int r)
        {
            float s = 0; for (int m = 0; m < 4; m++) s += a[p + m] * b[q + m];
            float g = s < 0 ? -1 : 1;
            for (int m = 0; m < Stride; m++) o[r + m] = a[p + m] * (1 - u) + b[q + m] * u * (m < 4 ? g : 1);
        }

        /// <summary>動きを変える。matchLegs なら足の形がいちばん近いコマから始める</summary>
        public void Play(string name, bool matchLegs = false, float blend = .26f)
        {
            if (Now == name && Clips[name].Loop) return;
            Array.Copy(cur, from, cur.Length); blending = true; mix = 0; length = blend; Now = name; Time = 0;
            if (!matchLegs) return;
            float best = 9;
            for (int k = 0; k < Clips[name].Frames; k++)
            {
                Sample(name, k, probe); float s = 0;
                foreach (int l in legs) { float d = 0; for (int m = 0; m < 4; m++) d += cur[l * Stride + m] * probe[l * Stride + m]; s += 1 - Math.Abs(d); }
                if (s < best) { best = s; Time = k; }
            }
        }

        public void Step(float dt, float rate)
        {
            Time += dt * 30 * rate; Sample(Now, Time, next); mix = Math.Min(1, mix + dt / length); float u = mix * mix * (3 - 2 * mix); if (mix >= 1) blending = false;
            for (int b = 0; b < Bones; b++)
            {
                int o = b * Stride;
                if (blending) Blend(from, o, next, o, u, cur, o); else Array.Copy(next, o, cur, o, Stride);
                float x = cur[o], y = cur[o + 1], z = cur[o + 2], w = cur[o + 3], l = 1f / (float)Math.Sqrt(x * x + y * y + z * z + w * w); x *= l; y *= l; z *= l; w *= l;
                cur[o] = x; cur[o + 1] = y; cur[o + 2] = z; cur[o + 3] = w;
                float hx = head[b * 3], hy = head[b * 3 + 1], hz = head[b * 3 + 2], cx = y * hz - z * hy + w * hx, cy = z * hx - x * hz + w * hy, cz = x * hy - y * hx + w * hz;
                float tx = cur[o + 4] - hx - 2 * (y * cz - z * cy), ty = cur[o + 5] - hy - 2 * (z * cx - x * cz), tz = cur[o + 6] - hz - 2 * (x * cy - y * cx);
                int p = b * 8;   // YとZの入れかえは鏡うつしなので、回転軸は向きが逆になる
                Palette[p] = -x; Palette[p + 1] = -z; Palette[p + 2] = -y; Palette[p + 3] = w; Palette[p + 4] = tx; Palette[p + 5] = tz; Palette[p + 6] = ty; Palette[p + 7] = 0;
            }
        }
    }
}
