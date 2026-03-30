import json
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


def test_run_calls_gemini_and_returns_scenes():
    from backend.config import Settings
    fake_scenes = {"scenes": [
        {"scene": 1, "narration": "Narração", "visual_prompt": "prompt visual"},
    ]}
    mock_response = MagicMock()
    mock_response.text = json.dumps(fake_scenes)

    mock_model = MagicMock()
    mock_model.generate_content.return_value = mock_response

    stub_settings = Settings(gemini_api_key="test-key")

    with patch("backend.pipeline.steps.generate_script.genai") as mock_genai, \
         patch("backend.pipeline.steps.generate_script.get_settings", return_value=stub_settings):
        mock_genai.GenerativeModel.return_value = mock_model
        mock_genai.types.GenerationConfig = MagicMock()

        from backend.pipeline.steps import generate_script
        style = {
            "script_prompt_template": "Crie sobre '{topic}' em {scene_count} cenas de {scene_duration_seconds}s.",
            "scene_count": 1,
            "scene_duration_seconds": 8,
        }
        scenes = generate_script.run(style, "Lobisomem", log=lambda m: None)

    assert len(scenes) == 1
    assert scenes[0]["narration"] == "Narração"
    mock_model.generate_content.assert_called_once()
