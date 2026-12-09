# 자료구조 2회고사: 핵심 문항(items.py)을 앱 데이터(web/data.js)로 만든다.
# 사용: python3 시험대비/앱/subject/build.py
# 필요: python 3.9+, pandoc, clang (코드 채점 테스트 확인)
import re, sys, pathlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))  # 앱/ (studykit)
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))         # 앱/subject
from config import APP, MANUSCRIPT, CLASS_CODE, META, CODE_LANG, CHAPTERS
from studykit import blanks, questions, csource, judgekit, output
from studykit.markdown import Html
from mock import MOCK
import mock2, mock3  # 모의고사 2, 3회 문항을 MOCK 뒤에 붙인다
from practice import CH, MC, KILLER, PARTS, STEM, BLANK_ALT
from refs import REWORD, CTX, CODE, REFS
from judge_tests import J, HEAD
from items import ITEMS
from mock_sets import SETS, MINUTES, POINTS, BLUEPRINT, points

H = Html()
src = csource.CSource(CLASS_CODE)
rd = lambda n: next(MANUSCRIPT.glob(n + "*.md")).read_text(encoding="utf-8")
SEL = {it["id"]: it for it in ITEMS}

# ---------- 원본 문항 (원고 02 문제, 03 해설, mock.py) ----------
qtext, etext = questions.parse_numbered(rd("02")), questions.parse_explanations(rd("03"))
assert len(qtext) == 40 and len(etext) == 40, (len(qtext), len(etext))

def context(qid, code, answers):
    return src.context(*CTX[qid], code, answers) if qid in CTX else None

# 문제 아래에 보여 줄 수업 함수
def refs(qid):
    names = MOCK[int(qid[1:]) - 1]["refs"] if qid[0] == "M" else REFS.get(qid, [])
    bare = lambda c: "\n".join(l for l in c.split("\n") if l.strip() and not l.strip().startswith("//"))   # 주석 줄, 빈 줄 제외
    return [{"name": CODE[n][2], "code": bare(src.function(*CODE[n]))} for n in names] or None

QB = questions.QuestionBank(H, REWORD, context, refs, judged=J.keys(), lang=CODE_LANG)
for n in range(1, 41):
    t = qtext[n].strip().rstrip("-").strip()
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
QMAP = {q["id"]: q for q in QB.items}

# ---------- 코드 빈칸 묶음 (원고 04) ----------
BLANKS = blanks.parse_blanks(rd("04"), BLANK_ALT, CODE_LANG)
BMAP = {blanks.blank_key(b): dict(b, ch=ch) for ch, sets in BLANKS.items() for b in sets}
CIRCLED = ["(%s)" % c for c in "가나다라마바사아자차카"]   # 빈칸 이름

def blank_item(key, sel):
    b = BMAP[key]
    code = b["code"]
    for k, it in enumerate(b["items"]):
        code = code.replace("[ %d ]" % it["n"], "⟦%d⟧" % k)
    notes = []
    for k, it in enumerate(b["items"]):
        if it["note"] and it["note"] not in [n for _, n in notes]: notes.append((CIRCLED[k], it["note"]))
    item = {"id": key, "ch": b["ch"], "kind": "wr", "stem": H(sel.get("stem") or f"{b['title']}: 빈칸을 채우시오."), "code": code,
            "parts": [{"label": CIRCLED[k], "type": "code", "accept": it["accept"], "inline": True}
                      for k, it in enumerate(b["items"])],
            "explain": H("\n".join(f"- {l} {n}" for l, n in notes)) if notes else None}
    if key in CTX:
        item["ctx"] = src.context(*CTX[key], b["code"], "\n".join(x for i in b["items"] for x in i["accept"]))
    if key in J:
        item["judge"] = key
        item["jslot"] = {str(k): str(it["n"]) for k, it in enumerate(b["items"])}
    return item

def question_item(qid, sel):
    q = dict(QMAP[qid])
    item = {k: q[k] for k in ("id", "ch", "kind", "stem", "explain")}
    if sel.get("stem"): item["stem"] = H(sel["stem"])
    for k in ("options", "answer", "code", "ctx", "refs"):
        if k in q: item[k] = q[k]
    if "parts" in q:
        parts = [dict(p) for p in q["parts"]]
        for p in parts:
            if p.get("model") is None: p.pop("model", None)
        if qid in J:
            assert not sel.get("drop"), qid
            item["judge"] = qid
            item["jslot"] = {str(i): "p%d" % i for i in J[qid]["parts"]}
        drop = set(sel.get("drop", []))
        item["parts"] = [p for i, p in enumerate(parts) if i not in drop]
        for p, lab in zip(item["parts"], sel.get("labels", [])): p["label"] = lab
    return item

# ---------- 핵심 문항 ----------
ITEMLIST = []
for sel in ITEMS:
    it = blank_item(sel["id"], sel) if sel["id"].startswith("b") else question_item(sel["id"], sel)
    it.update(point=H(sel["point"]), page=sel["page"])
    ITEMLIST.append(it)
assert len({i["id"] for i in ITEMLIST}) == len(ITEMLIST), "문항 중복"
for it in ITEMLIST: assert it["ch"] in CHAPTERS, it["id"]
DRILL = [it["id"] for it in ITEMLIST]

# ---------- 모의고사 ----------
# 회차마다 설계표(단원별 선택형, 서답형 수)를 확인하고, 선택형 → 서답형, 단원 순서로 놓는다.
# 핵심 문항에 이미 있는 문항은 그 항목(포인트, 쪽수 포함)을 같이 쓴다.
HAVE = {it["id"] for it in ITEMLIST}
for st in SETS:
    qs = [QMAP[i] for i in st["ids"]]
    assert len(set(st["ids"])) == 30, st["title"]
    for ch, (m, w) in BLUEPRINT.items():
        got = (sum(q["ch"] == ch and q["kind"] != "wr" for q in qs), sum(q["ch"] == ch and q["kind"] == "wr" for q in qs))
        assert got == (m, w), (st["title"], ch, got)
    st["ids"] = [q["id"] for q in sorted(qs, key=lambda q: (q["kind"] == "wr", q["ch"], q["no"]))]
    st["pts"] = points([(q["id"], "wr" if q["kind"] == "wr" else "mc", q["killer"], len(q.get("parts") or [])) for q in qs])
    for i in st["ids"]:
        if i not in HAVE:
            ITEMLIST.append(question_item(i, {})); HAVE.add(i)

# ---------- 코드 채점 테스트 (쓰는 것만) ----------
USED = {it["judge"] for it in ITEMLIST if it.get("judge")}
JU = {k: v for k, v in J.items() if k in USED}
EXPECT = judgekit.check(JU, HEAD, {"chapters": [{"blanks": [BMAP[k] for k in BMAP]}], "questions": QB.items}, silent=True)

data = H.finalize({
    "chapters": [{"id": k, "title": t, "items": [i["id"] for i in ITEMLIST if i["ch"] == k and i["id"] in DRILL]} for k, t in CHAPTERS.items()],
    "items": ITEMLIST,
    "drill": DRILL,
    "mock": {"sets": SETS, "minutes": MINUTES},
    "judge": judgekit.for_app(JU, HEAD, EXPECT)})
output.write(APP, data, META)
output.summary(data)
