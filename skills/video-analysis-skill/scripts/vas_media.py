"""FFmpeg-based shot detection and contact sheets for the VAS skill.

Times are seconds relative to the start of the video stream; milliseconds in
the published cut table are rounded once, then used consistently in CSV/JSON.
"""
from __future__ import annotations

import csv
import json
import math
import re
import subprocess
import tempfile
from pathlib import Path
from typing import Iterable

DEFAULT_THRESHOLD = 0.32
DEFAULT_MIN_SHOT = 0.45
CUT_FIELDS = (
    "index", "start", "end", "duration", "start_timecode", "end_timecode"
)
# FFmpeg showinfo prints pts_time followed by a floating-point value (including
# occasionally scientific notation). It is always a timestamp, not scene score.
_SCENE_PTS = re.compile(
    r"\bpts_time:\s*(-?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?)\b"
)


def _run(args: list[str]) -> subprocess.CompletedProcess[str]:
    try:
        proc = subprocess.run(
            args, capture_output=True, encoding="utf-8", errors="replace", check=False
        )
    except FileNotFoundError as exc:
        raise RuntimeError(
            f"{args[0]}가 PATH에 없습니다. Windows: winget install Gyan.FFmpeg; "
            "macOS: brew install ffmpeg"
        ) from exc
    if proc.returncode:
        lines = proc.stderr.strip().splitlines()
        details = "\n".join(lines[-8:])
        raise RuntimeError(f"{args[0]} 실행 실패 (종료 코드 {proc.returncode}): {details}")
    return proc


def _positive_number(value: object) -> float | None:
    try:
        n = float(value)
    except (ValueError, TypeError, OverflowError):
        return None
    return n if math.isfinite(n) and n > 0 else None


def probe(video: Path) -> dict:
    """Read the primary video stream and report whether an audio stream exists."""
    data = json.loads(_run([
        "ffprobe", "-v", "error", "-show_streams", "-show_format",
        "-of", "json", str(Path(video).resolve())
    ]).stdout)
    streams = data.get("streams", [])
    videos = [
        s for s in streams if s.get("codec_type") == "video"
        and not s.get("disposition", {}).get("attached_pic")
    ]
    if not videos:
        raise ValueError("영상 스트림이 없는 파일입니다.")
    stream = videos[0]
    duration = _positive_number(stream.get("duration"))
    if duration is None:
        duration = _positive_number(data.get("format", {}).get("duration"))
    if duration is None or round(duration, 3) <= 0:
        raise ValueError("유효한 영상 길이를 확인할 수 없습니다.")
    width = int(stream.get("width", 0))
    height = int(stream.get("height", 0))
    if width <= 0 or height <= 0:
        raise ValueError("영상 해상도를 확인할 수 없습니다.")
    return {
        "duration": duration,
        "width": width,
        "height": height,
        "has_audio": any(s.get("codec_type") == "audio" for s in streams),
        "video_stream": int(stream["index"]),
    }


def timecode(seconds: float) -> str:
    """Convert seconds to HH:MM:SS.mmm (including durations longer than 24 h)."""
    millis = round(seconds * 1000)
    if millis < 0:
        raise ValueError("timecode must not be negative")
    sec, ms = divmod(millis, 1000)
    minute, ss = divmod(sec, 60)
    hh, mm = divmod(minute, 60)
    return f"{hh:02d}:{mm:02d}:{ss:02d}.{ms:03d}"


def parse_scene_changes(log: str) -> list[float]:
    """Extract candidate timestamps from FFmpeg showinfo log lines."""
    results = []
    for line in log.splitlines():
        if "showinfo" not in line.lower():
            continue
        hit = _SCENE_PTS.search(line)
        if hit:
            sec = float(hit.group(1))
            if math.isfinite(sec) and sec >= 0:
                results.append(sec)
    return results


