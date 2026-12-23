# 에이전트용 설치 절차

설치를 요청받으면 아래 순서대로 작업할 컴퓨터에서 직접 실행합니다. 학생에게 명령을 복사하거나 실행하라고 하지 않습니다. OS나 패키지 관리자가 승인 화면을 띄우면 학생은 그 화면에서만 승인합니다. 관리자 권한으로 에이전트 전체를 실행하거나 실행 정책, 조직 정책 및 저장소 접근 제한을 우회하지 않습니다.

## 1. 저장소 받기

스킬은 공개 저장소 `hw5511/ai-artwork`의 `skills/video-analysis-skill` 폴더에 있습니다(로그인 필요 없음). 저장소 전체는 크므로 이 폴더만 받습니다. 받는 폴더는 임시 폴더가 아닌 사용자 소유 위치(예: 홈 아래 `video-analysis-skill-src`)에 둡니다.

```text
git clone --depth 1 --filter=blob:none --sparse https://github.com/hw5511/ai-artwork.git <영구-받기-폴더>
git -C <영구-받기-폴더> sparse-checkout set skills/video-analysis-skill
```

이후 **스킬 루트 = `<영구-받기-폴더>/skills/video-analysis-skill`** 이고, 아래 설치 스크립트는 이 폴더에서 실행합니다. Git이 없으면 https://github.com/hw5511/ai-artwork/archive/refs/heads/main.zip 을 내려받아 압축을 풀고 그 안의 `skills/video-analysis-skill` 폴더를 사용자 소유 위치로 옮깁니다(약 400MB). 같은 받기 폴더를 다시 쓸 수 있지만 다른 설치나 수정 중인 파일을 덮어쓰지 않습니다. 스킬 루트에 `SKILL.md`, `INSTALL.md`, `pyproject.toml`, `scripts/`가 함께 있는지 확인합니다.

## 2~8. 설치 스크립트 실행

스킬 루트에서 현재 사용 중인 클라이언트에 맞는 옵션으로 직접 실행합니다. 둘 다 쓰면 대상 옵션을 생략해도 됩니다. 활성화 스크립트를 실행하거나 전역 Python에 패키지를 설치하지 않습니다.

| OS | 실행 예시 | 계획만 출력 |
|---|---|---|
| Windows PowerShell 5.1+ | `powershell.exe -NoProfile -File .\scripts\install.ps1 -Target Codex` | `-DryRun` |
| macOS·Linux | `bash scripts/install.sh --target codex` | `--dry-run` |

PowerShell 스크립트 내용을 스크립트블록으로 실행할 때는 `-SkillRoot <스킬 루트 절대 경로>`를 전달합니다. 파일로 실행할 때는 스크립트 위치에서 스킬 루트를 찾습니다.

Claude Code에 설치할 때는 `-Target Claude` 또는 `--target claude`를 씁니다. 각 단계의 `OK` 또는 사유가 설명된 `SKIP`을 확인합니다. 필수 단계가 `FAIL`이면 중단된 단계와 출력된 로그를 보고 가능한 조치를 직접 한 뒤 다시 실행합니다. 드라이런은 설치나 등록을 검증하지 않습니다.

