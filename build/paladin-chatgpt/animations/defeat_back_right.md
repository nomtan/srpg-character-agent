# paladin_vein: defeat / back_right

## 添付する画像

- `references/paladin/front-left.png`
- `references/paladin/back-right.png`

## ChatGPTへの指示

添付したキャラクター画像を厳密なデザイン基準として使用してください。
同一キャラクターの `defeat` アニメーションを、`back_right` 向きで全8フレーム作成します。
まずFrame 1だけを生成し、その後は生成済みの直前フレームを追加添付して順番に作成してください。

全フレームで、顔、髪型、装備、武器、盾、マント、配色、頭身、カメラ角度、輪郭の太さ、接地位置を固定してください。
背景は完全透過。文字、UI、地面、影、余白の装飾は追加しないでください。
ドット絵として明確なピクセル単位で描き、アンチエイリアスやぼかしを使わないでください。

## 出力ファイル

- Frame 1: `frames/defeat/back_right/00.png`
- Frame 2: `frames/defeat/back_right/01.png`
- Frame 3: `frames/defeat/back_right/02.png`
- Frame 4: `frames/defeat/back_right/03.png`
- Frame 5: `frames/defeat/back_right/04.png`
- Frame 6: `frames/defeat/back_right/05.png`
- Frame 7: `frames/defeat/back_right/06.png`
- Frame 8: `frames/defeat/back_right/07.png`

## 進め方

1. `frames/defeat/back_right/00.md` を貼り付けてFrame 1を生成
2. 生成画像と参照画像を添付して次のフレーム用Markdownを貼り付ける
3. 全フレーム生成後、GIFなどで動きを確認する
4. 崩れたフレームだけ再生成する
