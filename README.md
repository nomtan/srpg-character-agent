# SRPG Character Agent

SRPG向けドット絵キャラクターのアニメーション設計・生成・検証を自動化するエージェント基盤です。

## 現在の機能

- キャラクター定義と武器種別アニメーション設計
- キャラクターバイブルから全フレーム用プロンプトを生成
- `mock` または OpenAI Images APIによるフレーム生成
- 透過PNGスプライトシート合成
- サイズ、空画像、半透明エッジ、接地位置、色数、前フレームとの差分検査

## セットアップ

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -e .
```

OpenAI画像生成も使う場合:

```bash
pip install -e ".[openai]"
export OPENAI_API_KEY="..."  # PowerShell: $env:OPENAI_API_KEY="..."
```

## 実行フロー

```bash
srpg-character-agent plan examples/paladin.json \
  --output build/paladin-manifest.json

srpg-character-agent prompts \
  examples/paladin-bible.json \
  build/paladin-manifest.json \
  --output build/paladin-prompts.json

# API費用なしの動作確認
srpg-character-agent render build/paladin-prompts.json \
  --provider mock --output-dir build/paladin

# 実画像生成
srpg-character-agent render build/paladin-prompts.json \
  --provider openai --output-dir build/paladin-openai

srpg-character-agent inspect build/paladin-manifest.json build/paladin \
  --output build/paladin-quality.json

srpg-character-agent sheet build/paladin-manifest.json build/paladin \
  --output build/paladin-spritesheet.png
```

OpenAIプロバイダーは大きな透過PNGを生成し、指定フレームサイズへnearest-neighborで縮小します。生成結果はそのまま採用せず、`inspect` のレポートと目視確認を通してからスプライトシートへ組み込む前提です。

## 参照画像の配置規約

```text
references/<character-id>/front-left.png
references/<character-id>/back-right.png
references/<character-id>/details.png
```

## ロードマップ

- Phase 1: アニメーション仕様とマニフェスト生成 ✅
- Phase 2: キャラクターバイブルとプロンプト生成 ✅
- Phase 3: モック・OpenAI画像生成プロバイダー ✅
- Phase 4a: 静的フレーム品質検査 ✅
- Phase 4b: 参照画像との類似度・アニメーション連続性検査
- Phase 5: PNGスプライトシート書き出し ✅
- Phase 6: Godot SpriteFramesリソース生成
