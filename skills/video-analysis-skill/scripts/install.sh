#!/usr/bin/env bash
# Bash 3.2+ (including macOS system Bash).
set -u
dry=0 target=both earshot_source= listen=1
names=(Source Python Venv Packages FFmpeg Earshot Doctor Registration)
say() { printf '%s %02d %s: %s\n' "$1" "$step" "${names[$((step-1))]}" "$2"; }
fail() { say FAIL "$1${log:+ See $log.}"; exit 1; }
log=
while [ "$#" -gt 0 ]; do
  case "$1" in
    --dry-run) dry=1; shift ;;
    --no-earshot-listen) listen=0; shift ;;
    --target) target=${2:-}; [ -n "$target" ] || break; shift 2 ;;
    --earshot-source) earshot_source=${2:-}; [ -n "$earshot_source" ] || break; shift 2 ;;
    *) break ;;
  esac
done
if [ "$#" -ne 0 ] || [[ ! "$target" =~ ^(codex|claude|both)$ ]]; then
  printf 'FAIL 00 Arguments: use --dry-run, --target codex|claude|both, --earshot-source DIR, or --no-earshot-listen.\n'
  exit 2
fi
platform=$(uname -s)
system_install() {
  case "$platform" in
    Darwin)
      if [ "$dry" = 1 ]; then printf 'brew install %s' "$1"; else brew install "$1"; fi ;;
    Linux)
      shift
      if [ "$dry" = 1 ]; then printf 'apt-get update && apt-get install -y %s' "$*"; else
        apt_cmd update && apt_cmd install -y "$@"
      fi ;;
    *) return 1 ;;
  esac
}
if [ "$dry" = 1 ]; then
  plans=('Verify complete skill source.' 'Find Python 3.10+ or install with Homebrew or apt.' 'Create or reuse skill-local .venv.' 'Install and verify CLI and dependencies with pip.' 'Find ffmpeg and ffprobe or install with Homebrew or apt.' 'Reuse or try to install optional earshot.' 'Run skill-local vas doctor.' "Register and verify ($target).")
  plans[1]="If Python is missing: $(system_install python@3.12 python3 python3-venv)"
  plans[4]="If FFmpeg is missing: $(system_install ffmpeg ffmpeg)"
  plans[5]='Try optional listen if space and network allow (estimated 0.5-1.5 GB).'
  if [ "$listen" = 0 ]; then plans[5]='Optional earshot base only; listen disabled.'; fi
  for step in {1..8}; do say SKIP "(dry-run) ${plans[$((step-1))]}"; done
  exit 0
fi

step=1
root=$(cd -- "$(dirname -- "$0")/.." && pwd -P) || fail 'Run from a complete checkout.'
for name in SKILL.md INSTALL.md README.md pyproject.toml requirements.txt scripts/vas.py scripts/vas_audio.py scripts/vas_media.py; do
  [ -f "$root/$name" ] || fail "Missing $name; fetch the complete authorized repository."
done
log=$(mktemp "${TMPDIR:-/tmp}/vas-install.XXXXXX") || fail 'Check temporary directory permissions.'
say OK 'Skill source verified.'

if [ "$platform" = Darwin ]; then
  export PATH="$PATH:/opt/homebrew/bin:/usr/local/bin"
fi
apt_cmd() {
  command -v apt-get >/dev/null || return 1
  if [ "$(id -u)" = 0 ]; then apt-get "$@"; else sudo apt-get "$@"; fi
}
py_ok() { "$1" -c 'import sys; sys.exit(sys.version_info < (3, 10))' >>"$log" 2>&1; }
find_python() {
  local candidate
  for candidate in python3 python python3.13 python3.12 python3.11 python3.10; do
    if command -v "$candidate" >/dev/null && py_ok "$candidate"; then python=$candidate; return 0; fi
  done
  return 1
}
step=2
venv="$root/.venv"
vp="$venv/bin/python"
python="$vp"
if ! py_ok "$vp" && ! find_python; then
  system_install python@3.12 python3 python3-venv >>"$log" 2>&1 ||
    fail 'Install Python 3.10+ via Homebrew or apt; check package-manager availability and permissions.'
  hash -r
  find_python || fail 'No Python 3.10+ after install; check PATH and the OS package version.'
fi
say OK 'Python 3.10+ available.'

step=3
venv_ok() {
  "$vp" -c 'import sys; sys.exit(sys.version_info < (3, 10) or sys.prefix == sys.base_prefix)' >>"$log" 2>&1 &&
    "$vp" -m pip --version >>"$log" 2>&1
}
if [ -L "$venv" ]; then fail 'Use a real, skill-local .venv directory; keep the existing link untouched.'; fi
if venv_ok; then
  say SKIP 'Reusing skill-local .venv.'
else
  if [ -e "$venv" ] && [ ! -f "$venv/pyvenv.cfg" ]; then
    fail 'A different file or incomplete directory occupies .venv; inspect and preserve it before retrying.'
  fi
  find_python || fail 'No system Python available to create or repair .venv.'
  if ! "$python" -m venv "$venv" >>"$log" 2>&1; then
    [ "$platform" = Linux ] && system_install unused python3-venv >>"$log" 2>&1 &&
      "$python" -m venv "$venv" >>"$log" 2>&1 ||
      fail 'Check write permission and Python venv/ensurepip support.'
  fi
  venv_ok || fail 'The venv must have Python 3.10+ and pip.'
  say OK 'Skill-local .venv ready.'
