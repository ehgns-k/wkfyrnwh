# 코드 카드: 뒷면 코드의 핵심 줄을 빈칸으로 만들어 키보드로 직접 쓰게 한다.
# 줄 종류별로 빈칸을 정한다.
#   if/while/else if (조건)   → 조건
#   for (초기; 조건; 증감)     → 초기값과 조건
#   타입 이름 = 식;            → 식
#   return 식;                 → 식
#   그 밖의 문장;              → 문장 전체
# 함수 머리, 괄호만 있는 줄, printf, return;, break;, 주석 줄은 그대로 둔다.
import re

TYPE = r"(?:const\s+)?(?:struct\s+)?(?:int|char|float|double|long|void|Node)\s*\**\s*"

def _paren(s, start):
    """s[start] == '(' 에서 짝이 맞는 ')' 위치"""
    d = 0
    for i in range(start, len(s)):
        if s[i] == "(": d += 1
        elif s[i] == ")":
            d -= 1
            if d == 0: return i
    return -1

def cloze(code):
    out, slots = [], []
    def slot(ans):
        slots.append(ans.strip())
        return "⟦%d⟧" % (len(slots) - 1)
    for line in code.split("\n"):
        body, cm = line, ""
        m = re.search(r"\s*//.*$", line)
        if m and line[:m.start()].count('"') % 2 == 0: body, cm = line[:m.start()], line[m.start():]
        s = body.strip()
        ind = body[:len(body) - len(body.lstrip())]
        if not s or re.fullmatch(r"[{}]+;?|else\s*\{?|\.\.\.|do\s*\{?", s) or s.startswith(("printf", "#", "//")) \
                or s in ("return;", "break;") or re.match(r"^" + TYPE + r"\w+\s*\([^;]*\)\s*\{?$", s):
            out.append(line); continue
        m = re.match(r"^(\}?\s*(?:else\s+)?(?:if|while))\s*\(", s)
        if m:
            i = s.index("(", len(m.group(1)) - 1); j = _paren(s, i)
            out.append(ind + s[:i + 1] + slot(s[i + 1:j]) + s[j:] + cm); continue
        m = re.match(r"^for\s*\(", s)
        if m:
            i = s.index("("); j = _paren(s, i)
            init, cond, step = [x.strip() for x in s[i + 1:j].split(";")]
            mi = re.match(r"^(" + TYPE + r"\w+\s*=\s*)(.*)$", init)
            init_s = mi.group(1) + slot(mi.group(2)) if mi else slot(init)
            out.append(ind + s[:i + 1] + init_s + "; " + slot(cond) + "; " + step + s[j:] + cm); continue
        m = re.match(r"^(\}\s*while\s*)\((.*)\);$", s)
        if m:
            out.append(ind + m.group(1) + "(" + slot(m.group(2)) + ");" + cm); continue
        m = re.match(r"^(" + TYPE + r"\w+(?:\[[^\]]*\])?\s*=\s*)(.*);$", s)
        if m:
            out.append(ind + m.group(1) + slot(m.group(2)) + ";" + cm); continue
        m = re.match(r"^return\s+(.*);$", s)
        if m:
            out.append(ind + "return " + slot(m.group(1)) + ";" + cm); continue
        m = re.match(r"^(.*);$", s)
        if m and not re.match(r"^" + TYPE + r"\w+(\[[^\]]*\])?;$", s):
            out.append(ind + slot(m.group(1)) + ";" + cm); continue
        out.append(line)
    return "\n".join(out), slots
