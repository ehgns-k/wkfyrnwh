# 모의고사 회차를 학교 정기고사 형식의 인쇄용 PDF(시험지, 정답)로 만든다.
# 사용: python3 시험대비/앱/subject/print_mock.py   (pandoc, node, playwright, pypdf 필요)
# 결과: 시험대비/모의고사/자료구조 모의고사 N회.pdf, 자료구조 모의고사 N회 정답.pdf
import re, html, json, subprocess, pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from config import EXAM, CLASS_CODE
from studykit import csource
from studykit.markdown import Html
from mock import MOCK
import mock2, mock3, mock_merge  # noqa: F401  (MOCK 뒤에 2, 3회와 병합 정렬 문항을 붙인다)
from mock_sets import SETS, MINUTES, points
from refs import class_code

OUT = EXAM / "모의고사"
WORK = OUT / "html"
src = csource.CSource(CLASS_CODE)
bare = lambda c: "\n".join(l for l in c.split("\n") if l.strip() and not l.strip().startswith("//"))
CIRC = "①②③④⑤"
BLANK = re.compile(r"\((가|나|다|라|마|바|사|아)\)")


def order(ids):
    """앱과 같은 순서: 선택형 → 단답형, 단원 순서."""
    q = lambda i: MOCK[int(i[1:]) - 1]
    return sorted(ids, key=lambda i: (q(i)["kind"] == "wr", q(i)["ch"], int(i[1:])))


def split_bogi(stem):
    """본문과 <보기>(ㄱ. ㄴ. ㄷ. 줄)을 나눈다."""
    m = re.search(r"(?m)^ㄱ\. ", stem)
    if not m: return stem, []
    head, block = stem[:m.start()].rstrip(), stem[m.start():]
    return head, [t.strip() for t in re.split(r"(?m)^[ㄱ-ㅎ]\. ", block)[1:]]


def blanks_in_code(h):
    """코드 안의 빈칸 (가) (나)를 같은 크기의 상자로 그린다. 상자 크기가 답의 힌트가 되지 않게 모두 같다."""
    return re.sub(r"<pre[^>]*>.*?</pre>", lambda m: BLANK.sub(r'<span class="bx">(\1)</span>', m.group(0)), h, flags=re.S)


def answer_text(p):
    a = (p.get("model") or (p["accept"][0] if p["accept"] else "")) if p["type"] != "self" else p.get("model", "")
    return a


def build(st):
    ids = order(st["ids"])
    qs = [dict(MOCK[int(i[1:]) - 1], id=i) for i in ids]
    pts = points([(q["id"], q["kind"], q["killer"], len(q.get("parts") or [])) for q in qs])
    H = Html()
    rows = []
    for q in qs:
        head, bogi = split_bogi(q["stem"])
        r = dict(q=q, head=H(head), bogi=[H(b) for b in bogi], explain=H(q["explain"]))
        if q["kind"] == "mc": r["opts"] = [H(o) for o in q["options"]]
        else: r["labels"] = [H(p["label"]) for p in q["parts"]]; r["ans"] = [H("`%s`" % answer_text(p)) if p["type"] == "code" else H(answer_text(p)) for p in q["parts"]]
        r["refs"] = [class_code(src, n) for n in q["refs"]]
        rows.append(r)
    rows = H.finalize(rows)
    return qs, rows, pts


