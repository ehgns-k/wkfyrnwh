# 자료구조 2회고사: 원고, 문항, 카드를 앱 데이터(web/data.js)로 만든다.
# 사용: python3 시험대비/앱/subject/build.py
# 필요: python 3.9+, pandoc, clang (코드 채점 테스트 확인)
import re, sys, pathlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))  # 앱/ (studykit)
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))         # 앱/subject
from config import APP, MANUSCRIPT, IMAGES, GUIDE, CLASS_CODE, SUBJECT, META, MOCK_MINUTES, CODE_LANG
from studykit import lesson, blanks, questions, cards, csource, judgekit, output
from studykit.markdown import Html
from mock import MOCK
from practice import CH, MC, KILLER, PARTS, STEM, BLANK_ALT
from refs import REFS, REWORD, CTX
from judge_tests import J, HEAD
from cards import C as CARD_SRC

H = Html()
src = csource.CSource(CLASS_CODE)
rd = lambda n: next(MANUSCRIPT.glob(n + "*.md")).read_text(encoding="utf-8")

# ---------- 단원 (원고 01) ----------
CHAP = lesson.split_chapters(rd("01").split("\n", 1)[1])

# ---------- 코드 빈칸 (원고 04) ----------
BLANKS = blanks.parse_blanks(rd("04"), BLANK_ALT, CODE_LANG)
assert sum(len(i["items"]) for v in BLANKS.values() for i in v) == 60

# ---------- 문항 (원고 02 문제, 03 해설, mock.py 모의고사) ----------
qtext, etext = questions.parse_numbered(rd("02")), questions.parse_explanations(rd("03"))
assert len(qtext) == 40 and len(etext) == 40, (len(qtext), len(etext))

def context(qid, code, answers):
    return src.context(*CTX[qid], code, answers) if qid in CTX else None

def refs(qid):
    return [{"name": f[2], "code": src.function(*f)} for f in REFS[qid]] if qid in REFS else None

QB = questions.QuestionBank(H, REWORD, context, refs, judged=J.keys(), lang=CODE_LANG)

for n in range(1, 41):
    t = qtext[n].strip().rstrip("-").strip()
    # 다른 문항을 가리키는 말은 문항 하나만 보고도 풀 수 있게 바꾼다
    t = t.replace("9번 문제의", "이중 연결 리스트 중간 삽입 코드").replace("15번 트리를", "앞 문제의 트리를")
    if n <= 20:
        stem, opts = questions.split_options(t)
        if n == 16:
            stem = stem.replace("앞 문제의 트리를", "다음 트리를") + "\n\n" + re.search(r"```\n.*?```", qtext[15], re.S).group(0)
        QB.add(f"P{n}", "practice", CH[n], n, "mc", stem, etext[n].strip(), n in KILLER, opts, MC[n - 1])
    else:
        QB.add(f"P{n}", "practice", CH[n], n, "wr", STEM.get(n, t), etext[n].strip(), n in KILLER, parts=PARTS[n])

for i, q in enumerate(MOCK, 1):
    if q["kind"] == "mc":
        QB.add(f"M{i}", "mock", q["ch"], i, "mc", q["stem"], q["explain"], q["killer"], q["options"], q["answer"])
    else:
        QB.add(f"M{i}", "mock", q["ch"], i, "wr", q["stem"], q["explain"], q["killer"], parts=q["parts"])

# ---------- 카드 (cards.py) ----------
ids = cards.CardIds(SUBJECT / "ids.json")
CARDS = cards.make_cards(CARD_SRC, H, ids)
ids.save()

# ---------- 단원 묶기 ----------
CHAPTERS = [lesson.chapter(k, title, lesson.steps(body, H), BLANKS.get(k, []), QB.ids("practice", k),
                           [c["id"] for c in CARDS if c["ch"] == k])
            for k, (title, body) in sorted(CHAP.items())]

# ---------- 코드 채점 ----------
for sets in BLANKS.values():
    for b in sets:
        key = blanks.blank_key(b)
        if key in J: b["judge"] = key
        if key in CTX: b["ctx"] = src.context(*CTX[key], b["code"], "\n".join(x for i in b["items"] for x in i["accept"]))
EXPECT = judgekit.check(J, HEAD, {"chapters": CHAPTERS, "questions": QB.items}, silent=True)

data = H.finalize({
    "judge": judgekit.for_app(J, HEAD, EXPECT),
    "killer": output.checklist(GUIDE.read_text(encoding="utf-8"), H),
    "chapters": CHAPTERS, "questions": QB.items, "cards": CARDS,
    "mock": {"minutes": MOCK_MINUTES, "items": QB.ids("mock")}})
output.write(APP, data, META, IMAGES)
output.summary(data)
