using System;
using System.Collections;
using System.Collections.Generic;

namespace Nagori.Core
{
    public struct Controls { public float X, Y, TurnX, TurnY; public bool Run, Act, Swing; }
    public enum Phase { Title, Scene, Play, End }
    public struct P3 { public float X, Y, Z; public P3(float x, float y, float z) { X = x; Y = y; Z = z; } public static P3 Lerp(P3 a, P3 b, float t) { return new P3(a.X + (b.X - a.X) * t, a.Y + (b.Y - a.Y) * t, a.Z + (b.Z - a.Z) * t); } }

    /// <summary>ゲームの中身。Unityに頼らないので、画面なしでも最後まで進めて確かめられる。x=東, y=北, z=高さ</summary>
    public sealed class Sim
    {
        public const float Scale = 1.12f, SeaLevel = -.35f, SeaLow = -1.9f;
        public sealed class Ghost { public Story.Person Who; public float X, Y, Z, Yaw, Home, Show, Want; public bool Done; }

        public readonly Land Land; public readonly Motion Body; public readonly List<Ghost> Ghosts = new List<Ghost>(); public readonly List<string> Names = new List<string>();
        public Phase Phase = Phase.Title; public float Clock, Fade, Tide, Sea = SeaLow, BellSwing;
        public P3 Hero, Focus, Boat, Tag, Cam, Look; public float HeroYaw, BoatYaw, BoatRoll, BoatPitch, Fov = 27, SkyX, SkyY; public bool TagShown;
        public string Goal = "", Hint = "", Who = "", Line = ""; public bool Talking { get { return talk != null; } }
        public bool HasMark, Finished, Calm; public P3 Mark; public float Aspect = 1.6f;
        /// <summary>このコマで鳴らす音: bell far step wet swing talk tag</summary>
        public readonly List<string> Sounds = new List<string>();
        public bool SeaShown { get { return Tide > .001f; } }
        public float ViewYaw, ViewPitch;

        sealed class Talk { public string Who; public string[] Lines; public int I; }
        sealed class Shot { public P3 A, B, Look; public float T, Len; }
        readonly float bellX, bellY, bellZ, boatX, boatY, startX, startY;
        float fadeTo, tideTo, speed, lockT, lockAge, foot, swing, swingT, sail, turnTo, camD, baseFov = 27; int combo; bool ringing, rung, sailing, turning, fresh = true, snap = true;
        P3 camAt; Talk talk; Shot shot; IEnumerator scene; float sceneWait;

        public Sim(Land land, Motion body, float bellX, float bellY, float boatX, float boatY, float startX, float startY, IEnumerable<Story.Person> people)
        {
            Land = land; Body = body; this.bellX = bellX; this.bellY = bellY; this.boatX = boatX; this.boatY = boatY; this.startX = startX; this.startY = startY; bellZ = land.At(bellX, bellY);
            land.Solids.Add(new Land.Circle(bellX - .62f, bellY, .2f)); land.Solids.Add(new Land.Circle(bellX + .62f, bellY, .2f)); land.Solids.Add(new Land.Circle(bellX, bellY, .32f));
            foreach (var p in people) Ghosts.Add(new Ghost { Who = p, X = p.X, Y = p.Y, Yaw = p.Yaw, Home = p.Yaw });
            Reset(); fadeTo = 1.35f;
        }

        void Reset()
        {
            foreach (var g in Ghosts) { g.Show = g.Want = 0; g.Done = false; g.Yaw = g.Home; }
            Names.Clear(); Hero = new P3(startX, startY, land(startX, startY)); HeroYaw = speed = lockT = Tide = tideTo = swing = ViewYaw = ViewPitch = 0; rung = sailing = ringing = turning = TagShown = Finished = false; talk = null; shot = null; scene = null; Goal = Hint = Who = Line = ""; fresh = snap = true; Body.Play("Idle");
        }
        float land(float x, float y) { return Land.At(x, y); }

        public void Begin() { Reset(); Fade = Math.Min(Fade, .2f); fadeTo = 1.35f; Run(Opening()); }

