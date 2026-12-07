# 과목 설정. 다른 과목으로 옮길 때 가장 먼저 고치는 파일이다.
import pathlib

SUBJECT = pathlib.Path(__file__).resolve().parent   # 앱/subject
APP = SUBJECT.parent                                 # 앱 (실행 파일, web/)
EXAM = APP.parent                                    # 시험대비 (원고, 그림, 요약본)
REPO = EXAM.parent                                   # 저장소 최상위

MANUSCRIPT = EXAM / "원고"          # 01 핵심 요약.md, 02 기출 예상 문제.md, ...
IMAGES = EXAM / "img"               # 원고의 그림. web/img로 복사된다
GUIDE = EXAM / "build" / "guide.md"  # 만점 체크리스트(킬러 노트)가 있는 문서
CLASS_CODE = REPO / "수업자료"       # 수업 예제 C 파일 (Chapter03 .../01 ....c)

META = {
    "title": "자료구조",            # 사이드바 제목
    "sub": "2회고사",               # 사이드바 부제
    "examLabel": "자료구조 2회고사",
    "window": "자료구조 시험대비",   # 창 제목, 실행 파일 이름과 같게
    "unit": "Chapter",              # 단원 이름 앞에 붙는 말 (Chapter 03)
    # 아래 두 값은 학습 기록의 저장 위치다. 바꾸면 기존 기록을 읽지 못하므로 과목마다 한 번 정하고 두지 않는다.
    "storageKey": "ds-study-v1",    # 브라우저 저장소 키
    "dataFolder": "DsStudy",        # %LOCALAPPDATA% 아래 폴더 (백업, 창 위치, WebView2 프로필)
}

MOCK_MINUTES = 50
CODE_LANG = "c"
