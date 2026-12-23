"""Installer entry points without system changes or network in tests."""
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
STEPS = ("Source", "Python", "Venv", "Packages", "FFmpeg", "Earshot", "Doctor", "Registration")
PS = shutil.which("powershell.exe") or shutil.which("pwsh")
BASH = shutil.which("bash")


def command(kind, script, *args):
    if kind == "sh":
        return [BASH, str(script), *args]
    return [PS, "-NoProfile", "-NonInteractive", "-File", str(script), *args]


@pytest.mark.parametrize("kind", ["sh", "ps1"])
def test_dry_run_order_options_and_no_changes(tmp_path, kind):
    if not (BASH if kind == "sh" else PS):
        pytest.skip(f"{kind} interpreter unavailable")
    script = tmp_path / f"install.{kind}"
    shutil.copyfile(ROOT / "scripts" / script.name, script)
    before = script.read_bytes()
    flags = ("--dry-run", "--target", "claude") if kind == "sh" else ("-DryRun", "-Target", "Claude")
    result = subprocess.run(command(kind, script, *flags), cwd=tmp_path, check=True,
                            capture_output=True, text=True, timeout=30)
    lines = result.stdout.splitlines()
    assert len(lines) == len(STEPS)
    for i, (line, step) in enumerate(zip(lines, STEPS), 1):
        assert line.startswith(f"SKIP {i:02d} {step}: (dry-run)")
    assert "claude" in lines[-1].lower()
    assert list(tmp_path.iterdir()) == [script]
    assert script.read_bytes() == before


@pytest.mark.parametrize("kind", ["sh", "ps1"])
def test_missing_source_fails_before_system_commands(tmp_path, kind):
    if not (BASH if kind == "sh" else PS):
        pytest.skip(f"{kind} interpreter unavailable")
    sub = tmp_path / "scripts"
    sub.mkdir()
    script = sub / f"install.{kind}"
    shutil.copyfile(ROOT / "scripts" / script.name, script)
    result = subprocess.run(command(kind, script), check=False, capture_output=True, text=True, timeout=30)
    assert result.returncode != 0
    assert "FAIL 01 Source" in result.stdout
    assert not (tmp_path / ".venv").exists()


@pytest.mark.skipif(os.name == "nt" or not BASH, reason="POSIX links and shell stubs")
def test_unix_reuses_setup_and_never_overwrites_other_skill(tmp_path):
    """Use local stubs; exercise real link creation and second-run behavior."""
    root = tmp_path / "skill with spaces"
    root.mkdir()
    bin_dir = root / ".venv" / "bin"
    bin_dir.mkdir(parents=True)
    for name in ("SKILL.md", "INSTALL.md", "README.md", "pyproject.toml", "requirements.txt",
                 "scripts/vas.py", "scripts/vas_audio.py", "scripts/vas_media.py", "scripts/install.sh"):
        dst = root / name
        dst.parent.mkdir(exist_ok=True)
        shutil.copyfile(ROOT / name, dst)

    def executable(name, body):
        path = bin_dir / name
        path.write_text("#!/bin/sh\n" + body + "\n")
        path.chmod(0o755)

    executable("python", 'if [ "$1" = "-" ]; then cat >/dev/null; echo test-fingerprint; fi; exit 0')
    for name in ("vas", "ffmpeg", "ffprobe"):
        executable(name, "exit 0")
    (bin_dir.parent / ".vas-install-source").write_text("test-fingerprint\n")
    home = tmp_path / "home"
    home.mkdir()
    env = dict(os.environ, HOME=str(home), TMPDIR=str(tmp_path))
    cmd = command("sh", root / "scripts/install.sh", "--target", "codex")
    link = home / ".agents/skills/video-analysis-skill"
    for _ in range(2):
        result = subprocess.run(cmd, check=True, env=env, capture_output=True, text=True, timeout=30)
        assert re.search(r"^SKIP 04 Packages:", result.stdout, re.M)
        assert "OK 07 Doctor:" in result.stdout
        assert link.resolve() == root
    assert not (home / ".claude").exists()

    link.unlink()
    link.mkdir()
    keep = link / "SKILL.md"
    keep.write_text("unrelated")
    result = subprocess.run(cmd, check=False, env=env, capture_output=True, text=True, timeout=30)
    assert result.returncode == 1
    assert "FAIL 08 Registration:" in result.stdout
    assert keep.read_text() == "unrelated"


