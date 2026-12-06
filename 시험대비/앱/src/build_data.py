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
from refs import REFS, REWORD, CTX
from cloze import cloze
import judge_check
REPO = ROOT.parent

def c_function(folder, file, name):
    """수업 예제 파일에서 함수 하나를 바로 위 주석과 함께 꺼낸다."""
    d = next(REPO.glob(folder + "*"))
    src = next(d.glob(file + "*.c")).read_text(encoding="utf-8-sig").replace("\r\n", "\n")
    L = src.split("\n")
    start = next(i for i, l in enumerate(L) if re.match(r"^[A-Za-z_][\w\s\*]*\b" + name + r"\s*\(", l) and not l.rstrip().endswith(";"))
    i = start
    while i > 0 and L[i - 1].strip().startswith("//"): i -= 1
    depth, j, seen = 0, start, False
    while True:
        depth += L[j].count("{") - L[j].count("}")
        seen = seen or "{" in L[j]
        if seen and depth == 0: break
        j += 1
    body = "\n".join(L[i:j + 1]).replace("\t", "    ")
    return re.sub(r"\n\s*\n\s*\n", "\n\n", body)

def c_context(folder, file, code, answers=""):
    """수업 예제 파일의 전역 선언(매크로, 구조체, 전역 변수) 중 code가 쓰는 것만 꺼낸다."""
    d = next(REPO.glob(folder + "*"))
    L = next(d.glob(file + "*.c")).read_text(encoding="utf-8-sig").replace("\r\n", "\n").replace("\t", "    ").split("\n")
    decls, depth, i = [], 0, 0
    while i < len(L):
        l, s_ = L[i], L[i].strip()
        if re.match(r"^[A-Za-z_][\w\s\*]*\b\w+\s*\([^;]*$", l) and not s_.startswith(("typedef", "struct")):
            d_, seen = 0, False
            while True:
                d_ += L[i].count("{") - L[i].count("}"); seen = seen or "{" in L[i]
                if seen and d_ == 0: break
                i += 1
        elif s_.startswith(("typedef struct", "struct")):
            blk = []
            while True:
                blk.append(re.sub(r"\s*//.*", "", L[i]).rstrip())
                if L[i].strip().startswith("}"): break
                i += 1
            name = re.search(r"\}\s*(\w+)?", blk[-1]).group(1) or "struct Node"
            decls.append((name, "\n".join(x for x in blk if x.strip())))
        elif s_.startswith("#define") and "_CRT" not in s_:
            decls.append((s_.split()[1], re.sub(r"\s*//.*", "", s_)))
        elif s_ and not s_.startswith(("#", "//")) and not re.search(r"\)\s*;$", s_):
            t = re.sub(r"\s*//.*", "", s_)
            names = re.findall(r"(\w+)\s*(?:\[[^\]]*\])?\s*(?:=[^,;]*)?[,;]", t)
            decls.append((names, t))
        i += 1
    used = lambda n, txt: bool(re.search(r"(?<![\w>.])" + re.escape(n) + r"\b", txt))
    def defined(n, txt):  # code 안에서 이미 선언한 것
        return bool(re.search(r"(?m)(?:typedef struct |struct |^\s*[A-Za-z_][\w\*\s]*[\s\*])" + re.escape(n) + r"\b\s*(?:\[[^\]]*\])?\s*(?:=|;|\{)", txt))
    keep = [False] * len(decls)
    changed = True
    while changed:
        changed = False
        ctx = code + "\n" + answers + "\n" + "\n".join(t for k, (_, t) in enumerate(decls) if keep[k])
        for k, (names, t) in enumerate(decls):
            ns = names if isinstance(names, list) else [names.split()[-1]]
            if keep[k] or any(defined(n, code) for n in ns): continue
            if any(used(n, ctx) for n in ns): keep[k] = True; changed = True
    return "\n".join(t for k, (_, t) in enumerate(decls) if keep[k])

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
    # '수업 자료 그림'은 앞 개념 단계에 합치고, '코드' 단계는 code로 표시한다(핵심만 학습할 때 건너뜀)
    res = []
    for t, body in out:
        if t == "수업 자료 그림" and res and not res[-1].get("code"):
            res[-1]["md"] += "\n\n" + body
            continue
        if t == "수업 자료 그림": t = "그림"
        st = {"title": t, "md": body}
        if t.startswith("코드: "): st.update(title="코드 · " + t[4:], code=True)
        res.append(st)
    for st in res:
        md = st.pop("md")
        st["_i"] = len(re.findall(r"!\[|<img", md))
        st["_t"] = len(re.sub(r"!\[[^\]]*\]\([^)]*\)|<[^>]+>|[#*`|>-]", "", md).strip())
        st["html"] = H(md)
    return res

