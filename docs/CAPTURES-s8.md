# 8회차 캡처 목록

```text
경로 | 담을 화면 | 슬라이드 ID
web/public/shots/s8/repair-plan.png | 실제 연습본과 컷 번호·시작·끝 프레임을 적은 수정표 | art-8-repair-2
web/public/shots/s8/repair-generation.png | 승인된 컷 하나의 입력과 로컬 생성 결과 파일 | art-8-repair-3
web/public/shots/s8/repair-before-after.png | 같은 시각의 실제 수정 전후 프레임과 인접 컷 | art-8-repair-4
web/public/shots/s8/remotion-repair.png | Remotion 편집 사본에서 승인된 범위만 교체한 실제 화면 | art-8-repair-5
web/public/shots/s8/hero-credits.png | 동일 계정의 실행 전 잔액, 실행 후 잔액, 해당 작업 차감 기록. 계정 정보 가림 | art-8-hero-2
web/public/shots/s8/hero-comparison.png | 기존 컷과 유료 결과의 같은 시각 실제 프레임 | art-8-hero-3
web/public/shots/s8/sound-mix.png | Remotion의 실제 대사·음악·효과음 배치와 레벨 화면 | art-8-render-1
web/public/shots/s8/caption-check.png | 실제 프레임의 자막 위치와 대사 싱크를 확인하는 Remotion 화면 | art-8-render-2
web/public/shots/s8/upscale-compare.png | 같은 프레임의 업스케일 전후 실물 비교와 길이·프레임 수 확인 | art-8-render-3
web/public/shots/s8/final-work.mp4 | 실습에서 나온 완성 광고 또는 숏드라마. 공개 허락을 받은 영상만 사용 | art-8-render-4
web/public/shots/s8/board-stills.png | 최종 영상에서 실제 뽑은 시작·핵심·끝 프레임 모음 | art-8-board-1
web/public/shots/s8/case-board-final.png | 실제 최종 프레임과 RESULT가 반영된 케이스 보드 전체 | art-8-board-2
web/public/shots/s8/classroom-gpu.png | 강의실 PC의 실제 GPU 이름, 총·가용 VRAM. 수치 미정, 파일은 실측 후 추가 | art-8-local-1
web/public/shots/s8/classroom-local-run.png | 선택한 작은 로컬 템플릿의 실제 이름, 실행 상태, 실측 VRAM과 결과. 모델·수치 미정 | art-8-local-3
```

## 강의실 실측 후 채울 값

- GPU 모델명, 총·가용 VRAM, 선택한 로컬 템플릿, 실행 시간, 관측 VRAM: 미정.
- 검토 후보(모델 파일 표기): SeedVR2 3B 4.0GB, RelayVSR 5.2GB. 파일 크기는 실제 VRAM 요구량이 아니에요. 실측 후 후보 하나를 정해 `classroom-gpu.png`와 `classroom-local-run.png`에 남겨요.
