# Organic Pixel UI

ピクセルアートの自然モチーフで、AIの「考え中・生成中・待ち時間」と、動画の制作過程・解説をやさしく見せるためのデザイン形式。SDT の制作現場で生まれ、メイキング動画や解説動画の定形として使われているものを、他でも使えるように公開したものです。

*Organic Pixel UI is a small design form born in SDT's video workflow: pixel-art nature motifs and speech-bubble cards that make AI thinking/generating/waiting states — and video making-of explainers — feel soft and readable. Published so anyone can use it.*

![example card](examples/example_card.png)

## コンセプト

- モチーフは自然のもの：花・星・月など、8×8 / 16×16 のピクセルアイコン
- 色はモノクロ基調＋生成り（クリーム）の地。余白が主役で、装飾は最小限
- AIが考えている・学んでいる・生成している・待っている状態には、花が開く／星が瞬くような、ささやかなアニメーションを当てる
- 情報は「吹き出しカード」で少しずつ出す。一度に全部を見せない

## 解説カードの定形（メイキング／解説動画用）

- 地色：クリーム `#F7EED9`（RGB 247, 238, 217）
- カード：白い吹き出し。黒の階段状（ピクセル）枠線＋下向きの尾
- フォント：DotGothic16（OFLライセンス）
- **文字は必ず吹き出しの中に収める**。はみ出すなら、文を短くするか改行する（縮小しすぎない）
- カードの切り替え点に、2音の効果音「ピプ」を置く（`assets/pipu.wav`）
- ロゴを置く場合はカード面だけに置き、映像素材側に焼き込みロゴがある場合は二重にしない
- カードと映像素材を交互に並べ、過程を順に追える構成にする

## 使い方

カード画像の生成（要 Pillow）:

```bash
pip install Pillow
python3 tools/render_card.py --text "タイトルは\n『こっちに気づいたね』" --out card.png
```

- `--width / --height` でサイズ変更（既定 720×1280）
- フォントは DotGothic16 が入っていれば自動で使います（`--font` で明示も可）

動画への組み立ては、カード画像と映像素材を ffmpeg で連結し、切り替え点に `assets/pipu.wav` を重ねるのが基本形です。

## ライセンス

- コードとドキュメント：MIT License（`LICENSE`）
- `assets/pipu.wav`：CC0 の録音（Freesound 392617 "Squeaky Dog Toy" by Poligonstudio, via sfxfree）から切り出した2音。再配布可
- DotGothic16 フォントは同梱していません。OFLライセンスで別途入手してください

## クレジット

Design form by SDT. Reference implementation prepared with Muse.
