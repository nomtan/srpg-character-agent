"""Command-line interface for SRPG Character Agent."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Sequence

from .planner import build_manifest
from .prompts import build_prompt_pack


def create_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="srpg-character-agent",
        description="Plan and prepare SRPG pixel-art character animations.",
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
        elif args.command == "prompts":
            result = build_prompt_pack(
                _read_json(args.bible), _read_json(args.manifest)
            )
        else:  # pragma: no cover
            raise ValueError(f"unsupported command: {args.command}")
        _write_json(args.output, result)
    except (OSError, json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
        raise SystemExit(f"error: {exc}") from exc

    print(f"Generated: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
