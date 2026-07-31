"""Static quality checks for rendered pixel-art animation frames."""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any

from PIL import Image, ImageChops


def inspect_frames(
    manifest: dict[str, Any], frames_root: Path, output_path: Path
) -> dict[str, Any]:
    frame = manifest.get("frame")
    animations = manifest.get("animations")
    if not isinstance(frame, dict) or not isinstance(animations, list):
        raise ValueError("manifest must contain frame and animations")

    expected_size = (int(frame["width"]), int(frame["height"]))
    results: list[dict[str, Any]] = []
    failures = 0

    for animation in animations:
        action = str(animation["action"])
        direction = str(animation["direction"])
        previous: Image.Image | None = None
        for index in range(int(animation["frames"])):
            relative = Path("frames") / action / direction / f"{index:02d}.png"
            path = frames_root / relative
            issues: list[str] = []
            metrics: dict[str, Any] = {}

            if not path.exists():
                issues.append("missing_file")
            else:
                with Image.open(path) as source:
                    image = source.convert("RGBA")
                    metrics["size"] = list(image.size)
                    if image.size != expected_size:
                        issues.append("wrong_size")

                    alpha = image.getchannel("A")
                    bbox = alpha.getbbox()
                    metrics["bbox"] = list(bbox) if bbox else None
                    if bbox is None:
                        issues.append("empty_frame")
                    else:
                        metrics["ground_y"] = bbox[3] - 1
                        metrics["opaque_ratio"] = round(
                            sum(1 for value in alpha.getdata() if value > 0)
                            / (image.width * image.height),
                            4,
                        )

                    colors = Counter(image.getdata())
                    metrics["unique_colors"] = len(colors)
                    semi_transparent = sum(
                        count for color, count in colors.items() if 0 < color[3] < 255
                    )
                    metrics["semi_transparent_pixels"] = semi_transparent
                    if semi_transparent:
                        issues.append("semi_transparent_edges")

                    if previous is not None and previous.size == image.size:
                        diff = ImageChops.difference(previous, image)
                        changed = sum(1 for pixel in diff.getdata() if pixel != (0, 0, 0, 0))
                        metrics["changed_ratio_from_previous"] = round(
                            changed / (image.width * image.height), 4
                        )
                    previous = image.copy()

            if issues:
                failures += 1
            results.append(
                {
                    "path": relative.as_posix(),
                    "action": action,
                    "direction": direction,
                    "frame_index": index,
                    "passed": not issues,
                    "issues": issues,
                    "metrics": metrics,
                }
            )

    report = {
        "schema_version": "1.0",
        "passed": failures == 0,
        "checked_frames": len(results),
        "failed_frames": failures,
        "frames": results,
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return report