def est_minutes(lesson, blanks, practice):
    # 읽기 400자/분, 그림 장당 0.3분, 빈칸 칸당 0.7분, 확인 문제 1.5분
    txt = sum(s["_t"] for s in lesson)
    img = sum(s["_i"] for s in lesson)
    nb = sum(len(b["items"]) for b in blanks)
    return max(10, int(round((txt / 400 + img * 0.3 + nb * 0.7 + len(practice) * 1.5) / 5.0)) * 5)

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
    for a, b in REWORD.get(qid, []):
        hit = a in stem or any(a in p["label"] for p in parts or [])
        assert hit, (qid, a)
        stem = stem.replace(a, b)
        if parts: parts = [dict(p, label=p["label"].replace(a, b)) for p in parts]
    # ㄱ. ㄴ. 보기를 고르는 문제는 보기를 직접 여러 개 고르는 문제로 바꾼다
    if kind == "mc" and re.search(r"(?m)^ㄱ\. ", stem):
        i0 = re.search(r"(?m)^ㄱ\. ", stem).start()
        block, stem = stem[i0:], stem[:i0].rstrip()
        bits = re.split(r"(?:^|\s)([ㄱ-ㅎ])\. ", block)
        items = [(bits[k], bits[k + 1].strip()) for k in range(1, len(bits), 2)]
        letters = [l for l, _ in items]
        chosen = re.findall(r"[ㄱ-ㅎ]", options[answer_ - 1])
        stem = re.sub(r"(\*\*)?모두(\*\*)? 고른 것은\?", r"\1모두\2 고르시오.", stem)
        num = {l: "①②③④⑤"[k] for k, l in enumerate(letters)}
        explain = re.sub(r"([ㄱ-ㅎ])(?=\s*[:은는이가,])", lambda m: num.get(m.group(1), m.group(1)), explain)
        kind, options, answer_ = "ms", [t for _, t in items], sorted(letters.index(c) + 1 for c in chosen)
    code = None
    if parts and any(p["type"] == "code" for p in parts):
        # 코드 빈칸 문항: ⓐ ⓑ 자리에 바로 입력하도록 코드를 문제 본문에서 떼어 낸다
        m = re.search(r"```c\n(.*?)```\n?", stem, re.S)
        code = m.group(1).rstrip("\n")
        stem = (stem[:m.start()] + stem[m.end():]).strip()
        for k, p in enumerate(parts):
            if p["type"] != "code": continue
            mark = p["label"].split()[-1]
            assert code.count(mark) == 1, (qid, mark)
            code = code.replace(mark, "⟦%d⟧" % k)
        code = code.replace("\t", "    ")
        code = re.sub(r"(?m)(?<=\() +(?=⟦)|(?<=⟧) +(?=[);])|^( *) (?=⟦)", lambda m: m.group(1) or "", code)
        parts = [dict(p, inline=True) if p["type"] == "code" else p for p in parts]
    q = {"id": qid, "set": set_, "ch": ch, "no": no, "kind": kind, "killer": killer,
         "stem": H(stem), "explain": H(explain)}
    if code is not None:
        q["code"] = code
        if qid in CTX: q["ctx"] = c_context(*CTX[qid], code, "\n".join(x for p in parts for x in p["accept"]))
    if qid in REFS:
        q["refs"] = [{"name": f[2], "code": c_function(*f)} for f in REFS[qid]]
    if qid in judge_check.J: q["judge"] = qid
    if kind in ("mc", "ms"):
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
    # 뒷면이 코드인 카드는 키보드로 직접 쓰는 코드 카드로 만든다
    m = re.search(r"```c?\n(.*?)```", a, re.S)
    if m:
        tpl, slots = cloze(m.group(1).rstrip("\n").replace("\t", "    "))
        note = (a[:m.start()] + a[m.end():]).strip()
        CARDS[-1].update(kind="code", code=tpl, slots=slots, note=H(note) if note else "")

