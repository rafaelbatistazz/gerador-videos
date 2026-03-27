# tests/test_pipeline_ffmpeg.py
import pytest
from pathlib import Path
from unittest.mock import patch, MagicMock


def test_build_concat_list(tmp_path):
    from backend.pipeline.steps.assemble_video import build_concat_list
    videos = [str(tmp_path / "scene_01.mp4"), str(tmp_path / "scene_02.mp4")]
    concat_path = tmp_path / "concat.txt"
    build_concat_list(videos, concat_path)
    lines = concat_path.read_text().splitlines()
    assert lines[0] == f"file '{tmp_path / 'scene_01.mp4'}'"
    assert lines[1] == f"file '{tmp_path / 'scene_02.mp4'}'"


def test_build_ffmpeg_concat_cmd():
    from backend.pipeline.steps.assemble_video import build_ffmpeg_concat_cmd
    cmd = build_ffmpeg_concat_cmd("/tmp/concat.txt", "/tmp/output.mp4", filters=[])
    assert "ffmpeg" in cmd[0]
    assert "/tmp/concat.txt" in cmd
    assert "/tmp/output.mp4" in cmd
    assert "-vf" not in cmd


def test_build_ffmpeg_concat_cmd_with_filters():
    from backend.pipeline.steps.assemble_video import build_ffmpeg_concat_cmd
    cmd = build_ffmpeg_concat_cmd("/tmp/concat.txt", "/tmp/output.mp4",
                                  filters=["eq=contrast=1.1", "scale=1920:1080"])
    vf_idx = cmd.index("-vf")
    assert cmd[vf_idx + 1] == "eq=contrast=1.1,scale=1920:1080"


def test_run_no_videos_raises(tmp_path):
    from backend.pipeline.steps.assemble_video import run
    scenes = [{"narration": "texto", "audio_path": None}]
    with pytest.raises(RuntimeError, match="Nenhuma cena"):
        run(scenes, {}, tmp_path, lambda msg: None)


def test_run_no_audio_moves_file(tmp_path):
    from backend.pipeline.steps.assemble_video import run
    scenes = [{"video_path": str(tmp_path / "scene_01.mp4"), "audio_path": None}]
    mock_result = MagicMock(returncode=0)
    with patch("subprocess.run", return_value=mock_result), \
         patch("shutil.move") as mock_move:
        final = run(scenes, {"ffmpeg_filters": []}, tmp_path, lambda msg: None)
    assert final == str(tmp_path / "final.mp4")
    mock_move.assert_called_once()
