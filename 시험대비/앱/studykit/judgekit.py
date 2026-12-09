# 컴파일러 채점 테스트를 확인하고 앱에 넣을 형태로 만든다.
#
# 테스트 정의 J = {키: {blanks|parts, src, same?, wrong?}}
#   blanks  [빈칸 번호]       코드 빈칸 묶음용. src의 @n@ 자리에 답이 들어간다
#   parts   [답 칸 순서]      서답형 문항용. src의 @p0@, @p1@ 자리에 답이 들어간다
#   src     테스트 프로그램(main 포함). 결과를 printf로 출력한다
#   same    {칸: [같은 뜻이므로 통과해야 하는 답]}
#   wrong   {칸: [틀렸으므로 걸러져야 하는 답]}
# check()는 정답으로 채운 프로그램을 실제로 컴파일, 실행해 기대 출력을 만들고
# 정답의 다른 표기, same은 같은 출력이, wrong은 다른 출력이 나오는지 확인한다.
# 앱은 학생 답 한 칸만 바꿔 넣은 프로그램의 출력을 기대 출력과 비교한다.
import re, subprocess, tempfile, pathlib

COMPILE = ["clang", "-std=c11", "-w", "-O0"]


def answers(d):
    """앱 데이터에서 {(묶음 또는 문항, 칸): [정답들]}"""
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


def fill(key, spec, vals, head):
    src = spec["src"]
    for k, v in vals.items():
        src = src.replace(f"@{k}@" if "blanks" in spec else f"@p{k}@", v)
    assert "@" not in re.sub(r'"[^"]*"', "", src), (key, re.findall(r"@\w+@", src))
    return head + src


def run(src, work):
    c = pathlib.Path(work) / "t.c"; exe = pathlib.Path(work) / "t"
    c.write_text(src, encoding="utf-8")
    r = subprocess.run(COMPILE + ["-o", str(exe), str(c)], capture_output=True, text=True)
    if r.returncode: return ("compile", r.stderr.split("\n")[0])
    try:
        r = subprocess.run([str(exe)], capture_output=True, text=True, timeout=3)
    except subprocess.TimeoutExpired:
        return ("timeout", "")
    if r.returncode: return ("crash", r.stdout)
    return ("ok", r.stdout)


def check(J, head, d, silent=False):
    """모든 테스트를 실행한다. 어긋나면 AssertionError. 돌려주는 값: {키: 기대 출력}"""
    A = answers(d)
    work = tempfile.mkdtemp()
    expect, bad = {}, 0
    for key, spec in J.items():
        slots = spec.get("blanks") or spec.get("parts")
        acc_of = lambda s: A[("b", s)] if "blanks" in spec else A[(key, s)]
        ref = {s: acc_of(s)[0] for s in slots}
        st, out = run(fill(key, spec, ref, head), work)
        if st != "ok": print("REF FAIL", key, st, out); bad += 1; continue
        expect[key] = out
        checks = []
        for s in slots:
            for alt in acc_of(s)[1:] + spec.get("same", {}).get(s, []): checks.append((s, alt, True))
            for w in spec.get("wrong", {}).get(s, []): checks.append((s, w, False))
        for s, v, want in checks:
            vals = dict(ref); vals[s] = v
            st, out = run(fill(key, spec, vals, head), work)
            got = st == "ok" and out == expect[key]
            if got != want: print("MISMATCH", key, s, repr(v), "want", want, st, out[:200]); bad += 1
        if not silent: print(key, "ok", len(checks), "checks")
    if not silent: print("problems", bad)
    assert bad == 0, "채점 테스트 불일치"
    return expect


def for_app(J, head, expect):
    """앱 data.js의 judge 항목. slots는 앱이 학생 답을 넣을 자리 이름"""
    return {k: {"src": head + v["src"], "expect": expect[k],
                "slots": ["%d" % n for n in v["blanks"]] if "blanks" in v else ["p%d" % n for n in v["parts"]]}
            for k, v in J.items()}
