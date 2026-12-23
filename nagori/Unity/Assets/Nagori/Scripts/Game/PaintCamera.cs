using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace Nagori
{
    /// <summary>
    /// 手描きカメラ。PaintObject を 色/光/向き/奥行き に描き分け、ペン線と水彩に仕上げる。
    /// Unityのふつうの描画は使わない (Camera の Culling Mask は Nothing)。画面の色はガンマ色空間が前提
    /// </summary>
    [ExecuteAlways, RequireComponent(typeof(Camera))]
    public sealed class PaintCamera : MonoBehaviour
    {
        public Shader finish;
        [Tooltip("太陽の来る方向")] public Vector3 sun = new Vector3(-.55f, .85f, -.62f);
        [Tooltip("固定の影をつくる範囲の中心")] public Vector3 shadowCenter = new Vector3(1, 1, -4);
        [Range(.3f, 1)] public float quality = 1;
        [Tooltip("手描きの強さ。斜線の影・線のゆれ・絵の具のむら。1で最大")] [Range(0, 1)] public float hand = .45f;
        [Range(.5f, 2)] public float penWidth = 1;
        [Range(0, 2)] public float wind = 1;
        [Tooltip("線を描き直す速さ (1秒に何回)。0で止まる")] [Range(0, 12)] public float redraw = 3;

        [System.NonSerialized] public float Fade = 1.35f, Sea = -9, Clock;
        [System.NonSerialized] public Vector2 Sky = new Vector2(.6f, 0);
        [System.NonSerialized] public Vector3 Focus = new Vector3(.95f, 3.2f, -2.5f);
        [System.NonSerialized] public Texture Height; [System.NonSerialized] public Vector4 LandBox = new Vector4(-13, -17, 27, 22);

        const int Statics = 2048, Heros = 512; const float StaticR = 19, HeroR = 1.5f, Depth = 90;
        Camera cam; Material mat; CommandBuffer cb; RenderTexture a, b, c, edge, sunStatic, sunHero; Texture2D grain; int staleShadow = 3; readonly RenderTargetIdentifier[] targets = new RenderTargetIdentifier[3];
        Vector2 scrollScene, scrollHero, lastScreen; Vector3 lastFocus; bool hasLast; float seaAtShadow;

        static readonly int VP = Shader.PropertyToID("_PaintVP"), SVP = Shader.PropertyToID("_ShadowVP"), SVS = Shader.PropertyToID("_SunVPStatic"), SVH = Shader.PropertyToID("_SunVPHero");

        void OnEnable()
        {
            cam = GetComponent<Camera>(); cam.cullingMask = 0; cam.clearFlags = CameraClearFlags.SolidColor; cam.backgroundColor = new Color(.984f, .949f, .867f); cam.allowMSAA = false; cam.allowHDR = false;
            cb = new CommandBuffer { name = "手描き" }; staleShadow = 3; hasLast = false;
        }
        void OnDisable() { Free(); if (cb != null) cb.Release(); cb = null; Kill(mat); Kill(grain); mat = null; grain = null; Drop(ref sunStatic); Drop(ref sunHero); }
        static void Kill(Object o) { if (!o) return; if (Application.isPlaying) Destroy(o); else DestroyImmediate(o); }
        static void Drop(ref RenderTexture t) { if (t) { t.Release(); Kill(t); } t = null; }
        void Free() { Drop(ref a); Drop(ref b); Drop(ref c); Drop(ref edge); }
        /// <summary>景色を動かしたら呼ぶ。固定の影を描き直す</summary>
        public void RefreshShadows() { staleShadow = Mathf.Max(staleShadow, 1); }

        static RenderTexture Make(string n, int w, int h, int depth, RenderTextureFormat f, FilterMode m, bool mips = false)
        {
            var t = new RenderTexture(w, h, depth, f, RenderTextureReadWrite.Linear) { name = n, filterMode = m, wrapMode = TextureWrapMode.Clamp, useMipMap = mips, autoGenerateMips = mips, hideFlags = HideFlags.HideAndDontSave }; t.Create(); return t;
        }

        bool Prepare(int w, int h)
        {
            if (!finish || !SystemInfo.SupportsRenderTextureFormat(RenderTextureFormat.RFloat)) return false;
            if (!mat) mat = new Material(finish) { hideFlags = HideFlags.HideAndDontSave };
            if (!grain)
            {
                long s = 7; const int n = 256; var px = new Color32[n * n]; System.Func<double> rnd = () => (s = s * 16807 % 2147483647) / 2147483647.0;
                System.Func<byte> g = () => (byte)Mathf.Clamp((float)((System.Math.Sqrt(-2 * System.Math.Log(rnd() + 1e-9)) * System.Math.Cos(6.2832 * rnd()) / 4.6 + .5) * 255), 0, 255);
                for (int i = 0; i < px.Length; i++) px[i] = new Color32(g(), g(), g(), g());
                grain = new Texture2D(n, n, TextureFormat.RGBA32, false, true) { wrapMode = TextureWrapMode.Repeat, filterMode = FilterMode.Bilinear, hideFlags = HideFlags.HideAndDontSave }; grain.SetPixels32(px); grain.Apply();
            }
            if (!sunStatic) { sunStatic = Make("影 (景色)", Statics, Statics, 24, RenderTextureFormat.RFloat, FilterMode.Point); staleShadow = 3; }
            if (!sunHero) sunHero = Make("影 (少年)", Heros, Heros, 24, RenderTextureFormat.RFloat, FilterMode.Point);
            if (!a || a.width != w || a.height != h)
            {
                Free(); a = Make("色と光", w, h, 24, RenderTextureFormat.ARGB32, FilterMode.Bilinear); b = Make("向きと空", w, h, 0, RenderTextureFormat.ARGB32, FilterMode.Bilinear); c = Make("奥行き", w, h, 0, RenderTextureFormat.RFloat, FilterMode.Point); edge = Make("線", w, h, 0, RenderTextureFormat.ARGB32, FilterMode.Trilinear, true);
                targets[0] = a; targets[1] = b; targets[2] = c; hasLast = false;
            }
            return true;
        }

        static Matrix4x4 SunMatrix(Vector3 s, Vector3 at, float r)
        {
            Vector3 f = -s, x = Vector3.Cross(Vector3.up, f).normalized, y = Vector3.Cross(f, x); var m = Matrix4x4.identity;
            m.SetRow(0, new Vector4(x.x, x.y, x.z, -Vector3.Dot(x, at)) / r); m.SetRow(1, new Vector4(y.x, y.y, y.z, -Vector3.Dot(y, at)) / r); m.SetRow(2, new Vector4(f.x / Depth, f.y / Depth, f.z / Depth, .5f - Vector3.Dot(f, at) / Depth)); return m;
        }

        void Draw(int pass, System.Predicate<PaintObject> pick)
        {
            foreach (var o in PaintObject.All) if (o && o.Mesh && o.Material && pick(o)) cb.DrawMesh(o.Mesh, o.transform.localToWorldMatrix, o.Material, 0, pass, o.Block);
        }

        void OnRenderImage(RenderTexture src, RenderTexture dst)
        {
            int sw = cam.pixelWidth, sh = cam.pixelHeight; float k = quality * Mathf.Min(1, Mathf.Sqrt(3.7e6f / Mathf.Max(1, (float)sw * sh))); int w = Mathf.Max(16, Mathf.RoundToInt(sw * k)), h = Mathf.Max(16, Mathf.RoundToInt(sh * k));
            if (!Prepare(w, h)) { Graphics.Blit(src, dst); return; }
            Vector3 s = sun.normalized; Matrix4x4 hero = SunMatrix(s, Focus + Vector3.up * .7f, HeroR), scenery = SunMatrix(s, shadowCenter, StaticR); if (Mathf.Abs(Sea - seaAtShadow) > .04f || !Application.isPlaying) RefreshShadows();
            cb.Clear();
            cb.SetGlobalVector("_SunDir", s); cb.SetGlobalVector("_HeroPos", Focus); cb.SetGlobalVector("_LandBox", LandBox); cb.SetGlobalFloat("_PaintTime", Clock); cb.SetGlobalFloat("_SeaLevel", Sea); cb.SetGlobalFloat("_Wind", wind); cb.SetGlobalTexture("_LandHeight", Height ? Height : Texture2D.blackTexture);
            cb.SetGlobalMatrix(SVS, scenery); cb.SetGlobalMatrix(SVH, hero);
            if (staleShadow > 0) { staleShadow--; seaAtShadow = Sea; cb.SetRenderTarget(sunStatic); cb.ClearRenderTarget(true, true, Color.white); cb.SetGlobalMatrix(SVP, scenery); Draw(1, o => o.shadow == SunShadow.Scenery); }
            cb.SetRenderTarget(sunHero); cb.ClearRenderTarget(true, true, Color.white); cb.SetGlobalMatrix(SVP, hero); Draw(1, o => o.shadow == SunShadow.Hero);
            cb.SetGlobalTexture("_SunMapStatic", sunStatic); cb.SetGlobalTexture("_SunMapHero", sunHero);
            cb.SetGlobalMatrix(VP, GL.GetGPUProjectionMatrix(cam.projectionMatrix, true) * cam.worldToCameraMatrix); cb.SetGlobalVector("_PaintCam", cam.transform.position); cb.SetGlobalVector("_PaintFwd", cam.transform.forward);
            cb.SetRenderTarget(targets, a); cb.ClearRenderTarget(true, true, Color.clear); Draw(0, o => true);
            Graphics.ExecuteCommandBuffer(cb);

            Scroll(w, h);
            mat.SetTexture("_FormA", a); mat.SetTexture("_FormB", b); mat.SetTexture("_FormC", c); mat.SetTexture("_Grain", grain); mat.SetVector("_PaintRes", new Vector4(w, h, Mathf.Max(w, h) / 900f, penWidth));
            mat.SetVector("_InkScroll", new Vector4(scrollScene.x, scrollScene.y, scrollHero.x, scrollHero.y)); mat.SetVector("_SkyScroll", Sky); mat.SetFloat("_Boil", Mathf.Floor(Clock * redraw) % 4); mat.SetFloat("_Fade", Fade); mat.SetFloat("_Hand", hand);
            Graphics.Blit(null, edge, mat, 0); mat.SetTexture("_EdgeTex", edge);
            if (w == sw && h == sh) { Graphics.Blit(null, dst, mat, 1); return; }
            var t = RenderTexture.GetTemporary(w, h, 0, RenderTextureFormat.ARGB32, RenderTextureReadWrite.Linear); t.filterMode = FilterMode.Bilinear; Graphics.Blit(null, t, mat, 1); Graphics.Blit(t, dst); RenderTexture.ReleaseTemporary(t);
        }

        /// <summary>紙の上の筆あとを、景色と少年にくっつけて動かす</summary>
        void Scroll(int w, int h)
        {
            Vector2 now = At(Focus, w, h); if (hasLast) { Vector2 moved = At(lastFocus, w, h) - lastScreen; if (moved.sqrMagnitude < (float)w * w) scrollScene += moved; if ((now - lastScreen).sqrMagnitude < (float)w * w) scrollHero += now - lastScreen; }
            lastScreen = now; lastFocus = Focus; hasLast = true;
        }
        Vector2 At(Vector3 p, int w, int h) { Vector3 v = cam.WorldToViewportPoint(p); return new Vector2(v.x * w, v.y * h); }
    }
}
