# 과목 설정. 다른 과목으로 옮길 때 가장 먼저 고치는 파일이다.
import pathlib

SUBJECT = pathlib.Path(__file__).resolve().parent   # 앱/subject
APP = SUBJECT.parent                                 # 앱 (실행 파일, web/)
EXAM = APP.parent                                    # 시험대비 (원고, 그림, 요약본)
REPO = EXAM.parent                                   # 저장소 최상위

MANUSCRIPT = EXAM / "원고"          # 02 기출 예상 문제.md, 03 해설, 04 코드 빈칸
CLASS_CODE = REPO / "수업자료"       # 수업 예제 C 파일 (Chapter03 .../01 ....c)

META = {
    "title": "자료구조 2회고사",     # 홈 화면 제목
    "window": "자료구조 시험대비",   # 창 제목, 실행 파일 이름과 같게
    # 아래 두 값은 학습 기록의 저장 위치다. 바꾸면 기존 기록을 읽지 못하므로 과목마다 한 번 정하고 두지 않는다.
    "storageKey": "ds-study-v1",    # 브라우저 저장소 키
    "dataFolder": "DsStudy",        # %LOCALAPPDATA% 아래 폴더 (백업, 창 위치, WebView2 프로필)
}

CODE_LANG = "c"

# 단원 번호와 이름 (문항의 단원 번호와 같아야 한다)
CHAPTERS = {
    "03": "순차 자료구조와 선형 리스트",
    "04": "연결 리스트",
    "05": "스택",
    "06": "큐",
    "07": "트리",
    "08": "그래프",
    "09": "정렬",
    "10": "검색",
}
