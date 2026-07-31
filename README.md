# SRPG Character Agent

SRPG向けドット絵キャラクターのアニメーション設計・生成・検証を自動化するためのエージェント基盤です。

## 現在の機能

- キャラクター定義JSONの読み込み
- 武器種別アニメーションカタログ
- 2方向または4方向のアニメーション展開
- スプライトシート用マニフェストJSON生成
- キャラクターバイブル管理
- 全アニメーション・全フレーム用の画像生成プロンプトパック生成
- フレーム間の同一性を保つseed group、固定条件、negative prompt出力
- 差し替え可能な画像生成プロバイダーインターフェース
- オフラインのモックPNG生成
- 透過PNGスプライトシート合成

## セットアップ

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -e .
```

## 1. アニメーション設計を生成

```bash
srpg-character-agent plan examples/paladin.json \
  --output build/paladin-manifest.json
```

## 2. 全フレームの生成指示を作成

```bash
srpg-character-agent prompts \
  examples/paladin-bible.json \
  build/paladin-manifest.json \
  --output build/paladin-prompts.json
```

## 3. フレームを生成

現在はパイプライン検証用の `mock` プロバイダーを使用できます。同じジョブIDから同じ透過PNGが生成されます。

```bash
srpg-character-agent render \
  build/paladin-prompts.json \
  --provider mock \
  --output-dir build/paladin
```

生成物:

```text
build/paladin/
├─ frames/<action>/<direction>/<frame>.png
└─ render-report.json
```

## 4. スプライトシートを合成

```bash
srpg-character-agent sheet \
  build/paladin-manifest.json \
  build/paladin \
  --output build/paladin-spritesheet.png
```

PNGと同時に、サイズと行数を記録した `paladin-spritesheet.json` も生成されます。

## 参照画像の配置規約

キャラクターバイブルの `references` には、リポジトリ内の相対パスを記載します。

```text
references/<character-id>/front-left.png
references/<character-id>/back-right.png
references/<character-id>/details.png
```

最低限、ゲームで使用する2方向の基準画像があると、実画像生成プロバイダー接続後の同一性が大きく改善します。参照画像がなくてもプロンプトパックとモック画像の生成は可能です。

## ロードマップ

- Phase 1: アニメーション仕様とマニフェスト生成 ✅
- Phase 2: 参照画像・キャラクターバイブル管理 ✅
- Phase 3a: プロバイダー抽象化とモック生成 ✅
- Phase 3b: 実画像生成プロバイダー接続
- Phase 4: フレーム整合性・輪郭・パレット検査
- Phase 5: PNGスプライトシート書き出し ✅
- Phase 6: Godot SpriteFramesリソース生成
