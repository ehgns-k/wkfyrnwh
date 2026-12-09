# 문항을 앱 형식으로 만든다.
#
# 문항 종류(kind)
#   mc  선택형(답 하나)          options, answer(1부터)
#   ms  선택형(모두 고르기)       options, answer([1부터, ...])
#   wr  서답형                   parts: [{label, type, accept, model?}]
# 답 칸 종류(part type)
#   seq 값의 순서, code 코드, num 수, kw 핵심어 포함, self 자가 채점
# 자세한 형식은 docs/content-format.md
import re


def parse_numbered(md):
    """'**12.** 본문' 형식으로 번호 붙은 문항을 {번호: 본문}으로 나눈다."""
    return {int(n): t for n, t in re.findall(r"(?ms)^\*\*(\d+)\.\*\* (.*?)(?=^\*\*\d+\.\*\*|^---|\Z)", md)}


def parse_explanations(md):
    """'**12.** 해설' 또는 '**12. ③** 해설' 형식의 해설을 {번호: 본문}으로 나눈다."""
    return {int(n): t for n, t in re.findall(r"(?ms)^\*\*(\d+)\.(?: [①②③④⑤])?\*\*\s*(.*?)(?=^\*\*\d+\.|^---|\Z)", md)}


def split_options(t, n=5):
    """본문에서 ① ~ ⑤ 보기를 떼어 (발문, [보기])를 돌려준다."""
    i = t.index("①")
    stem, rest = t[:i], t[i:]
    opts = [o.strip() for o in re.split(r"[①②③④⑤]", rest) if o.strip()]
    assert len(opts) == n, opts
    return stem.strip(), opts


class QuestionBank:
    """문항을 모은다.

    H        studykit.markdown.Html
    reword   {문항 id: [(바꿀 글, 새 글)]} 원고 문장을 앱에 맞게 고칠 때
    context  (문항 id, 코드, 정답들) -> 코드 위에 보여 줄 전역 선언 문자열 또는 None
    refs     문항 id -> [{name, code}] 참고 코드 또는 None
    judged   컴파일러 채점 테스트가 있는 문항 id 집합
    lang     코드 블록 언어 표시 (```c)
    """

    def __init__(self, H, reword=None, context=None, refs=None, judged=(), lang="c"):
        self.H, self.reword, self.context, self.refs = H, reword or {}, context, refs
        self.judged, self.lang = set(judged), lang
        self.items = []

    def add(self, qid, set_, ch, no, kind, stem, explain, killer, options=None, answer=None, parts=None):
        H = self.H
        for a, b in self.reword.get(qid, []):
            hit = a in stem or any(a in p["label"] for p in parts or [])
            assert hit, (qid, a)
            stem = stem.replace(a, b)
            if parts: parts = [dict(p, label=p["label"].replace(a, b)) for p in parts]
        # ㄱ. ㄴ. 보기의 조합을 고르는 문제는 보기를 직접 모두 고르는 문제(ms)로 바꾼다
        if kind == "mc" and re.search(r"(?m)^ㄱ\. ", stem):
            i0 = re.search(r"(?m)^ㄱ\. ", stem).start()
            block, stem = stem[i0:], stem[:i0].rstrip()
            bits = re.split(r"(?:^|\s)([ㄱ-ㅎ])\. ", block)
            items = [(bits[k], bits[k + 1].strip()) for k in range(1, len(bits), 2)]
            letters = [l for l, _ in items]
            chosen = re.findall(r"[ㄱ-ㅎ]", options[answer - 1])
            stem = re.sub(r"(\*\*)?모두(\*\*)? 고른 것은\?", r"\1모두\2 고르시오.", stem)
            stem = stem.replace("<보기>에서 있는 대로 고른 것은?", "모두 고르시오.")
            num = {l: "①②③④⑤"[k] for k, l in enumerate(letters)}
            explain = re.sub(r"([ㄱ-ㅎ])(?=\s*[:은는이가,])", lambda m: num.get(m.group(1), m.group(1)), explain)
            kind, options, answer = "ms", [t for _, t in items], sorted(letters.index(c) + 1 for c in chosen)
        code = None
        if parts and any(p["type"] == "code" for p in parts):
            # 코드 답 칸 문항: 본문의 코드를 떼어 (가) (나) 자리에 바로 입력하게 한다
            m = re.search(r"```" + self.lang + r"\n(.*?)```\n?", stem, re.S)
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
            if self.context:
                ctx = self.context(qid, code, "\n".join(x for p in parts for x in p["accept"]))
                if ctx: q["ctx"] = ctx
        if self.refs:
            r = self.refs(qid)
            if r: q["refs"] = r
        if qid in self.judged: q["judge"] = qid
        if kind in ("mc", "ms"):
            q["options"] = [H(o) for o in options]; q["answer"] = answer
        else:
            q["parts"] = [dict(p, label=H(p["label"]), model=H(p["model"]) if p.get("model") else None) for p in parts]
        self.items.append(q)
        return q

    def ids(self, set_, ch=None):
        return [q["id"] for q in self.items if q["set"] == set_ and (ch is None or q["ch"] == ch)]
