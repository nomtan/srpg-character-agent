from srpg_character_agent.prompts import build_prompt_pack


def test_build_prompt_pack_creates_one_job_per_frame() -> None:
    bible = {
        "character_id": "hero",
        "name": "Hero",
        "visual_style": "pixel art",
        "body_proportions": "2.5 heads tall",
        "silhouette": "knight",
        "hair": "black hair",
        "face": "determined",
        "outfit": "navy cloth",
        "armor": "white armor",
        "weapon": "sword",
        "shield": "kite shield",
        "cape": "short cape",
    }
    manifest = {
        "frame": {"width": 96, "height": 96},
        "animations": [
            {"action": "idle", "direction": "front_left", "frames": 3}
        ],
    }

    pack = build_prompt_pack(bible, manifest)

    assert len(pack["jobs"]) == 3
    assert pack["jobs"][0]["id"] == "hero_idle_front_left_00"
    assert pack["jobs"][2]["output"]["filename"].endswith("02.png")
    assert "Frame 3 of 3" in pack["jobs"][2]["prompt"]


def test_build_prompt_pack_requires_animation_rows() -> None:
    bible = {
        "character_id": "hero",
        "name": "Hero",
        "visual_style": "pixel art",
        "body_proportions": "2.5 heads tall",
        "silhouette": "knight",
        "hair": "black hair",
        "face": "determined",
        "outfit": "navy cloth",
        "armor": "white armor",
        "weapon": "sword",
        "shield": "kite shield",
        "cape": "short cape",
    }

    try:
        build_prompt_pack(bible, {"frame": {"width": 96, "height": 96}})
    except ValueError as exc:
        assert "manifest.animations" in str(exc)
    else:
        raise AssertionError("ValueError was not raised")