        // ---- 場面の進行 (yield return 秒数、または Say) ----
        void Run(IEnumerator s) { scene = s; sceneWait = 0; if (Phase != Phase.End) Phase = Phase.Scene; }
        object Say(string who, string[] lines) { talk = new Talk { Who = who, Lines = lines }; ShowLine(); return null; }
        void ShowLine() { Who = talk == null ? "" : talk.Who; Line = talk == null ? "" : talk.Lines[talk.I]; if (talk != null) Sounds.Add("talk"); }
        void RunScene(float dt)
        {
            if (scene == null || talk != null) return;
            sceneWait -= dt;
            while (scene != null && talk == null && sceneWait <= 0) { var s = scene; bool more = s.MoveNext(); if (scene != s) return; if (!more) { scene = null; return; } if (s.Current is float) sceneWait += (float)s.Current; }
        }
        IEnumerator Opening()
        {
            Phase = Phase.Scene; yield return 1.4f; yield return Say("", Story.Opening); Goal = Story.GoalBell; Phase = Phase.Play;
        }
        IEnumerator TideScene()
        {
            Goal = ""; yield return 1.6f; tideTo = 1; yield return 1.5f;
            shot = new Shot { A = new P3(1.4f, -2.7f, 6), B = new P3(2, -3.6f, 5.2f), Look = new P3(4.6f, -17, -.6f), Len = 9 }; yield return 5.4f;
            yield return Say("", Story.TideComes); shot = null; snap = true; foreach (var g in Ghosts) g.Want = 1; yield return 1.2f; MeetGoal(); Phase = Phase.Play;
        }
        void MeetGoal() { Goal = string.Format(Story.GoalMeet, Names.Count, Ghosts.Count); }
        IEnumerator Meet(Ghost g)
        {
            TurnTo(FaceTo(g.X, g.Y)); g.Yaw = (float)(Math.Atan2(Hero.Y - g.Y, Hero.X - g.X) + Math.PI / 2); yield return .35f;
            yield return Say(g.Who.Job + "の" + g.Who.Name, g.Who.Lines); g.Want = 0; g.Done = true; yield return .9f;
            double a = HeroYaw - Math.PI / 2; float tx = Hero.X + (float)Math.Cos(a) * .42f, ty = Hero.Y + (float)Math.Sin(a) * .42f; Tag = new P3(tx, ty, land(tx, ty) + .03f); TagShown = true;
            Body.Play("Kneel", false, .35f); lockT = 99; yield return 1.5f; TagShown = false; Names.Add(g.Who.Name); Sounds.Add("tag"); yield return Body.Clips["Kneel"].Frames / 30f / 1.25f - 1.6f; lockT = 0;
            if (Names.Count < Ghosts.Count) MeetGoal(); else { Goal = ""; Sounds.Add("far"); yield return 1.4f; yield return Say("", Story.AllNames); Goal = Story.GoalBoat; }
            Phase = Phase.Play;
        }
        IEnumerator Board()
        {
            Phase = Phase.End; Goal = ""; fadeTo = -.2f; yield return 1.5f; sailing = true; sail = 0; Body.Play("Idle"); snap = true; ViewYaw = 0; ViewPitch = .02f; fadeTo = 1.35f; yield return 2.6f;
            yield return Say("", Story.Sailing); yield return 1.2f; fadeTo = -.2f; Sounds.Add("far"); yield return 1.6f; Finished = true;
        }

        // ---- 毎コマ ----
        float FaceTo(float x, float y) { return (float)(Math.Atan2(y - Hero.Y, x - Hero.X) + Math.PI / 2); }
        void TurnTo(float yaw) { turnTo = yaw; turning = true; }
        bool Near(float x, float y, float r) { float dx = Hero.X - x, dy = Hero.Y - y; return dx * dx + dy * dy < r * r; }
        static float C(float v, float a, float b) { return Land.Clamp(v, a, b); }
        static float Ease(float t) { t = C(t, 0, 1); return t * t * (3 - 2 * t); }
        static float Sin(float v) { return (float)Math.Sin(v); }
        static float Follow(float dt, float k) { return 1 - (float)Math.Exp(-dt * k); }

        void Attack(bool ring) { string n = "Attack" + (combo++ % 3 + 1); Body.Play(n, false, .14f); lockT = Body.Clips[n].Frames / 30f / 1.15f; lockAge = 0; ringing = ring; speed = 0; Sounds.Add("swing"); }

