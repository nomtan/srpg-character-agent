from pathlib import Path

from PIL import Image

from srpg_character_agent.rendering import (
    MockFrameProvider,
    assemble_sprite_sheet,
    render_prompt_pack,
)


def test_render_prompt_pack_and_assemble_sheet(tmp_path: Path) -> None:
    prompt_pack = {
        "character_id": "hero",
        "jobs": [
            {
                "id": "hero_idle_front_left_00",
                "frame_index": 0,
                "frame_count": 2,
                "output": {
                    "width": 32,
                    "height": 32,
                    "filename": "frames/idle/front_left/00.png",
                },
            },
            {
                "id": "hero_idle_front_left_01",
                "frame_index": 1,
                "frame_count": 2,
                "output": {
                    "width": 32,
                    "height": 32,
                    "filename": "frames/idle/front_left/01.png",
                },
            },
        ],
    }
    report = render_prompt_pack(prompt_pack, tmp_path, MockFrameProvider())
    assert report["provider"] == "mock"
    assert report["frame_count"] == 2
    assert (tmp_path / "frames/idle/front_left/00.png").exists()

    manifest = {
        "frame": {"width": 32, "height": 32},
        "sheet": {"width": 64, "height": 32},
        "animations": [
            {"action": "idle", "direction": "front_left", "frames": 2}
        ],
    }
    output = tmp_path / "hero.png"
    metadata = assemble_sprite_sheet(manifest, tmp_path, output)
    assert metadata["width"] == 64
    assert metadata["height"] == 32
    with Image.open(output) as sheet:
        assert sheet.size == (64, 32)
        assert sheet.mode == "RGBA"


def test_render_rejects_unsafe_output_path(tmp_path: Path) -> None:
    prompt_pack = {
        "jobs": [
            {
                "id": "bad",
                "frame_index": 0,
                "frame_count": 1,
                "output": {
                    "width": 32,
                    "height": 32,
                    "filename": "../escape.png",
                },
            }
        ]
    }

    try:
        render_prompt_pack(prompt_pack, tmp_path, MockFrameProvider())
    except ValueError as exc:
        assert "unsafe output path" in str(exc)
    else:
        raise AssertionError("unsafe path must be rejected")
