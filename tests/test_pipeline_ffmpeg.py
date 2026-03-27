# tests/test_pipeline_ffmpeg.py
import pytest
from pathlib import Path


def test_build_concat_list(tmp_path):
    from backend.pipeline.steps.assemble_video import build_concat_list
    videos = [str(tmp_path / "scene_01.mp4"), str(tmp_path / "scene_02.mp4")]
    concat_path = tmp_path / "concat.txt"
    build_concat_list(videos, concat_path)
    content = concat_path.read_text()
    assert "scene_01.mp4" in content
    assert "scene_02.mp4" in content
    assert content.startswith("file")


def test_build_ffmpeg_concat_cmd():
    from backend.pipeline.steps.assemble_video import build_ffmpeg_concat_cmd
    cmd = build_ffmpeg_concat_cmd("/tmp/concat.txt", "/tmp/output.mp4", filters=[])
    assert "ffmpeg" in cmd[0]
    assert "/tmp/concat.txt" in cmd
    assert "/tmp/output.mp4" in cmd


def test_build_ffmpeg_concat_cmd_with_filters():
    from backend.pipeline.steps.assemble_video import build_ffmpeg_concat_cmd
    cmd = build_ffmpeg_concat_cmd("/tmp/concat.txt", "/tmp/output.mp4", filters=["eq=contrast=1.1"])
    assert "-vf" in cmd
    assert "eq=contrast=1.1" in cmd
