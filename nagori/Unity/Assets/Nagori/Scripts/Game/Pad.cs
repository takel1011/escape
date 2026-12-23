using Nagori.Core;
using UnityEngine;

namespace Nagori
{
    /// <summary>キーボード・マウス・ゲームパッド(左スティック)を、ゲームの操作に直す</summary>
    public sealed class Pad
    {
        Vector3 last; float moved; bool held;
        public bool Pause { get; private set; }

        public Controls Read(bool playing, bool talking)
        {
            var c = new Controls(); Pause = false;
#if ENABLE_LEGACY_INPUT_MANAGER
            Pause = Input.GetKeyDown(KeyCode.Escape) || Input.GetKeyDown(KeyCode.JoystickButton7);
            if (!playing) { held = false; return c; }
            c.X = Input.GetAxisRaw("Horizontal"); c.Y = Input.GetAxisRaw("Vertical"); if (c.X * c.X + c.Y * c.Y < .03f) c.X = c.Y = 0;
            c.Run = Input.GetKey(KeyCode.LeftShift) || Input.GetKey(KeyCode.RightShift) || Input.GetKey(KeyCode.JoystickButton5);
            c.Act = Input.GetKeyDown(KeyCode.E) || Input.GetKeyDown(KeyCode.Return) || Input.GetKeyDown(KeyCode.JoystickButton0); c.Swing = Input.GetKeyDown(KeyCode.Space) || Input.GetKeyDown(KeyCode.J) || Input.GetKeyDown(KeyCode.JoystickButton2);
            if (talking && c.Swing) { c.Act = true; c.Swing = false; }
            if (Input.GetKey(KeyCode.Q)) c.TurnX -= Time.deltaTime * 1.6f; if (Input.GetKey(KeyCode.R)) c.TurnX += Time.deltaTime * 1.6f;
            if (Input.GetMouseButtonDown(0) || Input.GetMouseButtonDown(1)) { held = true; moved = 0; last = Input.mousePosition; }
            else if (held && (Input.GetMouseButton(0) || Input.GetMouseButton(1))) { Vector3 d = Input.mousePosition - last; last = Input.mousePosition; moved += Mathf.Abs(d.x) + Mathf.Abs(d.y); float s = 4.5f / Mathf.Max(1, Screen.width); c.TurnX -= d.x * s; c.TurnY -= d.y * s * .6f; }
            else if (held) { held = false; if (moved < 6 && Input.GetMouseButtonUp(0)) { if (talking) c.Act = true; else c.Swing = true; } }
#endif
            return c;
        }
    }
}
