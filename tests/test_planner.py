import pytest

from srpg_character_agent.planner import build_manifest


def test_build_manifest_expands_actions_and_directions() -> None:
    manifest = build_manifest(
        {
            "id": "knight",
            "name": "Knight",
            "weapon_type": "sword_shield",
            "directions": ["front_left", "back_right"],
            "actions": ["idle", "attack", "guard"],
            "frame_width": 96,
            "frame_height": 96,
        }
    )

    assert manifest["sprite_sheet"] == {
        "layout": "rows",
        "columns": 8,
        "rows": 6,
        "width": 768,
        "height": 576,
    }
    assert manifest["animations"][0]["name"] == "idle_front_left"
    assert manifest["animations"][-1]["name"] == "guard_back_right"


def test_rejects_action_not_supported_by_weapon() -> None:
    with pytest.raises(ValueError, match="Unsupported actions"):
        build_manifest(
            {
                "id": "archer",
                "name": "Archer",
                "weapon_type": "bow",
                "directions": ["front_left"],
                "actions": ["guard"],
            }
        )


def test_rejects_unknown_direction() -> None:
    with pytest.raises(ValueError, match="Unsupported directions"):
        build_manifest(
            {
                "id": "mage",
                "name": "Mage",
                "weapon_type": "staff",
                "directions": ["front"],
                "actions": ["cast"],
            }
        )
