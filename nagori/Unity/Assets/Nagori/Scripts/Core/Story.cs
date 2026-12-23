namespace Nagori.Core
{
    /// <summary>ことばは全部ここ。書きかえるとゲーム内の文が変わる</summary>
    public static class Story
    {
        public sealed class Person { public string Mesh, Name, Job; public float X, Y, Yaw; public string[] Lines; }
        public const string Title = "なごりの潮", Tagline = "海をなくした丘で、\n名前をあずかる少年のおはなし。";
        public static readonly string[] Opening = { "海がどこかへ行ってしまってから、もう何年もたつ。", "父さんの櫂だけが、まだ潮の匂いをおぼえている。", "……家の前の小鐘を、鳴らしてみよう。" };
        public static readonly string[] TideComes = { "鐘の音に呼ばれて、むかしの海が帰ってくる。", "潮が満ちているあいだだけ、忘れられた人たちに会える。" };
        public static readonly string[] AllNames = { "沖のほうで、大きな鐘が鳴った。", "三つの名前を舟にのせて、潮が引くまえに漕ぎ出そう。" };
        public static readonly string[] Sailing = { "ヨル。カイ。ソラ。", "名前を呼ぶたび、波がひとつ、返事をした。" };
        public const string EndText = "名前は、潮にのって沖へ向かった。\nつづきは、本編で。";
        public const string GoalBell = "櫂で、小さな鐘を鳴らす", GoalMeet = "人影に会い、名前をあずかる　{0} / {1}", GoalBoat = "みぎわの舟に乗る";
        public const string ActBell = "鐘を鳴らす", ActTalk = "はなす", ActBoat = "舟に乗る";
        public static readonly Person[] People =
        {
            new Person { Mesh = "yoru", Name = "ヨル", Job = "灯台守", X = 9.6f, Y = -6.3f, Yaw = -.75f, Lines = new[] { "……鐘の音だ。まだ、鳴らす人がいたんだね。", "ぼくは灯台守だった。海がなくなって、照らすものもなくなったけれど。", "灯りのことは忘れていい。名前だけ、沖まで連れていって。" } },
            new Person { Mesh = "kai", Name = "カイ", Job = "貝ひろい", X = 5.1f, Y = -9.0f, Yaw = -.2f, Lines = new[] { "水の匂い！ ひさしぶりだなあ。", "いちばんきれいな貝を、だれかにあげる約束だったんだ。", "だれだったかは、もう思い出せない。……でも、約束したことは覚えてる。" } },
            new Person { Mesh = "sora", Name = "ソラ", Job = "渡り鳥の番人", X = -3.9f, Y = -6.5f, Yaw = .5f, Lines = new[] { "鳥は、海をめじるしに帰ってくるんです。", "だからわたしは、ここで待っています。もう、ずっと。", "もし沖で白い鳥を見たら……わたしの名前を、呼んでみてくれませんか。" } },
        };
    }
}
