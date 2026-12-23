using System;
using System.Collections.Generic;
using System.IO;
using Nagori.Core;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.SceneManagement;

namespace Nagori.EditorTools
{
    /// <summary>はじめて開いたとき、データから形・画材・場面を自動で作る。メニュー「なごりの潮」からも動かせる</summary>
    [InitializeOnLoad]
    public static class NagoriSetup
    {
        const string Root = "Assets/Nagori/", Built = Root + "Built", MeshDir = Built + "/Meshes", ScenePath = Root + "Nagori.unity";
        static readonly string[] Land_ = { "Ground", "Stones", "House", "Wood", "Shell", "Far", "Grass", "Leaves", "Frame", "Bell", "Boat" };

        static NagoriSetup() { EditorApplication.delayCall += FirstOpen; }
        static void FirstOpen()
        {
            if (Application.isBatchMode || EditorApplication.isPlayingOrWillChangePlaymode) return;
            if (EditorApplication.isCompiling || EditorApplication.isUpdating) { EditorApplication.delayCall += FirstOpen; return; }
            if (!File.Exists(ScenePath)) { if (SessionState.GetBool("Nagori.Tried", false)) return; SessionState.SetBool("Nagori.Tried", true); BuildAll(); }
            else if (!File.Exists(MeshDir + "/Ground.asset")) Relink();   // 別のパソコンで開いたとき、形だけ作り直してつなぐ
        }

        [MenuItem("なごりの潮/場面を最初から作り直す")]
        static void Rebuild()
        {
            if (File.Exists(ScenePath) && !EditorUtility.DisplayDialog("なごりの潮", "場面 Nagori.unity を最初の配置に作り直します。\n自分で動かした物の位置は元にもどります。", "作り直す", "やめる")) return;
            BuildAll();
        }

        public static void BuildAll()
        {
            if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
            try { Settings(); BuildMeshes(); BuildScene(); Debug.Log("なごりの潮: 準備ができました。上の ▶ を押すと始まります。"); }
            catch (Exception e) { Debug.LogException(e); EditorUtility.DisplayDialog("なごりの潮", "準備の途中で止まりました。Console の赤い文をそのまま教えてください。\n\n" + e.Message, "OK"); }
            finally { EditorUtility.ClearProgressBar(); }
        }

        static void Relink()
        {
            BuildMeshes(); var scene = EditorSceneManager.OpenScene(ScenePath, OpenSceneMode.Single);
            foreach (var root in scene.GetRootGameObjects()) foreach (var o in root.GetComponentsInChildren<PaintObject>(true)) if (o.builtMesh != "") { o.GetComponent<MeshFilter>().sharedMesh = Load<Mesh>(MeshDir + "/" + o.builtMesh + ".asset"); if (o.isActiveAndEnabled) { o.enabled = false; o.enabled = true; } }
            EditorSceneManager.MarkSceneDirty(scene); EditorSceneManager.SaveScene(scene);
        }

        static void Settings()
        {
            PlayerSettings.productName = Story.Title; PlayerSettings.colorSpace = ColorSpace.Gamma; PlayerSettings.defaultScreenWidth = 1280; PlayerSettings.defaultScreenHeight = 720; PlayerSettings.resizableWindow = true; PlayerSettings.runInBackground = false; GraphicsSettings.defaultRenderPipeline = null; QualitySettings.renderPipeline = null;
            var all = AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/ProjectSettings.asset"); if (all.Length == 0) return; var so = new SerializedObject(all[0]); var p = so.FindProperty("activeInputHandler");
            if (p != null && p.intValue == 1) { p.intValue = 2; so.ApplyModifiedPropertiesWithoutUndo(); EditorUtility.DisplayDialog("なごりの潮", "操作の設定を直しました。準備が終わったら、Unity を一度閉じて開き直してください。", "OK"); }
        }

