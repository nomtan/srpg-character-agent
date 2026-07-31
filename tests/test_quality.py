from pathlib import Path

from PIL import Image

from srpg_character_agent.quality import inspect_frames


def test_inspect_frames_reports_clean_mock_like_frame(tmp_path: Path) -> None:
    frame_path = tmp_path / "frames/idle/front_left/00.png"
    frame_path.parent.mkdir(parents=True)
    image = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for y in range(8, 15):
        for x in range(6, 10):
            image.putpixel((x, y), (255, 255, 255, 255))
    image.save(frame_path)

    manifest = {
        "frame": {"width": 16, "height": 16},
        "animations": [
            {"action": "idle", "direction": "front_left", "frames": 1}
        ],
    }
    report = inspect_frames(manifest, tmp_path, tmp_path / "quality.json")

    assert report["passed"] is True
    assert report["checked_frames"] == 1
    assert report["frames"][0]["metrics"]["ground_y"] == 14


def test_inspect_frames_detects_missing_file(tmp_path: Path) -> None:
    manifest = {
        "frame": {"width": 16, "height": 16},
        "animations": [
            {"action": "idle", "direction": "front_left", "frames": 1}
        ],
    }
    report = inspect_frames(manifest, tmp_path, tmp_path / "quality.json")
    assert report["passed"] is False
    assert report["frames"][0]["issues"] == ["missing_file"]