CSS = """
@page { size: A4; margin: 15mm 12mm 13mm 12mm; }
* { box-sizing: border-box; }
body { font-family: 'NanumMyeongjo', serif; font-size: 9.2pt; line-height: 1.45; color: #000; margin: 0; }
code, pre, .bx { font-family: 'NanumGothicCoding', monospace; }
code { font-size: 8.8pt; }
pre { font-size: 7.6pt; line-height: 1.3; margin: 4px 0; padding: 4px 6px; break-inside: avoid; border: 0.6pt solid #888; white-space: pre-wrap; word-break: break-all; tab-size: 4; }
pre code { font-size: inherit; }
p { margin: 3px 0; }
.top { border-bottom: 1.6pt solid #000; padding-bottom: 6px; margin-bottom: 6px; display: grid; grid-template-columns: 1fr auto 1fr; align-items: end; }
.top .l { font-size: 10pt; }
.top .c { font-family: 'NanumSquare', 'NanumGothic', sans-serif; font-size: 22pt; font-weight: 800; letter-spacing: 2px; }
.top .r { white-space: nowrap; justify-self: end; display: flex; gap: 6px; align-items: center; font-family: 'NanumGothic', sans-serif; font-size: 9pt; }
.top .r .cells { display: flex; }
.top .r .cells span { width: 6.5mm; height: 7.5mm; border: 0.8pt solid #000; margin-left: -0.8pt; }
.top .r .name { width: 26mm; height: 7.5mm; border: 0.8pt solid #000; }
.note { font-size: 9pt; margin: 0 0 8px; padding: 0 2px; }
.note div::before { content: "◦ "; }
.cols { column-count: 2; column-gap: 9mm; column-rule: 0.8pt solid #000; column-fill: auto; }
.sec, .secnote { break-after: avoid; }
.sec { column-span: none; text-align: center; font-family: 'NanumGothic', sans-serif; font-weight: 700; font-size: 10.5pt; margin: 2px 0 6px; }
.secnote { font-size: 8.6pt; font-weight: 700; margin: -2px 0 8px; }
/* 문항은 상자 단위로만 나눈다. 수업 코드 상자는 길어서 다음 단으로 이어질 수 있다 */
.q { margin-bottom: 12px; }
.stem, .bogi, .opts, .parts { break-inside: avoid; }
.q .no { font-weight: 700; }
.q .pt { white-space: nowrap; }
.bogi { border: 0.8pt solid #000; padding: 9px 8px 5px; margin: 9px 0 5px; position: relative; }
.bogi .t { position: absolute; top: -0.75em; left: 0; right: 0; text-align: center; }
.bogi .t span { background: #fff; padding: 0 6px; font-family: 'NanumGothic', sans-serif; font-size: 8.8pt; }
.bogi div.it { padding-left: 1.6em; text-indent: -1.6em; margin: 2px 0; }
.opts { margin-top: 5px; }
.opts.row { display: flex; flex-wrap: wrap; column-gap: 14px; }
.opts div { padding-left: 1.4em; text-indent: -1.4em; }
.refs { margin: 5px 0; }
.refs .rn { font-family: 'NanumGothic', sans-serif; font-size: 7.8pt; margin-top: 4px; }
.refs .rn { break-after: avoid; }
.refs pre { font-size: 6.9pt; line-height: 1.22; border-style: dashed; margin: 1px 0 3px; break-inside: auto; }
.bx { display: inline-block; width: 11ch; border: 0.8pt solid #000; text-align: center; line-height: 1.15; font-size: 7.8pt; vertical-align: baseline; }
.parts { margin-top: 6px; }
.parts .pp { display: flex; gap: 6px; align-items: flex-end; margin: 11px 0; }
.parts .pp .lb { flex: none; max-width: 60%; }
.parts .pp .ln { flex: 1; border-bottom: 0.6pt solid #000; height: 1.2em; }
.parts .blk { display: grid; grid-template-columns: 1fr 1fr; column-gap: 10px; }
.end { break-inside: avoid; margin-top: 14px; text-align: center; font-weight: 700; }
.chk { border: 0.8pt solid #000; padding: 6px 8px; margin-top: 8px; font-size: 8.6pt; text-align: left; font-weight: 400; }
/* 정답 */
.akh { border: 1.2pt solid #000; display: grid; grid-template-columns: 1fr auto 1fr; align-items: center; padding: 8px 12px; margin-bottom: 8px; }
.akh .c { font-family: 'NanumSquare', 'NanumGothic', sans-serif; font-size: 20pt; font-weight: 800; letter-spacing: 3px; }
.akh .r { justify-self: end; text-align: right; }
.akw { font-size: 8.8pt; display: grid; grid-template-columns: 30mm 1fr; gap: 6mm; align-items: start; }
table { border-collapse: collapse; width: 100%; }
th, td { border: 0.8pt solid #000; padding: 2px 6px; vertical-align: middle; }
th { background: #e9edf3; font-family: 'NanumGothic', sans-serif; font-size: 8.6pt; }
td.n { text-align: center; white-space: nowrap; width: 12mm; }
td.a { text-align: center; }
.wa div { margin: 1px 0; }
.wa .bl { display: grid; grid-template-columns: 2em 1fr; }
.wa .bl div { margin: 0; }
.wa code { font-size: 8.4pt; }
h2 { font-family: 'NanumGothic', sans-serif; font-size: 12pt; border-bottom: 1.2pt solid #000; padding-bottom: 3px; margin: 14px 0 8px; break-before: page; }
.ex { break-inside: avoid; margin: 0 0 9px; }
.ex .h { font-weight: 700; }
.ex2 { column-count: 2; column-gap: 9mm; column-rule: 0.8pt solid #000; }
"""


