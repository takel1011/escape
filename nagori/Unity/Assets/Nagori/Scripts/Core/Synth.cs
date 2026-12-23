using System;

namespace Nagori.Core
{
    /// <summary>音は全部ここで合成する: 潮騒・鐘・足音・小さな曲。返すのは -1..1 の波形 (モノラル)</summary>
    public static class Synth
    {
        public const int Rate = 44100;
        static readonly int[] Scale = { 0, 2, 4, 5, 7, 9, 10 };
        static float Hz(int d) { int o = (int)Math.Floor(d / 7.0); return 196f * (float)Math.Pow(2, (Scale[d - o * 7] + 12 * o) / 12.0); }

        static void Tone(float[] o, float t, float hz, float len, bool triangle, float vol, float attack = .01f)
        {
            int a = (int)(t * Rate), n = (int)(len * Rate); double ph = 0, st = hz / Rate; float decay = (float)Math.Log(.0003f / vol);
            for (int i = 0; i < n; i++, ph += st)
            {
                float s = i / (float)Rate, g = s < attack ? vol * s / attack : vol * (float)Math.Exp(decay * (s - attack) / Math.Max(.01f, len - attack)); double f = ph - Math.Floor(ph);
                float w = triangle ? (float)(4 * Math.Abs(f - .5) - 1) : (float)Math.Sin(2 * Math.PI * f);
                o[(a + i) % o.Length] += w * g;
            }
        }
        static void Noise(float[] o, float t, float len, float hz, float vol, int seed)
        {
            var r = new Random(seed); int a = (int)(t * Rate), n = (int)(len * Rate); float lo = 0, bd = 0, f = 2 * (float)Math.Sin(Math.PI * hz / Rate);
            for (int i = 0; i < n && a + i < o.Length; i++) { float x = (float)(r.NextDouble() * 2 - 1), hi = x - lo - bd * .9f; bd += f * hi; lo += f * bd; o[a + i] += bd * vol * (float)Math.Exp(-6f * i / n); }
        }
        /// <summary>ひびき。wrap なら輪になった曲として末尾が頭へ回りこむ</summary>
        static float[] Hall(float[] d, float wet, bool wrap)
        {
            var o = (float[])d.Clone(); int[] cl = { 1557, 1617, 1491, 1422, 1277, 1356 }, al = { 225, 556, 441 }; var sum = new float[d.Length];
            foreach (int l in cl) { var b = new float[l]; float lp = 0; int p = 0; for (int pass = wrap ? 0 : 1; pass < 2; pass++) for (int i = 0; i < d.Length; i++) { float y = b[p]; lp = y * .7f + lp * .3f; b[p] = d[i] + lp * .86f; p = (p + 1) % l; if (pass == 1) sum[i] += y; } }
            foreach (int l in al) { var b = new float[l]; int p = 0; for (int i = 0; i < d.Length; i++) { float y = b[p] - .5f * sum[i]; b[p] = sum[i] + .5f * y; p = (p + 1) % l; sum[i] = y; } }
            for (int i = 0; i < o.Length; i++) o[i] += sum[i] * wet / cl.Length;
            return o;
        }
        static void Bell(float[] o, float t, float hz, float vol) { float[,] p = { { 1, 1, 5 }, { 2, .55f, 4 }, { 2.76f, .4f, 2.6f }, { 5.4f, .22f, 1.3f }, { .5f, .45f, 6 } }; for (int i = 0; i < 5; i++) Tone(o, t, hz * p[i, 0], p[i, 2], false, vol * p[i, 1], .004f); }

        public static float[] Effect(string name)
        {
            float[] o;
            switch (name)
            {
                case "bell": o = new float[Rate * 7]; Bell(o, 0, 523, .20f); return Hall(o, .9f, false);
                case "far": o = new float[Rate * 9]; Bell(o, 0, 130.8f, .26f); Bell(o, 2.4f, 130.8f, .16f); return Hall(o, 1.2f, false);
                case "step": o = new float[Rate / 8]; Noise(o, 0, .1f, 1000, .30f, 3); return o;
                case "wet": o = new float[Rate / 4]; Noise(o, 0, .22f, 1700, .34f, 5); return o;
                case "swing": o = new float[Rate / 4]; Noise(o, 0, .24f, 1300, .45f, 7); return o;
                case "talk": o = new float[Rate / 2]; Tone(o, 0, 650, .12f, true, .05f); return Hall(o, .4f, false);
                case "tag": o = new float[Rate * 3]; int[] d = { 0, 2, 4, 7 }; for (int i = 0; i < 4; i++) Tone(o, i * .1f, Hz(d[i] + 7), 1.6f, false, .10f); return Hall(o, .9f, false);
            }
            throw new ArgumentException(name);
        }

        /// <summary>輪になる潮騒 (寄せて返す)</summary>
        public static float[] Sea()
        {
            int n = Rate * 18, f = Rate; var r = new Random(11); var o = new float[n + f]; float b = 0, lp = 0;
            for (int i = 0; i < o.Length; i++) { b = b * .97f + (float)(r.NextDouble() * 2 - 1) * .03f; float w = .5f + .5f * (float)Math.Sin(2 * Math.PI * 2 * i / n), k = .04f + .13f * w; lp += (b * 6 - lp) * k; o[i] = .55f * lp * (.35f + .65f * w); }
            var q = new float[n]; for (int i = 0; i < n; i++) q[i] = i < f ? o[i] * i / f + o[n + i] * (1 - i / (float)f) : o[i]; return q;
        }

        /// <summary>輪になる曲。うち1まわりは旋律を休む</summary>
        public static float[] Song()
        {
            string[] mel = { "4..5..7.6..4....", "3..4..5.2.......", "4..5..7.9..7..5.", "4..2..1.0......." }; int[] ch = { 0, 5, 3, 4 }, at = { 0, 3, 6, 10, 13 }, arp = { 0, 2, 4, 7, 4 }; const float d = .27f; var o = new float[(int)(d * 192 * Rate)];
            for (int s = 0; s < 192; s++)
            {
                int i = s % 16, bar = (s >> 4) % 4, lap = s >> 6, k = Array.IndexOf(at, i); float t = s * d; if (k >= 0) Tone(o, t, Hz(ch[bar] + arp[k]), 1.8f, true, .05f); if (i == 0) Tone(o, t, Hz(ch[bar] - 7), 4, false, .10f, .05f);
                char c = mel[bar][i]; if (c != '.' && lap != 2) Tone(o, t, Hz(c - '0' + 7), 1.7f, false, .075f, .03f); if (lap == 1 && i % 8 == 4) Tone(o, t, Hz(ch[bar] + 14), 1.2f, false, .018f);
            }
            return Hall(o, .8f, true);
        }
    }
}
