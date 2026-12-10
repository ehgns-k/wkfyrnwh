# 개발

## 필요한 도구

| 도구 | 쓰는 곳 |
|---|---|
| Python 3.9 이상 | `subject/build.py` |
| pandoc | 마크다운 → html |
| clang | 빌드할 때 컴파일러 채점 테스트 확인 (C 과목만) |
| Node.js, playwright | `tests/`, 인쇄용 PDF |
| .NET SDK | 실행 파일 빌드 (Linux에서도 Windows용으로 빌드된다) |

앱을 쓰기만 하는 컴퓨터에는 아무것도 필요 없다. Windows 10/11에 들어 있는 WebView2 런타임만 있으면 된다. 컴파일러 채점을 쓰려면 clang이나 gcc를 설치한다.

## 문항 목록이나 원고를 고친 뒤

```bash
python3 시험대비/앱/subject/build.py
```

`web/data.js`와 `app.json`이 바뀐다. 두 파일 모두 커밋한다. 빌드는 앱에 들어가는 문항의 컴파일러 채점 테스트를 실행하고, 어긋나면 `MISMATCH`를 출력하고 멈춘다.

모의고사 추적형 문항의 정답을 다시 계산하려면:

```bash
python3 시험대비/앱/subject/verify_mock.py
python3 시험대비/앱/subject/verify_mock2.py
python3 시험대비/앱/subject/verify_mock3.py
python3 시험대비/앱/subject/verify_mock4.py
python3 시험대비/앱/subject/docx_mock.py    # 인쇄용 모의고사 DOCX, PDF
```

인쇄용 완성본(md, pdf)을 다시 만들려면:

```bash
python3 시험대비/build/make_book.py
```

```bash
node 시험대비/build/make_pdf.js
```

Anki 덱을 다시 만들려면(genanki 필요):

```bash
python3 시험대비/anki/make_anki.py 시험대비/anki
```

## 화면을 고친 뒤

`web/`의 파일은 빌드 없이 바로 반영된다. 브라우저에서 `시험대비/앱/web/index.html`을 열어 확인하고 테스트를 돌린다.

```bash
node 시험대비/앱/tests/ccanon.test.js
```

```bash
node 시험대비/앱/tests/e2e.js
```

e2e 테스트에 폴더를 주면 화면을 찍어 둔다.

```bash
node 시험대비/앱/tests/e2e.js /tmp/shots
```

e2e 테스트가 확인하는 것: 창 제목, 모든 문항을 키보드로 정답 입력했을 때 정답 채점, 복습 일정(맞힘, 틀림, 기한, 시험 전날 제한), 오답 재출제와 처음 결과만 기록, 입력 칸의 Enter 이동, 다른 표기 인정, '내 답도 맞음', 이전 기록 변환, 컴파일러 채점 결과 표시, 백업 저장 메시지, 스크립트 오류.

## 실행 파일

```bash
cd 시험대비/앱/shell
dotnet build -c Release -o out
cd launcher
dotnet build -c Release -o out
```

- `shell/out/자료구조 시험대비.exe` → `시험대비/앱/`
- `shell/launcher/out/자료구조 시험대비.exe` → 저장소 최상위

WebView2 dll과 `runtimes/`는 바뀌지 않는 한 다시 복사할 필요 없다. `out/`, `bin/`, `obj/`는 커밋하지 않는다(.gitignore).

실행 파일은 화면 파일을 매번 디스크에서 읽으므로 화면이나 데이터만 바뀐 경우 다시 빌드하지 않는다.

## 배포

사용자는 `Update.bat`(git pull)으로 받는다. 실행 중인 exe는 덮어쓸 수 없으므로 앱을 닫고 받는다. 학습 기록은 저장소 밖에 있어 그대로 남는다.

배포 전 확인:

1. `python3 시험대비/앱/subject/build.py`가 오류 없이 끝난다
2. 테스트 두 개가 통과한다
3. 문항 id를 바꾸지 않았다

## 코드 규칙

- 화면 글자는 이름, 값, 단위, 짧은 상태 말만 쓴다. 설명이나 사용법은 README와 docs에 쓴다.
- 엔진에 과목 이름, 단원 번호, 문항 id를 쓰지 않는다. 과목에 따라 다른 값은 `META`나 data.js로 받는다.
- 학습 기록 구조를 바꾸면 `app.js`의 `parse()`에서 이전 기록을 새 구조로 옮긴다.
- 화면 스크립트는 빌드 단계 없는 순수 JavaScript로 쓴다. 외부 라이브러리를 쓰지 않는다.
