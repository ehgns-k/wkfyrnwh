# 원고(md), 문항, 카드를 앱 데이터(web/data.js)로 만든다.
# 사용: python3 앱/src/build_data.py
import json, re, shutil, subprocess, sys, pathlib

SRC = pathlib.Path(__file__).resolve().parent
APP = SRC.parent
ROOT = APP.parent                      # 시험대비
DOC = ROOT / "원고"
WEB = APP / "web"
sys.path.insert(0, str(SRC))
from mock import MOCK
from practice import CH, MC, KILLER, PARTS, STEM, BLANK_ALT

rd = lambda n: next(DOC.glob(n + "*.md")).read_text(encoding="utf-8")

# ---------- md → html (pandoc 한 번에 변환) ----------
_jobs = []
def keep_lines(md):
    """ㄱ. ㄴ. 같은 보기 줄이 한 문단으로 합쳐지지 않게 한다."""
    L, code = md.split("\n"), False
    for i in range(len(L) - 1):
        if L[i].startswith("```"): code = not code
        if not code and L[i].strip() and re.match(r"[ㄱ-ㅎ]\.", L[i + 1]):
            L[i] += "  "
    return "\n".join(L)

def H(md):
    """나중에 html로 바뀔 자리표시. 변환 결과는 finalize()에서 채운다."""
    _jobs.append(keep_lines(md))
    return {"__h": len(_jobs) - 1}

def finalize(obj):
    sep = '<div class="__sep"></div>'
    joined = ("\n\n" + sep + "\n\n").join(_jobs)
    html = subprocess.run(["pandoc", "-f", "gfm", "-t", "html", "--no-highlight", "--wrap=none"],
                          input=joined, capture_output=True, text=True, check=True).stdout
    parts = html.split(sep)
    assert len(parts) == len(_jobs), (len(parts), len(_jobs))
    parts = [p.strip() for p in parts]
    def fill(o):
        if isinstance(o, dict):
            if "__h" in o:
                p = parts[o["__h"]]
                if p.startswith("<p>") and p.endswith("</p>") and p.count("<p>") == 1: p = p[3:-4]
                return p
            return {k: fill(v) for k, v in o.items()}
        if isinstance(o, list): return [fill(v) for v in o]
        return o
    return fill(obj)

# ---------- 단원 ----------
TITLE = {}
MINUTES = {"03": 25, "04": 75, "05": 15, "06": 25, "07": 75, "08": 45, "09": 40}
summary = rd("01").split("\n", 1)[1]
chap_md = {}
for part in re.split(r"(?m)^(?=## Chapter \d\d\.)", summary)[1:]:
    m = re.match(r"## Chapter (\d\d)\. (.*)", part)
    TITLE[m.group(1)] = m.group(2).strip()
    chap_md[m.group(1)] = part.split("\n", 1)[1].strip().rstrip("-").strip()

def chunks(md):
    out, cur, title = [], [], "핵심 개념"
    code = False
    for line in md.split("\n"):
        if line.startswith("```"): code = not code
        m = None if code else re.match(r"(#{3,4}) (.*)", line)
        if m:
            if "".join(cur).strip(): out.append((title, "\n".join(cur)))
            title, cur = m.group(2).strip(), []
            continue
        cur.append(line)
    if "".join(cur).strip(): out.append((title, "\n".join(cur)))
    # '수업 자료 그림'과 '코드' 단계에는 앞 단계 제목을 붙인다
    res, last = [], "핵심 개념"
    for t, body in out:
        if t == "수업 자료 그림": t = last + " · 그림"
        elif t.startswith("코드: "): t = "코드 · " + t[4:]
        else: last = t
        res.append({"title": t, "html": H(body)})
    return res

# ---------- 코드 빈칸 ----------
blanks_md = rd("04")
main, ans = blanks_md.split("\n## 정답\n")
answer = {}
for a, b, c, d in re.findall(r"\| (\d+) \| `([^`]*)` \| (\d+) \| `([^`]*)` \|", ans):
    answer[int(a)] = b; answer[int(c)] = d
notes = {}
for line in ans.split("\n"):
    m = re.match(r"- ([\d, ]+)번: (.*)", line)
    if m:
        for n in re.findall(r"\d+", m.group(1)): notes[int(n)] = m.group(2)
BLANKS = {}
for sec in re.split(r"(?m)^(?=## [A-K]\. )", main)[1:]:
    head = sec.split("\n", 1)[0]
    m = re.match(r"## ([A-K])\. (.*) \(Chapter (\d\d)\)", head)
    code = re.search(r"```c\n(.*?)```", sec, re.S).group(1).rstrip("\n").replace("\t", "    ")
    nums = [int(x) for x in re.findall(r"\[ (\d+) \]", code)]
    BLANKS.setdefault(m.group(3), []).append({
        "title": m.group(2), "code": code,
        "items": [{"n": n, "accept": [answer[n]] + BLANK_ALT.get(n, []), "note": notes.get(n)} for n in nums]})
assert sum(len(i["items"]) for v in BLANKS.values() for i in v) == 60

# ---------- 단원 확인 문제 ----------
exam = rd("02"); expl = rd("03")
qtext = {int(n): t for n, t in re.findall(r"(?ms)^\*\*(\d+)\.\*\* (.*?)(?=^\*\*\d+\.\*\*|^---|\Z)", exam)}
etext = {int(n): t for n, t in re.findall(r"(?ms)^\*\*(\d+)\.(?: [①②③④⑤])?\*\*\s*(.*?)(?=^\*\*\d+\.|^---|\Z)", expl)}
assert len(qtext) == 40 and len(etext) == 40, (len(qtext), len(etext))

