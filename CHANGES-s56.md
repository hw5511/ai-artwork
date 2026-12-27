# CHANGES-s56: 5회차 블렌더 프리비즈 · 6회차 Kling 4.5 애니메이션 슬라이드 채움

기준 자료: SBS-180 조사 보고서 `20261222-aa-s56-research/REPORT.md` (시연 예시 설계, 7-1R 레퍼런스 후보, 5-2b DeokDi 화면 분석).
검토용 초안입니다. 아래 촬영과 리허설 전에는 배포하지 않습니다.

## 바뀐 것

- 5회차: `art-5p-ref` `art-5p-pick` `art-5p-design` `art-5p-previz` `art-5p-r2v` `art-5p-compare` `art-5p-repair` `art-5p-assemble` (파트 8개, 슬라이드 23장)
- 6회차: `art-6k-style` `art-6k-ref` `art-6k-sheets` `art-6k-r2v` `art-6k-kling` `art-6k-repair` `art-6k-layer` `art-6k-assemble` (파트 8개, 슬라이드 17장)
- 옛 「준비 중」 파트 `art-5p-intro` `art-6k-intro` 는 `web/src/content/parts/_archive/` 로 옮김
- `step05.json` `step06.json` 의 목표, 주제, 실습, 파트 목록 갱신

## 정한 것(우희 사마 12-23)

- 5회차: 회색 박스와 캡슐 인물, 카메라까지(캐릭터 모델링 안 함). 레퍼런스는 Atomic Blonde 계단 원테이크와 Blender Studio Charge 프리비즈.
- 6회차: R2V 멀티샷 하드컷이 기본이고 MiniMax가 하한선, 유료 R2V가 더 좋다는 기준. 고정이 필요한 샷만 배경, 인물, VFX를 따로 만들어 조립.

## 촬영이 필요한 곳 (콘텐츠 검사의 새 누락 10건)

| 경로 | 담을 화면 | 슬라이드 |
| --- | --- | --- |
| web/public/shots/s5p/blender-connect.png | 블렌더 연결 뒤 get_scene_info 결과와 장면 요약 | art-5p-previz-2 |
| web/public/shots/s5p/pose-sheet.png | 한 줄에 9명이 선 포즈 시트 렌더 | art-5p-previz-3 |
| web/public/shots/s5p/previz-smoke.png | 샷 보드(해상도 50%, 샷당 1프레임) | art-5p-previz-5 |
| web/public/shots/s5p/previz-full.mp4 | 샷을 이은 프리비즈 한 편(굽은 판) | art-5p-previz-6 |
| web/public/shots/s5p/minimax-r2v-node.png | Comfy Cloud MiniMax H3 R2V 템플릿에 Picture 1, 2, Video 1 연결 | art-5p-r2v-3 |
| web/public/shots/s5p/contact-sheet.png | 멀티샷을 샷별로 자른 대표 프레임 접촉 시트 | art-5p-repair-3 |
| web/public/shots/s6k/style-sheets.png | 인물 전신, 얼굴, 장소 시트 3장 | art-6k-sheets-2 |
| web/public/shots/s6k/anime-multishot.mp4 | 애니 스타일 R2V 멀티샷 결과 | art-6k-r2v-3 |
| web/public/shots/s6k/kling45-draft.mp4 | Kling 4.5 480p 초안 | art-6k-kling-3 |
| web/public/shots/s6k/layers-composite.png | 배경, 인물 셀, VFX를 조립한 고정 샷 1개 | art-6k-layer-3 |

## 재리허설이 필요한 곳 (실제로 돌려 본 적 없는 값)

1. MiniMax H3 R2V에 참조 영상(프리비즈)을 넣은 하드컷. 2샷 하드컷만 실증됐고 3샷 이상, 15초, 참조 영상 동시 입력은 기록이 없음 (art-5p-r2v-2, art-6k-r2v-2).
2. 프리비즈에 굽은 샷 번호와 렌즈 글자가 R2V 결과에 새는지. 그래서 참조는 깨끗한 판을 쓰도록 적었지만 시험하지 않음 (art-5p-r2v-2).
3. 학생 PC에서 `previz_rig.py` 실행, 스모크 렌더 시간, 전체 렌더 시간. 본부 PC는 노트북 GPU 실측뿐 (art-5p-previz).
4. 학생 PC에서 PySceneDetect 설치와 동작. 애니 셀 영상에서의 검출 정확도 미확인이라 프롬프트에 적은 시각을 1차로 쓰게 함 (art-5p-repair-2, art-6k-repair-1).
5. Kling 4.5 프리뷰의 계정 접근, 480p 초안과 Draft to Final 실제 흐름 (art-6k-kling).
6. Remotion으로 레이어 합성. ffmpeg overlay와 After Effects만 확인된 방법 (art-6k-layer-2).
7. 6회차 레이어 분리 1샷이 수업 시간 안에 되는지. 추정일 뿐 시연한 적 없음 (art-6k-layer).
8. 크레딧: 블록 1개 약 624, 6회차 후보 풀 약 1,221, Kling 4.5 15초 1,412. Comfy 요율표 기준이고 달러 환산은 역산값. 누구 계정으로 돌릴지 미정.

## 강사 준비가 필요한 곳

- Atomic Blonde 0:55~2:20 구간의 샷별 초, 카메라 이동, 인물 위치, 접촉 시각. 지금은 접촉 시트 8칸(12초 간격)으로 읽은 값이라 `art-5p-ref-2` `art-5p-design-3` 의 칸을 원본에서 직접 재서 채워야 함.
- `previz_rig.py` 배포 파일(movement-studio `archive/tools_legacy/archive/previz_legacy/previz_rig.py`). 공개 저장소에 넣어도 되는지는 우희 사마 판단. 지금 슬라이드는 「강사가 준 파일」이라고만 적음.
- Blender Studio Charge 영상의 라이선스와 프리비즈 파일 다운로드 조건 확인. 지금은 링크 재생만 가정.
- 영화 영상은 링크로만 재생하고 파일을 나누지 않는 것을 전제로 함. 수업에서 어디까지 재생할지는 우희 사마 판단.
- 시간 배분: 조사 보고서의 실습 순서는 회차당 180분이고 회차 길이는 2시간. 파트 요약의 분 표시가 합쳐서 5회차 155분, 6회차 175분이라 회차 길이와 안 맞음.

## 검사

- `node web/scripts/check-content.mjs`: 113건(main 103건 + 위 촬영 누락 10건). 새 파트에서 형식 오류 0건.
- `npm run build`: 이 변경 뒤에 다시 돌려 통과 확인(아래 PR 설명 참조).
