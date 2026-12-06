# judge.py의 테스트 프로그램을 실제로 컴파일해 정답, 같은 뜻의 표기, 오답이 의도대로 갈리는지 확인한다.
# 사용: python3 judge_check.py [작업 폴더]
import json, re, subprocess, sys, pathlib, tempfile
SRC = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(SRC))
from judge import J, HEAD

def load_data():
    s = (SRC.parent / "web" / "data.js").read_text(encoding="utf-8")
    return json.loads(s[s.index("{"):s.rindex("}") + 1])

def answers(d):
    A = {}
    for ch in d["chapters"]:
        for b in ch["blanks"]:
            for it in b["items"]:
                A[("b", it["n"])] = it["accept"]
    for q in d["questions"]:
        if q["kind"] == "wr":
            for i, p in enumerate(q["parts"]):
                A[(q["id"], i)] = p["accept"]
    return A

def fill(key, spec, vals):
    src = spec["src"]
    for k, v in vals.items():
        src = src.replace(f"@{k}@" if isinstance(k, int) and "blanks" in spec else f"@p{k}@" if "parts" in spec else f"@{k}@", v)
    assert "@" not in re.sub(r'"[^"]*"', "", src), (key, re.findall(r"@\w+@", src))
    return HEAD + src

def run(src, work):
    c = pathlib.Path(work) / "t.c"; exe = pathlib.Path(work) / "t"
    c.write_text(src, encoding="utf-8")
    r = subprocess.run(["clang", "-std=c11", "-w", "-O0", "-o", str(exe), str(c)], capture_output=True, text=True)
    if r.returncode: return ("compile", r.stderr.split("\n")[0])
    try:
        r = subprocess.run([str(exe)], capture_output=True, text=True, timeout=3)
    except subprocess.TimeoutExpired:
        return ("timeout", "")
    if r.returncode: return ("crash", r.stdout)
    return ("ok", r.stdout)

def main(silent=False, d=None):
    d = d or load_data(); A = answers(d)
    work = tempfile.mkdtemp()
    expect, bad = {}, 0
    for key, spec in J.items():
        slots = spec.get("blanks") or spec.get("parts")
        ref = {s: (A[("b", s)] if "blanks" in spec else A[(key, s)])[0] for s in slots}
        st, out = run(fill(key, spec, ref), work)
        if st != "ok": print("REF FAIL", key, st, out); bad += 1; continue
        expect[key] = out
        checks = []
        for s in slots:
            acc = A[("b", s)] if "blanks" in spec else A[(key, s)]
            for alt in acc[1:] + spec.get("same", {}).get(s, []): checks.append((s, alt, True))
            for w in spec.get("wrong", {}).get(s, []): checks.append((s, w, False))
        for s, v, want in checks:
            vals = dict(ref); vals[s] = v
            st, out = run(fill(key, spec, vals), work)
            got = st == "ok" and out == expect[key]
            if got != want: print("MISMATCH", key, s, repr(v), "want", want, st, out[:200]); bad += 1
        if not silent: print(key, "ok", len(checks), "checks")
    if not silent: print("problems", bad)
    assert bad == 0, "채점 테스트 불일치"
    return expect

if __name__ == "__main__":
    main()
