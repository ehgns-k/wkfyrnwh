# data.js 구조

`subject/build.py`가 만드는 `web/data.js`는 `window.DATA = {...};` 한 줄이다. 화면은 이 객체만 읽는다. html로 표시한 값은 빌드할 때 마크다운에서 바꾼 것이다.

```js
{
  meta: {
    title, sub, examLabel,   // 사이드바와 화면에 보이는 과목 이름
    window,                  // 창 제목
    unit,                    // 단원 이름 앞말 (Chapter)
    storageKey, dataFolder   // 학습 기록 저장 위치
  },
  chapters: [{
    id: "03", title,
    minutes, fast,           // 예상 학습 시간(분): 전체, 핵심만
    lesson: [{ title, html, code? }],      // code: true면 코드 해설 단계
    blanks: [{                             // 진단 빈칸 묶음
      title, code,                         // code 안의 [ n ]이 빈칸
      items: [{ n, accept: [정답, 다른 표기...], note }],
      judge?, ctx?                         // 컴파일러 채점 키, 위에 보여 줄 전역 선언
    }],
    practice: ["P1", ...],                 // 확인 문제 id
    cards: ["C1", ...]
  }],
  questions: [{
    id: "P1" | "M1", set: "practice" | "mock", ch, no,
    kind: "mc" | "ms" | "wr", killer,
    stem, explain,                         // html
    options?, answer?,                     // mc: 정답 번호, ms: [정답 번호들] (1부터)
    parts?: [{ label, type, accept, model, inline? }],   // wr
    code?, ctx?,                           // 코드 답 칸 문항: ⟦k⟧ 자리에 k번째 칸
    refs?: [{ name, code }],               // 참고 코드
    judge?                                 // 컴파일러 채점 키
  }],
  cards: [{
    id: "C1", ch, front, back,             // html
    kind?: "code", code?, slots?, note?    // 코드 카드: code 안의 ⟦k⟧ 자리에 slots[k]
  }],
  mock: { minutes, items: ["M1", ...] },
  killer: [{ title, items: [html] }],      // 만점 체크리스트
  judge: { 키: { src, expect, slots } }    // 컴파일러 채점: src의 @slot@ 자리에 답을 넣어 실행한 출력이 expect와 같으면 정답
}
```

## 규칙

- 단원 id, 문항 id, 카드 id는 학습 기록의 키다. 한 번 배포한 뒤에는 바꾸지 않는다. 카드 id는 `ids.json`이 지킨다.
- 문항의 `ch`는 단원 id 중 하나여야 한다. 단원을 마쳐야 그 단원의 카드와 킬러 문항이 열린다.
- `accept`의 첫 번째 값이 화면에 대표 정답으로 보인다.
- `killer: true` 문항은 단원을 마친 뒤 '킬러 문항'에 반복해서 나온다. 모의고사 문항은 모의고사를 본 뒤부터 나온다.
