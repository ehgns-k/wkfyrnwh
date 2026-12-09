# web/data.js 구조

빌드가 `window.DATA = {...};` 한 줄로 쓴다. 화면은 이 객체만 읽는다. 원고 형식이 달라도 `subject/build.py`가 이 구조만 만들면 엔진은 그대로 동작한다.

```js
window.DATA = {
  meta: { title, window, storageKey, dataFolder },
  chapters: [ { id: "03", title: "순차 자료구조와 선형 리스트", items: ["P22", "b1", ...] } ],
  items: [ 문항, ... ],     // 핵심 문항(푸는 순서대로) 다음에 모의고사에만 있는 문항
  drill: ["P22", "b1", ...],   // 핵심 문항 id. 연습은 이 문항과, 기록이 생긴 모의고사 문항을 푼다
  mock: { sets: [ { title: "1회", ids: [30개], pts: { 문항 id: 배점 } } ], minutes: 50 },   // 배점 합 100, 0.1점 단위
  judge: { 키: { src, expect, slots } }
};
```

## 문항

| 항목 | 내용 |
|---|---|
| `id` | 학습 기록의 키 |
| `ch` | 단원 id |
| `kind` | `mc` 선택형, `ms` 모두 고르기, `wr` 서답형 |
| `stem` | 본문 (html) |
| `options`, `answer` | 선택형 보기(html 배열)와 정답 번호(1부터). `ms`의 answer는 번호 배열 |
| `code` | 빈칸이 있는 코드. `⟦k⟧` 자리에 k번째 칸의 입력 칸이 들어간다 |
| `ctx` | 코드 위에 흐리게 보여 주는 전역 선언 |
| `refs` | 문제 아래에 붙이는 수업 함수 `[{name, code}]` (주석 줄과 빈 줄은 뺀 것) |
| `parts` | 답 칸 목록 `{label, type, accept, inline, model}`. `inline`이면 코드 안에, 아니면 코드 아래에 놓인다. `accept[0]`이 대표 정답. `self` 칸은 `model`(html)을 보여 준다. `reject`가 있으면 그 답은 컴파일러 채점 없이 오답 |
| `explain` | 해설 (html, 없으면 null) |
| `point` | 확인 뒤 바로 보여 주는 요점 (html). 모의고사에만 있는 문항은 없다 |
| `page` | 수업 프린트 쪽수. 모의고사에만 있는 문항은 없다 |
| `judge`, `jslot` | 컴파일러 채점 테스트 키와, 칸 번호 → 테스트 프로그램의 자리 이름 |

## 컴파일러 채점 테스트

`src`의 `@자리@`에 칸의 답을 넣는다. 채점할 칸만 학생 답으로, 나머지는 각 칸의 `accept[0]`으로 채워 실행하고, 출력이 `expect`와 같은지 본다. `slots`는 `src`에 있는 자리 이름 전부다.

## 지켜야 할 것

- 문항 id는 학습 기록의 키다. 한 번 배포한 뒤에는 바꾸지 않는다.
- 문항의 칸 순서를 바꾸면 '내 답도 맞음' 기록(`문항id:칸번호`)이 다른 칸으로 옮겨 간다.
