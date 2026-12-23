from __future__ import annotations

import json
import shutil
import subprocess
import sys
import wave
from types import SimpleNamespace

import pytest

from scripts import vas_audio


def test_parse_loudness_and_silence():
    log = """[ebur128] t: 0.8999 TARGET:-23 LUFS M: -25.3 S:-120.7
[ebur128] t: 0.9999 TARGET:-23 LUFS M: -24.0 S:-120.7
[ebur128] t: 1.2999 TARGET:-23 LUFS M: -22.0 S:-120.7
Summary:
  Integrated loudness:
    I: -23.5 LUFS
"""
    integrated, curve = vas_audio.parse_loudness(log)
    assert integrated == -23.5
    assert curve == [
        {"second": 1, "time": 1.0, "lufs": -24.0},
        {"second": 2, "time": 1.3, "lufs": -22.0},
    ]
    silence = "[silencedetect] silence_start: 0\n[silencedetect] silence_end: .5\nsilence_start: 1.5"
    assert vas_audio.parse_silence(silence, 2) == [
        {"start": 0, "end": 0.5, "duration": 0.5},
        {"start": 1.5, "end": 2, "duration": 0.5},
    ]


def test_transcript_offline_model_interface(monkeypatch, tmp_path):
    monkeypatch.setattr(vas_audio, "_audio_info", lambda _video: (True, 1.5))

    class FakeModel:
        def __init__(self, model, *, device, compute_type):
            assert (model, device, compute_type) == ("small", "cpu", "int8")

        def transcribe(self, path, *, language, word_timestamps):
            assert language is None and word_timestamps is True
            words = [
                SimpleNamespace(start=0.12, end=0.5, word="안녕", probability=0.9),
                SimpleNamespace(start=0.6, end=1.2, word=" 세계", probability=0.8),
            ]
            segment = SimpleNamespace(start=0.12, end=1.2, text="안녕 세계", words=words)
            return iter([segment]), SimpleNamespace(language="ko", language_probability=0.99, duration=1.5)

    monkeypatch.setitem(sys.modules, "faster_whisper", SimpleNamespace(WhisperModel=FakeModel))
    result = vas_audio.transcript(tmp_path / "영상.mp4", tmp_path)
    assert result["word_count"] == 2
    assert result["segments"][0]["words"][1]["start"] == 0.6
    assert json.loads((tmp_path / "transcript.json").read_text(encoding="utf-8")) == result
    assert "00:00:00,120 --> 00:00:01,200\n안녕 세계" in (tmp_path / "transcript.srt").read_text(encoding="utf-8")


def test_earshot_available_and_written(monkeypatch, tmp_path):
    monkeypatch.setattr(vas_audio, "earshot_command", lambda: ["earshot"])

    def fake_run(args, *, timeout):
        assert args[:2] == ["earshot", "timeline"]
        assert args[-2] == "--out"
        assert timeout == 900
        from pathlib import Path
        Path(args[-1]).write_text('{"events":[{"time":0.5,"tag":"bell"}]}', encoding="utf-8")
    monkeypatch.setattr(vas_audio, "_run", fake_run)
    result = vas_audio._earshot(tmp_path / "video.mp4", tmp_path, True)
    assert result == {"status": "ok"}
    earshot = json.loads((tmp_path / "earshot.json").read_text(encoding="utf-8"))
    assert earshot["data"]["events"][0]["tag"] == "bell"


requires_ffmpeg = pytest.mark.skipif(
    not shutil.which("ffmpeg") or not shutil.which("ffprobe"),
    reason="FFmpeg and ffprobe required for synthetic media fixture",
)


@requires_ffmpeg
def test_sound_actual_ffmpeg_offline(monkeypatch, tmp_path):
    video = tmp_path / "합성.mp4"
    subprocess.run([
        "ffmpeg", "-hide_banner", "-nostdin", "-loglevel", "error", "-y",
        "-f", "lavfi", "-i", "testsrc=size=96x64:rate=10:duration=1.5",
        "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=48000:duration=1.5",
        "-c:v", "mpeg4", "-c:a", "aac", "-shortest", str(video),
    ], check=True)
    monkeypatch.setattr(vas_audio, "earshot_command", lambda: None)
    result = vas_audio.sound(video, tmp_path / "out")
    assert result["integrated_lufs"] < 0
    assert len(result["momentary_lufs"]) >= 2
    assert result["earshot"]["status"] == "skipped"
    for name, rate, channels in [
        ("audio-16k-mono.wav", 16000, 1),
        ("audio-44k-stereo.wav", 44100, 2),
    ]:
        with wave.open(str(tmp_path / "out" / name)) as wav:
            assert wav.getframerate() == rate
            assert wav.getnchannels() == channels
            assert wav.getnframes() > rate


@requires_ffmpeg
def test_no_audio_skips_both_operations(monkeypatch, tmp_path):
    video = tmp_path / "silent.mp4"
    subprocess.run([
        "ffmpeg", "-hide_banner", "-nostdin", "-loglevel", "error", "-y",
        "-f", "lavfi", "-i", "testsrc=size=96x64:rate=10:duration=0.5",
        "-c:v", "mpeg4", str(video),
    ], check=True)
    monkeypatch.setattr(vas_audio, "earshot_command", lambda: pytest.fail("no audio should not launch earshot"))
    assert vas_audio.transcript(video, tmp_path / "out")["status"] == "skipped"
    result = vas_audio.sound(video, tmp_path / "out")
    assert result["status"] == "skipped"
    assert result["integrated_lufs"] is None
    assert (tmp_path / "out" / "transcript.srt").read_bytes() == b""
    assert not (tmp_path / "out" / "audio-16k-mono.wav").exists()


def test_missing_listen_extra_is_reported_without_launch(monkeypatch, tmp_path):
    monkeypatch.setattr(vas_audio, "_has_module", lambda name: name == "earshot")
    monkeypatch.setattr(vas_audio, "_run", lambda *a, **kw: pytest.fail("missing listen extra"))
    result = vas_audio._earshot(tmp_path / "video.mp4", tmp_path, True)
    assert result == {"status": "skipped", "code": "listen_missing",
                      "reason": "timeline unavailable: install earshot[listen]"}
    assert result == json.loads((tmp_path / "earshot.json").read_text(encoding="utf-8"))


def test_external_earshot_reports_missing_listen(monkeypatch, tmp_path):
    import subprocess
    monkeypatch.setattr(vas_audio, "earshot_command", lambda: ["earshot"])
    def reject(args, **kwargs):
        raise subprocess.CalledProcessError(1, args, output="Install earshot[listen].")
    monkeypatch.setattr(vas_audio, "_run", reject)
    assert vas_audio._earshot(tmp_path / "video.mp4", tmp_path, True)["code"] == "listen_missing"