        static void Dir(string p) { if (AssetDatabase.IsValidFolder(p)) return; string up = Path.GetDirectoryName(p).Replace('\\', '/'); Dir(up); AssetDatabase.CreateFolder(up, Path.GetFileName(p)); }
        static void Save(UnityEngine.Object o, string path) { var old = AssetDatabase.LoadAssetAtPath<UnityEngine.Object>(path); if (old) { EditorUtility.CopySerialized(o, old); UnityEngine.Object.DestroyImmediate(o); EditorUtility.SetDirty(old); } else AssetDatabase.CreateAsset(o, path); }
        static T Load<T>(string p) where T : UnityEngine.Object { var o = AssetDatabase.LoadAssetAtPath<T>(p); if (!o) throw new FileNotFoundException("見つかりません: " + p); return o; }

        static void BuildMeshes()
        {
            Dir(MeshDir); int done = 0;
            try
            {
                AssetDatabase.StartAssetEditing();
                foreach (var set in new[] { new KeyValuePair<string, string[]>("land", Land_), new KeyValuePair<string, string[]>("boy", new[] { "Boy" }), new KeyValuePair<string, string[]>("ghosts", new[] { "yoru", "kai", "sora" }) })
                {
                    var f = new BinFile(File.ReadAllBytes(Root + "Data/" + set.Key + ".bytes"));
                    foreach (string n in set.Value) { EditorUtility.DisplayProgressBar("なごりの潮", "形を作っています: " + n, done++ / 17f); Save(ToMesh(MeshBuild.From(f, n), n), MeshDir + "/" + n + ".asset"); }
                }
                Save(Plain("Sea", new[] { new Vector3(-400, 0, -400), new Vector3(-400, 0, 400), new Vector3(400, 0, 400), new Vector3(400, 0, -400) }, new[] { 0, 1, 2, 0, 2, 3 }, Color.white), MeshDir + "/Sea.asset"); Save(TagMesh(), MeshDir + "/Tag.asset");
            }
            finally { AssetDatabase.StopAssetEditing(); EditorUtility.ClearProgressBar(); }
            AssetDatabase.SaveAssets(); AssetDatabase.Refresh();
        }

        static Mesh ToMesh(MeshBuild b, string name)
        {
            int n = b.Count; var v = new Vector3[n]; var no = new Vector3[n]; var c = new Color32[n]; var s = new Vector4[n]; var k = new Vector2[n];
            for (int i = 0; i < n; i++) { v[i] = new Vector3(b.Position[i * 3], b.Position[i * 3 + 1], b.Position[i * 3 + 2]); no[i] = new Vector3(b.Normal[i * 3], b.Normal[i * 3 + 1], b.Normal[i * 3 + 2]); c[i] = new Color32(b.Color[i * 4], b.Color[i * 4 + 1], b.Color[i * 4 + 2], b.Color[i * 4 + 3]); s[i] = new Vector4(b.Shade[i * 4], b.Shade[i * 4 + 1], b.Shade[i * 4 + 2], b.Shade[i * 4 + 3]); k[i] = new Vector2(b.Sky[i], 0); }
            var m = new Mesh { name = name, indexFormat = n > 65000 ? IndexFormat.UInt32 : IndexFormat.UInt16 }; m.vertices = v; m.normals = no; m.colors32 = c; m.SetUVs(0, new List<Vector4>(s)); m.SetUVs(1, new List<Vector2>(k));
            if (b.BoneIndex != null) { var bi = new List<Vector4>(n); var bw = new List<Vector4>(n); for (int i = 0; i < n; i++) { bi.Add(new Vector4(b.BoneIndex[i * 4], b.BoneIndex[i * 4 + 1], b.BoneIndex[i * 4 + 2], b.BoneIndex[i * 4 + 3])); bw.Add(new Vector4(b.BoneWeight[i * 4], b.BoneWeight[i * 4 + 1], b.BoneWeight[i * 4 + 2], b.BoneWeight[i * 4 + 3])); } m.SetUVs(2, bi); m.SetUVs(3, bw); }
            m.SetTriangles(b.Triangles, 0); m.RecalculateBounds(); if (b.BoneIndex != null) m.bounds = new Bounds(new Vector3(0, .7f, 0), new Vector3(2.4f, 2.4f, 2.4f)); return m;
        }
        static Mesh Plain(string name, Vector3[] v, int[] t, Color32 col)
        {
            var m = new Mesh { name = name }; m.vertices = v; m.triangles = t; m.RecalculateNormals(); m.RecalculateBounds(); var c = new Color32[v.Length]; var s = new List<Vector4>(); var k = new List<Vector2>(); var n = m.normals; col.a = 0; for (int i = 0; i < v.Length; i++) { c[i] = col; s.Add(new Vector4(n[i].x, n[i].y, n[i].z, 0)); k.Add(new Vector2(1, 0)); } m.colors32 = c; m.SetUVs(0, s); m.SetUVs(1, k); return m;
        }
        static Mesh TagMesh()   // 名札: 小さな木の板
        {
            Vector3 h = new Vector3(.065f, .0125f, .11f); var v = new List<Vector3>(); var t = new List<int>(); Vector3[] ax = { Vector3.right, Vector3.up, Vector3.forward };
            for (int a = 0; a < 3; a++) for (int g = -1; g <= 1; g += 2) { Vector3 n = ax[a] * g, u = ax[(a + 1) % 3], w = Vector3.Cross(n, u); int o = v.Count; foreach (var q in new[] { n - u - w, n - u + w, n + u + w, n + u - w }) v.Add(Vector3.Scale(q, h)); t.AddRange(new[] { o, o + 1, o + 2, o, o + 2, o + 3 }); }
            return Plain("Tag", v.ToArray(), t.ToArray(), new Color32(237, 204, 140, 255));
        }

