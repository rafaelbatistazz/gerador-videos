# backend/pipeline/steps/assemble_video.py
import subprocess
import shutil
from pathlib import Path
from typing import Callable


def build_concat_list(video_paths: list[str], concat_file: Path) -> None:
    lines = []
    for p in video_paths:
        lines.append(f"file '{p}'")
    concat_file.write_text("\n".join(lines))


def build_ffmpeg_concat_cmd(concat_file: str, output_path: str, filters: list[str]) -> list[str]:
    cmd = [
        "ffmpeg", "-y",
        "-f", "concat", "-safe", "0",
        "-i", concat_file,
    ]
    if filters:
        cmd += ["-vf", ",".join(filters)]
    cmd += ["-c:v", "libx264", "-preset", "fast", "-crf", "23", output_path]
    return cmd


def merge_audio_video(video_path: str, audio_path: str, output_path: str) -> list[str]:
    return [
        "ffmpeg", "-y",
        "-i", video_path,
        "-i", audio_path,
        "-map", "0:v", "-map", "1:a",
        "-c:v", "copy", "-c:a", "aac", "-shortest",
        output_path,
    ]


def run(scenes: list[dict], style: dict, job_dir: Path, log: Callable[[str], None]) -> str:
    video_paths = [s["video_path"] for s in scenes if s.get("video_path")]
    if not video_paths:
        raise RuntimeError("Nenhuma cena de vídeo disponível para montar")

    log(f"Montando {len(video_paths)} cenas com FFMPEG...")

    # Step 1: concatenar vídeos
    concat_file = job_dir / "concat.txt"
    build_concat_list(video_paths, concat_file)
    raw_video = str(job_dir / "raw_concat.mp4")
    cmd = build_ffmpeg_concat_cmd(str(concat_file), raw_video, style.get("ffmpeg_filters", []))
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    if result.returncode != 0:
        raise RuntimeError(f"FFMPEG concat falhou:\n{result.stderr[-500:]}")
    log("Concatenação concluída")

    # Step 2: merge com áudio (se houver)
    audio_paths = [s.get("audio_path") for s in scenes if s.get("audio_path")]
    if audio_paths:
        log("Mergeando áudio com vídeo...")
        audio_list = job_dir / "audio_list.txt"
        audio_list.write_text("\n".join(f"file '{p}'" for p in audio_paths))
        merged_audio = str(job_dir / "merged_audio.mp3")
        audio_concat_result = subprocess.run([
            "ffmpeg", "-y", "-f", "concat", "-safe", "0",
            "-i", str(audio_list), "-c", "copy", merged_audio
        ], capture_output=True, text=True, timeout=300)
        if audio_concat_result.returncode != 0:
            raise RuntimeError(f"FFMPEG concat áudio falhou:\n{audio_concat_result.stderr[-500:]}")

        final_path = str(job_dir / "final.mp4")
        cmd = merge_audio_video(raw_video, merged_audio, final_path)
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
        if result.returncode != 0:
            raise RuntimeError(f"FFMPEG merge áudio falhou:\n{result.stderr[-500:]}")
        log("Merge de áudio concluído")
    else:
        final_path = str(job_dir / "final.mp4")
        shutil.move(raw_video, final_path)

    log(f"Vídeo final: {final_path}")
    return final_path
