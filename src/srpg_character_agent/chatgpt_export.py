"""Export provider-neutral prompt packs as ChatGPT-ready Markdown files."""

from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path
from typing import Any


def export_chatgpt_prompts(prompt_pack: dict[str, Any], output_dir: Path) -> dict[str, Any]:
    """Write ChatGPT-ready animation briefs and per-frame prompts."""
    jobs = prompt_pack.get("jobs")
    if not isinstance(jobs, list) or not jobs:
        raise ValueError("prompt pack jobs must be a non-empty list")

    references = [str(value) for value in prompt_pack.get("references", [])]
    character_id = str(prompt_pack.get("character_id") or "character")
    grouped: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for job in jobs:
        grouped[(str(job["action"]), str(job["direction"]))].append(job)

    output_dir.mkdir(parents=True, exist_ok=True)
    generated: list[str] = []
    index_lines = [
        f"# ChatGPT Image Prompts: {character_id}",
        "",
        "このフォルダのMarkdownをChatGPTへ貼り付け、指定された参照画像がある場合は同時に添付してください。",
        "同じアニメーションでは、直前に生成したフレーム画像も次の入力へ添付すると一貫性が上がります。",
        "",
        "## Reference images",
    ]
    if references:
        index_lines.extend(f"- `{path}`" for path in references)
    else:
        index_lines.append("- なし")
    index_lines.extend(["", "## Animation prompts"])

    for (action, direction), animation_jobs in sorted(grouped.items()):
        animation_jobs.sort(key=lambda item: int(item.get("frame_index", 0)))
        animation_path = output_dir / "animations" / f"{action}_{direction}.md"
        animation_path.parent.mkdir(parents=True, exist_ok=True)
        animation_path.write_text(
            _animation_markdown(character_id, action, direction, animation_jobs, references),
            encoding="utf-8",
        )
        generated.append(animation_path.relative_to(output_dir).as_posix())
        index_lines.append(f"- [{action} / {direction}]({animation_path.relative_to(output_dir).as_posix()})")

        for job in animation_jobs:
            frame_index = int(job.get("frame_index", 0))
            frame_path = output_dir / "frames" / action / direction / f"{frame_index:02d}.md"
            frame_path.parent.mkdir(parents=True, exist_ok=True)
            frame_path.write_text(_frame_markdown(job, references), encoding="utf-8")
            generated.append(frame_path.relative_to(output_dir).as_posix())

    index_path = output_dir / "INDEX.md"
    index_path.write_text("\n".join(index_lines) + "\n", encoding="utf-8")
    generated.insert(0, "INDEX.md")

    report = {
        "schema_version": "1.0",
        "character_id": character_id,
        "animation_count": len(grouped),
        "frame_count": len(jobs),
        "files": generated,
    }
    (output_dir / "chatgpt-export.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return report


def _animation_markdown(
    character_id: str,
    action: str,
    direction: str,
    jobs: list[dict[str, Any]],
    references: list[str],
) -> str:
    frame_count = len(jobs)
    reference_text = "\n".join(f"- `{path}`" for path in references) or "- 参照画像なし"
    frame_list = "\n".join(
        f"- Frame {int(job.get('frame_index', 0)) + 1}: `frames/{action}/{direction}/{int(job.get('frame_index', 0)):02d}.png`"
        for job in jobs
    )
    return f"""# {character_id}: {action} / {direction}

## 添付する画像

{reference_text}

## ChatGPTへの指示

添付したキャラクター画像を厳密なデザイン基準として使用してください。
同一キャラクターの `{action}` アニメーションを、`{direction}` 向きで全{frame_count}フレーム作成します。
まずFrame 1だけを生成し、その後は生成済みの直前フレームを追加添付して順番に作成してください。

全フレームで、顔、髪型、装備、武器、盾、マント、配色、頭身、カメラ角度、輪郭の太さ、接地位置を固定してください。
背景は完全透過。文字、UI、地面、影、余白の装飾は追加しないでください。
ドット絵として明確なピクセル単位で描き、アンチエイリアスやぼかしを使わないでください。

## 出力ファイル

{frame_list}

## 進め方

1. `frames/{action}/{direction}/00.md` を貼り付けてFrame 1を生成
2. 生成画像と参照画像を添付して次のフレーム用Markdownを貼り付ける
3. 全フレーム生成後、GIFなどで動きを確認する
4. 崩れたフレームだけ再生成する
"""


def _frame_markdown(job: dict[str, Any], references: list[str]) -> str:
    frame_index = int(job.get("frame_index", 0))
    frame_count = int(job.get("frame_count", 1))
    output = job.get("output", {})
    filename = str(output.get("filename", f"frame-{frame_index:02d}.png"))
    width = int(output.get("width", 96))
    height = int(output.get("height", 96))
    prompt = str(job.get("prompt", ""))
    negative = str(job.get("negative_prompt", ""))
    reference_text = "\n".join(f"- `{path}`" for path in references) or "- 参照画像なし"
    previous_note = (
        "参照画像に加えて、直前の生成フレームも添付してください。"
        if frame_index > 0
        else "キャラクターの基準画像を添付してください。"
    )
    return f"""# Frame {frame_index + 1} / {frame_count}

## 添付する画像

{reference_text}

{previous_note}

## ChatGPTへ貼り付けるプロンプト

次の条件で画像を1枚生成してください。

{prompt}

追加条件:
- 出力はこのフレーム1枚だけ
- 完成サイズは {width}x{height}px を想定
- 背景は完全透過
- キャラクター全体を切らずに収める
- 足元の接地位置とキャラクターの大きさを前後フレームで固定
- 参照画像と直前フレームからデザインを変更しない
- ファイル名の想定: `{filename}`

避ける内容:
{negative}

生成後は説明文を付けず、画像だけを出力してください。

## 修正依頼テンプレート

同じフレームを修正してください。ポーズと動作段階は維持したまま、参照画像に合わせて顔、髪、装備、武器、盾、マント、配色、頭身、輪郭、接地位置を修正してください。新しいデザイン要素は追加しないでください。
"""
