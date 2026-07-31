from pathlib import Path

from srpg_character_agent.chatgpt_export import export_chatgpt_prompts


def test_export_chatgpt_prompts_writes_index_animation_and_frames(tmp_path: Path) -> None:
    prompt_pack = {
        "character_id": "hero",
        "references": ["references/hero/front-left.png"],
        "jobs": [
            {
                "id": "hero_idle_front_left_00",
                "action": "idle",
                "direction": "front_left",
                "frame_index": 0,
                "frame_count": 2,
                "prompt": "Create the first idle frame.",
                "negative_prompt": "no background",
                "output": {
                    "width": 96,
                    "height": 96,
                    "filename": "frames/idle/front_left/00.png",
                },
            },
            {
                "id": "hero_idle_front_left_01",
                "action": "idle",
                "direction": "front_left",
                "frame_index": 1,
                "frame_count": 2,
                "prompt": "Create the second idle frame.",
                "negative_prompt": "no background",
                "output": {
                    "width": 96,
                    "height": 96,
                    "filename": "frames/idle/front_left/01.png",
                },
            },
        ],
    }

    report = export_chatgpt_prompts(prompt_pack, tmp_path)

    assert report["animation_count"] == 1
    assert report["frame_count"] == 2
    assert (tmp_path / "INDEX.md").exists()
    assert (tmp_path / "animations/idle_front_left.md").exists()
    frame = tmp_path / "frames/idle/front_left/01.md"
    assert frame.exists()
    text = frame.read_text(encoding="utf-8")
    assert "直前の生成フレーム" in text
    assert "96x96px" in text
    assert "画像だけを出力" in text


def test_export_chatgpt_prompts_requires_jobs(tmp_path: Path) -> None:
    try:
        export_chatgpt_prompts({}, tmp_path)
    except ValueError as exc:
        assert "jobs" in str(exc)
    else:
        raise AssertionError("ValueError was not raised")
