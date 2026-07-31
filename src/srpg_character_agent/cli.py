"""Command-line interface for SRPG Character Agent."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Sequence

from .planner import build_manifest
from .prompts import build_prompt_pack
from .rendering import assemble_sprite_sheet, get_provider, render_prompt_pack


def create_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="srpg-character-agent",
        description="Plan, prompt, render, and assemble SRPG pixel-art animations.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    plan_parser = subparsers.add_parser(
        "plan", help="Create an animation and sprite-sheet manifest"
    )
    plan_parser.add_argument("input", type=Path, help="Character JSON file")
    plan_parser.add_argument(
        "--output", "-o", type=Path, required=True, help="Output manifest JSON"
    )

    prompt_parser = subparsers.add_parser(
        "prompts", help="Create provider-neutral generation prompts for every frame"
    )
    prompt_parser.add_argument("bible", type=Path, help="Character bible JSON file")
    prompt_parser.add_argument("manifest", type=Path, help="Animation manifest JSON file")
    prompt_parser.add_argument(
        "--output", "-o", type=Path, required=True, help="Output prompt-pack JSON"
    )

    render_parser = subparsers.add_parser(
        "render", help="Render every frame in a prompt pack"
    )
    render_parser.add_argument("prompt_pack", type=Path, help="Prompt-pack JSON file")
    render_parser.add_argument(
        "--provider", default="mock", help="Frame provider name (default: mock)"
    )
    render_parser.add_argument(
        "--output-dir", type=Path, required=True, help="Directory for rendered frames"
    )

    sheet_parser = subparsers.add_parser(
        "sheet", help="Assemble rendered frames into a sprite sheet"
    )
    sheet_parser.add_argument("manifest", type=Path, help="Animation manifest JSON file")
    sheet_parser.add_argument("frames_root", type=Path, help="Rendered output directory")
    sheet_parser.add_argument(
        "--output", "-o", type=Path, required=True, help="Output PNG sprite sheet"
    )
    return parser


def _read_json(path: Path) -> dict:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return value


def _write_json(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(value, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def main(argv: Sequence[str] | None = None) -> int:
    args = create_parser().parse_args(argv)

    try:
        if args.command == "plan":
            result = build_manifest(_read_json(args.input))
            _write_json(args.output, result)
            generated = args.output
        elif args.command == "prompts":
            result = build_prompt_pack(
                _read_json(args.bible), _read_json(args.manifest)
            )
            _write_json(args.output, result)
            generated = args.output
        elif args.command == "render":
            result = render_prompt_pack(
                _read_json(args.prompt_pack), args.output_dir, get_provider(args.provider)
            )
            generated = args.output_dir / "render-report.json"
        elif args.command == "sheet":
            result = assemble_sprite_sheet(
                _read_json(args.manifest), args.frames_root, args.output
            )
            _write_json(args.output.with_suffix(".json"), result)
            generated = args.output
        else:  # pragma: no cover
            raise ValueError(f"unsupported command: {args.command}")
    except (
        OSError,
        json.JSONDecodeError,
        KeyError,
        TypeError,
        ValueError,
    ) as exc:
        raise SystemExit(f"error: {exc}") from exc

    print(f"Generated: {generated}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
