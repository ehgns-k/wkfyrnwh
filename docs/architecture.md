# 구성

## 엔진과 과목 데이터

| 구분 | 위치 | 다른 과목에서 |
|---|---|---|
| 화면 | `시험대비/앱/web/` (data.js 제외) | 그대로 쓴다 |
| 실행 파일 | `시험대비/앱/shell/` | 이름만 바꿔 다시 빌드한다 |
| 빌드 도구 | `시험대비/앱/studykit/` | 그대로 쓴다 |
| 테스트 | `시험대비/앱/tests/` | 그대로 쓴다 |
| 과목 설정, 핵심 문항 목록, 빌드 스크립트 | `시험대비/앱/subject/` | 새로 쓴다 |
| 원고 | `시험대비/원고/` | 새로 쓴다 |
| 빌드 결과 | `시험대비/앱/web/data.js`, `app.json` | 빌드가 만든다 |

엔진 코드에는 과목 이름, 단원 이름, 문항 번호가 들어 있지 않다. 과목에 따라 달라지는 값은 `subject/config.py`의 `META`, `CHAPTERS`와 `subject/items.py`에서 `data.js`와 `app.json`으로 전달된다.

## 저장소 배치

```
자료구조 시험대비.exe      실행기. 같은 이름의 앱을 시험대비\앱에서 찾아 실행한다
Update.bat                git pull
docs/                     이 문서들
수업자료/                  수업 PDF와 예제 C 파일 (Chapter03 ... Chapter09, 기타)
수행평가/
시험대비/
  원고/                    핵심 요약, 예상 문제, 해설, 코드 빈칸 (마크다운)
  img/                     원고 그림
  build/                   guide.md(만점 체크리스트 포함), 인쇄용 완성본 만들기
  anki/                    Anki 덱 (카드 원본 cards.py와 만들기 스크립트)
  자료구조 2회고사 완성본.md, .pdf
  앱/
    자료구조 시험대비.exe, *.dll, runtimes/   실행 파일과 WebView2 라이브러리
    app.json               실행 파일 설정 (빌드가 만든다)
    web/                   화면
    shell/                 실행 파일 소스
    studykit/              빌드 도구 (Python)
    subject/               과목 데이터와 빌드 스크립트
    tests/                 테스트
```

## 실행 흐름

1. 최상위의 실행기가 `시험대비\앱\<자기와 같은 이름>.exe`를 실행한다.
2. 앱 실행 파일(WinForms + WebView2)이 `app.json`에서 창 제목과 기록 폴더 이름을 읽는다.
3. `web/` 폴더를 `https://app.local/`로 연결해 `index.html`을 연다. 실행할 때마다 디스크 캐시를 비우므로 `git pull`로 받은 화면 파일이 바로 반영된다.
4. 백업 파일이 있으면 화면 스크립트보다 먼저 `window.__BACKUP`으로 넣어 둔다.
5. 화면은 `data.js`(과목 데이터), `ccanon.js`, `judge.js`, `app.js`, `mock.js` 순서로 읽고 홈 화면을 그린다.

브라우저에서 `web/index.html`을 바로 열어도 동작한다. 이때는 백업 파일과 컴파일러 채점만 빠진다.

## 화면 스크립트

| 파일 | 역할 |
|---|---|
| `ccanon.js` | C 식을 표준형으로 바꿔 같은 뜻인지 비교한다 |
| `judge.js` | 실행 파일과 메시지를 주고받아 컴파일러 채점을 요청한다 |
| `app.js` | 학습 기록, 복습 일정, 채점, 홈·문항·마침 화면, 키 처리 |
| `mock.js` | 모의고사 응시, 제출 뒤 채점, 결과와 문항 다시 보기 |
| `app.css` | 화면 모양 (어두운 테마 기본, 시스템 설정 따름) |

모듈이나 빌드 단계 없이 `index.html`의 순서대로 읽는다.

## 실행 파일과 화면 사이의 메시지

| 방향 | 메시지 | 뜻 |
|---|---|---|
| 화면 → 실행 파일 | `save:<json>` | 학습 기록 백업 |
| | `fullscreen` | 전체 화면 전환 |
| | `openBackup` | 백업 폴더 열기 |
| | `judge-hello` | 컴파일러 채점 준비 확인 |
| | `judge:<id>\n<소스>` | 소스를 컴파일해 실행 |
| 실행 파일 → 화면 | `{type:"judge-ready", ok, name}` | 쓸 수 있는 컴파일러 |
| | `{type:"judge", id, stage, out}` | 실행 결과. stage는 ok, compile, timeout, crash, host |

## 학습 기록

- 화면의 `localStorage`에 `META.storageKey` 이름으로 저장한다. 바뀐 내용은 잠시 모았다가 쓴다.
- 실행 파일은 같은 내용을 `%LOCALAPPDATA%\<dataFolder>\backup\state.json`에 쓰고 날짜별 사본을 14개까지 둔다.
- 시작할 때 둘 중 더 최근 것을 쓴다. 저장소 안에는 아무것도 쓰지 않으므로 `git pull`과 관계없이 기록이 남는다.
- `storageKey`와 `dataFolder`를 바꾸면 기존 기록을 읽지 못한다. 과목마다 처음 한 번 정하고 바꾸지 않는다.

기록의 구조(`app.js`의 `fresh()`):

| 항목 | 내용 |
|---|---|
| `v` | 기록 형식 번호(2). 이전 형식이면 시험일만 가져오고 새로 시작한다 |
| `examDate` | 시험일 |
| `items` | 문항 id별 `{box, due, n, miss, last, at}`: 상자, 다음 복습 시각, 푼 횟수, 틀린 횟수, 마지막 결과, 마지막 시각 |
| `accept` | 학생이 '내 답도 맞음'으로 인정한 답. 키는 `문항id:칸번호` |
| `ses` | 진행 중인 연습 세션 `{ids, pos, first, vals}`: 문항 순서, 현재 위치, 처음 푼 결과, 쓰던 답. 끝나면 null |
| `mock` | 모의고사 회차 번호별 `{best, last, at}`: 최고 점수, 최근 점수, 시각 |
| `saved` | 저장 시각. localStorage와 백업 중 최근 것을 고를 때 쓴다 |
