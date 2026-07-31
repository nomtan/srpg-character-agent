"""Command-line interface for SRPG Character Agent."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Sequence

from .planner import build_manifest


def create_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="srpg-character-agent",
        description="Generate an SRPG pixel-art animation manifest.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    plan_parser = subparsers.add_parser(
        "plan", help="Create an animation and sprite-sheet manifest"
    )
    plan_parser.add_argument("input", type=Path, help="Character JSON file")
    plan_parser.add_argument(
        "--output", "-o", type=Path, required=True, help="Output manifest JSON"
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = create_parser().parse_args(argv)

    try:
        source = json.loads(args.input.read_text(encoding="utf-8"))
        manifest = build_manifest(source)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        raise SystemExit(f"error: {exc}") from exc

    print(f"Generated manifest: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
