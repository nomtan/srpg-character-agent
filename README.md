# SRPG Character Agent

SRPG向けドット絵キャラクターのアニメーション設計・生成・検証を自動化するためのエージェント基盤です。

## 初期ゴール

1. キャラクター設定をJSONで定義する
2. 武器種とアクションから必要なアニメーション一覧を自動生成する
3. 向き・フレーム数・スプライトシート配置を一貫した仕様として出力する
4. 将来的に画像生成API、Aseprite、Godotインポートへ接続する

## 現在の機能

- キャラクター定義JSONの読み込み
- 武器種別アニメーションカタログ
- 2方向または4方向のアニメーション展開
- スプライトシート用マニフェストJSON生成
- CLI実行

## セットアップ

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -e .
```

## 実行例

```bash
srpg-character-agent plan examples/paladin.json --output build/paladin-manifest.json
```

## キャラクター定義例

```json
{
  "id": "paladin_vein",
  "name": "Vain",
  "weapon_type": "sword_shield",
  "directions": ["front_left", "back_right"],
  "frame_width": 96,
  "frame_height": 96,
  "actions": ["idle", "walk", "attack", "guard", "hit", "defeat"]
}
```

## 今後のロードマップ

- Phase 1: アニメーション仕様とマニフェスト生成
- Phase 2: 参照画像・キャラクターバイブル管理
- Phase 3: 画像生成プロバイダー接続
- Phase 4: フレーム整合性・輪郭・パレット検査
- Phase 5: PNGスプライトシート書き出し
- Phase 6: Godot SpriteFramesリソース生成