@pytest.mark.skipif(os.name == "nt" or not BASH, reason="POSIX command stubs")
@pytest.mark.parametrize(("platform", "python_cmd", "ffmpeg_cmd"), [
    ("Darwin", "brew install python@3.12", "brew install ffmpeg"),
    ("Linux", "apt-get install -y python3 python3-venv", "apt-get install -y ffmpeg"),
])
def test_unix_missing_dependencies_dry_plan(tmp_path, platform, python_cmd, ffmpeg_cmd):
    for name, body in (("uname", f"echo {platform}"), ("brew", "exit 77"), ("apt-get", "exit 77")):
        fake = tmp_path / name
        fake.write_text(f"#!/bin/sh\n{body}\n")
        fake.chmod(0o755)
    result = subprocess.run(command("sh", ROOT / "scripts/install.sh", "--dry-run", "--no-earshot-listen"),
                            env=dict(os.environ, PATH=str(tmp_path)), check=True,
                            capture_output=True, text=True, timeout=30)
    assert python_cmd in result.stdout
    assert ffmpeg_cmd in result.stdout
    assert "listen disabled" in result.stdout


@pytest.mark.skipif(not PS, reason="PowerShell not installed")
def test_windows_missing_dependencies_dry_plan(tmp_path):
    result = subprocess.run(command("ps1", ROOT / "scripts/install.ps1", "-DryRun", "-NoEarshotListen"),
                            env=dict(os.environ, PATH=str(tmp_path)), check=True,
                            capture_output=True, text=True, timeout=30)
    assert "winget install --id Python.Python.3.12 --exact" in result.stdout
    assert "winget install --id Gyan.FFmpeg --exact" in result.stdout
    assert "listen disabled" in result.stdout


@pytest.mark.skipif(not PS, reason="PowerShell not installed")
def test_windows_native_status_is_not_shadowed(tmp_path):
    import sys
    source = ROOT / "scripts/install.ps1"
    harness = tmp_path / "status.ps1"
    body = source.read_text().split("function Invoke-Check", 1)[1].split("function App", 1)[0]
    harness.write_text("param([string]$Python)\n$log = Join-Path $PSScriptRoot 'native.log'\n"
                       "function Invoke-Check" + body +
                       "\nif (-not (Invoke-Check $Python @('-c','raise SystemExit(0)'))) { exit 81 }\n"
                       "if (Invoke-Check $Python @('-c','raise SystemExit(7)')) { exit 82 }\n")
    subprocess.run(command("ps1", harness, sys.executable), check=True,
                   capture_output=True, text=True, timeout=30)


@pytest.mark.skipif(not PS, reason="PowerShell not installed")
def test_windows_scriptblock_uses_explicit_skill_root(tmp_path):
    (tmp_path / "SKILL.md").write_text("---\nname: video-analysis-skill\n---\n")
    harness = tmp_path / "invoke.ps1"
    harness.write_text(
        "param([string]$Src, [string]$Root)\n"
        "& ([ScriptBlock]::Create((Get-Content -LiteralPath $Src -Raw))) -SkillRoot $Root\n"
    )
    result = subprocess.run(command("ps1", harness, str(ROOT / "scripts/install.ps1"), str(tmp_path)),
                            capture_output=True, text=True, timeout=30)
    assert "Missing INSTALL.md" in result.stdout
    assert result.returncode != 0
