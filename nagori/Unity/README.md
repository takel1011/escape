# なごりの潮 (Unity版)

Unity 6.3 LTS (6000.3.x) 用。追加の素材や有料アセットは不要。

## はじめ方 (Mac)
1. https://unity.com/ja/download から Unity Hub を入れて、サインイン (個人用の無料ライセンスで可)
2. Unity Hub →「インストール」→「エディターをインストール」→ **Unity 6.3 LTS**
3. Unity Hub →「プロジェクト」→「追加」→「ディスクから加える」→ この `Unity` フォルダー
4. 開くと、形・画材・場面を自動で作る (初回は数分かかることがある)
5. Console に「準備ができました」と出たら、上の ▶ を押す

赤い文が Console に出たら、その文が手がかり。場面が無いときはメニュー「なごりの潮 → 場面を最初から作り直す」。

## 操作
歩く WASD/矢印・走る Shift・話す E・櫂 スペース・見まわす ドラッグ / Q・R・ひとやすみ Esc (ゲームパッドは左スティックとボタン)

## 自分で変えられるところ
| 変えたいこと | 場所 |
|---|---|
| 鐘・舟・少年・人影の位置 | 場面でそのまま動かす |
| 通れない場所 | 「通れない丸」(赤い輪) を動かす・複製する |
| 手描きの強さ | 「手描きカメラ」の Hand (0〜1) |
| 線の太さ・風・絵の細かさ | 「手描きカメラ」の Pen Width / Wind / Quality |
| せりふ・名前 | `Assets/Nagori/Scripts/Core/Story.cs` |

メニュー「なごりの潮 → アプリに書き出す」で Mac / Windows 用のアプリになる (`Builds/`)。

## しくみ
- `Scripts/Core` 物語・動き・音の計算。Unity に頼らない
- `Scripts/Game` 場面とのつなぎ、手描きカメラ、画面の文字、音
- `Shaders` 形の描画 (`NagoriForm`) と、ペン線・水彩の仕上げ (`NagoriFinish`)
- `Editor` 自動の場面づくりと書き出し
- `Data` 元の形。`nagori/Art/export_unity.py` で作り直せる。`Built/Meshes` は自動で作られる
- 描画は Built-in パイプライン、色空間は Gamma (自動で設定)
