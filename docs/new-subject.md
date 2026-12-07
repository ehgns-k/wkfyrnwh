# 새 과목 앱 만들기

예: '컴퓨터 구조 기말고사' 앱을 새 저장소에 만드는 경우.

## 1. 엔진 복사

새 저장소에 다음을 같은 위치로 복사한다.

```
시험대비/앱/web/            data.js와 img/는 빼고
시험대비/앱/shell/
시험대비/앱/studykit/
시험대비/앱/tests/
시험대비/앱/subject/        출발점으로 쓰고 내용은 모두 바꾼다
시험대비/앱/*.dll, runtimes/
docs/
.gitignore
Update.bat
```

엔진 파일은 고치지 않는 것을 원칙으로 한다. 엔진을 고쳐야 하면 두 저장소에 같이 반영해 엔진이 갈라지지 않게 한다.

## 2. 과목 설정

`subject/config.py`의 `META`를 바꾼다.

```python
META = {
    "title": "컴퓨터 구조",
    "sub": "기말고사",
    "examLabel": "컴퓨터 구조 기말고사",
    "window": "컴퓨터 구조 시험대비",   # 실행 파일 이름과 같게
    "unit": "Chapter",
    "storageKey": "ca-final-v1",       # 과목마다 다르게. 한 번 정하면 바꾸지 않는다
    "dataFolder": "CaStudy",           # 과목마다 다르게. 한 번 정하면 바꾸지 않는다
}
```

`storageKey`와 `dataFolder`가 다른 과목과 같으면 두 앱이 같은 기록을 덮어쓴다.

## 3. 원고 쓰기

[content-format.md](content-format.md)의 형식으로 쓴다. 분량의 기준은 다음과 같다.

| 원고 | 기준 |
|---|---|
| 핵심 요약 | 시험 범위의 개념을 빠짐없이, 단원당 개념 단계 2~10개 |
| 코드 빈칸 | 시험에 나올 함수의 핵심 줄. 단원 진단에 쓰므로 단원마다 한 묶음 이상 |
| 확인 문제 | 단원당 3~12문항. 선택형과 서답형을 섞는다 |
| 모의고사 | 실제 시험과 같은 문항 수, 시간, 개념:코드 비율 |
| 카드 | 시험 직전에 외우고 있어야 할 사실과 코드. 코드는 뒷면에 코드 블록으로 |
| 만점 체크리스트 | 상위권에서 점수가 갈리는 항목 |

코드가 없는 과목은 다음처럼 쓴다.

- 코드 빈칸 원고 대신 용어 빈칸을 쓰려면 `blanks.parse_blanks`의 `lang`을 원고의 코드 블록 언어 표시에 맞춘다(예: ```text). 식으로 읽을 수 없는 답은 공백을 뺀 글자가 같을 때만 맞는다. 표기가 여럿이면 `BLANK_ALT`에 모두 적는다.
- 서답형 칸은 `kw`, `seq`, `num`, `self`를 쓴다.
- `judge_tests.py`는 `J = {}`, `HEAD = ""`로 둔다. 빈칸이 없는 단원은 진단 없이 개념부터 시작한다.

## 4. 빌드 스크립트

`subject/build.py`는 원고를 읽어 `studykit`에 넘기는 일만 한다. 원고 형식이 같으면 다음만 고친다.

- 문항 수, 빈칸 수를 확인하는 `assert`
- 문항 번호와 단원을 잇는 부분(`practice.py`의 `CH`)
- 다른 문항을 가리키는 말을 고치는 부분('15번 트리를' → '앞 문제의 트리를' 같은)

빌드한다.

```bash
python3 시험대비/앱/subject/build.py
```

## 5. 실행 파일

창 제목은 `app.json`에서 읽으므로 실행 파일 이름만 바꿔 빌드한다.

```bash
cd 시험대비/앱/shell
dotnet build -c Release -o out -p:AppName="컴퓨터 구조 시험대비"
cd launcher
dotnet build -c Release -o out -p:AppName="컴퓨터 구조 시험대비"
```

`shell/out/컴퓨터 구조 시험대비.exe`를 `시험대비/앱/`에, `shell/launcher/out/컴퓨터 구조 시험대비.exe`를 저장소 최상위에 둔다. 실행기는 자기와 같은 이름의 앱을 `시험대비\앱`에서 찾는다. 아이콘을 바꾸려면 `shell/app.ico`와 `shell/launcher/app.ico`를 바꾼다.

## 6. 확인

```bash
node 시험대비/앱/tests/ccanon.test.js
node 시험대비/앱/tests/e2e.js
python3 시험대비/앱/subject/check.py
```

e2e 테스트는 data.js의 정답을 읽어 쓰므로 과목이 바뀌어도 그대로 돈다. 그다음 브라우저로 `web/index.html`을 열어 단원 하나를 처음부터 끝까지 풀어 본다. 원고의 오타나 정답 오류는 이 단계에서 가장 많이 나온다.

## 점검표

- [ ] `storageKey`, `dataFolder`가 다른 과목과 겹치지 않는다
- [ ] 실행 파일 두 개의 이름이 `META["window"]`와 같다
- [ ] 단원마다 진단 빈칸, 개념, 확인 문제, 카드가 있다
- [ ] 모의고사의 문항 수, 시간, 개념:코드 비율이 실제 시험과 같다
- [ ] 추적형 문항의 정답을 코드로 확인했다
- [ ] 테스트 세 개가 통과한다
