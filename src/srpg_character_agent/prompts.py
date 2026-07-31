"""Prompt-pack generation for pixel-art animation frames."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class CharacterBible:
    character_id: str
    name: str
    visual_style: str
    body_proportions: str
    silhouette: str
    hair: str
    face: str
    outfit: str
    armor: str
    weapon: str
    shield: str
    cape: str
    palette: tuple[str, ...]
    forbidden_changes: tuple[str, ...]
    references: tuple[str, ...]

    @classmethod
    def from_dict(cls, source: dict[str, Any]) -> "CharacterBible":
        required = (
            "character_id",
            "name",
            "visual_style",
            "body_proportions",
            "silhouette",
            "hair",
            "face",
            "outfit",
            "armor",
            "weapon",
            "shield",
            "cape",
        )
        missing = [key for key in required if not source.get(key)]
        if missing:
            raise ValueError(f"character bible is missing: {', '.join(missing)}")
        return cls(
            character_id=str(source["character_id"]),
            name=str(source["name"]),
            visual_style=str(source["visual_style"]),
            body_proportions=str(source["body_proportions"]),
            silhouette=str(source["silhouette"]),
            hair=str(source["hair"]),
            face=str(source["face"]),
            outfit=str(source["outfit"]),
            armor=str(source["armor"]),
            weapon=str(source["weapon"]),
            shield=str(source["shield"]),
            cape=str(source["cape"]),
            palette=tuple(map(str, source.get("palette", []))),
            forbidden_changes=tuple(map(str, source.get("forbidden_changes", []))),
            references=tuple(map(str, source.get("references", []))),
        )


_ACTION_GUIDANCE = {
    "idle": "subtle breathing and cloth motion; feet remain planted; seamless loop",
    "walk": "clear alternating steps; stable head height; readable weight transfer",
    "run": "forward lean, stronger arm and cape motion, consistent foot contact",
    "attack": "anticipation, strike, impact pose, recovery; preserve weapon length",
    "guard": "shield or weapon intercepts the threat; compact defensive silhouette",
    "cast": "readable preparation, magical release, and recovery without changing costume",
    "hit": "brief recoil from impact; no permanent deformation or equipment loss",
    "defeat": "controlled collapse ending in a readable final pose",
}


def build_prompt_pack(
    bible_source: dict[str, Any], manifest: dict[str, Any]
) -> dict[str, Any]:
    """Build provider-neutral prompts for every animation row and frame."""
    bible = CharacterBible.from_dict(bible_source)
    rows = manifest.get("animations")
    if not isinstance(rows, list) or not rows:
        raise ValueError("manifest.animations must be a non-empty list")

    shared = _shared_prompt(bible, manifest)
    negative = _negative_prompt(bible)
    jobs: list[dict[str, Any]] = []

    for row in rows:
        action = str(row["action"])
        direction = str(row["direction"])
        frames = int(row["frames"])
        for frame_index in range(frames):
            jobs.append(
                {
                    "id": f"{bible.character_id}_{action}_{direction}_{frame_index:02d}",
                    "action": action,
                    "direction": direction,
                    "frame_index": frame_index,
                    "frame_count": frames,
                    "seed_group": f"{bible.character_id}:{action}:{direction}",
                    "prompt": _frame_prompt(
                        shared, action, direction, frame_index, frames
                    ),
                    "negative_prompt": negative,
                    "output": {
                        "width": int(manifest["frame"]["width"]),
                        "height": int(manifest["frame"]["height"]),
                        "transparent_background": True,
                        "filename": f"frames/{action}/{direction}/{frame_index:02d}.png",
                    },
                }
            )

    return {
        "schema_version": "1.0",
        "character_id": bible.character_id,
        "references": list(bible.references),
        "consistency": {
            "shared_seed_per_animation": True,
            "pixel_perfect": True,
            "nearest_neighbor_only": True,
            "lock_canvas_and_ground_contact": True,
        },
        "jobs": jobs,
    }


def _shared_prompt(bible: CharacterBible, manifest: dict[str, Any]) -> str:
    palette = ", ".join(bible.palette) if bible.palette else "restricted coherent palette"
    return (
        f"Create one production-ready SRPG pixel-art animation frame of {bible.name}. "
        f"Style: {bible.visual_style}. Proportions: {bible.body_proportions}. "
        f"Silhouette: {bible.silhouette}. Hair: {bible.hair}. Face: {bible.face}. "
        f"Outfit: {bible.outfit}. Armor: {bible.armor}. Weapon: {bible.weapon}. "
        f"Shield: {bible.shield}. Cape: {bible.cape}. Palette: {palette}. "
        f"Canvas {manifest['frame']['width']}x{manifest['frame']['height']} pixels, "
        "transparent background, crisp hand-authored pixel clusters, no antialiasing, "
        "fixed character scale, fixed ground line, centered anchor point, game-ready sprite."
    )


def _frame_prompt(
    shared: str, action: str, direction: str, frame_index: int, frame_count: int
) -> str:
    progress = 0.0 if frame_count <= 1 else frame_index / (frame_count - 1)
    guidance = _ACTION_GUIDANCE.get(action, "clear readable motion with stable anatomy")
    return (
        f"{shared} Direction: {direction}. Animation: {action}; {guidance}. "
        f"Frame {frame_index + 1} of {frame_count}, normalized motion progress {progress:.3f}. "
        "Match adjacent frames exactly in identity, equipment, palette, pixel density, "
        "camera angle, lighting, outline thickness, and foot anchor."
    )


def _negative_prompt(bible: CharacterBible) -> str:
    forbidden = ", ".join(bible.forbidden_changes)
    base = (
        "no background, no floor tile, no text, no UI, no shadow outside sprite, "
        "no blur, no antialiasing, no gradients, no semi-transparent edge pixels, "
        "no camera change, no zoom, no anatomy drift, no extra limbs, no missing gear, "
        "no weapon swapping, no palette drift, no inconsistent proportions"
    )
    return f"{base}, {forbidden}" if forbidden else base
