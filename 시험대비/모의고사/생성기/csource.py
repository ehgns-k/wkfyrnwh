# 수업 예제 C 파일에서 코드를 꺼낸다.
#   function: 함수 하나를 바로 위 주석과 함께 (문항의 '참고 코드')
#   context:  코드 문항이 쓰는 전역 선언(매크로, 구조체, 전역 변수)만 (문항 코드 위에 표시)
# 파일은 (폴더 이름 앞부분, 파일 이름 앞부분)으로 찾는다. 예: ("Chapter04", "02 단순연결리스트")
# 선생님이 정리한 코드(저장소 최상위 코드 정리/의 .txt)도 같은 방법으로 찾는다.
import re


class CSource:
    def __init__(self, *roots):
        self.roots = roots

    def lines(self, folder, file):
        d = next(p for r in self.roots for p in r.glob(folder + "*") if p.is_dir())
        f = next(f for f in sorted(d.glob(file + "*")) if f.suffix in (".c", ".txt"))
        return f.read_text(encoding="utf-8-sig").replace("\r\n", "\n")

    def function(self, folder, file, name):
        L = self.lines(folder, file).split("\n")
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

    def context(self, folder, file, code, answers=""):
        """code가 쓰는 전역 선언만 원래 순서대로. code 안에서 이미 선언한 것은 뺀다."""
        L = self.lines(folder, file).replace("\t", "    ").split("\n")
        decls, i = [], 0
        while i < len(L):
            l, s_ = L[i], L[i].strip()
            if re.match(r"^[A-Za-z_][\w\s\*]*\b\w+\s*\([^;]*$", l) and not s_.startswith(("typedef", "struct")):
                d_, seen = 0, False   # 함수 정의는 건너뛴다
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

        def defined(n, txt):
            return bool(re.search(r"(?m)(?:typedef struct |struct |^\s*[A-Za-z_][\w\*\s]*[\s\*])" + re.escape(n) + r"\b\s*(?:\[[^\]]*\])?\s*(?:=|;|\{)", txt))
        keep = [False] * len(decls)
        changed = True
        while changed:   # 선언이 다른 선언을 쓰는 경우(구조체 안의 MAX 등)까지 따라간다
            changed = False
            ctx = code + "\n" + answers + "\n" + "\n".join(t for k, (_, t) in enumerate(decls) if keep[k])
            for k, (names, t) in enumerate(decls):
                ns = names if isinstance(names, list) else [names.split()[-1]]
                if keep[k] or any(defined(n, code) for n in ns): continue
                if any(used(n, ctx) for n in ns): keep[k] = True; changed = True
        return "\n".join(t for k, (_, t) in enumerate(decls) if keep[k])
