"""Local, timestamped speech and audio analysis for vas."""

from __future__ import annotations

import importlib.util
import json
import math
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any


def _run(args: list[str], *, timeout: float | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        args, capture_output=True, encoding="utf-8", errors="replace",
        check=True, timeout=timeout,
    )


def _write_json(path: Path, data: dict[str, Any]) -> None:
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    temp.replace(path)


def _number(value: Any) -> float | None:
    try:
        result = float(value)
    except (TypeError, ValueError):
        return None
    return result if math.isfinite(result) else None


def _audio_info(video: Path) -> tuple[bool, float | None]:
    result = _run([
        "ffprobe", "-v", "error", "-select_streams", "a:0",
        "-show_entries", "stream=index,duration:format=duration", "-of", "json",
        str(video.resolve()),
    ])
    data = json.loads(result.stdout)
    streams = data.get("streams", [])
    if not streams:
        return False, None
    duration = _number(streams[0].get("duration"))
    if duration is None:
        duration = _number(data.get("format", {}).get("duration"))
    return True, duration


def _seconds(value: float) -> float:
    return round(max(0.0, value), 3)


def srt_time(seconds: float) -> str:
    ms = max(0, round(seconds * 1000))
    hours, ms = divmod(ms, 3_600_000)
    minutes, ms = divmod(ms, 60_000)
    secs, ms = divmod(ms, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{ms:03d}"


def transcript(video: Path, out: Path, model: str = "small", language: str = "auto") -> dict[str, Any]:
    """Run CPU/int8 faster-whisper; write JSON and SubRip, including word times.

    Model weights must be available on disk or downloaded on the first run.
    A video with no audio is explicitly skipped, not reported as recognized speech.
    """
    if language not in {"auto", "ko", "en"}:
        raise ValueError("language must be auto, ko, or en")
    video, out = Path(video), Path(out)
    out.mkdir(parents=True, exist_ok=True)
    has_audio, duration = _audio_info(video)
    if not has_audio:
        result = {
            "status": "skipped", "reason": "오디오 트랙이 없습니다.",
            "language": None, "model": model, "segments": [], "word_count": 0,
        }
        _write_json(out / "transcript.json", result)
        (out / "transcript.srt").write_text("", encoding="utf-8")
        return result

    # Import lazily so fetch/cuts/sheets/doctor don't load model packages.
    from faster_whisper import WhisperModel

    recognizer = WhisperModel(model, device="cpu", compute_type="int8")
    segments, info = recognizer.transcribe(
        str(video.resolve()),
        language=None if language == "auto" else language,
        word_timestamps=True,
    )
    rows: list[dict[str, Any]] = []
    srt: list[str] = []
    word_count = 0
    for n, seg in enumerate(segments, 1):
        words = [
            {
                "start": _seconds(word.start), "end": _seconds(word.end),
                "word": word.word, "probability": _number(word.probability),
            }
            for word in (seg.words or [])
        ]
        word_count += sum(bool(word["word"].strip()) for word in words)
        rows.append({
            "index": n, "start": _seconds(seg.start), "end": _seconds(seg.end),
            "text": seg.text.strip(), "words": words,
        })
        srt.append(f"{n}\n{srt_time(seg.start)} --> {srt_time(seg.end)}\n{seg.text.strip()}\n")
    result = {
        "status": "ok", "model": model,
        "language": info.language,
        "language_probability": _number(getattr(info, "language_probability", None)),
        "duration": _number(getattr(info, "duration", duration)),
        "word_count": word_count, "segments": rows,
    }
    _write_json(out / "transcript.json", result)
    (out / "transcript.srt").write_text("\n".join(srt), encoding="utf-8")
    return result


_DECIMAL = r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?"
_LUFS = r"(?:%s|[+-]?(?:inf|nan))" % _DECIMAL
_MOMENTARY = re.compile(r"\bt:\s*(%s).*?\bM:\s*(%s)" % (_DECIMAL, _LUFS), re.I)
_INTEGRATED = re.compile(r"Integrated loudness:\s*\n\s*I:\s*(%s)\s*LUFS" % _LUFS, re.I)
_SILENCE_EVENT = re.compile(r"silence_(start|end):\s*(%s)" % _DECIMAL)


def parse_loudness(log: str) -> tuple[float | None, list[dict[str, float | None]]]:
    """Parse FFmpeg's measurement log, selecting the last sample in each second.

    Each point gives the actual sample timestamp and its 400 ms momentary LUFS.
    It is not the average over the second or the short-term 3 s LUFS.
    """
    integrated = [_number(m.group(1)) for m in _INTEGRATED.finditer(log)]
    buckets: dict[int, dict[str, float | None]] = {}
    for match in _MOMENTARY.finditer(log):
        t = _seconds(float(match.group(1)))
        # Use intervals (0, 1], (1, 2], etc. FFmpeg sample timestamps are
        # conventionally 0.099979, 0.199979 and may round to boundary seconds.
        bucket = max(0, math.ceil(t) - 1)
        buckets[bucket] = {"second": bucket + 1, "time": t, "lufs": _number(match.group(2))}
    return integrated[-1] if integrated else None, [buckets[n] for n in sorted(buckets)]


def parse_silence(log: str, duration: float | None) -> list[dict[str, float]]:
    """Pair silence events; close a trailing event only if duration is known."""
    ranges: list[dict[str, float]] = []
    start: float | None = None

    def append_range(begin: float, end: float) -> None:
        start_sec = _seconds(begin)
        end_sec = _seconds(min(end, duration) if duration is not None else end)
        if end_sec > start_sec:
            ranges.append({"start": start_sec, "end": end_sec, "duration": round(end_sec - start_sec, 3)})

    for match in _SILENCE_EVENT.finditer(log):
        event, value = match.group(1), float(match.group(2))
        if event == "start":
            start = value
        elif start is not None:
            append_range(start, value)
            start = None
    if start is not None and duration is not None:
        append_range(start, duration)
    return ranges


EARSHOT_LISTEN_HINT = "timeline unavailable: install earshot[listen]"


def _has_module(name: str) -> bool:
    try:
        return importlib.util.find_spec(name) is not None
    except (ImportError, ValueError):
        return False


def earshot_command() -> list[str] | None:
    # Prefer the installation we manage, not a base-only earshot on PATH.
    if _has_module("earshot"):
        return [sys.executable, "-m", "earshot"]
    exe = shutil.which("earshot")
    return [exe] if exe else None


def earshot_timeline_state(command: list[str] | None) -> str:
    if command is None:
        return "base_missing"
    if command == [sys.executable, "-m", "earshot"]:
        return ("ready" if all(_has_module(name) for name in ("torch", "transformers", "librosa"))
                else "listen_missing")
    # A standalone executable may use a different Python environment.
    return "external_unverified"


def _earshot(video: Path, out: Path, has_audio: bool) -> dict[str, Any]:
    output = out / "earshot.json"
    # When sound is re-run, stale success from an earlier run is never reused.
    result: dict[str, Any]
    if not has_audio:
        result = {"status": "skipped", "reason": "오디오 트랙이 없습니다."}
    else:
        command = earshot_command()
        timeline = earshot_timeline_state(command)
        if command is None:
            result = {"status": "skipped", "code": timeline, "reason": "earshot이 설치되지 않아 타임라인·이벤트 분석을 건너뜁니다."}
        elif timeline == "listen_missing":
            result = {"status": "skipped", "code": timeline, "reason": EARSHOT_LISTEN_HINT}
        else:
            pending = output.with_name("earshot.pending.json")
            pending.unlink(missing_ok=True)
            try:
                # Official CLI: timeline FILE --out result.json. No optional
                # cloud/LLM upload is invoked.
                _run(command + ["timeline", str(video.resolve()), "--out", str(pending.resolve())], timeout=900)
                data = json.loads(pending.read_text(encoding="utf-8"))
                if not isinstance(data, dict):
                    raise ValueError("earshot did not return a JSON object")
                result = {"status": "ok", "data": data}
            except (OSError, subprocess.SubprocessError, ValueError) as exc:
                detail = str(exc)
                if isinstance(exc, subprocess.CalledProcessError):
                    detail = "\n".join(filter(None, (exc.stderr, exc.stdout))).strip() or detail
                lowered = detail.lower()
                if "earshot[listen]" in lowered:
                    result = {"status": "skipped", "code": "listen_missing", "reason": EARSHOT_LISTEN_HINT}
                else:
                    result = {"status": "error", "reason": f"earshot 실행 실패: {detail[-500:]}"}
            finally:
                pending.unlink(missing_ok=True)
    _write_json(output, result)
    return {key: result[key] for key in ("status", "reason", "code") if key in result}


def _wav(video: Path, output: Path, rate: int, channels: int) -> None:
    pending = output.with_name(output.stem + ".pending.wav")
    try:
        _run([
            "ffmpeg", "-hide_banner", "-nostdin", "-loglevel", "error", "-y",
            "-i", str(video.resolve()), "-map", "0:a:0", "-vn",
            "-ar", str(rate), "-ac", str(channels), "-c:a", "pcm_s16le",
            str(pending.resolve()),
        ])
        pending.replace(output)
    finally:
        pending.unlink(missing_ok=True)


def sound(video: Path, out: Path) -> dict[str, Any]:
    """Extract WAVs, measure loudness and silence, and optionally run earshot."""
    video, out = Path(video), Path(out)
    out.mkdir(parents=True, exist_ok=True)
    mono = out / "audio-16k-mono.wav"
    stereo = out / "audio-44k-stereo.wav"
    has_audio, duration = _audio_info(video)
    if not has_audio:
        mono.unlink(missing_ok=True)
        stereo.unlink(missing_ok=True)
        result = {
            "status": "skipped", "reason": "오디오 트랙이 없습니다.",
            "integrated_lufs": None, "momentary_lufs": [], "silence_ranges": [],
            "earshot": _earshot(video, out, False),
        }
    else:
        _wav(video, mono, 16000, 1)
        _wav(video, stereo, 44100, 2)
        # Measure the original audio stream, not the channel-remixed WAV.
        ffmpeg = [
            "ffmpeg", "-hide_banner", "-nostdin", "-nostats", "-loglevel", "info",
            "-i", str(video.resolve()), "-map", "0:a:0", "-vn",
        ]
        loudness_log = _run(ffmpeg + ["-af", "ebur128", "-f", "null", "-"]).stderr
        silence_log = _run(ffmpeg + ["-af", "silencedetect=noise=-40dB:d=0.3", "-f", "null", "-"]).stderr
        integrated, curve = parse_loudness(loudness_log)
        result = {
            "status": "ok", "duration": duration,
            "audio_16k_mono": mono.name, "audio_44k_stereo": stereo.name,
            "integrated_lufs": integrated, "momentary_lufs": curve,
            "momentary_method": "각 초 구간 마지막 400ms LUFS 표본; 실제 표본 시각 기준",
            "silence_threshold_db": -40, "silence_min_seconds": 0.3,
            "silence_ranges": parse_silence(silence_log, duration),
            "earshot": _earshot(video, out, True),
        }
    _write_json(out / "sound.json", result)
    return result
