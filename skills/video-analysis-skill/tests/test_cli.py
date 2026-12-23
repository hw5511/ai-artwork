"""Offline CLI integration, including a real ffmpeg testsrc video."""
import json
import shutil
import socket
import subprocess

import pytest

import vas


@pytest.fixture(autouse=True)
def disable_network(monkeypatch):
    def deny(*_a, **_kw):
        raise AssertionError("tests must not access the network")
    monkeypatch.setattr(socket, "create_connection", deny)


@pytest.fixture
def video(tmp_path):
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        pytest.skip("ffmpeg and ffprobe needed for local synthetic video")
    file = tmp_path / "한글 공백 clip.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                    "testsrc=size=640x360:rate=15:duration=2",
                    "-an", "-c:v", "mpeg4", "-pix_fmt", "yuv420p", "-threads", "1",
                    str(file)], check=True)
    return file


def data(folder, name):
    return json.loads((folder / name).read_text(encoding="utf-8"))


def test_all_manifest_summary_and_cache(video, tmp_path, capsys):
    root = tmp_path / "분석 영상"
    args = ["all", str(video), "--output", str(root), "--frames-per-cut", "1"]
    assert vas.main(args) == 0
    folder = next(root.iterdir())
    report = data(folder, "manifest.json")
    assert report["steps"] == {
        "fetch": "ok", "cuts": "ok", "sheets": "ok",
        "transcript": "skipped", "sound": "skipped",
    }
    assert set(report["artifacts"]["cuts"]) == {"cuts.json", "cuts.csv"}
    assert "/".join(["frames", "cut-001-middle.png"]) in report["artifacts"]["sheets"]
    assert report["source"] == str(video)
    assert len(data(folder, "sheets.json")["opening"]) == 3
    assert "opening/frame-1.png" in report["artifacts"]["sheets"]
    assert data(folder, "info.json")["title"] == video.stem
    for names in report["artifacts"].values():
        assert all((folder / name).is_file() for name in names)
    summary = (folder / "summary.md").read_text(encoding="utf-8")
    assert "2.000초" in summary and "샷 수: 1" in summary and "첫 3초" in summary
    assert "직접 열어 확인" in summary and "오디오 트랙이 없습니다" in summary
    before = {p: p.stat().st_mtime_ns for p in folder.rglob("*") if p.is_file()}
    capsys.readouterr()
    assert vas.main(args) == 0
    assert capsys.readouterr().out.count("기존 결과") == 5
    assert {p: p.stat().st_mtime_ns for p in before} == before
    (folder / "frames/cut-001-middle.png").unlink()
    assert vas.main(args) == 0
    assert (folder / "frames/cut-001-middle.png").is_file()
    assert vas.main([*args, "--force"]) == 0


def test_fetch_batch_uses_status_and_continues(video, tmp_path, monkeypatch, capsys):
    root = tmp_path / "out"
    fail_url = "https://example.invalid/not-downloadable"
    monkeypatch.setattr(vas, "download", lambda *_: (_ for _ in ()).throw(ValueError("sample failure")))
    assert vas.main(["fetch", fail_url, str(video), "--output", str(root)]) == 1
    bad = vas.out_for(fail_url, root)
    good = vas.out_for(str(video), root)
    assert data(bad, "status.json")["steps"]["fetch"]["reason"] == "sample failure"
    assert data(good, "status.json")["steps"]["fetch"]["status"] == "ok"
    assert (good / "source.mp4").read_bytes() == video.read_bytes()
    assert capsys.readouterr().out.count("fetch:") == 2


def test_standalone_cuts_reuses_fetch_folder(video, tmp_path):
    root = tmp_path / "out"
    assert vas.main(["fetch", str(video), "--output", str(root)]) == 0
    folder = next(root.iterdir())
    assert vas.main(["cuts", str(folder / "source.mp4"), "--output", str(root)]) == 0
    assert list(root.iterdir()) == [folder]
    assert (folder / "cuts.csv").is_file()


def test_doctor_reports_platform_install(monkeypatch, capsys):
    monkeypatch.setattr(vas.shutil, "which", lambda _name: None)
    monkeypatch.setattr(vas, "installed", lambda _name: True)
    monkeypatch.setattr(vas, "earshot_command", lambda: None)
    assert vas.main(["doctor"]) == 1
    output = capsys.readouterr().out
    assert "winget install Gyan.FFmpeg" in output and "brew install ffmpeg" in output
    assert "earshot (선택)" in output


def test_doctor_reports_earshot_base_and_timeline_separately(monkeypatch, capsys):
    monkeypatch.setattr(vas, "installed", lambda _: True)
    monkeypatch.setattr(vas, "ffmpeg_ready", lambda: True)
    monkeypatch.setattr(vas, "earshot_command", lambda: ["installed-earshot"])
    monkeypatch.setattr(vas, "earshot_timeline_state", lambda _: "listen_missing")
    assert vas.doctor() == 0
    out = capsys.readouterr().out
    assert "base: 사용 가능" in out
    assert "timeline unavailable: install earshot[listen]" in out