def build_cuts(
    duration: float, scene_times: Iterable[float], min_shot: float = DEFAULT_MIN_SHOT
) -> list[dict]:
    """From ordered candidates, keep boundaries leaving both shots long enough.

    The first valid candidate is retained when multiple detections occur closer
    than the minimum length. If the whole video is shorter than min_shot, it
    remains a single shot. Scene detection is heuristic: fades and motion can
    be missed/overcounted and should be checked on the original frames.
    """
    if not math.isfinite(duration) or round(duration, 3) <= 0:
        raise ValueError("duration must be positive")
    if not math.isfinite(min_shot) or min_shot < 0:
        raise ValueError("minimum shot length must be finite and nonnegative")
    # Work in integer milliseconds, preserving positive-length rows.
    stop = round(duration * 1000)
    min_ms = max(1, math.ceil(min_shot * 1000 - 1e-8))
    boundaries = [0]
    candidates = sorted({
        round(t * 1000) for t in scene_times if math.isfinite(t) and 0 < t < duration
    })
    for t in candidates:
        if t - boundaries[-1] < min_ms or stop - t < min_ms:
            continue
        boundaries.append(t)
    boundaries.append(stop)
    rows: list[dict] = []
    for i, (a, b) in enumerate(zip(boundaries[:-1], boundaries[1:]), 1):
        start, end, size = a / 1000, b / 1000, (b - a) / 1000
        rows.append({
            "index": i, "start": start, "end": end, "duration": size,
            "start_timecode": timecode(start), "end_timecode": timecode(end),
        })
    return rows


def _write_json(path: Path, data: object) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def cuts(
    video: Path,
    out: Path,
    threshold: float = DEFAULT_THRESHOLD,
    min_shot: float = DEFAULT_MIN_SHOT,
) -> list[dict]:
    """Run FFmpeg scene detection and publish cuts.json and cuts.csv."""
    if not math.isfinite(threshold) or not 0 <= threshold <= 1:
        raise ValueError("scene threshold must be between 0 and 1")
    if not math.isfinite(min_shot) or min_shot < 0:
        raise ValueError("minimum shot length must be finite and nonnegative")
    video, out = Path(video).resolve(), Path(out)
    meta = probe(video)
    # setpts gives scene times relative to first frame; quote a comma for the
    # filter parser (no shell invocation or interpolation of user input).
    filt = f"setpts=PTS-STARTPTS,select='gt(scene,{threshold:.12g})',showinfo"
    log = _run([
        "ffmpeg", "-hide_banner", "-nostdin", "-loglevel", "info",
        "-filter_threads", "1", "-i", str(video),
        "-map", f"0:{meta['video_stream']}", "-an", "-sn", "-dn",
        "-vf", filt, "-f", "null", "-"
    ]).stderr
    rows = build_cuts(meta["duration"], parse_scene_changes(log), min_shot)
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out, prefix=".cuts-") as tmp:
        tmp = Path(tmp)
        _write_json(tmp / "cuts.json", rows)
        with (tmp / "cuts.csv").open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=CUT_FIELDS)
            writer.writeheader()
            for row in rows:
                writer.writerow({
                    k: f"{v:.3f}" if k in {"start", "end", "duration"} else v
                    for k, v in row.items()
                })
        for file in ("cuts.json", "cuts.csv"):
            (tmp / file).replace(out / file)
    return rows


def sample_times(row: dict, frames_per_cut: int) -> list[tuple[str, float]]:
    a, b = float(row["start"]), float(row["end"])
    if not math.isfinite(a) or not math.isfinite(b) or a < 0 or b <= a:
        raise ValueError("invalid cut range")
    mid = (a + b) / 2
    if frames_per_cut == 1:
        return [("middle", mid)]
    if frames_per_cut != 3:
        raise ValueError("frames_per_cut must be 1 or 3")
    # Short cuts still get three samples inside the cut, in chronological order.
    inset = 0.2 if b - a > 0.4 else (b - a) / 4
    return [("start", a + inset), ("middle", mid), ("end", b - inset)]


def _extract_frame(video: Path, stream: int, target: Path, seconds: float, lower: float) -> float:
    """Extract one original-resolution frame, falling back inside a short cut.

    The reported timestamp is the successful seek time, not an assertion of
    exact decoded PTS. Frame-accurate review remains available from the video.
    """
    # The requested seek may be between the last encoded frame and container
    # end. Retry inside the cut instead of silently producing a missing PNG.
    for seek in dict.fromkeys((seconds, (seconds + lower) / 2, lower)):
        target.unlink(missing_ok=True)
        _run([
            "ffmpeg", "-hide_banner", "-nostdin", "-loglevel", "error", "-y",
            "-ss", f"{seek:.6f}", "-i", str(video), "-map", f"0:{stream}",
            "-frames:v", "1", "-an", "-sn", "-dn", "-threads", "1",
            "-f", "image2", "-update", "1", str(target)
        ])
        if target.is_file() and target.stat().st_size > 0:
            return seek
    raise RuntimeError(f"컷에서 프레임을 추출하지 못했습니다: {timecode(seconds)}")


