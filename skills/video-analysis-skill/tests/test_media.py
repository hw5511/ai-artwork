"""Offline media tests, using only a locally synthesized testsrc clip."""
import csv
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
from PIL import Image

# Keep tests runnable before pip-installing the skill.
SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
from vas_media import (  # noqa: E402
    build_cuts, cuts, parse_scene_changes, probe, sample_times, sheets, timecode,
)


def test_showinfo_parsing_and_duration_math():
    output = """
[Parsed_showinfo_2 @ 000] n:0 pts:12 pts_time:1.001 ...
[Parsed_showinfo_2 @ 000] n:1 pts:26 pts_time:2e0 ...
[Parsed_showinfo_2 @ 000] n:2 pts:36 pts_time:-0.02 ...
[Parsed_showinfo_2 @ 000] n:3 pts:0 pts_time:NOPTS ...
unrelated pts_time:5
"""
    assert parse_scene_changes(output) == [1.001, 2.0]
    rows = build_cuts(3.5, [2, 1.001, 1.18, -1, 3.4, 2, 3.5], 0.45)
    assert [(r["start"], r["end"]) for r in rows] == [
        (0.0, 1.001), (1.001, 2.0), (2.0, 3.5),
    ]
    assert rows[1]["duration"] == 0.999
    assert rows[1]["start_timecode"] == "00:00:01.001"
    assert rows[-1]["end_timecode"] == "00:00:03.500"
    assert timecode(3600.125) == "01:00:00.125"


def test_short_clip_and_invalid_params():
    rows = build_cuts(0.25, [0.1, 0.2], 0.45)
    assert len(rows) == 1
    assert rows[0]["duration"] == 0.25
    samples = sample_times(rows[0], 3)
    assert [name for name, _ in samples] == ["start", "middle", "end"]
    assert 0 < samples[0][1] < samples[1][1] < samples[2][1] < 0.25
    with pytest.raises(ValueError):
        build_cuts(4, [], -1)
    with pytest.raises(ValueError):
        sample_times(rows[0], 2)


@pytest.fixture(scope="module")
def synth(tmp_path_factory):
    if not (shutil.which("ffmpeg") and shutil.which("ffprobe")):
        pytest.skip("ffmpeg and ffprobe are required for synthetic video tests")
    p = tmp_path_factory.mktemp("vas test 영상") / "가상 영상.mp4"
    # two actual hard scene changes at 1.0 and 2.0 seconds
    subprocess.run([
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-y",
        "-f", "lavfi", "-i", "testsrc=size=640x360:rate=12:duration=1",
        "-f", "lavfi", "-i", "color=black:size=640x360:rate=12:duration=1",
        "-f", "lavfi", "-i", "testsrc=size=640x360:rate=12:duration=1",
        "-filter_complex_threads", "1",
        "-filter_complex",
        "[0:v]format=yuv420p[v0];[1:v]format=yuv420p[v1];"
        "[2:v]format=yuv420p[v2];[v0][v1][v2]concat=n=3:v=1:a=0[v]",
        "-map", "[v]", "-c:v", "mpeg4", "-threads", "1", str(p),
    ], check=True, capture_output=True)
    return p


def test_cuts_with_ffmpeg(synth, tmp_path):
    meta = probe(synth)
    assert meta["width"] == 640 and meta["height"] == 360
    assert meta["duration"] == pytest.approx(3.0, abs=0.01)
    assert meta["has_audio"] is False
    rows = cuts(synth, tmp_path, threshold=0.2, min_shot=0.5)
    assert len(rows) == 3
    assert [r["start"] for r in rows] == pytest.approx([0, 1, 2], abs=0.1)
    assert rows[-1]["end"] == 3.0
    assert json.loads((tmp_path / "cuts.json").read_text(encoding="utf-8")) == rows
    with (tmp_path / "cuts.csv").open(encoding="utf-8", newline="") as f:
        csv_rows = list(csv.DictReader(f))
    assert csv_rows[0]["start"] == "0.000"
    assert csv_rows[-1]["end"] == "3.000"
    assert all(len(row["duration"].split(".")[-1]) == 3 for row in csv_rows)
    # Lower threshold accepts candidates; disabling the detector leaves one cut.
    assert len(cuts(synth, tmp_path, threshold=1.0)) == 1


def test_sheets_use_exact_grid_and_preserve_png_resolution(synth, tmp_path):
    rows = build_cuts(3.0, [0.7, 1.4], min_shot=0.4)
    result = sheets(synth, tmp_path, rows, frames_per_cut=3)
    assert len(result["frames"]) == 9
    assert result["sheets"] == ["sheets/sheet-001.png", "sheets/sheet-002.png"]
    for frame in result["frames"]:
        with Image.open(tmp_path / frame["path"]) as img:
            assert img.format == "PNG"
            assert img.size == (640, 360)
        row = rows[frame["cut_index"]-1]
        assert row["start"] <= frame["time"] < row["end"]
    for sheet in result["sheets"]:
        with Image.open(tmp_path / sheet) as img:
            assert img.size == (4 * 480, 2 * (270 + 28))
    assert json.loads((tmp_path / "sheets.json").read_text(encoding="utf-8")) == result
    # Rebuilding with the single-frame option should remove superseded
    # generated PNGs without touching any unrelated file.
    (tmp_path / "frames" / "student-notes.txt").write_text("keep", encoding="utf-8")
    result = sheets(synth, tmp_path, rows, frames_per_cut=1)
    assert len(result["frames"]) == 3
    assert all(f["sample"] == "middle" for f in result["frames"])
    assert len(list((tmp_path / "frames").glob("*.png"))) == 3
    assert len(list((tmp_path / "sheets").glob("*.png"))) == 1
    assert (tmp_path / "frames" / "student-notes.txt").read_text() == "keep"
