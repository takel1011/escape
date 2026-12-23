using System.Collections.Generic;
using System.Threading.Tasks;
using Nagori.Core;
using UnityEngine;

namespace Nagori
{
    /// <summary>音。波形は Core.Synth が起動時に別の仕事で合成し、できたものから鳴らせる</summary>
    public sealed class SoundBox : MonoBehaviour
    {
        static readonly string[] Names = { "step", "swing", "talk", "wet", "tag", "bell", "far" };
        readonly Dictionary<string, AudioClip> clips = new Dictionary<string, AudioClip>(); readonly List<KeyValuePair<string, Task<float[]>>> jobs = new List<KeyValuePair<string, Task<float[]>>>(); AudioSource fx, sea, song;
        public bool Muted { get { return AudioListener.volume < .5f; } set { AudioListener.volume = value ? 0 : 1; } }

        void Awake()
        {
            fx = Source(false); sea = Source(true); song = Source(true); sea.volume = 0; song.volume = 0;
            foreach (string n in Names) { string k = n; Job(k, () => Synth.Effect(k)); }
            Job("sea", Synth.Sea); Job("song", Synth.Song);
        }
        void Job(string n, System.Func<float[]> f) { jobs.Add(new KeyValuePair<string, Task<float[]>>(n, Task.Run(f))); }
        AudioSource Source(bool loop) { var s = gameObject.AddComponent<AudioSource>(); s.loop = loop; s.playOnAwake = false; s.spatialBlend = 0; return s; }

        void Update()
        {
            for (int i = jobs.Count - 1; i >= 0; i--)
            {
                var j = jobs[i]; if (!j.Value.IsCompleted) continue; jobs.RemoveAt(i); if (j.Value.IsFaulted) { Debug.LogException(j.Value.Exception); continue; }
                var c = AudioClip.Create(j.Key, j.Value.Result.Length, 1, Synth.Rate, false); c.SetData(j.Value.Result, 0); clips[j.Key] = c; if (j.Key == "sea") { sea.clip = c; sea.Play(); } if (j.Key == "song") { song.clip = c; song.Play(); }
            }
        }
        public void Play(string n) { AudioClip c; if (clips.TryGetValue(n, out c)) fx.PlayOneShot(c, n == "step" ? Random.Range(.7f, 1f) : 1); }
        public void Mix(float tide, bool playing, float dt) { sea.volume = Mathf.MoveTowards(sea.volume, .12f + .6f * tide, dt * .3f); song.volume = Mathf.MoveTowards(song.volume, playing ? .55f + .2f * tide : .4f, dt * .3f); }
    }
}
