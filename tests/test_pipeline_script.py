import pytest
from unittest.mock import MagicMock, patch


def test_parse_script_output_valid():
    from backend.pipeline.steps.generate_script import parse_script_output
    raw = {
        "scenes": [
            {"scene": 1, "narration": "Era uma noite escura...", "visual_prompt": "dark forest night"},
            {"scene": 2, "narration": "O som veio de longe.", "visual_prompt": "shadowy figure"},
        ]
    }
    result = parse_script_output(raw)
    assert len(result) == 2
    assert result[0]["narration"] == "Era uma noite escura..."
    assert result[0]["visual_prompt"] == "dark forest night"


def test_parse_script_output_missing_scenes_raises():
    from backend.pipeline.steps.generate_script import parse_script_output
    with pytest.raises(ValueError, match="scenes"):
        parse_script_output({"title": "algo"})


def test_build_prompt_injects_topic():
    from backend.pipeline.steps.generate_script import build_prompt
    template = "Crie sobre '{topic}' em {scene_count} cenas."
    result = build_prompt(template, topic="lobisomem", scene_count=5, scene_duration_seconds=10)
    assert "lobisomem" in result
    assert "5" in result
