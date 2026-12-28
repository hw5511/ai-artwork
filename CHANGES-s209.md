# CHANGES-s209: 4~6회차 재구성 (SBS-209)

## 4회차 윈터베리 광고 완성

3회차가 시트 뽑기까지 진행돼서, 남은 단계로 광고 한 편을 끝내는 회차로 바꿨습니다.
프롬프트 정본은 `E:/wi-data/projects/artwork-s2/session34-prompts-draft.md` 이고, 문구를 바꾸지 않고 그대로 옮겼습니다.

| 파트 | 프롬프트 정본 |
| --- | --- |
| art-4w-keyvisual | 「3부 통째 프롬프트 B」 끝 문단 |
| art-4w-conti | 「4부 통째 프롬프트」 |
| art-4w-magi | 「3-40」 |
| art-4w-review | 「4-3」 · 「4-5」 |
| art-4w-final | 「4-8」 |

결과 장의 그림은 12-28 리허설 결과(`rehearsal-1228/아트웍-3회차/`)에서 가져왔습니다. 수업 결과물을 받으면 교체합니다.

## 그림 없음 (리허설 결과가 아직 없는 화면)

리허설이 무드 필름까지만 진행돼서 아래 화면은 결과가 없습니다. 뷰어에는 「화면 자료 준비 중」으로 보입니다.

| 경로 | 담을 화면 | 슬라이드 |
| --- | --- | --- |
| web/public/shots/s4w/magi-shot.mp4 | MAGI-2 Reference to Video 결과 숏 하나 | art-4w-magi-2 |
| web/public/shots/s4w/cut-audit.png | footage 컷과 시트를 대조한 판정 표 | art-4w-review-2 |
| web/public/shots/s4w/regen-before-after.png | 다시 만든 컷의 교체 전후 비교 | art-4w-review-3 |
| web/public/shots/s4w/final-compare.mp4 | Remotion 최종본과 레퍼런스 비교 영상 | art-4w-final-2 |
| web/public/shots/s5k/kling45-draft.mp4 | Kling 4.5 480p 초안 | art-5k-kling-3 |
| web/public/shots/s6b/blender-connect.png | Blender 연결 뒤 장면 물체 목록 요약 | art-6b-flow-3 |
| web/public/shots/s6b/scene-build.png | 장면 정면 · 위 · 카메라 시점 렌더 세 장 | art-6b-assets-2 |
| web/public/shots/s6b/shot-board.png | 샷마다 가운데 프레임을 모은 shot_board.png | art-6b-camera-2 |
| web/public/shots/s6b/blender-final.mp4 | 블렌더 렌더를 이은 최종 영상 | art-6b-render-2 |

## 5회차 숏드라마와 Kling 4.5 애니메이션

- 숏드라마 파트 14개 중 7개를 남겼습니다: art-5-reference, art-5-draft, art-5-sheets, art-5-queue, art-6-review, art-6-repair, art-6-edit.
- 뺀 7개는 `web/src/content/parts/_archive/` 로 옮겼습니다: art-5-writer, art-5-confirm, art-5-dialogue, art-6-sound, art-6-hero, art-6-export, art-6-feedback.
- Kling 파트 2개(art-5k-style, art-5k-kling)는 열린 PR #33(worker/aa-s56-1223)의 art-6k-style, art-6k-kling 에서 가져왔습니다.
  출처가 정본 문서나 실측 기록이 아닌 숫자(초당 크레딧, 공개 날짜, 길이 범위, 프레임 수, 14일)는 뺐습니다. 복사 프롬프트 2개는 PR #33 문구 그대로이고 리허설 전입니다.

## 6회차 블렌더로 영상 완성

- 프리비즈 → 참조 영상 방식 대신 블렌더 렌더를 최종 화면으로 쓰는 회차로 새로 썼습니다(art-6b-flow, art-6b-assets, art-6b-camera, art-6b-render).
- 카메라 무브 기준표는 PR #33 art-5p-design 에서 숫자를 뺀 것입니다. 복사 프롬프트 4개는 새로 썼고 리허설 전입니다.
- NVIDIA Omniverse USD 무료 팩은 소개만 합니다. MDL 재질의 블렌더 호환은 확인 중입니다.
- 옛 「준비 중」 파트 art-5p-intro, art-6k-intro 는 `_archive/` 로 옮겼습니다.
