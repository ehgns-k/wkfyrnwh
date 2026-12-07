# 코드 빈칸 원고를 읽는다.
#
# 원고 형식 (docs/content-format.md 참고)
#   ## A. 묶음 제목 (Chapter 03)
#   ```c
#   if ([ 1 ]) {          ← [ 번호 ]가 빈칸
#   ```
#   ## 정답
#   | 1 | `*count == 0` | 2 | `index >= *count` |     ← 한 줄에 두 개씩
#   - 1, 2번: 해설                                     ← 선택
import re


def parse_blanks(md, alt=None, lang="c"):
    """{단원 번호: [빈칸 묶음]}을 돌려준다. alt는 {빈칸 번호: [같은 뜻의 다른 답]}"""
    alt = alt or {}
    main, ans = md.split("\n## 정답\n")
    answer = {}
    for a, b, c, d in re.findall(r"\| (\d+) \| `([^`]*)` \| (\d+) \| `([^`]*)` \|", ans):
        answer[int(a)] = b; answer[int(c)] = d
    for a, b in re.findall(r"\| (\d+) \| `([^`]*)` \|\s*\|\s*\|", ans):  # 마지막 줄이 하나뿐인 경우
        answer.setdefault(int(a), b)
    notes = {}
    for line in ans.split("\n"):
        m = re.match(r"- ([\d, ]+)번: (.*)", line)
        if m:
            for n in re.findall(r"\d+", m.group(1)): notes[int(n)] = m.group(2)
    out = {}
    for sec in re.split(r"(?m)^(?=## [A-Z]\. )", main)[1:]:
        head = sec.split("\n", 1)[0]
        m = re.match(r"## ([A-Z])\. (.*) \(Chapter (\d\d)\)", head)
        code = re.search(r"```" + lang + r"\n(.*?)```", sec, re.S).group(1).rstrip("\n").replace("\t", "    ")
        nums = [int(x) for x in re.findall(r"\[ (\d+) \]", code)]
        out.setdefault(m.group(3), []).append({
            "title": m.group(2), "code": code,
            "items": [{"n": n, "accept": [answer[n]] + alt.get(n, []), "note": notes.get(n)} for n in nums]})
    return out


def blank_key(b):
    """빈칸 묶음의 키: 첫 빈칸 번호 앞에 b를 붙인다 (b1, b6, ...)"""
    return "b%d" % b["items"][0]["n"]
