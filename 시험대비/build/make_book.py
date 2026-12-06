# 원고 폴더의 01 ~ 05 .md를 하나의 완성본 md로 합친다.
# 사용: python3 build/make_book.py  →  자료구조 2회고사 완성본.md
import re, pathlib
D = pathlib.Path(__file__).resolve().parent.parent
rd = lambda n: next((D / "원고").glob(n + "*.md")).read_text(encoding="utf-8")

def body(t):  # 첫 줄 제목 제거
    return t.split("\n", 1)[1].lstrip("\n")

def breaks(t):  # 보기 줄(①, ㄱ.)이 한 문단으로 합쳐지지 않게 줄바꿈 유지
    L, code = t.split("\n"), False
    for i in range(len(L) - 1):
        if L[i].startswith("```"): code = not code
        if not code and L[i].strip() and re.match(r"[①-⑤ㄱ-ㅎ]", L[i + 1]) and not L[i].startswith(("|", "#", "-")):
            L[i] += "  "
    return "\n".join(L)

def demote(t, n=1):
    out, code = [], False
    for l in t.split("\n"):
        if l.startswith("```"): code = not code
        if not code and re.match(r"#{1,5} ", l): l = "#" * n + l
        out.append(l)
    return "\n".join(out)

PB = '\n<div class="pb"></div>\n\n'
summary = rd("01")
chaps = re.split(r"(?m)^(?=## Chapter \d\d\.)", body(summary))[1:]
blanks = rd("04")
bl_main, bl_ans = blanks.split("\n## 정답\n")
bl_secs = re.split(r"(?m)^(?=## [A-K]\. )", bl_main)[1:]
sec_of = {}
for s in bl_secs:
    m = re.search(r"\(Chapter (\d\d)\)", s.split("\n")[0])
    sec_of.setdefault(m.group(1), []).append(s.rstrip().rstrip("-").rstrip())

exam = body(rd("02"))
exam = exam.split("\n---\n", 1)[1]
answers = body(rd("03"))
review = body(rd("05"))

titles = {}
for c in chaps:
    m = re.match(r"## Chapter (\d\d)\. (.*)", c)
    titles[m.group(1)] = m.group(2).strip()


GUIDE = (D / "build" / "guide.md").read_text(encoding="utf-8")
o = []
o.append('<div class="cover">\n\n# 자료구조 2회고사 완성본\n\n충남삼성고등학교 자료구조 · 범위 Chapter 03 ~ 09\n\n</div>\n')
o.append(PB + "## 목차\n")
o.append("| 구성 | 내용 |\n|---|---|")
o.append("| [1부 학습 안내](#part1) | 공부 방법, 세션별 시간표, 만점 체크리스트 |")
o.append("| [2부 챕터별 학습](#part2) | 챕터마다 진단 빈칸 → 개념 → 슬라이드 그림 → 예제 코드 |")
for k in sorted(titles):
    o.append(f"| &nbsp;&nbsp;[Chapter {k}](#ch{k}) | {titles[k]} |")
o.append("| [3부 실전 모의고사](#part3) | 선택형 20문항, 서답형 20문항 |")
o.append("| [4부 정답과 해설](#part4) | 코드 빈칸 정답, 모의고사 정답과 해설 |")
o.append("| [부록](#appx) | 예제 코드 검토 결과 |\n")

# 1부
o.append(PB + '<a id="part1"></a>\n\n# 1부 학습 안내\n')
o.append(GUIDE)

# 2부
o.append(PB + '<a id="part2"></a>\n\n# 2부 챕터별 학습\n')
for i, c in enumerate(chaps):
    k = re.match(r"## Chapter (\d\d)", c).group(1)
    c = c.rstrip().rstrip("-").rstrip()
    head, rest = c.split("\n", 1)
    o.append((PB if i else "\n") + f'<a id="ch{k}"></a>\n\n' + head + "\n")
    if k in sec_of:
        o.append(f"### 진단: 코드 빈칸\n\n정답은 4부 '코드 빈칸 정답'에 있다. 다 맞으면 아래 개념은 글과 표만 훑고, 틀린 빈칸이 있으면 그 부분의 그림과 코드까지 본다.\n")
        for x in sec_of[k]:
            o.append(demote(x, 2) + "\n")
    o.append("### 개념 정리\n\n" + demote(rest.strip(), 1).replace("\n## ", "\n### ") + "\n")

# 3부
o.append(PB + '<a id="part3"></a>\n\n# 3부 실전 모의고사\n')
o.append("- 범위: Chapter 03 ~ 09\n- 구성: 선택형 20문항, 서답형 20문항\n- 권장 시간: 선택형 30분, 서답형 60분\n")
o.append(breaks(exam.strip()) + "\n")

# 4부
o.append(PB + '<a id="part4"></a>\n\n# 4부 정답과 해설\n')
o.append("## 코드 빈칸 정답\n\n" + demote(bl_ans.strip(), 1) + "\n")
o.append(PB + "## 모의고사 정답 및 해설\n\n" + demote(answers.strip(), 1) + "\n")

# 부록
o.append(PB + '<a id="appx"></a>\n\n# 부록 예제 코드 검토 결과\n\n' + review.strip() + "\n")

(D / "자료구조 2회고사 완성본.md").write_text("\n".join(o), encoding="utf-8")
print("ok")