| 단계 | 실행과 확인 | 막힐 때 |
|---|---|---|
| 2. Python | `py -3 --version` 또는 `python3 --version`으로 3.10 이상을 찾습니다. Windows는 `winget install --id Python.Python.3.12 --exact --source winget --scope user`, macOS는 `brew install python@3.12`, Debian·Ubuntu 계열은 `sudo apt-get update` 후 `sudo apt-get install -y python3 python3-venv`를 사용하고 다시 버전을 확인합니다. | WinGet, Homebrew 또는 apt가 없거나 Python이 여전히 3.10 미만이면 승인된 패키지 경로를 확인하고, 없으면 중단합니다. 출처 동의가 필요하면 해당 패키지 관리자 화면을 보이게 하고 학생이 검토하도록 합니다. |
| 3. 가상 환경 | 선택한 Python에서 `-m venv .venv`를 실행합니다. Windows는 `.venv\Scripts\python.exe`, macOS·Linux는 `.venv/bin/python`을 직접 실행해 버전, 가상 환경 여부, pip를 확인합니다. | Linux에서 ensurepip가 없으면 사용 중인 Python에 맞는 venv 패키지를 설치하고 재시도합니다. 다른 파일이나 링크가 `.venv`를 차지하면 덮어쓰지 않습니다. |
| 4. 패키지 | 가상 환경 Python으로 `-m pip install .`, `-m pip check`를 실행하고 yt-dlp·faster-whisper·Pillow import와 가상 환경의 `vas --help`를 확인합니다. 확인된 설치는 다시 사용합니다. | 로그에서 패키지 저장소 연결, Python 버전과 CPU 아키텍처를 확인합니다. OS가 설치를 막으면 우회하지 않습니다. |
| 5. FFmpeg | `ffmpeg -version`과 `ffprobe -version`을 실행합니다. 없으면 `winget install --id Gyan.FFmpeg --exact --source winget`, `brew install ffmpeg`, 또는 `sudo apt-get install -y ffmpeg`로 설치하고 두 명령을 다시 확인합니다. | 설치 후 새 터미널의 PATH를 읽거나 현재 프로세스에 패키지 관리자가 만든 경로를 반영합니다. OS 승인이 필요하면 해당 설치 화면에서만 받습니다. |
| 6. earshot | 이미 CLI 또는 모듈로 잡히면 재사용합니다. 없다면 Git이 있을 때 가상 환경 Python으로 `-m pip install "earshot @ git+https://github.com/Leonxlnx/earshot"`를 시도합니다. 신뢰하는 로컬 소스가 있으면 `-EarshotSource <폴더>` 또는 `--earshot-source <폴더>`를 사용할 수 있습니다. | 기본값으로 `earshot[listen]`을 시도합니다. venv 및 임시 폴더에 4GiB 이상 여유가 있어야 하고, 시작 전에 휠 다운로드 예상치(0.5~1.5GB, 최초 모델 별도)를 표시합니다. `-NoEarshotListen` 또는 `--no-earshot-listen`으로 생략할 수 있습니다. 설치가 안 되면 로그를 남기고 타임라인만 건너뜁니다. PyPI의 동명 패키지는 설치하지 않습니다. |
| 7. 진단 | 가상 환경의 `.venv\Scripts\vas.exe doctor` 또는 `.venv/bin/vas doctor`를 실행하고 종료 코드 0을 확인합니다. | 필수 패키지나 ffmpeg·ffprobe가 누락되면 그 단계만 고치고 재시도합니다. earshot 부재 자체는 실패가 아닙니다. |
| 8. 등록 | Codex는 `~/.agents/skills/video-analysis-skill`, Claude Code는 `~/.claude/skills/video-analysis-skill`입니다. 이미 그 위치에 설치했으면 그대로 쓰고, 아니라면 Windows의 디렉터리 정션 또는 macOS·Linux의 심볼릭 링크를 설치 폴더로 연결합니다. 대상 위치의 `SKILL.md`에서 `name: video-analysis-skill`을 확인합니다. | 기존에 다른 폴더를 가리키는 항목은 덮어쓰지 않습니다. 폴더 확인 뒤에 실제 클라이언트의 다음 세션도 확인합니다. |

등록 뒤 Codex의 스킬 목록(`/skills` 또는 입력창의 `$` 메뉴), Claude Code의 `/video-analysis-skill` 자동완성에서 이름을 확인합니다. 현재 세션에서 안 보이면 같은 컴퓨터·계정에서 새 세션을 열고 다시 확인합니다. 해당 클라이언트를 제어할 수 없으면 파일 수준 등록까지만 확인했다고 알립니다. 스크립트의 성공 메시지는 클라이언트 UI를 봤다는 뜻이 아닙니다.

분석 명령은 스킬 폴더가 아니라 **영상 작업 폴더**에서 실행하고, 등록된 스킬 폴더 아래 가상 환경의 `vas` 절대 경로를 사용합니다. WinGet 직후라면 새 프로세스에서 먼저 `vas doctor`를 다시 확인합니다. 시스템 PATH에 `vas`를 전역 등록할 필요는 없습니다.

공식 참고: [Codex 발견 경로](https://developers.openai.com/codex/skills), [Claude Code 스킬](https://code.claude.com/docs/en/skills), [earshot 설치](https://leonxlnx.github.io/earshot-site/).