def fmt_pt(v): return ("%.1f" % v)


def exam_html(st, qs, rows, pts):
    n_mc = sum(q["kind"] == "mc" for q in qs)
    out = [f"""<div class="top"><div class="l">자료구조 2회고사 대비<br>모의고사 {st['title']}</div><div class="c">자 료 구 조</div>
<div class="r">학번<div class="cells">{'<span></span>' * 5}</div>성명<div class="name"></div></div></div>
<div class="note"><div>시험 시간은 {MINUTES}분이며, 선택형 {n_mc}문항, 단답형 {len(qs) - n_mc}문항이다. 배점은 문항 끝에 표시되어 있다.</div>
<div>선택형은 답을 하나만 고른다. 단답형은 답만 쓰며, 풀이 과정은 쓰지 않는다.</div>
<div>코드는 C 문법에 맞게 쓴다. 같은 동작을 하는 다른 표기도 정답으로 인정한다.</div>
<div>문제에서 말하는 수업 코드는 문항 아래 점선 상자에 함께 실었다.</div></div>
<div class="cols">"""]
    out.append('<div class="sec">&lt; 선택형 문항 &gt;</div>')
    k = 0
    for q, r in zip(qs, rows):
        if q["kind"] == "wr" and k == n_mc:
            out.append('<div class="sec" style="margin-top:6px">&lt; 서답형(단답형) 문항 &gt;</div><div class="secnote">※ 문항 번호와 문항 내 세부 기호를 반드시 기입한 후 답안을 작성하시오.</div>')
        k += 1
        no = str(k) if q["kind"] == "mc" else f"서{k - n_mc}(단답형)"
        stem = blanks_in_code(r["head"])
        stem = re.sub(r"^(<p>)?", lambda m: (m.group(1) or "") + f'<span class="no">{no}.</span> ', stem, count=1)
        stem = stem.replace("&lt;보기&gt;", "&lt;보기&gt;")
        ptag = f' <span class="pt">[{fmt_pt(pts[q["id"]])}점]</span>'
        # 배점은 묻는 문장 끝에 붙인다(학교 시험지 형식)
        ps = [m for m in re.finditer(r"<p>(.*?)</p>", stem, re.S)]
        tgt = next((m for m in ps if re.search(r"[?]|시오\.|하였다\.", m.group(1))), ps[0] if ps else None)
        stem = stem[:tgt.end() - 4] + ptag + stem[tgt.end() - 4:] if tgt else stem + ptag
        body = [f'<div class="stem">{stem}</div>']
        if r["bogi"]:   # 발문과 <보기>는 같은 단에 둔다
            body[0] = body[0][:-len("</div>")] + ('<div class="bogi"><div class="t"><span>&lt; 보 기 &gt;</span></div>' +
                        "".join(f'<div class="it">{c}. {b}</div>' for c, b in zip("ㄱㄴㄷㄹㅁ", r["bogi"])) + "</div></div>")
        if r["refs"]:
            body.append('<div class="refs">' + "".join(f'<div class="rn">수업 코드: {html.escape(n)}</div><pre>{html.escape(c)}</pre>' for n, c in r["refs"]) + "</div>")
        if q["kind"] == "mc":
            short = all(len(re.sub("<[^>]+>", "", o)) <= 14 for o in r["opts"])
            body.append(f'<div class="opts{" row" if short else ""}">' + "".join(f"<div>{CIRC[i]} {o}</div>" for i, o in enumerate(r["opts"])) + "</div>")
        else:
            blank = [(p, l) for p, l in zip(q["parts"], r["labels"]) if p["type"] == "code"]
            other = [(p, l) for p, l in zip(q["parts"], r["labels"]) if p["type"] != "code"]
            parts = ['<div class="parts">']
            if blank:
                parts.append('<div class="pp"><span class="lb">(1) 빈칸 ' + ", ".join(l for _, l in blank) + "에 들어갈 코드</span></div>")
                parts.append('<div class="blk">' + "".join(f'<div class="pp"><span class="lb">{l} :</span><span class="ln"></span></div>' for _, l in blank) + "</div>")
            for j, (p, l) in enumerate(other):
                parts.append(f'<div class="pp"><span class="lb">({j + 1 + bool(blank)}) {l} :</span><span class="ln"></span></div>')
            parts.append("</div>")
            body.append("".join(parts))
        out.append('<div class="q">' + "".join(body) + "</div>")
    out.append('<div class="end">※ 마지막 면입니다.<div class="chk">* 확인 사항<br>◦ 답안지의 학번, 성명을 확인하시오.<br>◦ 서답형은 문항 번호와 세부 기호를 썼는지 확인하시오.</div></div>')
    out.append("</div>")
    return page(f"자료구조 모의고사 {st['title']}", "".join(out))


