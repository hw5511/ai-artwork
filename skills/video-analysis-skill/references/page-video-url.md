# 페이지에서 영상 주소 찾기 (스크립트로 영상이 열리는 페이지)

`vas fetch`는 yt-dlp가 지원하는 사이트와 공개 HTML의 `video`/`source`/`og:video` 주소를 처리해요. 수상작 소개 페이지처럼 영상이 스크립트로 붙는 페이지는 `status.json`에 「page URL has no downloadable video」가 나와요. 그때 에이전트가 직접 영상 주소를 찾는 방법이에요. 접근 제한이나 로그인을 우회하지 않고, 공개된 페이지가 스스로 불러오는 주소만 써요.

## 찾는 순서

1. 페이지 HTML을 받아요: `curl -sL -A "Mozilla/5.0" "<페이지 주소>" -o page.html`. 서버가 `Accept` 헤더에 따라 JSON이나 HTML을 돌려주는 경우가 있어서, JSON이 오면 `-H "Accept: text/html"`을 붙여 다시 받아요.
2. 페이지 안에서 영상 주소를 만드는 단서를 찾아요: `.mp4`, `data-name`, `data-type`, `openFiles`, `filePathName`, `source`. 값이 `2026/w19987/w19987.mp4` 같은 경로이면 스크립트가 어떤 앞부분 주소를 붙이는지 같은 `<script>`에서 읽어요.
3. 앞부분 주소와 경로를 합쳐 영상 주소를 만들고 `curl -sI "<영상 주소>"`로 `200`, `content-type: video/mp4`, `content-length`를 확인해요.
4. 한 페이지에 영상이 여럿이면 제목·길이·용량으로 분석할 것을 고르고, 고른 이유를 `analysis.md`에 적어요(예: 본편 15초 한 편).
5. 파일로 내려받아 `vas all <파일>`을 실행해요(`curl -L -o`). 용량이 크면(100MB 이상) 디스크를 먼저 확인해요.
6. 그래도 주소를 못 찾으면 브라우저 개발자 도구의 Network 탭에서 영상 요청 주소를 알려 달라고 학생에게 부탁해요. 추정한 주소로 분석을 만들지 않아요.

## 예: 대한민국광고대상 수상작 페이지

수상작 페이지(`https://adawards.ad.co.kr/annual/winners/<번호>`)는 영상 파일 정보를 `data-name="2026/w19987/w19987.mp4"` 속성으로 두고, 페이지 스크립트가 앞에 `https://adawards.ad.co.kr/data/entry/file/`을 붙여 재생해요(2026-12-23 확인). 그래서 영상 주소는 다음 모양이에요.

```
https://adawards.ad.co.kr/data/entry/file/2026/w19987/w19987.mp4
```

여러 영상이 있는 작품은 두 번째부터 이름 끝에 `-1`, `-2`가 붙어요(`w19991-1.mp4`). 이 주소는 사이트가 바뀌면 달라질 수 있으니 쓰기 전에 3번의 `curl -sI`로 확인해요. 영상 저작권은 광고주와 제작사에 있으니 분석용으로만 받고, 결과물(`analysis.md`)에는 영상 파일을 싣지 않고 타임코드와 설명만 적어요.
