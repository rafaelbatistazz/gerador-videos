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
