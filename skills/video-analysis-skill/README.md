# 영상 분석 스킬 (VAS)

광고, 숏폼 드라마, 쇼츠의 레퍼런스를 컷 단위로 분석하는 Codex·Claude Code용 스킬이에요. 영상 링크나 파일을 주면 Python CLI `vas`가 프레임, 컷, 전사, 소리 측정 결과를 만들고, 에이전트가 실제 화면과 타임코드를 확인해 연출 분석을 작성해요.

## 수강생에게 전달할 설치 요청 한 줄

> 이 링크의 영상 분석 스킬 설치해 줘 https://github.com/hw5511/ai-artwork/tree/main/skills/video-analysis-skill

Codex에 이 한 줄을 보내면 에이전트가 [INSTALL.md](INSTALL.md)를 따라 설치, 자체 진단, 스킬 등록을 진행해요. 학생은 OS가 띄운 승인 화면에만 응답해요. 공개 저장소(hw5511/ai-artwork)의 `skills/video-analysis-skill` 폴더라 GitHub 로그인 없이 받을 수 있어요.

## 사용 예시

장착한 에이전트에 영상 링크나 파일을 주면 돼요. 아래는 에이전트용 CLI 예시예요. `vas`는 스킬 폴더 안 가상 환경의 실행 파일을 뜻해요. 여러 입력을 한꺼번에 분석해요. 파일 경로에 공백이 있으면 따옴표로 감싸 주세요.

```sh
vas all "reference.mp4" "reference2.mp4"
vas all "https://example.com/video.mp4"
```

링크는 YouTube, Instagram, TikTok, X, Vimeo, 직접 MP4 링크 등 yt-dlp에서 처리 가능한 사이트가 대상이에요. 다운로드가 실패하면 그 사유를 기록하고 다음 영상으로 진행해요. 실제 다운로드 여부는 서비스의 접근 조건과 원본 상태에 따라 달라요. yt-dlp가 지원하지 않는 페이지에서는 HTML에 직접 공개된 영상 주소를 찾아 영상별 폴더에 저장해요. 찾지 못하면 MP4 주소나 파일을 요청해요.

필요한 단계만 실행할 수도 있어요.

| 명령 | 하는 일 |
|---|---|
| `vas fetch <url-or-file> [...]` | 링크를 내려받거나 로컬 영상 파일을 준비하고 정보를 저장해요. |
| `vas cuts <video>` | 장면 전환 후보를 검출해 컷 시작·끝·길이와 타임코드를 정리해요. |
| `vas sheets <video>` | 컷당 대표 프레임을 추출하고 한 칸이 480픽셀 이상인 4열 × 2행의 접촉 시트로 정리해요. |
| `vas transcript <video>` | 자동 전사와 단어·구간 타임스탬프를 생성해요. |
| `vas sound <video>` | WAV, 음량·무음 결과와 이용 가능한 earshot 분석을 생성해요. |
| `vas all <url-or-file> [...]` | 위 처리 단계를 차례로 실행하고 manifest와 자동 요약을 생성해요. |

`vas --help` 및 `vas <명령> --help`에서 세부 옵션을 확인해요. 처리된 단계는 다시 실행해도 기존 결과를 재사용하며, `--force`로 새로 분석할 수 있어요. 컷을 다른 설정으로 재검출했다면 `vas sheets`에도 같은 `--threshold`와 `--min-shot`을 넘겨 주세요. `vas all`은 해당 옵션을 두 단계에 함께 적용해요.

## 결과물

기본 저장 위치는 실행한 작업 폴더의 `video-analysis/<slug>/`이고 영상마다 별도의 폴더를 만들어요.

| 결과물 | 내용 |
|---|---|
| `info.json`, `status.json` | 영상 정보 및 처리 성공·실패 이유 |
| `cuts.json`, `cuts.csv` | 컷 번호·시작·끝·길이(초)·타임코드 |
| 접촉 시트, `frames/` | 전체 컷 탐색용 시트와 개별 원본 크기 PNG |
| `transcript.json`, `transcript.srt` | 구간·단어별 전사 타임스탬프 및 자막 |
| WAV·음량·무음·earshot 결과 | 음향 데이터와 시간 정보, earshot 이용 여부 |
| `manifest.json`, `summary.md` | 생성된 자료들의 경로 및 영상 길이·컷 리듬·음량·전사 단어 수·첫 3초 확인 자료 |

자동 요약은 연출 분석의 완성본이 아니에요. SKILL.md를 읽은 에이전트가 접촉 시트와 개별 프레임, 영상 원본, 전사 및 소리 결과를 확인하여 영상별 `analysis.md`를 작성해요. 화면이 충분히 확인되지 않았다면 관찰 한계를 표시해요.

## 분석 뒤에 읽을 문서

| 문서 | 내용 |
|---|---|
| [references/page-video-url.md](references/page-video-url.md) | 스크립트로 영상이 열리는 페이지에서 영상 주소를 찾는 방법 |
| [references/remotion-editing.md](references/remotion-editing.md) | 분석 결과로 영상을 만들 때 `ffmpeg`가 아니라 Remotion 프로젝트로 편집하는 순서, 바뀐 구간만 다시 렌더하는 방법 |
| [references/comfy-queue.md](references/comfy-queue.md) | Comfy 큐에 빨리 끝나는 작업부터 넣고, 기다리는 동안 미리 할 것을 정하는 순서 |
| [references/samples/](references/samples/README.md) | 대한민국광고대상 2026 수상작 3편 분석 견본 |

## 테스트

pytest를 별도로 설치하고 저장소 루트에서 테스트를 실행해요.

```sh
python -m pip install pytest
python -m pytest
```

테스트는 ffmpeg testsrc로 만든 짧은 임시 영상 등 로컬 자료로 실행해요. 실영상 다운로드나 외부 서비스 호출을 하지 않아요.

## 자료 이용

권한 있는 영상을 분석하고 다운로드에 실패하면 파일을 직접 요청해요. 분석은 컷표와 시간 근거 중심으로 전달하며 원본 영상이나 음원을 결과물에 복사해 배포하지 않아요.

## 참고한 공식 문서

- [yt-dlp 설치와 포맷 선택](https://github.com/yt-dlp/yt-dlp#format-selection)
- [faster-whisper CPU int8와 단어 타임스탬프](https://github.com/SYSTRAN/faster-whisper#usage)
- [FFmpeg ebur128](https://ffmpeg.org/ffmpeg-filters.html#ebur128)
- [earshot 타임라인](https://github.com/Leonxlnx/earshot#listen)
