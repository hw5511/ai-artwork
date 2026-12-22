# SBS-179 · 1회차 Codex 첫 실습

기준: `dot/aa-genmethods` (`1abe4ad03e0fdde73a8e8f34ece49800bfc0bd26`). 생성 방식 6가지, 노드 그래프 실습, 다른 회차는 유지합니다.

## 변경

- `art-1-4-4`: 수업 폴더 이름을 아트웍으로 지정합니다.
- `art-1-5-folder`: CLI 설치 요청 직전, 아트웍 폴더를 만든 뒤 Codex가 해당 폴더에서 열렸는지 확인하는 화면을 추가합니다.
- `art-1-5-1~6`: 설치, 브라우저 로그인, 직접 인증, 인증 상태 확인, skill-creator로 현재 폴더에 스킬 생성 순서로 설명합니다. 새 설치 프롬프트를 요청 원문 그대로 복사 블록에 넣었습니다. 별도 스킬 생성 요청은 제거했습니다. 기존 링크·권한 확인 캡처는 중간 단계에만 사용합니다.
- `art-1-6-1~3`: 기존 머그잔·5초·720p 실습을 20대 남자 전신 이미지 → Comfy CLI LTX 2.5 I2V → 8초 춤 영상으로 바꿨습니다. 요청 원문 복사 블록은 첫 이미지 슬라이드 한 곳에 있고, 다음 슬라이드에서는 한 요청의 후속 작업을 확인합니다.
- 기존 모든 슬라이드 ID와 순서를 유지합니다. 새 폴더 슬라이드 한 장 때문에 그 이후 숫자 주소가 한 장씩 밀립니다.

## 실제 촬영·실습 결과 필요

기존의 다른 프롬프트나 머그잔 결과를 새 실습의 성공 화면으로 표시하지 않습니다. 다음 파일은 실제 수업 절차와 결과를 확보한 후 해당 경로에 저장합니다. 이미지를 새로 합성하거나 성공 출력을 꾸미지 않았습니다.

| 파일 (web/public/shots/s1/) | 슬라이드 | 촬영·생성할 내용 |
|---|---|---|
| `s179-codex-artwork-folder.png` | art-1-5-folder | 이름이 아트웍인 수업용 폴더를 Codex에서 연 실제 화면 |
| `s179-comfy-install-prompt.png` | art-1-5-1 | 새 요청 원문이 입력된 Codex 화면 |
| `s179-comfy-auth-skill-creator.png` | art-1-5-4 | 인증 상태 확인 뒤 skill-creator 실행 안내 |
| `s179-comfy-skill-file.png` | art-1-5-5 | 아트웍 폴더에 생성된 실제 SKILL.md |
| `s179-delegate-image.png` | art-1-6-1 | 새 요청 입력 및 전신 이미지 생성 단계 |
| `s179-delegate-video.png` | art-1-6-2 | 실제 LTX 2.5 I2V 생성 단계 |
| `s179-first-image.png` | art-1-6-3 | 위 실습에서 만든 전신 이미지 |
| `s179-first-video.mp4` | art-1-6-3 | 같은 이미지로 만든 8초 춤 영상 |

개인 경로, 계정 정보, 인증 코드는 촬영에서 가립니다. 원본 캡처·기존 미디어는 삭제하지 않았습니다.

## 검수

- 새 복사 문구는 사용자 제공 원문과 문자 단위로 일치합니다.
- 미디어는 실제 재촬영·생성이 필요한 상태입니다. 콘텐츠 검사에 해당 미디어 및 과거 리허설 프롬프트 해시가 남습니다. 기존 리허설 보존 기준은 새 실습을 실제로 다시 실행하기 전까지 변경하지 않습니다.
- `npm run build` 통과 (TypeScript + Vite, 2180 모듈).
- 콘텐츠 검사: 기준 브랜치 78건 → 변경 후 90건. 증가한 12건은 위 촬영 경로 8개와 의도적으로 수정·제거한 이전 리허설 프롬프트 4개입니다. 나머지 기존 검사 실패는 이번 작업 범위 밖입니다.

- 390px 화면의 관련 슬라이드(22~32)에서 가로 넘침이 없고 두 복사 버튼의 클립보드 원문 일치를 확인했습니다.
- 1920×1080 전체 화면 17쌍을 [docs/review/s179](docs/review/s179/)에 첨부합니다. 새 폴더 슬라이드에는 삽입 위치의 기존 CLI 설치 슬라이드가 변경 전 화면으로 대응합니다. 촬영 필요 화면은 뷰어의 기존 준비 중 표시입니다.

| 슬라이드 ID | 변경 전 | 변경 후 |
|---|---|---|
| art-1-4-4 | [전](docs/review/s179/art-1-4-4-before.webp) | [후](docs/review/s179/art-1-4-4-after.webp) |
| art-1-5-1 | [전](docs/review/s179/art-1-5-1-before.webp) | [후](docs/review/s179/art-1-5-1-after.webp) |
| art-1-5-2 | [전](docs/review/s179/art-1-5-2-before.webp) | [후](docs/review/s179/art-1-5-2-after.webp) |
| art-1-5-3 | [전](docs/review/s179/art-1-5-3-before.webp) | [후](docs/review/s179/art-1-5-3-after.webp) |
| art-1-5-4 | [전](docs/review/s179/art-1-5-4-before.webp) | [후](docs/review/s179/art-1-5-4-after.webp) |
| art-1-5-5 | [전](docs/review/s179/art-1-5-5-before.webp) | [후](docs/review/s179/art-1-5-5-after.webp) |
| art-1-5-6 | [전](docs/review/s179/art-1-5-6-before.webp) | [후](docs/review/s179/art-1-5-6-after.webp) |
| art-1-6-1 | [전](docs/review/s179/art-1-6-1-before.webp) | [후](docs/review/s179/art-1-6-1-after.webp) |
| art-1-6-2 | [전](docs/review/s179/art-1-6-2-before.webp) | [후](docs/review/s179/art-1-6-2-after.webp) |
| art-1-6-3 | [전](docs/review/s179/art-1-6-3-before.webp) | [후](docs/review/s179/art-1-6-3-after.webp) |
| art-1-1-cover | [전](docs/review/s179/art-1-1-cover-before.webp) | [후](docs/review/s179/art-1-1-cover-after.webp) |
| art-1-2-cover | [전](docs/review/s179/art-1-2-cover-before.webp) | [후](docs/review/s179/art-1-2-cover-after.webp) |
| art-1-3-cover | [전](docs/review/s179/art-1-3-cover-before.webp) | [후](docs/review/s179/art-1-3-cover-after.webp) |
| art-1-4-cover | [전](docs/review/s179/art-1-4-cover-before.webp) | [후](docs/review/s179/art-1-4-cover-after.webp) |
| art-1-5-cover | [전](docs/review/s179/art-1-5-cover-before.webp) | [후](docs/review/s179/art-1-5-cover-after.webp) |
| art-1-6-cover | [전](docs/review/s179/art-1-6-cover-before.webp) | [후](docs/review/s179/art-1-6-cover-after.webp) |
| art-1-5-folder | [전](docs/review/s179/art-1-5-folder-before.webp) | [후](docs/review/s179/art-1-5-folder-after.webp) |
