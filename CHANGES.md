# 생성 방식과 ComfyUI 실습 화면

## 생성 방식

- `web/src/content/parts/art-1-3.json`: `art-1-3-1`에서 I2I를 빼고 T2I와 Image Edit만 남겼습니다. 영상의 T2V·I2V·FLF2V·R2V는 그대로입니다.
- 파트 제목을 **생성 방식 6가지**로 바꿨습니다. 목차와 파트 표지는 이 제목을 자동으로 읽습니다. 활성 회차·파트 JSON에 다른 I2I 목록은 없었습니다. 인페인팅은 다시 넣지 않았습니다.

## 앱 모드 전환 안내 검수

| 위치 | 변경 및 기존 이미지 확인 |
| --- | --- |
| `art-1-1.json` 파트 요약 | 앱 목록 소개를 노드 그래프 실습 안내로 바꿨습니다. |
| `art-1-1-2` 제목·설명·링크 라벨 | 시작 화면에서 ComfyUI를 열고 노드가 연결된 격자에서 실습합니다. `/shots/s1/comfy-app-home.png`는 노드 화면이 아닌 Cloud 시작 화면입니다. |
| `art-1-1-3` 제목·설명 | Apps 목록 대신 노드 그래프로 열 템플릿을 고르는 흐름을 안내합니다. `/shots/s1/comfy-app-list.png`는 이전 Apps 목록입니다. |
| `art-1-3-2` 제목·설명 | 이미지 앱 대신 이미지 생성·편집 템플릿을 안내합니다. `/shots/s1/image-apps.png`는 이전 이미지 앱 편집 화면입니다. |
| `art-1-3-5` 제목·설명 | 영상 앱 대신 노드 그래프에서 쓸 영상 템플릿의 입력을 안내합니다. `/shots/s1/video-apps.png`는 이전 영상 앱 편집 화면입니다. |
| `art-2-krea2-1` 설명·캡처 주소 | Krea를 검색한 뒤 노드 그래프로 작업한다고 명시했습니다. `/shots/s2/comfy-krea2-templates.jpg`는 실제 템플릿 검색 목록이므로 교체하지 않습니다. |

1회차 위 이미지 4개는 [CAPTURES-s1.md](docs/CAPTURES-s1.md)에 재촬영 대상으로 표시했습니다. 이미지 경로·파일과 실습 URL은 바꾸지 않았습니다. `app.comfy.org`는 접속 주소이며 앱 모드 사용 지시와는 다릅니다. 2회차 LTX·MiniMax·SeedVR2·RelayVSR 참조 이미지 역시 템플릿 검색 화면으로 확인했습니다. 기준 브랜치에 없는 `/shots/s1/comfy-template-size.png`는 실물을 확인하지 못했고 기존 촬영 목록에 그대로 두었습니다.

## 다음 두 파트 삽입 위치

새 슬라이드는 추가하지 않았습니다. 기존 ID와 링크를 유지하려면 후속 브랜치가 Krea 2 텍스트→이미지를 `web/src/content/parts/art-1-7.json` (`id: art-1-7`), Moss 이미지 편집을 `web/src/content/parts/art-1-8.json` (`id: art-1-8`)에 작성합니다. 함께 합칠 때 `web/src/content/sessions/artwork/step01.json`의 `parts` 배열을 `… art-1-3 → art-1-7 → art-1-8 → art-1-4 …` 순서로 등록합니다. 표지는 뷰어가 생성하므로 별도 슬라이드를 넣지 않습니다.

## 검수

- `web/`의 `npm run build` 통과.
- 기준 브랜치의 콘텐츠 검사 실패에는 미촬영 이미지와 이전 파트 보존 검사가 포함됩니다. 이번 변경은 기존 문제를 늘리지 않습니다.
- [1920×1080 전후 캡처](docs/review/aa-genmethods/)는 변경된 본문 슬라이드와 자동 목차가 바뀐 1회차 파트 표지를 포함합니다. 390px에서도 확인했습니다.
