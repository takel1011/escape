# なごりの潮 — 造形

Unity版に使う素材を、Blender (`pip install bpy==5.3.1`) のスクリプトで作る。

| ファイル | 内容 |
| --- | --- |
| `human.py` `hero.py` `dress.py` | 主人公の少年。人体に布を物理計算で着せ、髪・道具・色を付ける |
| `mocap.py` `rig.py` `look.py` | 実際の人の動きを骨に移す。歩き・走り・立ち・しゃがむ・攻撃3種 |
| `home.py` `inkwash.py` | 最初の場所と、厚塗り + ペン線の画風 |
| `land.py` `view_land.py` | 没にした写実寄りの土地。船・鯨・鐘などの部品は流用できる |

順番: `hero.py` → `dress.py` → `rig.py` → `home.py 1600 hero` → `inkwash.py home_pass.npz home.png` (`hero near` / `hero face` で主人公に寄る)

## 使った素材
- 人体: MakeHuman (CC0)
- 動き: The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.
