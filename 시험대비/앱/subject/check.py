# 코드 채점 테스트만 다시 확인한다 (build.py도 매번 확인한다).
# 사용: python3 시험대비/앱/subject/check.py
import json, sys, pathlib
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
from studykit import judgekit
from judge_tests import J, HEAD

s = (HERE.parent / "web" / "data.js").read_text(encoding="utf-8")
judgekit.check(J, HEAD, json.loads(s[s.index("{"):s.rindex("}") + 1]))
