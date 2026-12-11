# 모의고사 점검. 문항을 고친 뒤 docx_mock.py보다 먼저 실행한다.
#   1. 회차마다 설계표(단원별 선택형, 서답형 문항 수)와 20문항을 확인한다.
#   2. 서답형 코드 칸은 judge_tests.py의 테스트 프로그램에 정답을 넣어 clang으로 컴파일, 실행하고,
#      정답의 다른 표기는 같은 출력이, 오답은 다른 출력이 나오는지 확인한다.
#   3. verify_mock*.py를 실행해 추적형 정답을 다시 계산한다(출력을 문항의 정답과 비교해 본다).
# 사용: python3 시험대비/모의고사/생성기/check.py
import subprocess, sys, pathlib
from mock import MOCK
import mock2, mock3, mock_merge, mock4, mock5  # noqa: F401
from mock_sets import SETS, BLUEPRINT
from judge_tests import J, HEAD
import judgekit

HERE = pathlib.Path(__file__).resolve().parent
q = lambda i: MOCK[int(i[1:]) - 1]

for st in SETS:
    ids = st["ids"]
    assert len(set(ids)) == len(ids) == sum(m + w for m, w in BLUEPRINT.values()) == 20, st["title"]
    for ch, (m, w) in BLUEPRINT.items():
        got = (sum(q(i)["ch"] == ch and q(i)["kind"] == "mc" for i in ids), sum(q(i)["ch"] == ch and q(i)["kind"] == "wr" for i in ids))
        assert got == (m, w), (st["title"], ch, got)
    for i in ids:
        if q(i)["kind"] == "mc": assert 1 <= q(i)["answer"] <= len(q(i)["options"]) == 5, i
print("설계표 확인")

used = {i for st in SETS for i in st["ids"]}
JU = {k: v for k, v in J.items() if k in used}
qs = [dict(id=i, kind="wr", parts=q(i)["parts"]) for i in sorted(used) if q(i)["kind"] == "wr"]
judgekit.check(JU, HEAD, {"chapters": [], "questions": qs}, silent=True)
print("코드 채점 테스트", len(JU), "문항 확인")

for f in sorted(HERE.glob("verify_mock*.py")):
    print("=====", f.name)
    r = subprocess.run([sys.executable, str(f)], capture_output=True, text=True, cwd=HERE)
    print(r.stdout[-4000:], r.stderr[-2000:])
    assert r.returncode == 0, f.name