        static Material Mat(string name, string keyword, float kind) { var m = new Material(Load<Shader>(Root + "Shaders/NagoriForm.shader")) { name = name }; if (keyword != null) m.EnableKeyword(keyword); m.SetFloat("_Kind", kind); string p = Built + "/" + name + ".mat"; Save(m, p); return Load<Material>(p); }
        static PaintObject Put(string name, string mesh, Material m, Transform parent, Vector3 at, float yaw, float scale, SunShadow sh)
        {
            var g = new GameObject(name); g.SetActive(false); g.transform.SetParent(parent, false); g.transform.localPosition = at; g.transform.localRotation = Quaternion.Euler(0, yaw, 0); g.transform.localScale = Vector3.one * scale; g.AddComponent<MeshFilter>().sharedMesh = Load<Mesh>(MeshDir + "/" + mesh + ".asset"); var r = g.AddComponent<MeshRenderer>(); r.sharedMaterial = m; r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false; var o = g.AddComponent<PaintObject>(); o.shadow = sh; o.builtMesh = mesh; g.SetActive(true); return o;
        }

        static void BuildScene()
        {
            EditorUtility.DisplayProgressBar("なごりの潮", "場面を組み立てています", .95f); var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            Material plain = Mat("景色", null, 0), sway = Mat("草と葉", "NAGORI_SWAY", 0), skin = Mat("少年", "NAGORI_SKIN", 1), ghost = Mat("人影", "NAGORI_GHOST", .5f), water = Mat("海", "NAGORI_WATER", .25f);
            var land = new Land(new BinFile(File.ReadAllBytes(Root + "Data/motion.bytes"))); Func<float, float, Vector3> on = (x, z) => new Vector3(x, land.At(x, z), z);
            Transform world = new GameObject("景色").transform; foreach (var n in new[] { "Ground:地面", "Stones:石と丸太", "House:家", "Wood:木と柵", "Shell:巻き貝の丘", "Far:遠くの海原", "Grass:草", "Leaves:葉と花" }) { var q = n.Split(':'); Put(q[1], q[0], q[0] == "Grass" || q[0] == "Leaves" ? sway : plain, world, Vector3.zero, 0, 1, q[0] == "Far" ? SunShadow.None : SunShadow.Scenery); }
            Transform bell = new GameObject("鐘").transform; bell.position = on(-.75f, -4.15f); Put("鐘の台", "Frame", plain, bell, Vector3.zero, 0, .86f, SunShadow.Scenery); var bb = Put("鐘の本体", "Bell", plain, bell, new Vector3(0, 1.62f, 0), 0, 1, SunShadow.Scenery);
            var boat = Put("舟", "Boat", plain, null, on(3.5f, -12.3f), -16, 1, SunShadow.Scenery); var hero = Put("少年", "Boy", skin, null, on(.95f, -2.5f), 0, Sim.Scale, SunShadow.Hero); var tag = Put("名札", "Tag", plain, null, on(1.5f, -3), 0, 1, SunShadow.None); var sea = Put("海", "Sea", water, null, new Vector3(0, Sim.SeaLow, 0), 0, 1, SunShadow.None); sea.gameObject.SetActive(false);
            Transform folk = new GameObject("人影").transform; var people = new List<NagoriGame.Someone>(); foreach (var p in Story.People) people.Add(new NagoriGame.Someone { id = p.Mesh, body = Put(p.Name, p.Mesh, ghost, folk, on(p.X, p.Y), -p.Yaw * Mathf.Rad2Deg, Sim.Scale, SunShadow.None) });
            Transform solids = new GameObject("通れない丸").transform; for (int i = 0; i < Land.DefaultSolids.GetLength(0); i++) { var g = new GameObject("丸 " + (i + 1)); g.transform.SetParent(solids, false); g.transform.position = on(Land.DefaultSolids[i, 0], Land.DefaultSolids[i, 1]); g.AddComponent<SolidCircle>().radius = Land.DefaultSolids[i, 2]; }

            var camGo = new GameObject("手描きカメラ") { tag = "MainCamera" }; camGo.SetActive(false); var cam = camGo.AddComponent<Camera>(); cam.nearClipPlane = .3f; cam.farClipPlane = 420; cam.fieldOfView = 27; camGo.AddComponent<AudioListener>(); var paint = camGo.AddComponent<PaintCamera>(); paint.finish = Load<Shader>(Root + "Shaders/NagoriFinish.shader"); camGo.transform.position = new Vector3(-1.35f, 6.2f, -14.8f); camGo.transform.LookAt(new Vector3(-1.35f, 4.7f, -2.5f)); camGo.SetActive(true);
            var hudGo = new GameObject("画面の文字", typeof(RectTransform)); var hud = hudGo.AddComponent<Hud>(); hud.body = Load<Font>(Root + "Fonts/ZenKurenaido.ttf"); hud.title = Load<Font>(Root + "Fonts/Yomogi.ttf"); var snd = new GameObject("音").AddComponent<SoundBox>();
            var game = new GameObject("ゲーム").AddComponent<NagoriGame>(); game.motion = Load<TextAsset>(Root + "Data/motion.bytes"); game.paint = paint; game.hud = hud; game.sound = snd; game.hero = hero; game.boat = boat; game.sea = sea; game.nameTag = tag; game.bellFrame = bell; game.bell = bb.transform; game.people = people; game.solids = solids;
            EditorSceneManager.MarkSceneDirty(scene); if (!EditorSceneManager.SaveScene(scene, ScenePath)) throw new IOException("場面を保存できませんでした"); EditorBuildSettings.scenes = new[] { new EditorBuildSettingsScene(ScenePath, true) }; AssetDatabase.SaveAssets();
        }

        [MenuItem("なごりの潮/アプリに書き出す (Mac)")] static void Mac() { Export(BuildTarget.StandaloneOSX, "Builds/Mac/Nagori.app"); }
        [MenuItem("なごりの潮/アプリに書き出す (Windows)")] static void Win() { Export(BuildTarget.StandaloneWindows64, "Builds/Windows/Nagori.exe"); }
        static void Export(BuildTarget t, string path)
        {
            if (!BuildPipeline.IsBuildTargetSupported(BuildTargetGroup.Standalone, t)) { EditorUtility.DisplayDialog("なごりの潮", "Unity Hub の「インストール → 歯車 → モジュールを加える」で、この行き先の Build Support を足してください。", "OK"); return; }
            Directory.CreateDirectory(Path.GetDirectoryName(path)); var r = BuildPipeline.BuildPlayer(new[] { ScenePath }, path, t, BuildOptions.None); if (r.summary.result == UnityEditor.Build.Reporting.BuildResult.Succeeded) EditorUtility.RevealInFinder(path); else Debug.LogError("書き出しに失敗しました: " + r.summary.result);
        }
    }
}
