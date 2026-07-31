"""External image-generation providers."""

from __future__ import annotations

import base64
import io
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from PIL import Image


@dataclass(frozen=True)
class OpenAIFrameProvider:
    """Generate frames through the OpenAI Images API.

    The provider intentionally generates at a supported larger size and then
    downsamples with nearest-neighbor resampling to the requested sprite size.
    """

    model: str = "gpt-image-1.5"
    quality: str = "medium"
    api_key: str | None = None
    name: str = "openai"

    def render(self, job: dict[str, Any], output_path: Path) -> None:
        try:
            from openai import OpenAI
        except ImportError as exc:  # pragma: no cover - depends on optional extra
            raise RuntimeError(
                "OpenAI provider requires: pip install -e '.[openai]'"
            ) from exc

        key = self.api_key or os.environ.get("OPENAI_API_KEY")
        if not key:
            raise RuntimeError("OPENAI_API_KEY is required for provider=openai")

        output = job["output"]
        width = int(output["width"])
        height = int(output["height"])
        prompt = str(job["prompt"])
        negative = str(job.get("negative_prompt", "")).strip()
        if negative:
            prompt = f"{prompt}\nAvoid: {negative}."

        client = OpenAI(api_key=key)
        response = client.images.generate(
            model=self.model,
            prompt=prompt,
            size="1024x1024",
            quality=self.quality,
            background="transparent",
            output_format="png",
            n=1,
        )
        if not response.data or not response.data[0].b64_json:
            raise RuntimeError("OpenAI image response did not contain b64_json data")

        raw = base64.b64decode(response.data[0].b64_json)
        with Image.open(io.BytesIO(raw)) as generated:
            rgba = generated.convert("RGBA")
            sprite = rgba.resize((width, height), Image.Resampling.NEAREST)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            sprite.save(output_path, format="PNG")