def layout_sheets(
    frames: list[dict], root: Path, cell_width: int = 480, image_height: int = 270
) -> list[str]:
    """Create full 4x2 contact sheets, preserving image proportions."""
    from PIL import Image, ImageDraw, ImageFont

    if cell_width < 480 or image_height < 1:
        raise ValueError("contact sheet cells must be at least 480 pixels wide")
    root = Path(root)
    (root / "sheets").mkdir(parents=True, exist_ok=True)
    label_h = 28
    row_h = image_height + label_h
    try:
        font = ImageFont.truetype("DejaVuSans.ttf", 17)
    except OSError:
        try:
            font = ImageFont.load_default(size=17)
        except TypeError:  # Pillow before the size keyword was supported
            font = ImageFont.load_default()
    names = []
    for i in range(0, len(frames), 8):
        canvas = Image.new("RGB", (4 * cell_width, 2 * row_h), "#171717")
        draw = ImageDraw.Draw(canvas)
        for j, frame in enumerate(frames[i:i+8]):
            x, y = (j % 4) * cell_width, (j // 4) * row_h
            with Image.open(root / frame["path"]) as src:
                picture = src.convert("RGB")
                picture.thumbnail((cell_width, image_height), Image.Resampling.LANCZOS)
                canvas.paste(picture, (
                    x + (cell_width-picture.width)//2, y + (image_height-picture.height)//2
                ))
            draw.text(
                (x+8, y+image_height+4),
                f"Cut {frame['cut_index']:03d} | {frame['timecode']}",
                fill="white", font=font
            )
        name = f"sheets/sheet-{i//8+1:03d}.png"
        canvas.save(root / name, format="PNG")
        names.append(name)
    return names


def sheets(video: Path, out: Path, cuts_list: list[dict], frames_per_cut: int = 3) -> dict:
    """Extract full-size PNGs, then 4x2 contact sheets and their JSON index."""
    if frames_per_cut not in {1, 3}:
        raise ValueError("frames_per_cut must be 1 or 3")
    if not cuts_list:
        raise ValueError("no cut table")
    video, out = Path(video).resolve(), Path(out)
    meta = probe(video)
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out, prefix=".sheets-") as tmp:
        stage = Path(tmp)
        (stage / "frames").mkdir()
        frame_rows = []
        seen = set()
        for row in cuts_list:
            index = int(row["index"])
            if index < 1 or index in seen:
                raise ValueError("cut indexes must be unique positive integers")
            seen.add(index)
            for sample, seconds in sample_times(row, frames_per_cut):
                rel = f"frames/cut-{index:03d}-{sample}.png"
                actual_seek = _extract_frame(
                    video, meta["video_stream"], stage / rel, seconds, float(row["start"])
                )
                frame_rows.append({
                    "cut_index": index, "sample": sample,
                    "time": round(actual_seek, 3),
                    "timecode": timecode(actual_seek),
                    "path": rel,
                })
        names = layout_sheets(frame_rows, stage)
        result = {"frames": frame_rows, "sheets": names}
        _write_json(stage / "sheets.json", result)
        # A force/reconfiguration rerun may produce fewer files. Remove only
        # names generated by VAS, never user-added artifacts in these folders.
        for folder, expr in (
            ("frames", r"cut-\d{3,}-(?:start|middle|end)\.png"),
            ("sheets", r"sheet-\d{3,}\.png"),
        ):
            dest = out / folder
            dest.mkdir(exist_ok=True)
            for old in dest.iterdir():
                if old.is_file() and re.fullmatch(expr, old.name):
                    old.unlink()
            for file in (stage / folder).iterdir():
                file.replace(dest / file.name)
        (stage / "sheets.json").replace(out / "sheets.json")
    return result


def opening_frames(video: Path, out: Path) -> list[dict]:
    """Keep three opening samples even when the first cut is much longer than 3 s."""
    meta = probe(video)
    limit = min(3.0, meta["duration"])
    samples = []
    with tempfile.TemporaryDirectory(prefix=".opening-", dir=out) as tmp:
        stage = Path(tmp)
        for i, fraction in enumerate((0.05, 0.5, 0.9), 1):
            rel = f"opening/frame-{i}.png"
            file = stage / Path(rel).name
            seek = _extract_frame(video, meta["video_stream"], file, limit * fraction, 0)
            samples.append({"time": round(seek, 3), "timecode": timecode(seek), "path": rel})
        target = out / "opening"
        target.mkdir(exist_ok=True)
        for sample in samples:
            file = out / sample["path"]
            (stage / file.name).replace(file)
    return samples