def key_html(st, qs, rows, pts):
    n_mc = sum(q["kind"] == "mc" for q in qs)
    mc = "".join(f'<tr><td class="n">{i + 1}</td><td class="a">{CIRC[q["answer"] - 1]}</td></tr>' for i, q in enumerate(qs[:n_mc]))
    wr = []
    for i, (q, r) in enumerate(zip(qs[n_mc:], rows[n_mc:])):
        blank = [(l, a) for p, l, a in zip(q["parts"], r["labels"], r["ans"]) if p["type"] == "code"]
        other = [(l, a) for p, l, a in zip(q["parts"], r["labels"], r["ans"]) if p["type"] != "code"]
        lines = []
        if blank: lines.append('<div class="bl">' + "".join(f"<div>{'(1)' if k == 0 else ''}</div><div>{l} {a}</div>" for k, (l, a) in enumerate(blank)) + "</div>")
        lines += [f"<div>({j + 1 + bool(blank)}) {a}</div>" for j, (l, a) in enumerate(other)]
        wr.append(f'<tr><td class="n">서{i + 1}</td><td class="wa">{"".join(lines)}</td></tr>')
    head = f"""<div class="akh"><div>자료구조 2회고사 대비</div><div class="c">정 답</div><div class="r">모의고사 {st['title']}<br>{MINUTES}분 · 100점</div></div>
<div class="akw"><table><tr><th>선택형</th><th>정답</th></tr>{mc}</table>
<table><tr><th>서답형</th><th>정답</th></tr>{"".join(wr)}</table></div>"""
    ex = []
    for i, (q, r) in enumerate(zip(qs, rows)):
        no = str(i + 1) if i < n_mc else f"서{i + 1 - n_mc}"
        ans = CIRC[q["answer"] - 1] if q["kind"] == "mc" else ""
        ex.append(f'<div class="ex"><span class="h">{no}.</span> {("<b>" + ans + "</b> ") if ans else ""}[{fmt_pt(pts[q["id"]])}점] {r["explain"]}</div>')
    return page(f"자료구조 모의고사 {st['title']} 정답", head + '<h2>해설</h2><div class="ex2">' + "".join(ex) + "</div>")


def page(title, body):
    return f'<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><title>{title}</title><style>{CSS}</style></head><body>{body}</body></html>'


def main():
    WORK.mkdir(parents=True, exist_ok=True)
    jobs = []
    for st in SETS:
        qs, rows, pts = build(st)
        name = f"자료구조 모의고사 {st['title']}"
        (WORK / f"{name}.html").write_text(exam_html(st, qs, rows, pts), encoding="utf-8")
        (WORK / f"{name} 정답.html").write_text(key_html(st, qs, rows, pts), encoding="utf-8")
        jobs += [dict(html=str(WORK / f"{name}.html"), pdf=str(OUT / f"{name}.pdf"), head=f"자료구조 모의고사 {st['title']}", cont=True),
                 dict(html=str(WORK / f"{name} 정답.html"), pdf=str(OUT / f"{name} 정답.pdf"), head=f"자료구조 모의고사 {st['title']} 정답", cont=False)]
    subprocess.run(["node", str(pathlib.Path(__file__).with_name("print_pdf.js")), json.dumps(jobs)], check=True)
    from pypdf import PdfReader, PdfWriter
    for j in jobs:
        a, b = PdfReader(j["pdf"] + ".a.pdf"), PdfReader(j["pdf"] + ".b.pdf")
        w = PdfWriter()
        for k in range(len(a.pages) - 1): w.add_page(a.pages[k])
        w.add_page(b.pages[-1])
        w.add_metadata({"/Title": j["head"]})
        with open(j["pdf"], "wb") as f: w.write(f)
        pathlib.Path(j["pdf"] + ".a.pdf").unlink(); pathlib.Path(j["pdf"] + ".b.pdf").unlink()
        print(j["pdf"], len(a.pages), "쪽")


if __name__ == "__main__":
    main()
