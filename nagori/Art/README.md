# なごりの潮 — 造形

Unity版に使う素材を、Blender (`pip install bpy==5.3.1`) のスクリプトで作る。

| ファイル | 内容 |
| --- | --- |
| `human.py` `hero.py` `dress.py` | 主人公の少年。人体に布を物理計算で着せ、髪・道具・色を付ける |
| `heroes.py` `heroes_cast.py` | 主人公の候補6人 (汐・凪・夜・貝・空・玄)。体も髪も服も一から作る |
| `mocap.py` `rig.py` `look.py` | 実際の人の動きを骨に移す。歩き・走り・立ち・しゃがむ・攻撃3種 |
| `home.py` `inkwash.py` | 最初の場所と、厚塗り + ペン線の画風 |
| `land.py` `view_land.py` | 没にした写実寄りの土地。船・鯨・鐘などの部品は流用できる |

順番: `hero.py` → `dress.py` → `rig.py` → `home.py 1600 hero` → `inkwash.py home_pass.npz home.png` (`hero near` / `hero face` で主人公に寄る)

候補6人: `heroes_cast.py [名前...]` → `home.py 1700 shio nagi yoru kai sora kuro` で並び、`home.py 760 shio tall` で全身、`home.py 720 shio face` で顔 → `inkwash.py`

素朴な少年 (いまの方向): 服3種 `plain1..3`、目6種 `eye_sea eye_dot eye_ember eye_drop eye_moon eye_wash` (縦長)。目の形は `round_` まる / `wide_` 横長 / `tare_` たれ目 に替えられる (例 `wide_sea`)。手描きの目と少し細い顔: `te_fude te_pen te_suisai te_kire te_hori te_iro`。使い方は同じ (`face zoom` で目に寄る)

## 使った素材
- 人体: MakeHuman (CC0)
- 動き: The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.

## 手描き仕上げと体験版
- `boy.py` `motion.py`: 決まった主人公 (ペンの目)。骨・動き7種と、服の縫い目・しわ・模様のペン線
- `sketch.py`: `inkwash.py` の代わりに使う手描き仕上げ。`sketch.py boya_pass.npz boya.png`
- `export_demo.py land|boy|ghosts`: ブラウザ体験版 `../Demo/data/*.bin` を書き出す。`boy` の前に `PEN=2 boy.py` (遠目でも線が残る太さ)
- `../Demo/`: 遊べる体験版 (three.js r160, MIT)。`python3 -m http.server` で開く。見た目と流れを確かめるためのもので、製品版は Unity で作る