def split_options(t):
    i = t.index("①")
    stem, rest = t[:i], t[i:]
    opts = [o.strip() for o in re.split(r"[①②③④⑤]", rest) if o.strip()]
    assert len(opts) == 5, opts
    return stem.strip(), opts

QUESTIONS = []
def add_q(qid, set_, ch, no, kind, stem, explain, killer, options=None, answer_=None, parts=None):
    q = {"id": qid, "set": set_, "ch": ch, "no": no, "kind": kind, "killer": killer,
         "stem": H(stem), "explain": H(explain)}
    if kind == "mc":
        q["options"] = [H(o) for o in options]; q["answer"] = answer_
    else:
        q["parts"] = [dict(p, label=H(p["label"]), model=H(p["model"]) if p.get("model") else None) for p in parts]
    QUESTIONS.append(q)

for n in range(1, 41):
    t = qtext[n].strip().rstrip("-").strip()
    t = t.replace("9번 문제의", "이중 연결 리스트 중간 삽입 코드").replace("15번 트리를", "앞 문제의 트리를")
    if n <= 20:
        stem, opts = split_options(t)
        if n == 16:
            stem = stem.replace("앞 문제의 트리를", "다음 트리를") + "\n\n" + re.search(r"```\n.*?```", qtext[15], re.S).group(0)
        add_q(f"P{n}", "practice", CH[n], n, "mc", stem, etext[n].strip(), n in KILLER, opts, MC[n - 1])
    else:
        stem = STEM.get(n, t)
        if n == 27:
            stem = """이중 연결 리스트에서 `curr` 노드 뒤(중간)에 `newNode`를 삽입하는 다음 코드에서 (라)를 (다)보다 먼저 실행하면 어떤 문제가 생기는지 서술하시오.

```c
(가) newNode->prev = curr;
(나) newNode->next = curr->next;
(다) curr->next->prev = newNode;
(라) curr->next = newNode;
```"""
        add_q(f"P{n}", "practice", CH[n], n, "wr", stem, etext[n].strip(), n in KILLER, parts=PARTS[n])

for i, q in enumerate(MOCK, 1):
    if q["kind"] == "mc":
        add_q(f"M{i}", "mock", q["ch"], i, "mc", q["stem"], q["explain"], q["killer"], q["options"], q["answer"])
    else:
        add_q(f"M{i}", "mock", q["ch"], i, "wr", q["stem"], q["explain"], q["killer"], parts=q["parts"])

# ---------- 플래시카드 ----------
src = (ROOT / "anki" / "make_anki.py").read_text(encoding="utf-8")
ns = {}
exec(src[src.index("C = []"):src.index("def fmt")], ns)
# 카드 번호는 ids.json에 고정해 둔다. 카드를 중간에 넣거나 순서를 바꿔도
# 기존 카드의 학습 기록이 다른 카드로 옮겨 가지 않는다.
import hashlib
IDS = SRC / "ids.json"
reg = json.loads(IDS.read_text(encoding="utf-8")) if IDS.exists() else {}
def card_id(tag, q):
    k = hashlib.sha1((tag + "\n" + q.strip()).encode("utf-8")).hexdigest()[:16]
    if k not in reg:
        reg[k] = "C%d" % (max([int(v[1:]) for v in reg.values()] + [0]) + 1)
    return reg[k]
CARDS = []
for i, (tag, q, a) in enumerate(ns["C"]):
    CARDS.append({"id": card_id(tag, q), "ch": tag[2:], "front": H(q.replace("\n```", "\n\n```").replace("```\n", "```\n", 1)),
                  "back": H(a.replace("\n```", "\n\n```"))})

assert len({c["id"] for c in CARDS}) == len(CARDS), "카드 앞면 중복"
IDS.write_text(json.dumps(reg, ensure_ascii=False, indent=0, sort_keys=True) + "\n", encoding="utf-8")

# ---------- 묶기 ----------
CHAPTERS = []
for k in sorted(TITLE):
    CHAPTERS.append({"id": k, "title": TITLE[k], "minutes": MINUTES[k],
                     "lesson": chunks(chap_md[k]), "blanks": BLANKS.get(k, []),
                     "practice": [q["id"] for q in QUESTIONS if q["set"] == "practice" and q["ch"] == k],
                     "cards": [c["id"] for c in CARDS if c["ch"] == k]})

# ---------- 킬러 노트(만점 체크리스트) ----------
guide = (ROOT / "build" / "guide.md").read_text(encoding="utf-8")
chk = guide[guide.index("## 만점 체크리스트"):]
KILLER_NOTE = []
for grp in re.split(r"(?m)^### ", chk)[1:]:
    title, body = grp.split("\n", 1)
    items = [H(m) for m in re.findall(r"(?m)^- \[ \] (.*)$", body)]
    KILLER_NOTE.append({"title": title.strip(), "items": items})

data = finalize({"killer": KILLER_NOTE, "chapters": CHAPTERS, "questions": QUESTIONS, "cards": CARDS,
                 "mock": {"minutes": 50, "items": [q["id"] for q in QUESTIONS if q["set"] == "mock"]}})

WEB.mkdir(exist_ok=True)
(WEB / "data.js").write_text("window.DATA = " + json.dumps(data, ensure_ascii=False) + ";\n", encoding="utf-8")
if (WEB / "img").exists(): shutil.rmtree(WEB / "img")
shutil.copytree(ROOT / "img", WEB / "img")
print("chapters", len(CHAPTERS), "questions", len(QUESTIONS), "cards", len(CARDS),
      "steps", sum(len(c["lesson"]) for c in CHAPTERS))
for c in CHAPTERS:
    print(c["id"], c["title"], len(c["lesson"]), "steps", len(c["blanks"]), "blank sets", len(c["practice"]), "q", len(c["cards"]), "cards")
