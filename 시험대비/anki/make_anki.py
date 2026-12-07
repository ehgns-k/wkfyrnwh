import csv, html, pathlib, sys, genanki

OUT = sys.argv[1]

# 카드 원본은 앱/subject/cards.py에 있다.
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "앱" / "subject"))
from cards import C


def fmt(s):
    out, parts = [], s.split("```")
    for i, p in enumerate(parts):
        if i % 2 == 1:
            code = p.strip("\n").replace("\t", "    ")
            out.append('<pre style="text-align:left;font-family:Consolas,monospace;font-size:14px">' + html.escape(code) + "</pre>")
        else:
            t = html.escape(p.strip("\n")).replace("\n", "<br>")
            if t:
                out.append("<div>" + t + "</div>")
    return "".join(out)


model = genanki.Model(
    1607392319,
    "자료구조 기본",
    fields=[{"name": "앞면"}, {"name": "뒷면"}],
    templates=[{
        "name": "카드 1",
        "qfmt": "{{앞면}}",
        "afmt": "{{FrontSide}}<hr id=answer>{{뒷면}}",
    }],
    css=".card{font-family:'Malgun Gothic',sans-serif;font-size:18px;text-align:left;color:#000;background:#fff;line-height:1.5}",
)
deck = genanki.Deck(2059400110, "자료구조 2회고사")
for tag, q, a in C:
    deck.add_note(genanki.Note(model=model, fields=[fmt(q), fmt(a)], tags=[tag],
                               guid=genanki.guid_for(q)))
genanki.Package(deck).write_to_file(OUT + "/자료구조_2회고사.apkg")

with open(OUT + "/자료구조_2회고사.tsv", "w", encoding="utf-8", newline="") as f:
    f.write("#separator:tab\n#html:true\n#tags column:3\n")
    w = csv.writer(f, delimiter="\t", quoting=csv.QUOTE_MINIMAL)
    for tag, q, a in C:
        w.writerow([fmt(q), fmt(a), tag])

from collections import Counter
print(len(C), Counter(t for t, _, _ in C))