fi
export PATH="$venv/bin:$PATH"

step=4
vas="$venv/bin/vas"
stamp="$venv/.vas-install-source"
fingerprint=$("$vp" - "$root" <<'PY'
import hashlib
import sys
from pathlib import Path
root = Path(sys.argv[1])
files = ("pyproject.toml", "requirements.txt", "README.md", "scripts/vas.py", "scripts/vas_audio.py", "scripts/vas_media.py")
digest = hashlib.sha256()
for f in files:
    digest.update(hashlib.sha256((root / f).read_bytes()).digest())
print(digest.hexdigest())
PY
) || fail 'Check source files are readable.'
packages_ok() {
  [ -x "$vas" ] && "$vas" --help >>"$log" 2>&1 &&
    "$vp" -c 'import yt_dlp, faster_whisper, PIL' >>"$log" 2>&1 &&
    "$vp" -m pip check >>"$log" 2>&1
}
if [ -f "$stamp" ] && [ "$(cat "$stamp")" = "$fingerprint" ] && packages_ok; then
  say SKIP 'Installed CLI and dependencies are current.'
else
  "$vp" -m pip install --disable-pip-version-check "$root" >>"$log" 2>&1 && packages_ok &&
    printf '%s\n' "$fingerprint" >"$stamp" || fail 'Check package-index access and Python wheel availability.'
  say OK 'CLI installed and dependencies verified.'
fi

step=5
ffmpeg_ok() { ffmpeg -version >>"$log" 2>&1 && ffprobe -version >>"$log" 2>&1; }
if ffmpeg_ok; then
  say SKIP 'ffmpeg and ffprobe already work.'
else
  system_install ffmpeg ffmpeg >>"$log" 2>&1 || fail 'Check Homebrew or apt and its approval prompt.'
  hash -r
  ffmpeg_ok || fail 'Verify that ffmpeg and ffprobe are on PATH.'
  say OK 'ffmpeg and ffprobe version checks passed.'
fi

step=6
has_earshot() {
  "$vp" -c 'from vas_audio import earshot_command; raise SystemExit(not earshot_command())' >>"$log" 2>&1
}
spec=
if [ -n "$earshot_source" ]; then
  spec=$(cd -- "$earshot_source" 2>>"$log" && pwd -P) || spec=
elif command -v git >/dev/null; then
  spec='earshot @ git+https://github.com/Leonxlnx/earshot'
fi
earshot_pip() {
  GIT_TERMINAL_PROMPT=0 "$vp" -m pip install --disable-pip-version-check --retries 1 --timeout 10 "$@" >>"$log" 2>&1
}
has_listen() { "$vp" -c 'import earshot, torch, transformers, librosa' >>"$log" 2>&1; }
has_space() {
  "$vp" -c 'import shutil,sys,tempfile; sys.exit(min(shutil.disk_usage(sys.prefix).free, shutil.disk_usage(tempfile.gettempdir()).free) < 4 * 1024**3)' >>"$log" 2>&1
}
detail='listen not installed'
if [ "$listen" = 1 ] && ! has_listen; then
  if [ -n "$spec" ] && has_space; then
    printf 'Listen download estimate: 0.5-1.5 GB of wheels; first-use models are separate.\n'
    if [ "$platform" != Linux ] || earshot_pip --index-url https://download.pytorch.org/whl/cpu 'torch>=2.6'; then
      if [ -n "$earshot_source" ]; then extra="$spec[listen]"
      else extra='earshot[listen] @ git+https://github.com/Leonxlnx/earshot'; fi
      earshot_pip "$extra" || :
    fi
  else
    detail='listen needs 4 GiB free and an earshot source'
  fi
fi
if ! has_earshot && [ -n "$spec" ]; then earshot_pip "$spec" || :; fi
if has_listen; then
  say OK 'Earshot timeline dependencies available.'
elif has_earshot; then
  say SKIP "Earshot base only: $detail. See $log."
else
  say SKIP "Earshot unavailable: $detail. See $log."
fi

step=7
"$vas" doctor >>"$log" 2>&1 || fail 'Fix the required dependency reported by vas doctor and rerun.'
say OK 'vas doctor passed.'

step=8
same_skill() { [ -r "$1/SKILL.md" ] && [ "$(cd -- "$1" && pwd -P)" = "$root" ]; }
register() {
  local base=$1 dest
  dest="$base/video-analysis-skill"
  if ! same_skill "$dest"; then
    if [ -e "$dest" ] || [ -L "$dest" ]; then
      fail "Another entry occupies $dest; preserve it and resolve the conflict."
    fi
    mkdir -p -- "$base" && ln -s -- "$root" "$dest" && same_skill "$dest" ||
      fail "Cannot register $dest; check permissions."
  fi
  grep -Eq '^name:[[:space:]]*video-analysis-skill[[:space:]]*$' "$dest/SKILL.md" ||
    fail "Missing skill name in $dest/SKILL.md."
}
[ -n "${HOME:-}" ] || fail 'Set HOME for the current user.'
case "$target" in both|codex) register "$HOME/.agents/skills" ;; esac
case "$target" in both|claude) register "$HOME/.claude/skills" ;; esac
say OK "Verified discovery entries ($target); CLI: $vas"
