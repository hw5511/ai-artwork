# 2회차 레퍼런스와 30초 세로 쇼츠

## 합친 내용

- `dot/aa-genmethods`에서 분기해 `dot/aa-s180`과 `dot/aa-s3v2`의 이력을 합쳤습니다.
- 2회차는 **레퍼런스 실습 → 이미지·영상 업스케일 → 30초 세로 쇼츠** 순서입니다. Pinterest에서 [검색어]를 찾고 [스타일 이름]의 참조 이미지 4~5장을 작업 폴더에 저장하는 일부터, 분석·`style.txt` 작성·콘셉트 이미지 세 장 생성까지 Codex의 `@브라우저` 요청 한 번으로 이어갑니다. 소재는 확정하지 않았습니다.
- `art-2-upscale.json`은 바꾸지 않았습니다. 기존 실습 프롬프트가 `krea2_sample.png`와 `best_720p.mp4`를 입력으로 요구합니다. 이 두 파일은 새 2회차의 앞 단계에서 같은 이름으로 생성되지 않으므로, 실습 전에 이전 회차 결과나 강사 제공 원본을 해당 이름으로 준비해야 합니다.
- 쇼츠 실습의 기존 `art-3-*` ID, JSON, 미디어 경로를 유지했습니다. 2회차 목록에 등록돼 화면에서는 2회차로 표시됩니다. 설치 → 주제 → 샷·대본 → 배경음·효과음 → 캐릭터·배경·스티커 → Remotion → 완성 영상 순서는 그대로입니다. 영상 분석 스킬은 별도 PR #1(옛 저장소, 12-23 삭제)에서 검토 대기 중이었습니다 — 지금은 이 저장소 skills/video-analysis-skill.
- 3회차 제목은 **3회차 (내용 정하는 중)**이며 파트가 없습니다. 4회차 이후 파일과 번호는 바꾸지 않았습니다.

## Krea 2 보관

`art-2-krea2.json`을 원문 그대로 `web/src/content/parts/_archive/`로 옮겼습니다. 1회차 Krea 2 텍스트→이미지 실습과 중복을 피한다는 결정에 따릅니다. 이번 기준 브랜치의 1회차에는 범용 이미지 생성 안내와 Krea 2 추가 위치 계획만 있어, 새 1회차 실습과 아래 자료의 세부 중복까지는 확인할 수 없습니다. 아래 내용과 이미지 파일은 옮기거나 삭제하지 않았습니다.

| 기존 슬라이드 | 이미지·설명 |
| --- | --- |
| `art-2-krea2-1` | `web/public/shots/s2/comfy-krea2-templates.jpg`: 노드 그래프를 유지한 템플릿 검색, 텍스트 생성과 이미지 스타일 참조 템플릿의 차이 |
| `art-2-krea2-2` | `web/public/shots/s2/krea2-styles-clothed.jpg`: 같은 인물·구도에서 실사는 창가 빛과 옷감, 일러스트는 선과 색을 비교 |
| `art-2-krea2-3` | `web/public/shots/s2/codex-krea2.png`: `reference_apple_portrait.png`와 `style.txt`를 쓰는 로컬 Comfy CLI 요청, 흰 니트 인물·창가·커피 예시와 `krea2_sample.png` 저장 |

## 촬영팀 인계

[CHANGES-s180.md](CHANGES-s180.md)와 [CHANGES-s3v2.md](CHANGES-s3v2.md)의 촬영 항목을 합쳤습니다. 기존 경로를 바꾸지 않아 쇼츠가 2회차에 표시되어도 파일은 `shots/s3/`에 둡니다. 발간에 필요한 새 미디어 10개와 유지하는 수달 예시 3개입니다.

| 슬라이드 ID | 파일명 | 실제 캡처·결과 요건 |
| --- | --- | --- |
| art-2-ref-4 | `web/public/shots/s2/reference-pinterest-search.png` | Codex의 @브라우저 Pinterest [검색어] 검색, 실제로 작업 폴더에 저장한 이미지 4~5장과 출처 기록 |
| art-2-ref-2 | `web/public/shots/s2/reference-gpt-analysis.png` | 저장한 이미지들의 색감·빛·질감·구도·소품 비교, 실제 콘셉트 프롬프트와 style.txt |
| art-2-ref-5 | `web/public/shots/s2/reference-concept-results.png` | 실제 생성된 concept-01.png, concept-02.png, concept-03.png 나란히 비교 |
| art-3-skills-1 | `web/public/shots/s3/s3v2-skills.png` | 한 번의 Codex 설치 요청과 세 스킬 인식·실행 점검 결과. 설치 미완료를 성공처럼 표시하지 않습니다. |
| art-3-plan-1 | `web/public/shots/s3/s3v2-topic.png` | 주제 후보 3개와 한 줄 훅, 학생 선택 및 실제 topic.md 생성 화면 |
| art-3-plan-2 | `web/public/shots/s3/s3v2-shots-script.png` | 같은 주제의 shots.md(샷·길이·필요 이미지)와 script.md(시간·장면·화면 글자·소리), 총 30초 검증 화면 |
| art-3-music-2 | `web/public/shots/s3/s3v2-music-result.png` | Comfy CLI 로컬 음악 생성 결과와 music.wav 저장·30초 길이 확인 |
| art-3-sound-1 | `web/public/shots/s3/s3v2-sfx-result.png` | earshot 후보 듣기 후 선택한 실제 효과음 2~4개, 파일명·출처·시점 확인 |
| art-3-short-1 | `web/public/shots/s3/character-sheet.png` | **기존 유지**: 같은 노란 목도리 수달의 여러 포즈 시트 예시 |
| art-3-short-2 | `web/public/shots/s3/cropped-poses.png` | **기존 유지**: 수달의 분리된 포즈별 PNG 예시 |
| art-3-short-3 | `web/public/shots/s3/background-stickers.png` | **기존 유지**: 수달 쇼츠의 배경과 분리된 소품 스티커 예시 |
| art-3-short-5 | `web/public/shots/s3/s3v2-remotion-timeline.png` | 실제 샷·글자·시트 이미지·음악·효과음 타임라인과 30초 세로 MP4 렌더 결과 |
| art-3-edit-2 | `web/public/shots/s3/s3v2-otter-short.mp4` | 기존 수달 예시 재료로 만든 실제 30초 세로 완성 영상. 화면·소리 정상 재생 확인 |

