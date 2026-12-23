using System.Collections.Generic;
using UnityEngine;

namespace Nagori
{
    public enum SunShadow { Scenery, Hero, None }

    /// <summary>手描きカメラに映るもの。置いて、動かして、増やせる</summary>
    [ExecuteAlways, DisallowMultipleComponent, RequireComponent(typeof(MeshFilter), typeof(MeshRenderer))]
    public sealed class PaintObject : MonoBehaviour
    {
        public static readonly List<PaintObject> All = new List<PaintObject>();
        [Tooltip("影の落とし方。景色 / 少年 / 落とさない")] public SunShadow shadow = SunShadow.Scenery;
        [HideInInspector] public string builtMesh = "";   // 自動で作った形の名前。別のパソコンで開いたとき、つなぎ直すのに使う
        public Mesh Mesh { get; private set; }
        public Material Material { get; private set; }
        public MaterialPropertyBlock Block { get; private set; }
        MeshRenderer rend;

        void OnEnable() { rend = GetComponent<MeshRenderer>(); Mesh = GetComponent<MeshFilter>().sharedMesh; Material = rend.sharedMaterial; Block = new MaterialPropertyBlock(); All.Add(this); }
        void OnDisable() { All.Remove(this); }
        /// <summary>Block を書きかえたら呼ぶ (Sceneビューにも同じ姿で映すため)</summary>
        public void Apply() { if (rend) rend.SetPropertyBlock(Block); }
    }
}
