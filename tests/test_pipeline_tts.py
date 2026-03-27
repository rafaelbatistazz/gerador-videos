import pytest
from unittest.mock import patch, MagicMock
from pathlib import Path


def test_skip_tts_when_no_narration():
    from backend.pipeline.steps.generate_tts import should_skip_scene
    assert should_skip_scene("") == True
    assert should_skip_scene("   ") == True
    assert should_skip_scene("Texto real") == False


def test_audio_filename():
    from backend.pipeline.steps.generate_tts import audio_filename
    assert audio_filename(1) == "audio_scene_01.mp3"
    assert audio_filename(10) == "audio_scene_10.mp3"


def test_run_saves_audio_and_sets_path(tmp_path):
    from backend.pipeline.steps.generate_tts import run
    scenes = [{"narration": "Olá mundo", "visual_prompt": "sunset"}]
    style = {"tts_voice_id": "voice123", "tts_model": "eleven_multilingual_v2"}
    logs = []

    mock_resp = MagicMock()
    mock_resp.content = b"fake_audio_bytes"
    mock_resp.raise_for_status = MagicMock()

    with patch("backend.pipeline.steps.generate_tts.httpx.post", return_value=mock_resp):
        result = run(scenes, style, tmp_path, logs.append)

    assert result[0]["audio_path"] == str(tmp_path / "audio_scene_01.mp3")
    assert (tmp_path / "audio_scene_01.mp3").read_bytes() == b"fake_audio_bytes"


def test_run_no_voice_id_sets_audio_path_none():
    from backend.pipeline.steps.generate_tts import run
    from pathlib import Path
    scenes = [{"narration": "Texto", "visual_prompt": "cena"}]
    style = {"tts_voice_id": None}
    logs = []

    result = run(scenes, style, Path("/tmp"), logs.append)

    assert result[0]["audio_path"] is None


def test_run_skips_empty_narration(tmp_path):
    from backend.pipeline.steps.generate_tts import run
    scenes = [
        {"narration": "", "visual_prompt": "cena 1"},
        {"narration": "Texto real", "visual_prompt": "cena 2"},
    ]
    style = {"tts_voice_id": "voice123", "tts_model": "eleven_multilingual_v2"}
    logs = []

    mock_resp = MagicMock()
    mock_resp.content = b"audio"
    mock_resp.raise_for_status = MagicMock()

    with patch("backend.pipeline.steps.generate_tts.httpx.post", return_value=mock_resp) as mock_post:
        result = run(scenes, style, tmp_path, logs.append)

    assert result[0]["audio_path"] is None
    assert result[1]["audio_path"] == str(tmp_path / "audio_scene_02.mp3")
    mock_post.assert_called_once()  # só 1 chamada — cena vazia pulada
