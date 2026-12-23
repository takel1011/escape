using System;
using Nagori.Core;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace Nagori
{
    /// <summary>画面の文字と紙の札。部品は起動時に組み立てる</summary>
    public sealed class Hud : MonoBehaviour
    {
        public Font body, title;
        public event Action OnStart, OnResume, OnQuit, OnMute;
        static readonly Color Ink = new Color32(67, 48, 58, 255), Paper = new Color32(251, 242, 221, 255), Tint = new Color32(220, 236, 240, 255), Wood = new Color32(236, 202, 141, 255), Red = new Color32(184, 72, 58, 255);
        Sprite card, tri; RectTransform root, goal, hint, say, who, mark, titleCard, end, pause, tags; Text goalT, hintT, sayT, whoT, muteT; readonly Text[] tagT = new Text[3]; readonly Image[] tagI = new Image[3]; Button startB, againB, resumeB; string shownLine = ""; float lineT;
        public bool Paused { get { return pause.gameObject.activeSelf; } }

        void Awake()
        {
            card = Card(); tri = Triangle();
            var cv = gameObject.AddComponent<Canvas>(); cv.renderMode = RenderMode.ScreenSpaceOverlay; var sc = gameObject.AddComponent<CanvasScaler>(); sc.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize; sc.referenceResolution = new Vector2(1280, 720); sc.matchWidthOrHeight = .6f; gameObject.AddComponent<GraphicRaycaster>(); root = (RectTransform)transform;
            if (!EventSystem.current) { var e = new GameObject("EventSystem", typeof(EventSystem), typeof(StandaloneInputModule)); e.transform.SetParent(null); }

            goal = Panel("目あて", root, new Vector2(0, 1), new Vector2(26, -22), new Vector2(420, 50), Paper); goalT = Label(goal, body, 22, TextAnchor.MiddleCenter);
            tags = Box("名札", root, new Vector2(0, 1), new Vector2(26, -86), new Vector2(170, 96));
            for (int i = 0; i < 3; i++) { var p = Panel("札" + i, tags, new Vector2(0, 1), new Vector2(i * 54, 0), new Vector2(48, 92), Wood); tagI[i] = p.GetComponent<Image>(); tagT[i] = Label(p, body, 23, TextAnchor.MiddleCenter); tagT[i].lineSpacing = .85f; }
            hint = Panel("できること", root, new Vector2(.5f, 0), new Vector2(0, 44), new Vector2(260, 52), Paper); hintT = Label(hint, body, 24, TextAnchor.MiddleCenter); hintT.supportRichText = true;
            say = Panel("ことば", root, new Vector2(.5f, 0), new Vector2(0, 34), new Vector2(820, 140), Paper); sayT = Label(say, body, 26, TextAnchor.MiddleLeft, 40); who = Panel("だれ", say, new Vector2(0, 1), new Vector2(34, 26), new Vector2(230, 44), Tint); whoT = Label(who, body, 21, TextAnchor.MiddleCenter);
            Pic("つぎへ", say, tri, new Vector2(1, 0), new Vector2(-26, 18), new Vector2(20, 18)).color = Red;
            mark = Pic("目じるし", root, tri, new Vector2(0, 0), Vector2.zero, new Vector2(36, 32)).rectTransform; mark.pivot = new Vector2(.5f, 0);

            titleCard = Panel("表紙", root, new Vector2(0, .5f), new Vector2(64, 0), new Vector2(500, 520), new Color(Paper.r, Paper.g, Paper.b, .94f));
            Line(titleCard, title, 64, Story.Title, 40, 92); Line(titleCard, body, 25, Story.Tagline, 142, 84); startB = Btn(titleCard, "はじめる", new Vector2(0, 1), new Vector2(44, -246), () => { if (OnStart != null) OnStart(); });
            Line(titleCard, body, 20, "歩く：WASD / 矢印　　走る：Shift\n話す：E　　櫂をふる：スペース\n見まわす：マウスでドラッグ / Q・R\nひとやすみ：Esc", 330, 150);

            end = Panel("おわり", root, new Vector2(.5f, .5f), Vector2.zero, new Vector2(4000, 4000), Paper); var e2 = Box("中", end, new Vector2(.5f, .5f), Vector2.zero, new Vector2(640, 420));
            Mid(e2, title, 72, Story.Title, 30, 100); Mid(e2, body, 25, Story.EndText, 160, 90); againB = Btn(e2, "もう一度あそぶ", new Vector2(.5f, 1), new Vector2(0, -290), () => { if (OnStart != null) OnStart(); });

            pause = Panel("ひとやすみ", root, new Vector2(.5f, .5f), Vector2.zero, new Vector2(400, 420), Paper); Mid(pause, title, 40, "ひとやすみ", 24, 60);
            resumeB = Btn(pause, "つづける", new Vector2(.5f, 1), new Vector2(0, -106), () => { if (OnResume != null) OnResume(); }); var m = Btn(pause, "音 あり", new Vector2(.5f, 1), new Vector2(0, -180), () => { if (OnMute != null) OnMute(); }); muteT = m.GetComponentInChildren<Text>(); Btn(pause, "全画面 / 窓", new Vector2(.5f, 1), new Vector2(0, -254), () => { Screen.fullScreen = !Screen.fullScreen; }); Btn(pause, "おわる", new Vector2(.5f, 1), new Vector2(0, -328), () => { if (OnQuit != null) OnQuit(); });
            goal.gameObject.SetActive(false); hint.gameObject.SetActive(false); say.gameObject.SetActive(false); mark.gameObject.SetActive(false); tags.gameObject.SetActive(false); end.gameObject.SetActive(false); pause.gameObject.SetActive(false); Select(startB);
        }

        public void SetPaused(bool on) { pause.gameObject.SetActive(on); Select(on ? resumeB : null); }
        public void SetMuted(bool m) { muteT.text = m ? "音 なし" : "音 あり"; }
        static void Select(Button b) { if (EventSystem.current) EventSystem.current.SetSelectedGameObject(b ? b.gameObject : null); }
        static void Show(Component c, bool on) { if (c.gameObject.activeSelf != on) c.gameObject.SetActive(on); }

        public void Refresh(Sim s, Camera cam, float dt)
        {
            bool t = s.Phase == Phase.Title; if (titleCard.gameObject.activeSelf != t) { Show(titleCard, t); if (!t) Select(null); }
            if (end.gameObject.activeSelf != s.Finished) { Show(end, s.Finished); Select(s.Finished ? againB : null); }
            Show(goal, s.Goal != ""); if (goalT.text != s.Goal) { goalT.text = s.Goal; goal.sizeDelta = new Vector2(Mathf.Clamp(goalT.preferredWidth + 54, 120, 620), 50); }
            string h = s.Hint == "" ? "" : "<color=#b8483a>E</color>　" + s.Hint; Show(hint, h != ""); if (h != "" && hintT.text != h) { hintT.text = h; hint.sizeDelta = new Vector2(hintT.preferredWidth + 60, 52); }
            Show(say, s.Talking); Show(who, s.Who != ""); if (whoT.text != s.Who) { whoT.text = s.Who; who.sizeDelta = new Vector2(whoT.preferredWidth + 44, 44); }
            if (shownLine != s.Line) { shownLine = s.Line; sayT.text = s.Line; lineT = 0; }
            lineT += dt; var ic = Ink; ic.a = Mathf.Clamp01(lineT * 2.5f); sayT.color = ic;
            Show(tags, s.Names.Count > 0 && !s.Finished); for (int i = 0; i < 3; i++) { bool on = i < s.Names.Count; string n = on ? string.Join("\n", s.Names[i].ToCharArray()) : ""; if (tagT[i].text != n) tagT[i].text = n; var tc = Wood; tc.a = on ? 1 : .35f; tagI[i].color = tc; }
            Show(mark, s.HasMark && !Paused);
            if (s.HasMark)
            {
                Vector3 v = cam.WorldToViewportPoint(new Vector3(s.Mark.X, s.Mark.Z, s.Mark.Y)); if (v.z < 0) { v.x = v.x > .5f ? 0 : 1; v.y = .2f; }
                float x = Mathf.Clamp(v.x, .05f, .95f), y = Mathf.Clamp(v.y, .20f, .86f); bool off = x != v.x || y != v.y; var size = root.rect.size; float a = off ? Mathf.Atan2((v.y - y) * size.y, (v.x - x) * size.x) * Mathf.Rad2Deg + 90 : 0;
                mark.anchoredPosition = new Vector2(x * size.x, y * size.y + Mathf.Sin(s.Clock * 3) * 4); mark.localRotation = Quaternion.Euler(0, 0, a);
            }
        }

        // ---- 部品 ----
        static RectTransform Box(string n, RectTransform p, Vector2 anchor, Vector2 pos, Vector2 size) { var r = (RectTransform)new GameObject(n, typeof(RectTransform)).transform; r.SetParent(p, false); r.anchorMin = r.anchorMax = r.pivot = anchor; r.anchoredPosition = pos; r.sizeDelta = size; return r; }
        RectTransform Panel(string n, RectTransform p, Vector2 anchor, Vector2 pos, Vector2 size, Color c) { var r = Box(n, p, anchor, pos, size); var i = r.gameObject.AddComponent<Image>(); i.sprite = card; i.type = Image.Type.Sliced; i.color = c; i.raycastTarget = false; return r; }
        static Image Pic(string n, RectTransform p, Sprite s, Vector2 anchor, Vector2 pos, Vector2 size) { var i = Box(n, p, anchor, pos, size).gameObject.AddComponent<Image>(); i.sprite = s; i.raycastTarget = false; return i; }
        static Text Label(RectTransform p, Font f, int size, TextAnchor al, float pad = 6) { var r = Box("文字", p, Vector2.zero, Vector2.zero, Vector2.zero); r.anchorMax = Vector2.one; r.offsetMin = new Vector2(pad, 4); r.offsetMax = new Vector2(-pad, -4); var t = r.gameObject.AddComponent<Text>(); t.font = f; t.fontSize = size; t.alignment = al; t.color = Ink; t.raycastTarget = false; t.lineSpacing = 1.15f; t.horizontalOverflow = HorizontalWrapMode.Wrap; t.verticalOverflow = VerticalWrapMode.Overflow; return t; }
        static void Line(RectTransform p, Font f, int size, string s, float y, float h) { var r = Box("行", p, new Vector2(0, 1), new Vector2(44, -y), new Vector2(420, h)); Label(r, f, size, TextAnchor.UpperLeft, 0).text = s; }
        static void Mid(RectTransform p, Font f, int size, string s, float y, float h) { var r = Box("行", p, new Vector2(.5f, 1), new Vector2(0, -y), new Vector2(600, h)); Label(r, f, size, TextAnchor.UpperCenter, 0).text = s; }
        Button Btn(RectTransform p, string s, Vector2 anchor, Vector2 pos, UnityEngine.Events.UnityAction act)
        {
            var r = Panel(s, p, anchor, pos, new Vector2(260, 60), Color.white); var i = r.GetComponent<Image>(); i.raycastTarget = true; Label(r, body, 26, TextAnchor.MiddleCenter).text = s; var b = r.gameObject.AddComponent<Button>(); b.targetGraphic = i;
            var c = b.colors; c.normalColor = Paper; c.highlightedColor = Color.white; c.selectedColor = new Color32(250, 222, 160, 255); c.pressedColor = Wood; b.colors = c; b.onClick.AddListener(act); return b;
        }
        /// <summary>ゆがんだペンの枠がついた紙。引きのばして使う</summary>
        static Sprite Card()
        {
            const int n = 128; var px = new Color32[n * n]; Func<float, float, float> wob = (t, s) => 1.5f * Mathf.Sin(t * .11f + s) + .8f * Mathf.Sin(t * .27f + s * 2.3f);
            for (int y = 0; y < n; y++) for (int x = 0; x < n; x++)
                {
                    float l = x - 5 - wob(y, 1), r = n - 6 - x - wob(y, 4), b = y - 5 - wob(x, 2), t = n - 6 - y - wob(x, 7), rad = 16 + 6 * Mathf.Sin(x * .05f + y * .03f), dx = Mathf.Min(l, r), dy = Mathf.Min(b, t), d = dx < rad && dy < rad ? rad - Mathf.Sqrt((rad - dx) * (rad - dx) + (rad - dy) * (rad - dy)) : Mathf.Min(dx, dy);
                    float ink = Mathf.Clamp01(1.9f + .5f * Mathf.Sin(x * .09f + y * .13f) - Mathf.Abs(d - 2)), fill = Mathf.Clamp01(d + .5f); px[y * n + x] = Color.Lerp(new Color(1, 1, 1, fill), new Color(.27f, .19f, .23f, 1), ink);
                }
            var tex = new Texture2D(n, n, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp }; tex.SetPixels32(px); tex.Apply(); return Sprite.Create(tex, new Rect(0, 0, n, n), new Vector2(.5f, .5f), 100, 0, SpriteMeshType.FullRect, new Vector4(34, 34, 34, 34));
        }
        static Sprite Triangle()
        {
            const int n = 64; var px = new Color32[n * n]; Vector2 a = new Vector2(7, 55), b = new Vector2(57, 56), c = new Vector2(31, 7); Func<Vector2, Vector2, Vector2, float> side = (p, u, v) => { Vector2 e = (v - u).normalized; return (p.x - u.x) * e.y - (p.y - u.y) * e.x; };
            for (int y = 0; y < n; y++) for (int x = 0; x < n; x++) { var p = new Vector2(x + 1.2f * Mathf.Sin(y * .25f), y + 1.2f * Mathf.Sin(x * .22f)); float d = Mathf.Min(side(p, a, b), Mathf.Min(side(p, b, c), side(p, c, a))); px[y * n + x] = Color.Lerp(new Color(.95f, .73f, .31f, Mathf.Clamp01(d + .5f)), new Color(.27f, .19f, .23f, 1), Mathf.Clamp01(3 - Mathf.Abs(d - 2.5f)) * Mathf.Clamp01(d + 1)); }
            var tex = new Texture2D(n, n, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp }; tex.SetPixels32(px); tex.Apply(); return Sprite.Create(tex, new Rect(0, 0, n, n), new Vector2(.5f, .5f));
        }
    }
}
