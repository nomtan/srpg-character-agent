# SRPG Character Agent

SRPG向けドット絵キャラクターのアニメーション設計・生成・検証を自動化するエージェント基盤です。

## 現在の機能

- キャラクター定義と武器種別アニメーション設計
- キャラクターバイブルから全フレーム用プロンプトを生成
- ChatGPT画像生成へそのまま貼れるMarkdownプロンプトを書き出し
- `mock` または OpenAI Images APIによるフレーム生成
- 透過PNGスプライトシート合成
- サイズ、空画像、半透明エッジ、接地位置、色数、前フレームとの差分検査

## セットアップ

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -e .
```

## ChatGPTで画像生成する推奨フロー

```bash
srpg-character-agent plan examples/paladin.json \
  --output build/paladin-manifest.json

srpg-character-agent prompts \
  examples/paladin-bible.json \
  build/paladin-manifest.json \
  --output build/paladin-prompts.json

srpg-character-agent chatgpt-prompts \
  build/paladin-prompts.json \
  --output-dir build/paladin-chatgpt
```

出力例:

```text
build/paladin-chatgpt/
├─ INDEX.md
├─ chatgpt-export.json
├─ animations/
│  ├─ idle_front_left.md
│  └─ attack_back_right.md
└─ frames/
   └─ idle/front_left/
      ├─ 00.md
      ├─ 01.md
      └─ ...
```

1. `INDEX.md` を開く
2. 対象アニメーションのMarkdownを確認する
3. 指定された参照画像とフレーム用Markdownの内容をChatGPTへ渡す
4. Frame 2以降は直前に生成した画像も添付する
5. 生成PNGをMarkdownに書かれたパスへ保存する
6. `inspect` と `sheet` を実行する

ChatGPT Plusの画像生成を使う場合、OpenAI APIキーやAPI課金設定は不要です。画像の保存と次フレームへの添付は手動で行います。

## 保存後の検査とスプライトシート合成

```bash
srpg-character-agent inspect build/paladin-manifest.json build/paladin \
  --output build/paladin-quality.json

srpg-character-agent sheet build/paladin-manifest.json build/paladin \
  --output build/paladin-spritesheet.png
```

## APIまたはモックで自動生成する場合

```bash
# API費用なしの動作確認
srpg-character-agent render build/paladin-prompts.json \
  --provider mock --output-dir build/paladin

# OpenAI Images APIを利用
pip install -e ".[openai]"
export OPENAI_API_KEY="..."  # PowerShell: $env:OPENAI_API_KEY="..."
srpg-character-agent render build/paladin-prompts.json \
  --provider openai --output-dir build/paladin-openai
```

## 参照画像の配置規約

```text
references/<character-id>/front-left.png
references/<character-id>/back-right.png
references/<character-id>/details.png
```

## ロードマップ

- Phase 1: アニメーション仕様とマニフェスト生成 ✅
- Phase 2: キャラクターバイブルとプロンプト生成 ✅
- Phase 3a: ChatGPT手動画像生成用プロンプト書き出し ✅
- Phase 3b: モック・OpenAI画像生成プロバイダー ✅
- Phase 4a: 静的フレーム品質検査 ✅
- Phase 4b: 参照画像との類似度・アニメーション連続性検査
- Phase 5: PNGスプライトシート書き出し ✅
- Phase 6: Godot SpriteFramesリソース生成