        public void Step(float dt, Controls c)
        {
            Sounds.Clear(); Clock += dt; bool act = c.Act, hit = c.Swing;
            Fade += C(fadeTo - Fade, -dt * 1.1f, dt * .9f);
            if (Phase == Phase.Play || rung) { ViewYaw += c.TurnX; if (!rung) ViewYaw = C(ViewYaw, -1.05f, 1.05f); ViewPitch = C(ViewPitch + c.TurnY, -.10f, .34f); }
            if (act && talk != null) { act = false; if (++talk.I >= talk.Lines.Length) talk = null; ShowLine(); }
            RunScene(dt);
            Tide += C(tideTo - Tide, -dt / 5, dt / 7); Sea = SeaLow + (SeaLevel - SeaLow) * Ease(Tide);

            float target = 0, len = (float)Math.Sqrt(c.X * c.X + c.Y * c.Y); if (len > 1) { c.X /= len; c.Y /= len; len = 1; }
            if (lockT > 0) { lockT -= dt; lockAge += dt; if (ringing && lockAge > .30f) { ringing = false; Ring(); } if (lockT <= 0) Body.Play("Idle", false, .3f); }
            Hint = "";
            if (Phase == Phase.Play && lockT <= 0 && talk == null)
            {
                bool bell = Near(bellX, bellY, 1.5f), boat = Names.Count == Ghosts.Count && Near(boatX, boatY, 2.1f); Ghost near = null;
                foreach (var g in Ghosts) if (g.Show > .6f && !g.Done && Near(g.X, g.Y, 1.35f)) near = g;
                Hint = boat ? Story.ActBoat : near != null ? Story.ActTalk : bell && !rung ? Story.ActBell : "";
                if (act && boat) { Phase = Phase.End; Run(Board()); }
                else if (act && near != null) Run(Meet(near));
                else if ((act && bell && !rung) || hit) { if (bell) TurnTo(FaceTo(bellX, bellY)); Attack(bell); }
                else if (len > .12f) { float a = (float)Math.Atan2(c.Y, c.X) + ViewYaw; TurnTo(a + (float)Math.PI / 2); target = c.Run ? Body.Clips["Run"].Speed * Scale : Body.Clips["Walk"].Speed * Scale * C(len * 1.15f, .55f, 1.1f); }
            }
            if (turning) { double d = (turnTo - HeroYaw + Math.PI) % (2 * Math.PI); if (d < 0) d += 2 * Math.PI; d -= Math.PI; HeroYaw += (float)d * Follow(dt, 11); if (Math.Abs(d) < .02 && target == 0) turning = false; }
            speed += C(target - speed, -dt * 9, dt * 6);
            float rate;
            if (lockT > 0) rate = Body.Now == "Kneel" ? 1.25f : 1.15f;
            else
            {
                float w = Body.Clips["Walk"].Speed * Scale, r = Body.Clips["Run"].Speed * Scale; rate = 1;
                if (speed < .12f) Body.Play("Idle", false, .3f);
                else if (speed > (Body.Now == "Run" ? 1.35f : 1.6f)) { Body.Play("Run", true); rate = C(speed / r, .75f, 1.15f); }
                else { Body.Play("Walk", true); rate = C(speed / w, .6f, 1.4f); }
            }
            if (speed > .01f && !sailing)
            {
                double a = HeroYaw - Math.PI / 2; float ox = Hero.X, oy = Hero.Y; Hero.X += (float)Math.Cos(a) * speed * dt; Hero.Y += (float)Math.Sin(a) * speed * dt; Land.Solve(ref Hero.X, ref Hero.Y);
                foreach (var g in Ghosts) if (g.Show > .5f) Land.Push(ref Hero.X, ref Hero.Y, g.X, g.Y, .5f);
                float h = land(Hero.X, Hero.Y); if (SeaShown && h < Sea - .3f && h < land(ox, oy)) { Hero.X = ox; Hero.Y = oy; }
                foot += speed * dt; if (foot > (speed > 1.6f ? .82f : .56f)) { foot = 0; Sounds.Add(Tide > .5f && h < Sea + .02f ? "wet" : "step"); }
            }
            if (SeaShown && !sailing && land(Hero.X, Hero.Y) < Sea - .3f) Hero.Y += dt * .8f;
            Body.Step(dt, rate);

            float bob = .035f * Sin(Clock * 1.1f);
            if (sailing)
            {
                sail += dt; float d = sail * .42f + .02f * sail * sail; Boat = new P3(boatX + d * .75f, boatY - .4f - d * .5f, SeaLevel - .16f + bob); BoatRoll = .03f * Sin(Clock * .9f); BoatPitch = .02f * Sin(Clock * 1.2f); BoatYaw = -.6f;
                Hero = new P3(Boat.X - .25f, Boat.Y, Boat.Z + .13f); HeroYaw = 1; turning = false;
            }
            else
            {
                Boat = new P3(boatX, boatY, Math.Max(land(boatX, boatY) - .02f, Sea - .17f + (SeaShown ? bob : 0))); BoatRoll = SeaShown ? .03f * Sin(Clock * .9f) : .12f; BoatPitch = 0; BoatYaw = .28f;
                float h = land(Hero.X, Hero.Y); Hero.Z = fresh ? h : Hero.Z + (h - Hero.Z) * Follow(dt, 14); fresh = false;
            }
            Focus = Hero; swingT += dt; swing *= (float)Math.Exp(-dt * .45f); BellSwing = .5f * swing * Sin(swingT * 5.2f);
            for (int i = 0; i < Ghosts.Count; i++) { var g = Ghosts[i]; g.Show += C(g.Want - g.Show, -dt / 1.6f, dt / 1.8f); g.Z = land(g.X, g.Y) + .05f + .03f * Sin(Clock * 1.3f + i * 2); }
            Camera(dt); Marker();
        }

