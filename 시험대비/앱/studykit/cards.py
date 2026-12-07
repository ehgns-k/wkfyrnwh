# 플래시카드를 앱 형식으로 만든다.
# 뒷면에 코드 블록이 있는 카드는 코드 카드(kind: code)가 된다. 코드의 핵심 줄이 빈칸이 되고
# 키보드로 직접 써서 자동 채점한다. 나머지는 개념 카드(뒤집어 보고 스스로 평가)다.
import hashlib, json, re
from .cloze import cloze


class CardIds:
    """카드 번호를 ids.json에 고정한다.
    카드를 중간에 넣거나 순서를 바꿔도 기존 카드의 학습 기록이 다른 카드로 옮겨 가지 않는다.
    앞면 글이나 단원 태그를 고치면 새 카드로 취급된다."""

    def __init__(self, path):
        self.path = path
        self.reg = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}

    def __call__(self, tag, front):
        k = hashlib.sha1((tag + "\n" + front.strip()).encode("utf-8")).hexdigest()[:16]
        if k not in self.reg:
            self.reg[k] = "C%d" % (max([int(v[1:]) for v in self.reg.values()] + [0]) + 1)
        return self.reg[k]

    def save(self):
        self.path.write_text(json.dumps(self.reg, ensure_ascii=False, indent=0, sort_keys=True) + "\n", encoding="utf-8")


def make_cards(src, H, ids, chapter_of=lambda tag: tag[2:]):
    """src: [(태그, 앞면, 뒷면)]. 태그 'Ch03'에서 단원 번호를 얻는 방법은 chapter_of로 바꾼다."""
    cards = []
    for tag, q, a in src:
        c = {"id": ids(tag, q), "ch": chapter_of(tag),
             "front": H(q.replace("\n```", "\n\n```")), "back": H(a.replace("\n```", "\n\n```"))}
        m = re.search(r"```c?\n(.*?)```", a, re.S)
        if m:
            tpl, slots = cloze(m.group(1).rstrip("\n").replace("\t", "    "))
            note = (a[:m.start()] + a[m.end():]).strip()
            c.update(kind="code", code=tpl, slots=slots, note=H(note) if note else "")
        cards.append(c)
    assert len({c["id"] for c in cards}) == len(cards), "카드 앞면 중복"
    return cards
