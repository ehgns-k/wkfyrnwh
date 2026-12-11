# 경로 설정
import pathlib

GEN = pathlib.Path(__file__).resolve().parent   # 시험대비/모의고사/생성기
EXAM = GEN.parent.parent                         # 시험대비
REPO = EXAM.parent                               # 저장소 최상위
CLASS_CODE = REPO / "수업자료"                    # 수업 예제 C 파일 (Chapter03 .../01 ....c)
TEACHER_CODE = REPO / "코드 정리"                 # 선생님이 정리한 시험용 코드 (.txt). 수업 예제와 다르면 이쪽을 따른다
