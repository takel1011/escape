using UnityEngine;

namespace Nagori
{
    /// <summary>通れない丸。岩や木を足したら、これも置く</summary>
    public sealed class SolidCircle : MonoBehaviour
    {
        [Min(.05f)] public float radius = .5f;
        void OnDrawGizmos()
        {
            Gizmos.color = new Color(.85f, .3f, .2f, .8f); Vector3 c = transform.position, p = c + Vector3.right * radius;
            for (int i = 1; i <= 24; i++) { float a = i / 24f * Mathf.PI * 2; Vector3 q = c + new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)) * radius; Gizmos.DrawLine(p, q); p = q; }
        }
    }
}
