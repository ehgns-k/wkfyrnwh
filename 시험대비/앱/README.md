# 자료구조 시험대비 앱

저장소 맨 위 폴더의 `자료구조 시험대비.exe` 또는 이 폴더의 `자료구조 시험대비.exe`를 실행한다. 설치 과정은 없다.

- 필요 환경: Windows 10/11 (WebView2 런타임 포함)
- 학습 기록 위치: `%LOCALAPPDATA%\DsStudy`
- F11: 전체 화면

## 버튼

| 동작 | 8BitDo Micro | 키보드 |
|---|---|---|
| 이동 | 방향 키 | 방향 키 |
| 선택 | A | Enter, Space |
| 뒤로, 나가기 | B | Esc |
| 이전, 다음 | L, R | `[`, `]` |
| 스크롤 | L2, R2 | PgUp, PgDn |
| 메뉴 | + | M |
| 오늘 학습 이어서 하기 | − | H |
| 카드 평가 다시/어려움/알맞음/쉬움 | B / Y / A / X | 1 / 2 / 3 / 4 |

컨트롤러는 D 모드로 연결한다. K 모드에서는 키보드 입력으로 동작한다.

## 폴더

- `web/`: 앱 화면과 학습 데이터
- `shell/`: 실행 파일 소스 (.NET Framework 4.8, WebView2)
- `src/`: 원고에서 `web/data.js`를 만드는 스크립트 (`python3 src/build_data.py`)