        void Ring() { swing = 1; swingT = 0; Sounds.Add("bell"); if (rung) return; rung = true; Run(TideScene()); }

        void Camera(float dt)
        {
            bool tall = Aspect < 1, title = Phase == Phase.Title; baseFov = tall ? C(27 + (1 - Aspect) * 22, 27, 42) : 27;
            float want = title ? 12.5f : sailing ? 11 : (tall ? 9.4f : 8.2f) + 1.6f * Ease(Tide) * (talk != null && talk.Who != "" ? -1.6f : .25f), yaw = ViewYaw + (title ? .10f * Sin(Clock * .16f) - .05f : sailing ? .35f : 0), pitch = .135f + ViewPitch + (title ? -.02f : sailing ? .10f : 0);
            var look = new P3(Focus.X + (title ? (tall ? .2f : -2.3f) : 0), Focus.Y, Focus.Z + (title ? (tall ? 2.3f : 1.5f) : tall ? .75f : .95f));
            if (snap) { camAt = look; camD = want; snap = false; }
            camAt = P3.Lerp(camAt, look, Follow(dt, 5)); camD += (want - camD) * Follow(dt, 1.6f);
            if (shot != null) { shot.T += dt; Cam = P3.Lerp(shot.A, shot.B, Ease(shot.T / shot.Len)); Look = shot.Look; Fov = Math.Max(40, baseFov); SkyX = 1.9f; SkyY = .10f; return; }
            float sy = Sin(yaw), cy = (float)Math.Cos(yaw), cp = (float)Math.Cos(pitch), d = Land.ClearDistance(camAt.X, camAt.Y, sy, -cy, camD), x = camAt.X + sy * cp * d, y = camAt.Y - cy * cp * d, z = camAt.Z + Sin(pitch) * d;
            z = Math.Max(z, Math.Max((y > -17 ? land(x, y) : -.8f) + .75f, Sea + .5f)); Cam = new P3(x, y, z); Look = camAt; Fov = baseFov;
            float el = (float)Math.Atan2(camAt.Z - z, cp * d); SkyX = .6f - yaw * 1.6f; SkyY = -(el + .12f) * 2;
        }

        void Marker()
        {
            HasMark = false; if (Phase != Phase.Play) return;
            if (!rung) { HasMark = true; Mark = new P3(bellX, bellY, bellZ + 2.35f); return; }
            if (Names.Count == Ghosts.Count) { HasMark = true; Mark = new P3(boatX, boatY, Boat.Z + 1.3f); return; }
            float best = 1e9f; foreach (var g in Ghosts) if (!g.Done) { float dx = Hero.X - g.X, dy = Hero.Y - g.Y, d = dx * dx + dy * dy; if (d < best) { best = d; HasMark = true; Mark = new P3(g.X, g.Y, g.Z + 1.85f); } }
        }
    }
}
