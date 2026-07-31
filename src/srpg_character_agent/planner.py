"""Animation planning and sprite-sheet manifest generation."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

SUPPORTED_DIRECTIONS = {
    "front_left",
    "front_right",
    "back_left",
    "back_right",
}

BASE_ACTIONS: dict[str, dict[str, Any]] = {
    "idle": {"frames": 6, "fps": 6, "loop": True},
    "walk": {"frames": 8, "fps": 10, "loop": True},
    "run": {"frames": 8, "fps": 12, "loop": True},
    "hit": {"frames": 4, "fps": 10, "loop": False},
    "defeat": {"frames": 8, "fps": 8, "loop": False},
    "victory": {"frames": 8, "fps": 8, "loop": False},
}

WEAPON_ACTIONS: dict[str, dict[str, dict[str, Any]]] = {
    "unarmed": {
        "attack": {"frames": 8, "fps": 12, "loop": False},
    },
    "sword": {
        "attack": {"frames": 8, "fps": 12, "loop": False},
    },
    "sword_shield": {
        "attack": {"frames": 8, "fps": 12, "loop": False},
        "guard": {"frames": 6, "fps": 8, "loop": False},
    },
    "spear": {
        "attack": {"frames": 10, "fps": 12, "loop": False},
    },
    "axe": {
        "attack": {"frames": 10, "fps": 10, "loop": False},
    },
    "bow": {
        "attack": {"frames": 10, "fps": 12, "loop": False},
    },
    "dual_blades": {
        "attack": {"frames": 12, "fps": 14, "loop": False},
    },
    "staff": {
        "attack": {"frames": 8, "fps": 10, "loop": False},
        "cast": {"frames": 10, "fps": 10, "loop": False},
    },
}


@dataclass(frozen=True)
class CharacterSpec:
    id: str
    name: str
    weapon_type: str
    directions: tuple[str, ...]
    actions: tuple[str, ...]
    frame_width: int = 96
    frame_height: int = 96

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "CharacterSpec":
        required = ("id", "name", "weapon_type", "directions", "actions")
        missing = [key for key in required if key not in data]
        if missing:
            raise ValueError(f"Missing required fields: {', '.join(missing)}")

        directions = tuple(data["directions"])
        invalid_directions = sorted(set(directions) - SUPPORTED_DIRECTIONS)
        if invalid_directions:
            raise ValueError(
                "Unsupported directions: " + ", ".join(invalid_directions)
            )

        weapon_type = str(data["weapon_type"])
        if weapon_type not in WEAPON_ACTIONS:
            raise ValueError(f"Unsupported weapon_type: {weapon_type}")

        actions = tuple(data["actions"])
        available_actions = set(BASE_ACTIONS) | set(WEAPON_ACTIONS[weapon_type])
        invalid_actions = sorted(set(actions) - available_actions)
        if invalid_actions:
            raise ValueError(
                f"Unsupported actions for {weapon_type}: "
                + ", ".join(invalid_actions)
            )

        frame_width = int(data.get("frame_width", 96))
        frame_height = int(data.get("frame_height", 96))
        if frame_width <= 0 or frame_height <= 0:
            raise ValueError("frame_width and frame_height must be positive")

        return cls(
            id=str(data["id"]),
            name=str(data["name"]),
            weapon_type=weapon_type,
            directions=directions,
            actions=actions,
            frame_width=frame_width,
            frame_height=frame_height,
        )


def _action_definition(spec: CharacterSpec, action: str) -> dict[str, Any]:
    if action in WEAPON_ACTIONS[spec.weapon_type]:
        return WEAPON_ACTIONS[spec.weapon_type][action]
    return BASE_ACTIONS[action]


def build_manifest(data: dict[str, Any]) -> dict[str, Any]:
    """Build a deterministic row-based sprite-sheet manifest."""
    spec = CharacterSpec.from_dict(data)
    animations: list[dict[str, Any]] = []
    row = 0

    for action in spec.actions:
        definition = _action_definition(spec, action)
        for direction in spec.directions:
            frames = int(definition["frames"])
            animations.append(
                {
                    "name": f"{action}_{direction}",
                    "action": action,
                    "direction": direction,
                    "frames": frames,
                    "fps": int(definition["fps"]),
                    "loop": bool(definition["loop"]),
                    "sheet": {
                        "row": row,
                        "x": 0,
                        "y": row * spec.frame_height,
                        "width": frames * spec.frame_width,
                        "height": spec.frame_height,
                    },
                }
            )
            row += 1

    max_frames = max((entry["frames"] for entry in animations), default=0)
    return {
        "schema_version": "0.1.0",
        "character": {
            "id": spec.id,
            "name": spec.name,
            "weapon_type": spec.weapon_type,
        },
        "frame": {
            "width": spec.frame_width,
            "height": spec.frame_height,
        },
        "sprite_sheet": {
            "layout": "rows",
            "columns": max_frames,
            "rows": len(animations),
            "width": max_frames * spec.frame_width,
            "height": len(animations) * spec.frame_height,
        },
        "animations": animations,
    }
