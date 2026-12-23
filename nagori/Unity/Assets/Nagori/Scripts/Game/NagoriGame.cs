using System;
using System.Collections.Generic;
using Nagori.Core;
using UnityEngine;

namespace Nagori
{
    /// <summary>
    /// 本編。中身の計算は Core.Sim、ここは「場面に置いたもの」とつなぐだけ。
    /// 鐘・舟・少年・人影・通れない丸は、場面で動かした位置がそのまま使われる
    /// </summary>
    public sealed class NagoriGame : MonoBehaviour
    {
        [Serializable] public sealed class Someone { [Tooltip("Story.cs の人物の Mesh 名")] public string id; public PaintObject body; }
        public TextAsset motion; public PaintCamera paint; public Hud hud; public SoundBox sound;
        public PaintObject hero, boat, sea, nameTag; public Transform bellFrame, bell; public List<Someone> people = new List<Someone>(); public Transform solids;
        [Tooltip("重いとき、自動で絵の細かさを下げる")] public bool autoQuality = true;

        Sim sim; Camera cam; readonly Pad pad = new Pad(); readonly Vector4[] bones = new Vector4[98]; Quaternion bellRest; float slow, fast; Texture2D height;
        static readonly int Bone = Shader.PropertyToID("_Bone"), ShowId = Shader.PropertyToID("_Show");
        static Vector3 V(P3 p) { return new Vector3(p.X, p.Z, p.Y); }
        static Quaternion Yaw(float r) { return Quaternion.Euler(0, -r * Mathf.Rad2Deg, 0); }

        void Start()
        {
            QualitySettings.vSyncCount = 1; cam = paint.GetComponent<Camera>(); var file = new BinFile(motion.bytes); var land = new Land(file);
            foreach (var c in solids.GetComponentsInChildren<SolidCircle>()) land.Solids.Add(new Land.Circle(c.transform.position.x, c.transform.position.z, c.radius));
            var who = new List<Story.Person>(); foreach (var p in people) { var s = Array.Find(Story.People, q => q.Mesh == p.id); if (s == null) { Debug.LogError("Story.cs に人物がありません: " + p.id); continue; } var at = p.body.transform; who.Add(new Story.Person { Mesh = s.Mesh, Name = s.Name, Job = s.Job, Lines = s.Lines, X = at.position.x, Y = at.position.z, Yaw = -Mathf.DeltaAngle(0, at.eulerAngles.y) * Mathf.Deg2Rad }); }
            Vector3 b = bellFrame.position, o = boat.transform.position, h = hero.transform.position; sim = new Sim(land, new Core.Motion(file), b.x, b.z, o.x, o.z, h.x, h.z, who); bellRest = bell.localRotation;
            var half = new ushort[land.Height.Length]; for (int i = 0; i < half.Length; i++) half[i] = Mathf.FloatToHalf(land.Height[i]);
            height = new Texture2D(land.W, land.H, TextureFormat.RHalf, false, true) { filterMode = FilterMode.Bilinear, wrapMode = TextureWrapMode.Clamp }; height.SetPixelData(half, 0); height.Apply(); paint.Height = height; paint.LandBox = new Vector4(land.X0, land.Y0, (land.W - 1) * land.D, (land.H - 1) * land.D);
            hud.OnStart += () => sim.Begin(); hud.OnResume += () => hud.SetPaused(false); hud.OnMute += () => { sound.Muted = !sound.Muted; hud.SetMuted(sound.Muted); }; hud.OnQuit += Quit; hud.SetMuted(sound.Muted); nameTag.gameObject.SetActive(false);
        }
        void OnDestroy() { if (height) Destroy(height); }
        static void Quit()
        {
#if UNITY_EDITOR
            UnityEditor.EditorApplication.isPlaying = false;
#else
            Application.Quit();
#endif
        }

        void Update()
        {
            if (sim == null) return;
            bool playing = sim.Phase != Phase.Title && !sim.Finished && !hud.Paused; Controls c = pad.Read(playing, sim.Talking); if (pad.Pause && !sim.Finished) hud.SetPaused(!hud.Paused);
            sim.Aspect = cam.aspect; float dt = hud.Paused ? 0 : Mathf.Min(Time.deltaTime, .05f); if (dt > 0) { sim.Step(dt, c); foreach (string s in sim.Sounds) sound.Play(s); }
            sound.Mix(sim.Tide, sim.Phase == Phase.Play, Time.deltaTime); Place(); hud.Refresh(sim, cam, Time.deltaTime); if (autoQuality) Tune();
        }

        void Place()
        {
            hero.transform.SetPositionAndRotation(V(sim.Hero), Yaw(sim.HeroYaw)); float[] p = sim.Body.Palette; for (int i = 0; i < bones.Length; i++) bones[i] = i * 4 + 3 < p.Length ? new Vector4(p[i * 4], p[i * 4 + 1], p[i * 4 + 2], p[i * 4 + 3]) : new Vector4(0, 0, 0, 1);
            hero.Block.SetVectorArray(Bone, bones); hero.Apply();
            boat.transform.SetPositionAndRotation(V(sim.Boat), Quaternion.Euler(-sim.BoatRoll * Mathf.Rad2Deg, -sim.BoatYaw * Mathf.Rad2Deg, -sim.BoatPitch * Mathf.Rad2Deg)); bell.localRotation = bellRest * Quaternion.Euler(-sim.BellSwing * Mathf.Rad2Deg, 0, 0);
            for (int i = 0; i < sim.Ghosts.Count; i++) { var g = sim.Ghosts[i]; var o = people.Find(q => q.id == g.Who.Mesh).body; bool on = g.Show > .01f; if (o.gameObject.activeSelf != on) o.gameObject.SetActive(on); if (!on) { o.transform.rotation = Yaw(g.Yaw); continue; } o.transform.position = new Vector3(g.X, g.Z, g.Y); o.transform.rotation = Quaternion.Slerp(o.transform.rotation, Yaw(g.Yaw), 1 - Mathf.Exp(-Time.deltaTime * 5)); o.Block.SetFloat(ShowId, g.Show); o.Apply(); }
            if (sea.gameObject.activeSelf != sim.SeaShown) sea.gameObject.SetActive(sim.SeaShown); sea.transform.position = new Vector3(0, sim.Sea, 0);
            if (nameTag.gameObject.activeSelf != sim.TagShown) nameTag.gameObject.SetActive(sim.TagShown); nameTag.transform.position = V(sim.Tag);
            cam.transform.position = V(sim.Cam); cam.transform.LookAt(V(sim.Look)); cam.fieldOfView = sim.Fov; paint.Fade = sim.Fade; paint.Sea = sim.Sea; paint.Clock = sim.Clock; paint.Sky = new Vector2(sim.SkyX, sim.SkyY); paint.Focus = V(sim.Focus);
        }

        void Tune()
        {
            float t = Time.unscaledDeltaTime; if (t > .3f) return; if (t > .024f) { slow += 1; fast = 0; } else { slow = Mathf.Max(0, slow - .5f); fast += t; }
            if (slow > 40 && paint.quality > .45f) { paint.quality = Mathf.Max(.45f, paint.quality * .85f); slow = 0; } else if (fast > 20 && paint.quality < 1) { paint.quality = Mathf.Min(1, paint.quality * 1.1f); fast = 0; }
        }
    }
}
