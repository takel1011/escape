using System;
using System.Collections.Generic;
using System.Globalization;
using System.Text;

namespace Nagori.Core
{
    /// <summary>Art/export_demo.py・export_unity.py が書き出すデータを読む。[ヘッダ長 u32][JSON][配列…]</summary>
    public sealed class BinFile
    {
        public readonly Dictionary<string, object> Head;
        readonly byte[] data;
        readonly int start;

        public BinFile(byte[] bytes)
        {
            data = bytes;
            int n = (int)BitConverter.ToUInt32(bytes, 0);
            Head = (Dictionary<string, object>)new Json(Encoding.UTF8.GetString(bytes, 4, n)).Value();
            start = 4 + n;
        }

        public Dictionary<string, object> Map(string key) { return (Dictionary<string, object>)Head[key]; }

        /// <summary>[位置, 個数, 型名] の指す配列を取り出す</summary>
        public T[] Array<T>(object reference) where T : struct
        {
            var r = (List<object>)reference;
            var a = new T[Int(r[1])];
            Buffer.BlockCopy(data, start + Int(r[0]), a, 0, Buffer.ByteLength(a));
            return a;
        }

        public static int Int(object o) { return (int)(double)o; }
        public static float Float(object o) { return (float)(double)o; }
        public static float[] Floats(object o) { var l = (List<object>)o; var a = new float[l.Count]; for (int i = 0; i < a.Length; i++) a[i] = Float(l[i]); return a; }

        sealed class Json
        {
            readonly string s; int i;
            public Json(string text) { s = text; }
            void Skip() { while (i < s.Length && s[i] <= ' ') i++; }
            public object Value()
            {
                Skip();
                char c = s[i];
                if (c == '{')
                {
                    var d = new Dictionary<string, object>(); i++; Skip();
                    while (s[i] != '}') { string k = Str(); Skip(); i++; d[k] = Value(); Skip(); if (s[i] == ',') { i++; Skip(); } }
                    i++; return d;
                }
                if (c == '[')
                {
                    var l = new List<object>(); i++; Skip();
                    while (s[i] != ']') { l.Add(Value()); Skip(); if (s[i] == ',') { i++; Skip(); } }
                    i++; return l;
                }
                if (c == '"') return Str();
                if (c == 't') { i += 4; return true; }
                if (c == 'f') { i += 5; return false; }
                if (c == 'n') { i += 4; return null; }
                int b = i; while (i < s.Length && "+-0123456789.eE".IndexOf(s[i]) >= 0) i++;
                return double.Parse(s.Substring(b, i - b), CultureInfo.InvariantCulture);
            }
            string Str()
            {
                var b = new StringBuilder(); i++;
                while (s[i] != '"')
                {
                    if (s[i] != '\\') { b.Append(s[i++]); continue; }
                    i++; char e = s[i++];
                    if (e == 'u') { b.Append((char)int.Parse(s.Substring(i, 4), NumberStyles.HexNumber)); i += 4; }
                    else b.Append(e == 'n' ? '\n' : e == 't' ? '\t' : e);
                }
                i++; return b.ToString();
            }
        }
    }
}
