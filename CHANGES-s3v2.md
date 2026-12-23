# SBS-182v2 · 3회차 30초 세로 쇼츠

기준: `dot/aa-genmethods` (`1abe4ad03e0fdde73a8e8f34ece49800bfc0bd26`). 기존 15초안을 수정한 `dot/aa-s182`는 사용하지 않았습니다.

## 변경한 수업 순서

1. `art-3-skills`: earshot·Remotion·영상 분석 스킬의 설치와 실행 확인을 한 번에 Codex에 요청합니다.
2. `art-3-plan`: 주제 3개와 한 줄 훅을 논의한 뒤 확정한 주제를 `topic.md`에 저장합니다. 샷별 필요한 이미지와 길이를 `shots.md`, 시간·장면·화면 글자·소리의 30초 시간표를 `script.md`에 작성합니다.
3. `art-3-music`, `art-3-sound`: 내 주제에 맞춰 로컬 음악 모델로 가사 없는 30초 `music.wav`를 만들고, earshot으로 실제 후보를 들어 효과음 2~4개를 고릅니다. 파일명과 시점은 `sfx-plan.md`에 기록합니다.
4. `art-3-short`: 수달의 기존 이미지 세 장을 worked example로 유지합니다. 학생은 자신의 주제와 샷 목록으로 ComfyUI 노드 그래프에서 시트·배경·스티커를 직접 생성하고 포즈·스티커의 투명 PNG 정리를 Codex로 진행합니다.
5. `art-3-edit`: 기존 Remotion 편집 슬라이드 ID를 유지하면서 실제 재료와 30초 대본·샷 목록에 맞춰 9:16 MP4를 렌더링합니다. 완성 예시 영상 자리도 추가합니다.
6. `art-3-next.json`와 `art-3-voice.json`은 원문 그대로 `web/src/content/parts/_archive/`로 이동했습니다. 15초의 별도 음성 계획·한 번에 맡기기 슬라이드는 활성 목록에서 제외했습니다.

## 촬영팀 전달 사항

새 화면과 실제 결과 파일은 촬영팀이 추가합니다. 가짜 캡처·영상·출력 파일은 만들지 않았습니다. 아래 파일명은 모두 `web/public/shots/s3/` 기준입니다. 기존 그림 세 장은 수달 예시로 계속 사용합니다. 새 PNG·MP4 경로에는 현재 뷰어의 자료 준비 중 표시가 뜹니다.

| 슬라이드 ID | 파일명 | 실제 캡처·결과 요건 |
|---|---|---|
| art-3-skills-1 | s3v2-skills.png | 한 번의 Codex 설치 요청과 세 스킬 인식·실행 점검 결과. 설치 미완료를 성공처럼 표시하지 않습니다. |
| art-3-plan-1 | s3v2-topic.png | 주제 후보 3개와 한 줄 훅, 학생 선택 및 실제 topic.md 생성 화면 |
| art-3-plan-2 | s3v2-shots-script.png | 같은 주제의 shots.md(샷·길이·필요 이미지)와 script.md(시간·장면·화면 글자·소리), 총 30초 검증 화면 |
| art-3-music-2 | s3v2-music-result.png | Comfy CLI 로컬 음악 생성 결과와 music.wav 저장·30초 길이 확인 |
| art-3-sound-1 | s3v2-sfx-result.png | earshot 후보 듣기 후 선택한 실제 효과음 2~4개, 파일명·출처·시점 확인 |
| art-3-short-1 | character-sheet.png | **기존 유지**: 같은 노란 목도리 수달의 여러 포즈 시트 예시 |
| art-3-short-2 | cropped-poses.png | **기존 유지**: 수달의 분리된 포즈별 PNG 예시 |
| art-3-short-3 | background-stickers.png | **기존 유지**: 수달 쇼츠의 배경과 분리된 소품 스티커 예시 |
| art-3-short-5 | s3v2-remotion-timeline.png | 실제 샷·글자·시트 이미지·음악·효과음 타임라인과 30초 세로 MP4 렌더 결과 |
| art-3-edit-2 | s3v2-otter-short.mp4 | 기존 수달 예시 재료로 만든 실제 30초 세로 완성 영상. 화면·소리 정상 재생 확인 |

`art-3-music-1`은 기존 모델 비교표를 30초 실습에 맞춰 수정한 표이므로 화면 캡처가 필요하지 않습니다. 게시할 캡처는 개인 경로, 사이드바 제목, 로그인 정보 및 인증 코드를 가리고 원본 해상도로 보관합니다.

완성 영상 조사: 기준 브랜치의 추적 영상 파일 28개를 파일명·ffprobe 길이 및 크기·관련 설명서로 확인했습니다. `downloads/session5/demo/my-short.mp4`는 4회차 수업 클립을 편집한 영상이며, session6 예시는 건축 쇼츠입니다. `ai-artwork-report/videos/`는 별도 Richking 보고서 영상입니다. 완성 수달 영상은 찾지 못해 위 예정 파일을 지정했습니다. 다른 30초 영상인 session4의 park-30s.mp4 및 finished-ad.mp4도 4회차 광고 자료이므로 수달 완성본으로 넣지 않습니다. bookshop-short.mp4는 기존 프롬프트에서만 확인됩니다.

영상 분석 스킬: 요청하신 공식 저장소 링크를 프롬프트에 그대로 사용했습니다. 작업 시점 main은 아직 스킬 기능이 반영되지 않았습니다. 검증용 스킬은 별도 PR #1(옛 저장소 hw5511/video-analysis-skill, 12-23 삭제 — 스킬은 이제 이 저장소 skills/video-analysis-skill)의 `dot/vas-v1`에 있으므로 정식 설치가 가능해진 뒤 촬영하거나, 사용자가 허용한 검증용 브랜치에서 촬영합니다. 이 브랜치에서는 그 저장소를 변경하지 않았습니다.

## 검수

- `cd web && npm run build` 성공(TypeScript, Vite).
- 활성 파트 6개, 본문 11장 + 자동 표지 6장. 1920×1080 및 390×844에서 17개 슬라이드 경로, 가로 넘침 및 JS 오류 없음. 실제 브라우저 복사 버튼 9개 모두 JSON 원문과 일치. 기존 이미지 3개 로드 및 예정 자료의 안내 표시를 확인했습니다.
- `node web/scripts/check-content.mjs`: 기준 78건 → 변경 84건(기존 미촬영 음성 파일 오류 1건 제외, 새로 예약한 PNG/MP4 7건 추가). 기존 리허설 해시/이관 기준은 이번 소재 변경으로 새 리허설을 수행하지 않았으므로 수정하지 않았습니다. 촬영 전 현재 PR의 콘텐츠 검사 CI는 실패합니다.
- 전후 실제 화면 캡처는 요청에 따라 직접 촬영하지 않았습니다. 촬영팀이 채울 정확한 경로와 화면 요건을 위 표에 남겼습니다.
- main / integrate/artwork-1221 / gh-pages에는 커밋·머지·배포하지 않습니다.
