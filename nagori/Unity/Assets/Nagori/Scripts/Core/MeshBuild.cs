using System.Collections.Generic;

namespace Nagori.Core
{
    /// <summary>
    /// Blender (右手系・Zが上) の形を Unity (左手系・Yが上) に直した配列。
    /// 色のa=そよぎ / UV0=陰影用の向き+影を受けない印 / UV1.x=空の見え方 / UV2,3=骨の番号と重み
    /// </summary>
    public sealed class MeshBuild
    {
        public int Count;
        public float[] Position, Normal, Shade, Sky, BoneIndex, BoneWeight;   // 3,3,4,1,4,4 個ずつ
        public byte[] Color;
        public int[] Triangles;
        public float[] Min = { 1e9f, 1e9f, 1e9f }, Max = { -1e9f, -1e9f, -1e9f };

        public static MeshBuild From(BinFile f, string name)
        {
            Dictionary<string, object> h = f.Map(name);
            int n = BinFile.Int(h["n"]);
            float[] lo = BinFile.Floats(h["lo"]), sc = BinFile.Floats(h["sc"]);
            var p = f.Array<ushort>(h["pos"]); var no = f.Array<sbyte>(h["nor"]); var sn = f.Array<sbyte>(h["sn"]); var ix = f.Array<uint>(h["idx"]);
            var m = new MeshBuild { Count = n, Color = f.Array<byte>(h["col"]), Position = new float[n * 3], Normal = new float[n * 3], Shade = new float[n * 4], Sky = new float[n], Triangles = new int[ix.Length] };
            for (int i = 0; i < n; i++)
            {
                for (int k = 0; k < 3; k++)
                {
                    int u = k == 0 ? 0 : 3 - k;   // YとZを入れかえる
                    float v = lo[k] + p[i * 4 + k] / 65535f * sc[k];
                    m.Position[i * 3 + u] = v;
                    if (v < m.Min[u]) m.Min[u] = v;
                    if (v > m.Max[u]) m.Max[u] = v;
                    m.Normal[i * 3 + u] = no[i * 4 + k] / 127f;
                    m.Shade[i * 4 + u] = sn[i * 4 + k] / 127f;
                }
                m.Shade[i * 4 + 3] = sn[i * 4 + 3] / 127f;
                m.Sky[i] = p[i * 4 + 3] / 65535f;
            }
            for (int i = 0; i < ix.Length; i += 3) { m.Triangles[i] = (int)ix[i]; m.Triangles[i + 1] = (int)ix[i + 2]; m.Triangles[i + 2] = (int)ix[i + 1]; }
            if (h.ContainsKey("bi"))
            {
                var bi = f.Array<byte>(h["bi"]); var bw = f.Array<ushort>(h["bw"]);
                m.BoneIndex = new float[n * 4]; m.BoneWeight = new float[n * 4];
                for (int i = 0; i < n * 4; i++) { m.BoneIndex[i] = bi[i]; m.BoneWeight[i] = bw[i] / 65535f; }
            }
            return m;
        }
    }
}
