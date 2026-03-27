# tests/test_pipeline_kling.py
import pytest
from unittest.mock import patch, MagicMock


def test_build_kling_prompt():
    from backend.pipeline.steps.generate_scenes import build_kling_prompt
    result = build_kling_prompt("wolf running in forest", "cinematic horror, dark")
    assert "wolf running in forest" in result
    assert "cinematic horror" in result


def test_scene_video_filename():
    from backend.pipeline.steps.generate_scenes import scene_video_filename
    assert scene_video_filename(1) == "scene_01.mp4"
    assert scene_video_filename(12) == "scene_12.mp4"


def test_poll_timeout_raises():
    from backend.pipeline.steps.generate_scenes import poll_kling_job
    mock_get = MagicMock(return_value=MagicMock(
        status_code=200,
        json=lambda: {"data": {"task_status": "processing"}}
    ))
    with patch("httpx.get", mock_get):
        with pytest.raises(TimeoutError, match="timeout"):
            poll_kling_job("fake-task-id", "fake-key", timeout_seconds=0.1, poll_interval=0.05)
