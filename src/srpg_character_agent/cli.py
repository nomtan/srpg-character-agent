"""Command-line interface for SRPG Character Agent."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Sequence

from .chatgpt_export import export_chatgpt_prompts
from .planner import build_manifest
from .prompts import build_prompt_pack
from .quality import inspect_frames
from .rendering import assemble_sprite_sheet, get_provider, render_prompt_pack


def create_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="srpg-character-agent",
        description="Plan, prompt, export, render, inspect, and assemble SRPG animations.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    plan_parser = subparsers.add_parser("plan")
    plan_parser.add_argument("input", type=Path)
    plan_parser.add_argument("--output", "-o", type=Path, required=True)

    prompt_parser = subparsers.add_parser("prompts")
    prompt_parser.add_argument("bible", type=Path)
    prompt_parser.add_argument("manifest", type=Path)
    prompt_parser.add_argument("--output", "-o", type=Path, required=True)

    chatgpt_parser = subparsers.add_parser(
        "chatgpt-prompts",
        help="Export Markdown prompts for manual image generation in ChatGPT",
    )
    chatgpt_parser.add_argument("prompt_pack", type=Path)
    chatgpt_parser.add_argument("--output-dir", type=Path, required=True)

    render_parser = subparsers.add_parser("render")
    render_parser.add_argument("prompt_pack", type=Path)
    render_parser.add_argument("--provider", default="mock", choices=("mock", "openai"))
    render_parser.add_argument("--output-dir", type=Path, required=True)

    inspect_parser = subparsers.add_parser("inspect")
    inspect_parser.add_argument("manifest", type=Path)
    inspect_parser.add_argument("frames_root", type=Path)
    inspect_parser.add_argument("--output", "-o", type=Path, required=True)

    sheet_parser = subparsers.add_parser("sheet")
    sheet_parser.add_argument("manifest", type=Path)
    sheet_parser.add_argument("frames_root", type=Path)
    sheet_parser.add_argument("--output", "-o", type=Path, required=True)
    return parser


def _read_json(path: Path) -> dict:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return value


def _write_json(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def main(argv: Sequence[str] | None = None) -> int:
    args = create_parser().parse_args(argv)
    try:
        if args.command == "plan":
            _write_json(args.output, build_manifest(_read_json(args.input)))
            generated = args.output
        elif args.command == "prompts":
            _write_json(
                args.output,
                build_prompt_pack(_read_json(args.bible), _read_json(args.manifest)),
            )
            generated = args.output
        elif args.command == "chatgpt-prompts":
            export_chatgpt_prompts(_read_json(args.prompt_pack), args.output_dir)
            generated = args.output_dir / "INDEX.md"
        elif args.command == "render":
            render_prompt_pack(
                _read_json(args.prompt_pack), args.output_dir, get_provider(args.provider)
            )
            generated = args.output_dir / "render-report.json"
        elif args.command == "inspect":
            inspect_frames(_read_json(args.manifest), args.frames_root, args.output)
            generated = args.output
        elif args.command == "sheet":
            result = assemble_sprite_sheet(
                _read_json(args.manifest), args.frames_root, args.output
            )
            _write_json(args.output.with_suffix(".json"), result)
            generated = args.output
        else:  # pragma: no cover
            raise ValueError(f"unsupported command: {args.command}")
    except (OSError, RuntimeError, json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
        raise SystemExit(f"error: {exc}") from exc

    print(f"Generated: {generated}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
