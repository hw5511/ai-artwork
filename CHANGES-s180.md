# SBS-180 · 2회차 레퍼런스 추출 실습

기준: `dot/aa-genmethods`의 `1abe4ad03e0fdde73a8e8f34ece49800bfc0bd26`.

## 변경

- `art-2-ref`: 기존 레퍼런스 기반 시각 자료의 레이아웃과 그림을 유지하고, SVG 안의 LoRA 표현도 지웠습니다. LoRA 설명과 요약을 제거했습니다. Pinterest 검색 → 4~5장 저장 → GPT로 색감·빛·질감·구도·소품 분석 → 공통 콘셉트 프롬프트 작성 → 이미지 3장 생성 순서입니다. 분석용 및 생성용 복사 액션을 각각 넣었습니다.
- [스타일 이름], [검색어]와 레퍼런스·출력 이미지 예시는 아직 미정입니다. 기존 단일 사과 사진 예제를 이 새 실습의 확정 예시처럼 보여주지 않습니다.
- `step02.json`: 회차 목표·주제·실습 안내와 파트 순서를 새 구성에 맞췄습니다. `art-2-video-modes`를 활성 목록에서 빼고 JSON 원문 그대로 `web/src/content/parts/_archive/art-2-video-modes.json`으로 옮겼습니다. 시드 고정 주제도 해당 파트에 포함되어 함께 제외했습니다.
- `art-2-krea2`와 `art-2-upscale`은 정확히 그대로 보존했습니다.

## 미정 이미지 슬롯

실제 예시가 결정되면 다음 경로에 캡처를 추가합니다. 지금은 기존 뷰어의 미촬영 이미지 표시 상태를 사용하고 가상의 화면이나 생성 결과를 넣지 않습니다.

| 슬라이드 | 예정 경로 (web/public 아래) | 실제 자료 |
| --- | --- | --- |
| art-2-ref-4 | shots/s2/reference-pinterest-search.png | [검색어] 검색 결과와 선택한 4~5장 |
| art-2-ref-2 | shots/s2/reference-gpt-analysis.png | 실제 첨부 이미지 분석 결과와 콘셉트 프롬프트 |
| art-2-ref-5 | shots/s2/reference-concept-results.png | 실제 생성된 concept-01.png, concept-02.png, concept-03.png를 나란히 비교한 캡처 |

## 1회차 영상 파트에 없는 자료 (옮기지 않음)

`art-1-3`에는 네 영상 방식의 입력·결과 표와 이전 앱 화면이 있습니다. 다음 내용은 보관본에만 있고 이번 브랜치에서는 옮기지 않았습니다.

| 보관 슬라이드 | 추가 설명과 화면·파일 |
| --- | --- |
| art-2-video-modes-1, -2 | 방식별 로컬 모델 선택: LTX T2V/I2V/FLF2V, MiniMax R2V. Pika H3 Flex 44.5GB, FastH3 OmniRef 42.9GB라는 기존 자료 및 `/shots/s2/comfy-ltx25-templates.jpg`, `/shots/s2/comfy-minimax-r2v.jpg`. 수치 재검증 필요. |
| -7 | Comfy Cloud 대기열에서 짧은 영상부터 실행하고 대기 시간에 프롬프트를 준비하는 설명. |
| -5, -3, -6, -4 | 네 개 실습의 원문 복사 프롬프트 및 `/shots/s2/codex-t2v.png`, `codex-i2v.png`, `codex-flf2v.png`, `codex-r2v.png`; `/downloads/session2/s2-20261220/reference_apple_portrait.png`, `/downloads/session2/step2/minimax_first.png`, `minimax_last.png`, `minimax_subject.png`. |
| -8, -9 | 해상도 실측·프레임 비교: `/shots/s2/ltx-480p.mp4`, `ltx-720p.mp4`, `ltx-frame-sheet.jpg`. 실습 PC의 480p 13분 00초 / 720p 14분 11초 및 두 영상의 2초 이후 차이. |
| -10 | 720p와 시드 고정·빛 프롬프트 변경 비교 실습 원문, `/shots/s2/codex-fixed-seed.png`. |

## Krea 2 중복 여부

1회차의 예정 Krea 2 T2I 실습과 2회차 `art-2-krea2-1`(템플릿 검색 및 텍스트 생성), `-3`(CLI 생성 요청)은 텍스트→이미지 사용 단계에서 일부 겹칠 예정입니다. 새 1회차 파트는 기준 브랜치에 없으므로 정확한 중복 장수는 아직 판단할 수 없습니다. 2회차의 스타일 참조와 실사·그림체 비교(`-1`, `-2`), 스타일 추출 결과를 이용하는 `-3`은 심화 연습으로 구분 가능합니다. 현행 Krea 2 프롬프트는 기존 `reference_apple_portrait.png`와 `style.txt`를 요구하므로 유지 시 기존 자료(위 다운로드 경로)를 별도 제공하거나 소재 확정 뒤 프롬프트를 갱신해야 합니다. 요청에 따라 이번에는 Krea 2 파트나 해당 이미지 파일을 수정하지 않았습니다.

## 검수

- `cd web && npm run build` 성공. 기준과 수정본 모두 빌드했습니다.
- 활성 2회차 파트는 레퍼런스, Krea 2, 업스케일 세 개입니다. 보관본 Git blob은 원본과 동일하며 Krea 2 및 업스케일 파일은 수정하지 않았습니다.
- 1920×1080 전후 화면 19쌍(38장)은 `docs/review/aa-s180/`에 저장했습니다. 신규 슬라이드의 before는 기존 대응 단계, 삭제·보관 슬라이드의 after는 해당 파트를 빼고 이어지는 화면입니다. 보관한 파트는 업스케일 표지로 건너가는 모습으로 공통 비교했습니다. 390px 폭 7개 화면에서 가로 넘침이 없으며, 복사 액션 2개의 실제 클립보드 내용이 JSON 원문과 일치했습니다.
- 별도 콘텐츠 검사(`node web/scripts/check-content.mjs`)는 기준 78건, 수정 후 84건의 오류를 표시합니다. 추가 6건은 예정 이미지 3개, 교체한 원문 프롬프트·다운로드 링크 2건, 보관 파트에 대한 이전 마이그레이션 기준 1건입니다. 이미지·새 프롬프트 리허설이 확정되면 검사를 갱신해야 합니다. 콘텐츠 검사 규칙 자체는 바꾸지 않았습니다.
