# tests/test_pipeline_kling.py
import pytest
from unittest.mock import patch, MagicMock


def test_build_kling_prompt():
    from backend.pipeline.steps.generate_scenes import build_kling_prompt
    result = build_kling_prompt("wolf running in forest", "cinematic horror, dark")
    assert result == "wolf running in forest, cinematic horror, dark"


def test_build_kling_prompt_no_suffix():
    from backend.pipeline.steps.generate_scenes import build_kling_prompt
    assert build_kling_prompt("wolf running in forest", "") == "wolf running in forest"
    assert build_kling_prompt("wolf running in forest", None) == "wolf running in forest"


def test_scene_video_filename():
    from backend.pipeline.steps.generate_scenes import scene_video_filename
    assert scene_video_filename(1) == "scene_01.mp4"
    assert scene_video_filename(12) == "scene_12.mp4"


def test_poll_timeout_raises():
    from backend.pipeline.steps.generate_scenes import poll_kling_job
    from backend.config import Settings
    mock_get = MagicMock(return_value=MagicMock(
        status_code=200,
        json=lambda: {"data": {"task_status": "processing"}}
    ))
    stub_settings = Settings(kling_access_key="test-access", kling_secret_key="test-secret")
    with patch("backend.pipeline.steps.generate_scenes.get_settings", return_value=stub_settings):
        with patch("httpx.get", mock_get):
            with pytest.raises(TimeoutError, match="timeout"):
                poll_kling_job("fake-task-id", timeout_seconds=0.1, poll_interval=0.05)