이번 통합의 전후 화면은 지시대로 촬영하지 않았습니다. 이전 브랜치에서 합쳐진 검토 이미지는 당시 검토용이며, 이 통합판의 화면으로 대체하지 않습니다. 공개 캡처에는 개인 경로와 로그인 정보가 보이지 않게 해 주세요.

## 검수

- `cd web && npm run build` 통과. `/ai-artwork/` 경로의 실제 빌드에서 1920×1080, 390×844로 2회차 26장 및 복사 버튼 11개를 확인했습니다. 두 화면 크기에서 가로 넘침과 스크립트 오류가 없었고 수달 예시 이미지 3장이 표시됐습니다.
- 회차 목록에서 3회차를 열면 제목과 준비 중 안내가 표시됩니다. 2회차 마지막 장의 다음 버튼은 준비 중인 3회차를 건너뛰어 4회차를 엽니다.
- 콘텐츠 검사: 기준 78건, 통합 뒤 92건. 예정 미디어 10개, 바뀐 복사 프롬프트와 보관한 이전 파트를 찾는 기존 이관 검사, 다른 회차의 미촬영 자료가 포함됩니다. 기존 검사나 미디어를 임의로 바꾸지 않아 현재 CI에서 콘텐츠 검사는 실패합니다.

## 리허설 반영 (2026-12-23, 본부 PC)

수강생처럼 새 작업 폴더에서 Codex 앱으로 2회차 요청을 처음부터 순서대로 보냈습니다. 예시 소재는 검색어 `cozy winter cafe illustration`, 스타일 「따뜻한 겨울 카페 일러스트」입니다. 결과 쇼츠는 `web/public/shots/s3/s3v2-example-short.mp4`(웹용 720×1280 축소본, 원본 1080×1920 30초)입니다.

### 고친 것

- `art-2-ref-4`: Pinterest는 로그인하지 않으면 검색 결과가 가려져 Codex가 멈춥니다. Codex 브라우저 창의 구글 로그인 버튼은 새 창이 열리지 않아, 이메일 로그인 안내를 설명 3번으로 넣었습니다.
- `art-2-upscale-3`: 실습 프롬프트가 새 2회차에서 만들지 않는 `krea2_sample.png`, `best_720p.mp4`를 요구했습니다. 앞 단계 결과인 `concept-01.png`와 1회차의 춤 영상을 쓰도록 바꾸고 다시 리허설했습니다.
- `art-3-edit-2`: 준비 중이던 수달 예시 영상 자리를 리허설에서 만든 30초 쇼츠로 채웠습니다(`s3v2-otter-short.mp4` → `s3v2-example-short.mp4`).
- 미디어 10개를 실제 리허설 화면으로 채웠습니다. `codex-upscale.png`는 새 프롬프트 화면과 같은 확대율 비교로 바꿨습니다.
- `web/scripts/migration-manifest.json`: 보관한 옛 2·3회차 파트 기준(옛 session2 step1~3, krea2, video-modes, session3 step1~9)을 빼고, 이번에 리허설한 2회차 복사 프롬프트를 새 기준으로 넣었습니다. 2회차 관련 콘텐츠 검사 실패는 0건입니다(다른 회차의 기존 실패는 그대로).

### 남은 것

- 영상 분석 스킬(`hw5511/video-analysis-skill`(12-23 부터 `hw5511/ai-artwork` 의 `skills/video-analysis-skill` 로 옮김))은 기본 브랜치에 설치 파일이 없고 PR #1 브랜치에만 있습니다. 그대로면 수강생 설치가 실패합니다.
- 리허설 시간: 레퍼런스 26분, 스킬 3종 설치 36분(파이썬 패키지), 업스케일 SeedVR2 7B 첫 로딩 약 7분, Remotion 조립·렌더 약 20분. 수업 시간 배분에 반영이 필요합니다.
- 캐릭터 시트·배경·스티커 슬라이드는 「ComfyUI에서 직접 생성」 흐름입니다. 리허설에서는 Codex에 Comfy CLI 로컬 생성을 부탁해 진행했습니다.
- `[검색어]`, `[스타일 이름]` 칸은 소재가 정해지면 채웁니다.
