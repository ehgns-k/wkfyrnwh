# 핵심 요약 원고를 단원과 개념 단계로 나눈다.
#
# 원고 형식 (docs/content-format.md 참고)
#   ## Chapter 03. 단원 제목        ← 단원 (제목 패턴은 split_chapters의 pattern으로 바꿀 수 있다)
#   ### 개념 제목                   ← 개념 단계 하나
#   #### 수업 자료 그림             ← 바로 앞 개념 단계에 합쳐진다
#   ### 코드: 함수 이름             ← 코드 해설 단계. '핵심만' 학습에서는 건너뛴다
import re
from .markdown import plain_len, image_count

FIGURE = "수업 자료 그림"
CODE = "코드: "


def split_chapters(md, pattern=r"## Chapter (\d\d)\. (.*)"):
    """원고 전체를 {단원 번호: (제목, 본문)}으로 나눈다."""
    out = {}
    head = re.compile(pattern)
    for part in re.split(r"(?m)^(?=" + pattern.split("(")[0] + ")", md)[1:]:
        m = head.match(part)
        if not m: continue
        out[m.group(1)] = (m.group(2).strip(), part.split("\n", 1)[1].strip().rstrip("-").strip())
    return out


def steps(md, H, first_title="핵심 개념"):
    """단원 본문을 개념 단계 목록으로 나눈다. 각 단계: {title, html, code?}"""
    out, cur, title, code = [], [], first_title, False
    for line in md.split("\n"):
        if line.startswith("```"): code = not code
        m = None if code else re.match(r"(#{3,4}) (.*)", line)
        if m:
            if "".join(cur).strip(): out.append((title, "\n".join(cur)))
            title, cur = m.group(2).strip(), []
            continue
        cur.append(line)
    if "".join(cur).strip(): out.append((title, "\n".join(cur)))
    res = []
    for t, body in out:
        if t == FIGURE and res and not res[-1].get("code"):
            res[-1]["md"] += "\n\n" + body
            continue
        if t == FIGURE: t = "그림"
        st = {"title": t, "md": body}
        if t.startswith(CODE): st.update(title="코드 · " + t[len(CODE):], code=True)
        res.append(st)
    for st in res:
        md_ = st.pop("md")
        st["_t"], st["_i"] = plain_len(md_), image_count(md_)
        st["html"] = H(md_)
    return res


def est_minutes(lesson, blanks, practice):
    """예상 학습 시간(분, 5분 단위). 읽기 400자/분, 그림 장당 0.3분, 빈칸 칸당 0.7분, 확인 문제 1.5분"""
    txt = sum(s["_t"] for s in lesson)
    img = sum(s["_i"] for s in lesson)
    nb = sum(len(b["items"]) for b in blanks)
    return max(10, int(round((txt / 400 + img * 0.3 + nb * 0.7 + len(practice) * 1.5) / 5.0)) * 5)


def chapter(id_, title, lesson, blanks, practice, cards):
    """앱의 단원 객체. minutes는 전체 학습, fast는 코드 해설을 뺀 '핵심만' 학습 시간"""
    ch = {"id": id_, "title": title, "minutes": est_minutes(lesson, blanks, practice),
          "fast": est_minutes([s for s in lesson if not s.get("code")], blanks, practice),
          "lesson": lesson, "blanks": blanks, "practice": practice, "cards": cards}
    for st in lesson: del st["_t"], st["_i"]
    return ch