assert len({c["id"] for c in CARDS}) == len(CARDS), "카드 앞면 중복"
IDS.write_text(json.dumps(reg, ensure_ascii=False, indent=0, sort_keys=True) + "\n", encoding="utf-8")

# ---------- 묶기 ----------
CHAPTERS = []
for k in sorted(TITLE):
    ls, bl = chunks(chap_md[k]), BLANKS.get(k, [])
    pr = [q["id"] for q in QUESTIONS if q["set"] == "practice" and q["ch"] == k]
    CHAPTERS.append({"id": k, "title": TITLE[k], "minutes": est_minutes(ls, bl, pr),
                     "fast": est_minutes([s for s in ls if not s.get("code")], bl, pr),
                     "lesson": ls, "blanks": bl, "practice": pr,
                     "cards": [c["id"] for c in CARDS if c["ch"] == k]})
    for st in ls: del st["_t"], st["_i"]

# ---------- 킬러 노트(만점 체크리스트) ----------
guide = (ROOT / "build" / "guide.md").read_text(encoding="utf-8")
chk = guide[guide.index("## 만점 체크리스트"):]
KILLER_NOTE = []
for grp in re.split(r"(?m)^### ", chk)[1:]:
    title, body = grp.split("\n", 1)
    items = [H(m) for m in re.findall(r"(?m)^- \[ \] (.*)$", body)]
    KILLER_NOTE.append({"title": title.strip(), "items": items})

# ---------- 코드 채점 ----------
for k, sets in BLANKS.items():
    for b in sets:
        key = "b%d" % b["items"][0]["n"]
        if key in judge_check.J: b["judge"] = key
        if key in CTX: b["ctx"] = c_context(*CTX[key], b["code"], "\n".join(x for i in b["items"] for x in i["accept"]))
EXPECT = judge_check.main(silent=True, d={"chapters": CHAPTERS, "questions": QUESTIONS})
JUDGE = {k: {"src": judge_check.HEAD + v["src"], "expect": EXPECT[k],
             "slots": ["%d" % n for n in v["blanks"]] if "blanks" in v else ["p%d" % n for n in v["parts"]]}
         for k, v in judge_check.J.items()}

data = finalize({"judge": JUDGE, "killer": KILLER_NOTE, "chapters": CHAPTERS, "questions": QUESTIONS, "cards": CARDS,
                 "mock": {"minutes": 50, "items": [q["id"] for q in QUESTIONS if q["set"] == "mock"]}})

WEB.mkdir(exist_ok=True)
(WEB / "data.js").write_text("window.DATA = " + json.dumps(data, ensure_ascii=False) + ";\n", encoding="utf-8")
if (WEB / "img").exists(): shutil.rmtree(WEB / "img")
shutil.copytree(ROOT / "img", WEB / "img")
print("chapters", len(CHAPTERS), "questions", len(QUESTIONS), "cards", len(CARDS),
      "steps", sum(len(c["lesson"]) for c in CHAPTERS))
for c in CHAPTERS:
    print(c["id"], c["title"], len(c["lesson"]), "steps", len(c["blanks"]), "blank sets", len(c["practice"]), "q", len(c["cards"]), "cards")
