using System;
using System.Collections.Generic;

namespace Nagori.Core
{
    /// <summary>歩ける地面の高さと、よけるもの。座標は x=東, y=北, 高さ (Unity では x, z, y)</summary>
    public sealed class Land
    {
        public struct Circle { public float X, Y, R; public Circle(float x, float y, float r) { X = x; Y = y; R = r; } }
        public readonly float X0, Y0, D; public readonly int W, H; public readonly float[] Height;
        public readonly List<Circle> Solids = new List<Circle>();
        // 家 (中心, 傾き, 半分の幅)
        public const float HouseX = -1.2f, HouseY = 2.2f, HouseA = -.18f, HouseHX = 3.35f, HouseHY = 2.4f;

        public Land(BinFile f)
        {
            var h = f.Map("height"); X0 = BinFile.Float(h["x0"]); Y0 = BinFile.Float(h["y0"]); D = BinFile.Float(h["d"]); W = BinFile.Int(h["w"]); H = BinFile.Int(h["h"]); Height = f.Array<float>(h["a"]);
        }

        public float At(float x, float y)
        {
            float u = Clamp((x - X0) / D, 0, W - 1.001f), v = Clamp((y - Y0) / D, 0, H - 1.001f); int i = (int)u, j = (int)v, k = j * W + i; float a = u - i, b = v - j;
            return (Height[k] * (1 - a) + Height[k + 1] * a) * (1 - b) + (Height[k + W] * (1 - a) + Height[k + W + 1] * a) * b;
        }

        public void Solve(ref float x, ref float y)
        {
            foreach (var c in Solids) Push(ref x, ref y, c.X, c.Y, c.R + .2f);
            float s = (float)Math.Sin(HouseA), q = (float)Math.Cos(HouseA), dx = x - HouseX, dy = y - HouseY, u = dx * q + dy * s, v = -dx * s + dy * q;
            if (Math.Abs(u) < HouseHX && Math.Abs(v) < HouseHY)
            {
                if (HouseHX - Math.Abs(u) < HouseHY - Math.Abs(v)) u = (u < 0 ? -1 : 1) * HouseHX; else v = (v < 0 ? -1 : 1) * HouseHY;
                x = HouseX + u * q - v * s; y = HouseY + u * s + v * q;
            }
            x = Clamp(x, -8.6f, 11.2f); y = Clamp(y, -12.6f, 1.2f);
        }

        public static void Push(ref float x, ref float y, float cx, float cy, float r)
        {
            float dx = x - cx, dy = y - cy, l = (float)Math.Sqrt(dx * dx + dy * dy);
            if (l < r && l > 1e-4f) { x = cx + dx / l * r; y = cy + dy / l * r; }
        }

        /// <summary>目線が家にめり込まない距離</summary>
        public static float ClearDistance(float x, float y, float dirX, float dirY, float want)
        {
            float s = (float)Math.Sin(HouseA), q = (float)Math.Cos(HouseA), ox = x - HouseX, oy = y - HouseY, u = ox * q + oy * s, v = -ox * s + oy * q, a = dirX * q + dirY * s, b = -dirX * s + dirY * q, t0 = 0, t1 = want;
            Slab(u, a, HouseHX + 1.3f, ref t0, ref t1); Slab(v, b, HouseHY + .5f, ref t0, ref t1);
            return t1 > t0 ? Math.Max(1.6f, t0 - .2f) : want;
        }
        static void Slab(float o, float d, float h, ref float t0, ref float t1)
        {
            if (Math.Abs(d) < 1e-5f) { if (Math.Abs(o) > h) t1 = -1; return; }
            float p = (-h - o) / d, q = (h - o) / d; t0 = Math.Max(t0, Math.Min(p, q)); t1 = Math.Min(t1, Math.Max(p, q));
        }
        public static float Clamp(float v, float a, float b) { return v < a ? a : v > b ? b : v; }

        /// <summary>岩・木・柵など、最初から置いてあるもの</summary>
        public static readonly float[,] DefaultSolids =
        {
            { -4.9f, -4.3f, .6f }, { -4.2f, -4.8f, .4f }, { -7.4f, -7, .85f }, { -6.4f, -7.7f, .45f }, { 6.4f, -5.7f, .55f }, { 7.1f, -6.3f, .38f }, { 2.1f, -8.3f, .46f }, { 2.8f, -8.8f, .32f }, { -1.5f, -10.3f, .55f }, { 8.8f, -9.1f, .6f }, { 4.5f, -10.8f, .42f }, { 10.6f, -5.2f, .75f }, { 5, -3.6f, .35f },
            { -5.4f, -.6f, .8f }, { -4.9f, .4f, .9f }, { 3.6f, .1f, .75f }, { 4.7f, 1.2f, 1 }, { 7, 1, .8f }, { -8.2f, -1.2f, 1 }, { 8.9f, 4.6f, .6f }, { -3.55f, -3.7f, .35f }, { -2.35f, -1.35f, .42f }, { -2.95f, -1.5f, .34f }, { 8.3f, -7.6f, .22f },
            { 4.5f, -1.6f, .22f }, { 5.45f, -1.88f, .22f }, { 6.4f, -2.16f, .22f }, { 7.35f, -2.44f, .22f }, { 8.3f, -2.72f, .22f }, { 9.25f, -3.0f, .22f }, { 10.2f, -3.28f, .22f },
        };
    }
}
