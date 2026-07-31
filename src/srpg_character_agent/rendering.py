"""Frame rendering providers and sprite-sheet assembly."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Protocol

from PIL import Image, ImageDraw


class FrameProvider(Protocol):
    name: str

    def render(self, job: dict[str, Any], output_path: Path) -> None:
        """Render one frame and save it as a PNG."""


@dataclass(frozen=True)
class MockFrameProvider:
    name: str = "mock"

    def render(self, job: dict[str, Any], output_path: Path) -> None:
        output = job["output"]
        width = int(output["width"])
        height = int(output["height"])
        if width <= 0 or height <= 0:
            raise ValueError("frame dimensions must be positive")

        digest = hashlib.sha256(str(job["id"]).encode("utf-8")).digest()
        body = (digest[0], digest[1], digest[2], 255)
        accent = (digest[3], digest[4], digest[5], 255)
        image = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)
        cx = width // 2
        ground = height - max(4, height // 10)
        scale = max(2, min(width, height) // 16)
        frame_index = int(job.get("frame_index", 0))
        frame_count = max(1, int(job.get("frame_count", 1)))
        phase = frame_index / frame_count
        bob = int(round(scale * 0.6 * (1 if phase < 0.5 else -1)))

        draw.rectangle(
            [cx - 2 * scale, ground - 7 * scale + bob, cx + 2 * scale, ground - 2 * scale + bob],
            fill=body,
        )
        draw.rectangle(
            [cx - scale, ground - 10 * scale + bob, cx + scale, ground - 8 * scale + bob],
            fill=accent,
        )
        draw.line(
            [cx + 2 * scale, ground - 6 * scale + bob, cx + 5 * scale, ground - 9 * scale + bob],
            fill=accent,
            width=max(1, scale // 2),
        )
        draw.line(
            [cx - scale, ground - 2 * scale + bob, cx - 2 * scale, ground],
            fill=body,
            width=max(1, scale),
        )
        draw.line(
            [cx + scale, ground - 2 * scale + bob, cx + 2 * scale, ground],
            fill=body,
            width=max(1, scale),
        )
        output_path.parent.mkdir(parents=True, exist_ok=True)
        image.save(output_path, format="PNG")


def get_provider(name: str) -> FrameProvider:
    normalized = name.strip().lower()
    if normalized == "mock":
        return MockFrameProvider()
    if normalized == "openai":
        from .providers import OpenAIFrameProvider

        return OpenAIFrameProvider()
    raise ValueError(f"unknown provider: {name}")


def render_prompt_pack(
    prompt_pack: dict[str, Any], output_dir: Path, provider: FrameProvider
) -> dict[str, Any]:
    jobs = prompt_pack.get("jobs")
    if not isinstance(jobs, list) or not jobs:
        raise ValueError("prompt pack jobs must be a non-empty list")

    rendered: list[dict[str, Any]] = []
    for job in jobs:
        relative = Path(str(job["output"]["filename"]))
        if relative.is_absolute() or ".." in relative.parts:
            raise ValueError(f"unsafe output path: {relative}")
        destination = output_dir / relative
        provider.render(job, destination)
        rendered.append({"id": job["id"], "path": relative.as_posix()})

    report = {
        "schema_version": "1.0",
        "provider": provider.name,
        "character_id": prompt_pack.get("character_id"),
        "frame_count": len(rendered),
        "frames": rendered,
    }
    report_path = output_dir / "render-report.json"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return report


def assemble_sprite_sheet(
    manifest: dict[str, Any], frames_root: Path, output_path: Path
) -> dict[str, Any]:
    frame = manifest.get("frame")
    sheet = manifest.get("sprite_sheet") or manifest.get("sheet")
    animations = manifest.get("animations")
    if not isinstance(frame, dict) or not isinstance(sheet, dict):
        raise ValueError("manifest must contain frame and sprite_sheet objects")
    if not isinstance(animations, list) or not animations:
        raise ValueError("manifest.animations must be a non-empty list")

    frame_width = int(frame["width"])
    frame_height = int(frame["height"])
    sheet_width = int(sheet["width"])
    sheet_height = int(sheet["height"])
    canvas = Image.new("RGBA", (sheet_width, sheet_height), (0, 0, 0, 0))

    for row_index, animation in enumerate(animations):
        action = str(animation["action"])
        direction = str(animation["direction"])
        for frame_index in range(int(animation["frames"])):
            source = frames_root / "frames" / action / direction / f"{frame_index:02d}.png"
            if not source.exists():
                raise FileNotFoundError(f"missing rendered frame: {source}")
            with Image.open(source) as image:
                rgba = image.convert("RGBA")
                if rgba.size != (frame_width, frame_height):
                    raise ValueError(
                        f"unexpected frame size for {source}: {rgba.size}; expected {(frame_width, frame_height)}"
                    )
                canvas.alpha_composite(
                    rgba, (frame_index * frame_width, row_index * frame_height)
                )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(output_path, format="PNG")
    return {
        "output": output_path.as_posix(),
        "width": sheet_width,
        "height": sheet_height,
        "rows": len(animations),
    }
