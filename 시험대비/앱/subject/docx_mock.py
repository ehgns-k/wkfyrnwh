# 모의고사 회차를 학교 정기고사 양식의 DOCX(시험지, 정답)로 만들고 LibreOffice로 PDF도 만든다.
# 사용: python3 시험대비/앱/subject/docx_mock.py   (python-docx, fonttools, Pillow, LibreOffice 필요)
# 결과: 시험대비/모의고사/자료구조 모의고사 N회 인쇄본.pdf(시험지, 별지, 정답, 해설을 양면 인쇄 순서로 합친 것)
#       시험대비/모의고사/Source/ 에 문서별 DOCX와 PDF
#
# 학교 정기고사 시험지와 똑같이 만든다(혼자 공부하는 데만 쓴다). 기준은 시험대비/학교 기출/의 스캔본이다(300dpi에서 잰 값, 단위 mm).
# 학교 로고와 꼬리말 로고(subject/assets/)는 2024-2-2 기술·가정 원안지 1면에서 잘라 냈다.
#   - 용지 A4, 본문 폭 177mm(좌우 여백 16.4), 2단, 단 사이 7.4mm에 세로선
#   - 1면 머리말: '2024학년도 2학기 2회고사'(고딕), 과목명(굵은 고딕, 자간 넓음), 나이스 번호·성명 칸, 쪽 번호(굵은 기울임), 굵은 선
#   - 1면 왼쪽 위에 학교 로고(22mm)
#   - 2면부터 머리말: 과목명 가운데, 쪽 번호 오른쪽, 아래 굵은 선. 꼬리말: 굵은 선, 가운데 학교 이름 로고
#   - 마지막 면: '※ 마지막 면입니다.', 확인 사항 상자, 저작권 상자
#   - 본문 명조, 한글 높이 2.63mm, 줄 간격 4.75mm. 학교 글꼴(신명조 계열)은 상용 글꼴이라 나눔명조로 같은 크기를 맞췄다
#     (나눔명조 7.9pt의 한글 높이와 폭이 기출 본문과 같다). 글꼴은 문서에 넣어 어느 PC에서나 같게 보인다
#   - 코드: 테두리 상자, 첫 줄 '<C 코드>'(굵게), 본문과 같은 명조, 빈칸은 같은 크기의 상자 안에 ㉠ ㉡ (기술·가정 기출)
#   - <보기>: 위 테두리 가운데 '< 보 기 >' 상자. 선지는 짧으면 한 줄에 5개, 중간이면 3개
#   - 서답형: '서1(단답형).' 발문 끝 '물음에 답하시오.', 소문항 (1) (2), 소문항 번호 안내 (수학과 기출 서6)
import re, io, uuid, shutil, subprocess, pathlib, sys, zipfile, tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from docx import Document
from docx.shared import Mm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from PIL import Image, ImageDraw, ImageFont

from config import EXAM, CLASS_CODE
from studykit import csource
from mock import MOCK
import mock2, mock3, mock_merge, mock4  # noqa: F401  (MOCK 뒤에 나머지 문항을 붙인다)
from mock_sets import SETS, MINUTES, points
from refs import class_code

OUT = EXAM / "모의고사"
SRC = OUT / "Source"
src = csource.CSource(CLASS_CODE)

ASSETS = pathlib.Path(__file__).resolve().parent / "assets"
FIRST_TOP, TITLE_BEFORE, TITLE_AFTER = 42, 6, 17   # pt. 1면 머리말 세로 위치(연도 줄 26mm, 과목명 36mm, 칸 51mm, 굵은 선 65mm)
YEAR_LINE = "2026학년도 2학기 2회고사"     # 1면 첫 줄
GRADE, TERM, ROUND = "2", "2026학년도 2학기", "2회 고사"   # 정답 공개 머리
SERIF, SANS = "NanumMyeongjo", "NanumGothic"
FONT_FILES = {SERIF: ("NanumMyeongjo.ttf", "NanumMyeongjoBold.ttf"), SANS: ("NanumGothic.ttf", "NanumGothicBold.ttf")}
FONT_DIR = pathlib.Path("/usr/share/fonts/truetype/nanum")
BODY = 7.9          # pt. 한글 높이 2.63mm (기출과 같음)
LINE = 13.5         # pt. 줄 간격 4.75mm
CODE, CODE_LINE = 6.9, 9.3   # 코드 상자
SMALL, SMALL_LINE = 5.6, 7.4  # 긴 코드는 본문에 작게 싣고 별지에 본래 크기로 다시 싣는다(생명과학Ⅱ·고급 생명과학 기출의 별지)
LONG = 20                     # 이 줄 수를 넘는 코드가 '긴 코드'
ANNEX, ANNEX_LINE = 8.4, 11.6 # 별지의 코드 크기
# 이름이 같은 수업 함수를 구별하는 말(refs의 접두어)
KIND = {"단순": "단순 연결 리스트", "tail": "tail 원형 연결 리스트", "원형": "원형 연결 리스트", "이중": "이중 연결 리스트",
        "BST": "이진 탐색 트리", "원형큐": "원형 큐", "순차큐": "순차 큐"}
PAGE_W, MARGIN, GAP = 210, 16.4, 7.4
COL = (PAGE_W - 2 * MARGIN - GAP) / 2      # 단 폭 84.9mm
CIRC = "①②③④⑤"
BLANK_SYM = "㉠㉡㉢㉣㉤㉥㉦㉧"
BLANK = re.compile(r"\((가|나|다|라|마|바|사|아)\)")
GA = "가나다라마바사아"
to_sym = lambda s: BLANK.sub(lambda m: BLANK_SYM[GA.index(m.group(1))], s)

# 소문항 문장. 앱에서는 짧은 이름표(parts의 label)로 답을 받고, 시험지에는 학교 양식대로 문장으로 묻는다.
# 코드 빈칸은 '(1) 빈칸 ㉠ ~ ㉤에 들어갈 코드를 각각 쓰시오.'로 한 번에 묻는다.
SUBQ = {
    "M23": ["`insertAfterValue(head, 40, 45)`가 출력하는 메시지를 쓰시오.", "마지막 `printList(head)`의 출력 결과를 쓰시오."],
    "M25": ["마지막 연산 후 front의 값을 쓰시오.", "마지막 연산 후 rear의 값을 쓰시오.", "`enqueue(G)`를 실행한 결과를 쓰시오."],
    "M27": ["35를 탐색할 때 비교하는 노드를 비교 순서대로 쓰시오.", "수업 코드로 20을 삭제한 뒤 전위 순회한 결과를 쓰시오."],
    "M29": ["정점 0에서 시작한 DFS의 방문 순서를 쓰시오.", "정점 0에서 시작한 BFS의 방문 순서를 쓰시오."],
    "M54": ["main의 출력 결과를 쓰시오."],
    "M57": ["'큐가 가득 찼습니다.'가 출력될 때 enqueue에 전달된 값을 모두 쓰시오.", "두 번째, 세 번째 dequeue가 반환한 값을 차례로 쓰시오.",
            "마지막 front의 값을 쓰시오.", "마지막 rear의 값을 쓰시오.", "`print()`의 출력 결과를 쓰시오."],
    "M58": ["main 실행 뒤 중위 순회 결과를 쓰시오."],
    "M59": ["30을 대체한 값을 쓰시오.", "삭제 후 전위 순회 결과를 쓰시오.", "삭제 후 레벨 순회 결과를 쓰시오."],
    "M60": ["정점 2에서 시작한 DFS의 방문 순서를 쓰시오.", "정점 2에서 시작한 BFS의 방문 순서를 쓰시오."],
    "M85": ["main에서 `printList`가 출력하는 결과를 쓰시오."],
    "M87": ["main의 `print()`가 출력하는 결과를 쓰시오.", "main 실행이 끝난 뒤 front와 rear의 값을 차례로 쓰시오."],
    "M90": ["정점 0의 인접 리스트에 저장된 정점을 순서대로 쓰시오.", "정점 3에서 시작한 DFS의 방문 순서를 쓰시오.", "정점 3에서 시작한 BFS의 방문 순서를 쓰시오."],
    "M99": ["'스택이 가득 찼습니다.'가 출력되는 횟수를 쓰시오.", "printf로 출력되는 수를 출력 순서대로 쓰시오.",
            "실행이 끝난 뒤 stack[0] ~ stack[3]에 저장된 값을 차례로 쓰시오."],
    "M100": ["printf로 출력되는 수를 출력 순서대로 쓰시오.", "'스택이 비어 있습니다.'가 출력되는 횟수를 쓰시오.",
             "실행이 끝난 뒤 top의 값을 쓰시오.", "실행이 끝난 뒤 stack[0]에 저장된 값을 쓰시오."],
    "M101": ["'스택이 가득 찼습니다.'가 출력되는 횟수를 쓰시오.", "printf로 출력되는 수를 출력 순서대로 쓰시오.",
             "실행이 끝난 뒤 stack[0] ~ stack[2]에 저장된 값을 차례로 쓰시오."],
}

# 묶음 문항(기술·가정 기출 '[18~19] 다음을 읽고 물음에 답하시오.'). 첫 문항 id: (문항 id들, 제시문 첫 문장)
# 묶음의 수업 코드는 제시문에 한 번만 싣는다. 같은 회차의 다른 문항은 이미 실은 수업 코드를 다시 싣지 않는다.
GROUPS = {
    "M9": (("M9", "M10"), "다음은 수업의 배열 스택 코드이다."),
    "M40": (("M40", "M41"), "다음은 수업의 배열 스택 코드이다."),
    "M70": (("M70", "M71"), "다음은 수업의 배열 스택 코드이다."),
}

# 트리 그림. 괄호 표기: 노드(왼쪽, 오른쪽), 빈 자식은 비워 둔다. 앱은 같은 트리를 글자 그림으로 보여 준다.
TREES = {"M14": "8(3(1,6(4,7)),10(,14(13,)))", "M16": "50(40(30,),60)", "M48": "A(B(D,E),C(F,))", "M77": "A(B(D,E(G,)),C(,F))"}


# ---------------------------------------------------------------- 낮은 수준 도구
def set_font(run, name=SERIF, size=BODY, bold=False, italic=False, spacing=None):
    run.font.size = Pt(size); run.font.bold = bold; run.font.italic = italic; run.font.name = name
    rpr = run._element.get_or_add_rPr()
    f = rpr.find(qn("w:rFonts"))
    if f is None: f = OxmlElement("w:rFonts"); rpr.insert(0, f)
    for k in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"): f.set(qn(k), name)
    if spacing is not None:
        sp = OxmlElement("w:spacing"); sp.set(qn("w:val"), str(int(spacing * 20))); rpr.append(sp)
    return run


def pfmt(p, before=0, after=0, line=LINE, exact=True, left=0, hanging=0, first=0, align=None, keep=False, tabs=()):
    f = p.paragraph_format
    f.space_before, f.space_after = Pt(before), Pt(after)
    if line: f.line_spacing = Pt(line)
    if exact and line:
        from docx.enum.text import WD_LINE_SPACING
        f.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    f.left_indent = Mm(left + hanging)
    if hanging: f.first_line_indent = Mm(-hanging)
    elif first: f.first_line_indent = Mm(first)
    if align is not None: p.alignment = align
    f.keep_with_next = keep
    f.widow_control = True
    for t in tabs: f.tab_stops.add_tab_stop(Mm(t))
    return p


def border(el, side, sz=4, val="single", space=0):
    """el: pPr 또는 tcPr. sz는 1/8pt."""
    tag = "w:pBdr" if el.tag == qn("w:pPr") else "w:tcBorders"
    b = el.find(qn(tag))
    if b is None: b = OxmlElement(tag); el.append(b)
    e = OxmlElement(f"w:{side}")
    e.set(qn("w:val"), val); e.set(qn("w:sz"), str(sz)); e.set(qn("w:space"), str(space)); e.set(qn("w:color"), "000000")
    b.append(e)


def cell_border(cell, **sides):
    tcpr = cell._tc.get_or_add_tcPr()
    old = tcpr.find(qn("w:tcBorders"))
    if old is not None: tcpr.remove(old)
    for side in ("top", "left", "bottom", "right"):
        v = sides.get(side)
        border(tcpr, side, *(v if isinstance(v, tuple) else (v or 0,)), val="single" if v else "nil")


def cell_margins(table, top=0, left=0, bottom=0, right=0):
    tblpr = table._tbl.tblPr
    m = OxmlElement("w:tblCellMar")
    for side, v in (("top", top), ("left", left), ("bottom", bottom), ("right", right)):
        e = OxmlElement(f"w:{side}"); e.set(qn("w:w"), str(int(v / 25.4 * 1440))); e.set(qn("w:type"), "dxa"); m.append(e)
    tblpr.append(m)


def table(container, rows, widths, align=None):
    try:
        t = container.add_table(rows=rows, cols=len(widths))
    except TypeError:
        t = container.add_table(rows, len(widths), Mm(sum(widths)))
    t.autofit = False
    tblpr = t._tbl.tblPr
    ind = OxmlElement("w:tblInd"); ind.set(qn("w:w"), "0"); ind.set(qn("w:type"), "dxa"); tblpr.append(ind)
    for row in t.rows:
        for c, w in zip(row.cells, widths): c.width = Mm(w)
    grid = t._tbl.tblGrid
    for gc, w in zip(grid.findall(qn("w:gridCol")), widths): gc.set(qn("w:w"), str(int(w / 25.4 * 1440)))
    if align is not None: t.alignment = align
    return t


def row_height(row, mm, exact=False):
    trpr = row._tr.get_or_add_trPr()
    h = OxmlElement("w:trHeight"); h.set(qn("w:val"), str(int(mm / 25.4 * 1440))); h.set(qn("w:hRule"), "exact" if exact else "atLeast")
    trpr.append(h)
    cs = OxmlElement("w:cantSplit"); trpr.append(cs)


def field(p, code, cached, **font):
    """PAGE, NUMPAGES 같은 필드."""
    def fc(t):
        r = p.add_run(); set_font(r, **font); e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), t); r._element.append(e)
    fc("begin")
    r = p.add_run(); set_font(r, **font); it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = f" {code} "; r._element.append(it)
    fc("separate")
    set_font(p.add_run(cached), **font)
    fc("end")


def float_pic(run, path, width_mm, x_mm, y_mm):
    """그림을 쪽 기준 절대 위치(x, y mm)에 글자 뒤로 띄운다."""
    run.add_picture(str(path), width=Mm(width_mm))
    inl = run._element.find(".//" + qn("wp:inline"))
    emu = lambda mm: str(int(mm * 36000))
    ext = inl.find(qn("wp:extent"))
    anchor = OxmlElement("wp:anchor")
    for k, v in (("distT", "0"), ("distB", "0"), ("distL", "0"), ("distR", "0"), ("simplePos", "0"), ("relativeHeight", "0"),
                 ("behindDoc", "1"), ("locked", "0"), ("layoutInCell", "1"), ("allowOverlap", "1")):
        anchor.set(k, v)
    sp = OxmlElement("wp:simplePos"); sp.set("x", "0"); sp.set("y", "0"); anchor.append(sp)
    for tag, rel, val in (("wp:positionH", "page", x_mm), ("wp:positionV", "page", y_mm)):
        e = OxmlElement(tag); e.set("relativeFrom", rel)
        o = OxmlElement("wp:posOffset"); o.text = emu(val); e.append(o); anchor.append(e)
    anchor.append(ext)
    ee = OxmlElement("wp:effectExtent")
    for k in ("l", "t", "r", "b"): ee.set(k, "0")
    anchor.append(ee)
    anchor.append(OxmlElement("wp:wrapNone"))
    for tag in ("wp:docPr", "wp:cNvGraphicFramePr", "a:graphic"):
        e = inl.find(qn(tag))
        if e is not None: anchor.append(e)
    inl.getparent().replace(inl, anchor)


def inline(p, text, size=BODY, bold=False, name=SERIF):
    """`코드`와 **굵게**만 처리한다. 코드는 본문 글꼴 그대로 쓴다(기출과 같음)."""
    for part in re.split(r"(\*\*.+?\*\*|`[^`]+`)", text):
        if not part: continue
        if part.startswith("**"): set_font(p.add_run(part[2:-2]), name, size, True)
        elif part.startswith("`"): set_font(p.add_run(part[1:-1]), name, size, bold)
        else: set_font(p.add_run(part), name, size, bold)


# ---------------------------------------------------------------- 그림
def parse_tree(s):
    i = 0
    def node():
        nonlocal i
        j = i
        while i < len(s) and s[i] not in "(),": i += 1
        lab = s[j:i]
        if not lab: return None
        l = r = None
        if i < len(s) and s[i] == "(":
            i += 1; l = node(); i += 1; r = node(); i += 1
        return [lab, l, r]
    return node()


def tree_png(spec):
    """중위 순서로 x, 깊이로 y를 정해 원과 선으로 그린다."""
    root = parse_tree(spec); pos = {}; order = []
    def walk(n, d):
        if not n: return
        walk(n[1], d + 1); order.append(n); pos[id(n)] = (len(order) - 1, d); walk(n[2], d + 1)
    walk(root, 0)
    S, R = 90, 30            # 한 칸, 원 반지름 (px, 600dpi 기준으로 축소해 넣는다)
    depth = max(d for _, d in pos.values())
    W, H = (len(order) - 1) * S + 2 * R + 20, depth * S * 1.0 + 2 * R + 20
    im = Image.new("RGB", (int(W), int(H)), "white"); g = ImageDraw.Draw(im)
    font = ImageFont.truetype(str(FONT_DIR / FONT_FILES[SERIF][0]), 32)
    xy = lambda n: (R + 10 + pos[id(n)][0] * S, R + 10 + pos[id(n)][1] * S)
    def edges(n):
        if not n: return
        for c in n[1:]:
            if c: g.line([xy(n), xy(c)], fill="black", width=3); edges(c)
    edges(root)
    for n in order:
        x, y = xy(n)
        g.ellipse([x - R, y - R, x + R, y + R], fill="white", outline="black", width=3)
        g.text((x, y), n[0], fill="black", font=font, anchor="mm")
    buf = io.BytesIO(); im.save(buf, "PNG", dpi=(600, 600)); buf.seek(0)
    return buf, W / 600 * 25.4 * 1.15


def matrix(text):
    """'     0  1  2\\n0  [ 0  1  0 ]' 꼴의 인접 행렬."""
    lines = [l for l in text.split("\n") if l.strip()]
    head = lines[0].split()
    rows = [(l.split("[")[0].strip(), l.split("[")[1].split("]")[0].split()) for l in lines[1:]]
    return head, rows


# ---------------------------------------------------------------- 문서 조각
def cont_field(p):
    """Word에서는 마지막 면이 아닐 때만 보이는 { IF { PAGE } < { NUMPAGES } "< 다음 면 계속 >" "" }."""
    font = dict(name=SANS, size=9.5, bold=True, spacing=1.2)
    def fc(t):
        r = p.add_run(); set_font(r, **font); e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), t); r._element.append(e)
    def instr(t):
        r = p.add_run(); set_font(r, **font); it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = t; r._element.append(it)
    fc("begin"); instr(" IF ")
    fc("begin"); instr(" PAGE "); fc("separate"); set_font(p.add_run("1"), **font); fc("end")
    instr(" < ")
    fc("begin"); instr(" NUMPAGES "); fc("separate"); set_font(p.add_run("2"), **font); fc("end")
    instr(' "< 다음 면 계속 >" "" ')
    fc("separate"); set_font(p.add_run("< 다음 면 계속 >"), **font); fc("end")


def footer(sec, cont=True, right=None):
    """굵은 선(본문 아래 271.5mm)과 학교 이름 로고(280.6mm, 폭 26.3mm). 모든 면 같음."""
    for f in (sec.first_page_footer, sec.footer):
        p = f.paragraphs[0]; pfmt(p, line=13, align=WD_ALIGN_PARAGRAPH.RIGHT)
        border(p._p.get_or_add_pPr(), "top", sz=14, space=0)
        if cont:   # 오른쪽 '< 다음 면 계속 >'. 마지막 면에서는 PDF를 만들 때 지운다(mask_last_footer)
            cont_field(p)
        p2 = f.add_paragraph(); pfmt(p2, before=12, line=None, exact=False, align=WD_ALIGN_PARAGRAPH.CENTER)
        p2.add_run().add_picture(str(ASSETS / "cnsa_footer.png"), width=Mm(27.4))
        if right:   # 별지의 '(인)'
            p2.add_run("\t"); set_font(p2.add_run(right), SERIF, 9)
            p2.paragraph_format.tab_stops.add_tab_stop(Mm(170), 2)


class Exam:
    def __init__(self, title, sub, pages_hint=6):
        self.doc = Document()
        self.title, self.sub = title, sub
        self.grouped = set()      # 묶음 제시문에 수업 코드가 있는 문항
        self.annex = []           # 별지: [문항 번호들, 제목, 코드 줄]
        self.no = ""              # 지금 쓰는 문항 번호(별지 표의 '문항 번호')
        self.gap = 8
        st = self.doc.styles["Normal"]
        st.font.size = Pt(BODY); st.font.name = SERIF
        rpr = st.element.get_or_add_rPr()
        f = rpr.find(qn("w:rFonts"))
        if f is None: f = OxmlElement("w:rFonts"); rpr.insert(0, f)
        for k in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"): f.set(qn(k), SERIF)
        lang = OxmlElement("w:lang"); lang.set(qn("w:eastAsia"), "ko-KR"); rpr.append(lang)
        # 한글 단어 단위 줄바꿈(기출과 같음)
        ppr = st.element.get_or_add_pPr()
        for tag in ("w:wordWrap",):
            e = OxmlElement(tag); e.set(qn("w:val"), "0"); ppr.append(e)
        e = OxmlElement("w:jc"); e.set(qn("w:val"), "both"); ppr.append(e)
        sec = self.doc.sections[0]
        sec.page_width, sec.page_height = Mm(210), Mm(297)
        sec.left_margin = sec.right_margin = Mm(MARGIN)
        sec.top_margin, sec.bottom_margin = Mm(29), Mm(26)
        sec.header_distance, sec.footer_distance = Mm(10.5), Mm(9.6)
        sec.different_first_page_header_footer = True
        self.sec = sec

    # 머리말과 꼬리말
    def headers(self, first_line):
        sec = self.sec
        # 1면
        h = sec.first_page_header
        p = h.paragraphs[0]; pfmt(p, before=FIRST_TOP, line=17, align=WD_ALIGN_PARAGRAPH.CENTER)
        set_font(p.add_run(first_line), SANS, 12.5)
        float_pic(p.add_run(), ASSETS / "cnsa_logo.png", 24.4, 15.2, 28.4)
        p = h.add_paragraph(); pfmt(p, before=TITLE_BEFORE, after=TITLE_AFTER, line=34, align=WD_ALIGN_PARAGRAPH.CENTER)
        set_font(p.add_run(" ".join(self.title)), SANS, 25, bold=True, spacing=3)
        t = table(h, 1, [32.3, 21, 7.44, 7.44, 7.44, 7.44, 7.44, 10.4, 14.5, 38.3, 23.5])
        row_height(t.rows[0], 9, exact=True)
        cell_margins(t)
        cells = t.rows[0].cells
        for k, c in enumerate(cells):
            c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            on = k in (1, 2, 3, 4, 5, 6, 8, 9)
            cell_border(c, top=4 if on else 0, bottom=4 if on else 0, left=4 if on else 0, right=4 if on else 0)
            pfmt(c.paragraphs[0], line=None, exact=False, align=WD_ALIGN_PARAGRAPH.CENTER)
        set_font(cells[1].paragraphs[0].add_run("나이스 번호"), SERIF, 10.2)
        set_font(cells[8].paragraphs[0].add_run("성명"), SERIF, 10.2)
        pn = cells[10].paragraphs[0]; pn.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        field(pn, "PAGE", "1", name=SANS, size=20, bold=True, italic=True)
        set_font(pn.add_run("/"), SANS, 20, True, True)
        field(pn, "NUMPAGES", "6", name=SANS, size=20, bold=True, italic=True)
        p = h.add_paragraph(); pfmt(p, before=0, after=0, line=11.5)
        border(p._p.get_or_add_pPr(), "bottom", sz=14, space=1)
        # 2면부터
        h = sec.header
        p = h.paragraphs[0]; pfmt(p, line=26, align=WD_ALIGN_PARAGRAPH.CENTER, tabs=())
        t = table(h, 1, [40, 97.2, 40])
        cells = t.rows[0].cells
        for c in cells:
            cell_border(c); c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.BOTTOM
        p.getparent = None
        h._element.remove(p._p)
        c = cells[1].paragraphs[0]; pfmt(c, line=26, align=WD_ALIGN_PARAGRAPH.CENTER)
        set_font(c.add_run(" ".join(self.title)), SANS, 17, bold=True, spacing=1.5)
        c = cells[2].paragraphs[0]; pfmt(c, line=26, align=WD_ALIGN_PARAGRAPH.RIGHT)
        field(c, "PAGE", "2", name=SANS, size=20, bold=True, italic=True)
        set_font(c.add_run("/"), SANS, 20, True, True)
        field(c, "NUMPAGES", "6", name=SANS, size=20, bold=True, italic=True)
        p = h.add_paragraph(); pfmt(p, line=4)
        border(p._p.get_or_add_pPr(), "bottom", sz=14, space=1)
        # 꼬리말: 굵은 선, 가운데 학교 이름 로고
        footer(sec)

    def columns(self):
        sectpr = self.sec._sectPr
        cols = sectpr.find(qn("w:cols"))
        if cols is None: cols = OxmlElement("w:cols"); sectpr.append(cols)
        cols.set(qn("w:num"), "2"); cols.set(qn("w:space"), str(int(GAP / 25.4 * 1440))); cols.set(qn("w:sep"), "1")

    # 본문
    def p(self, **kw):
        p = self.doc.add_paragraph(); pfmt(p, **kw); return p

    def notes(self, lines):
        for i, t in enumerate(lines):
            p = self.p(hanging=2.2, line=12.8, before=0)
            set_font(p.add_run("◦ "), SERIF, BODY)
            for part in re.split(r"(\[\])", t):
                if part == "[]":   # 과목코드 두 칸
                    for k in range(2):
                        if k: set_font(p.add_run("\u200a"), SERIF, BODY)
                        r = p.add_run("\u2002\u2002"); set_font(r, SERIF, BODY)
                        b = OxmlElement("w:bdr")
                        for k2, v in (("w:val", "single"), ("w:sz", "4"), ("w:space", "0"), ("w:color", "000000")): b.set(qn(k2), v)
                        r._element.get_or_add_rPr().append(b)
                elif part:
                    set_font(p.add_run(part), SERIF, BODY)
        p = self.p(line=6, after=0)
        border(p._p.get_or_add_pPr(), "bottom", sz=6, space=1)

    def section_title(self, text, before=14):
        p = self.p(before=before, after=10 if before == 14 else 2, line=16, align=WD_ALIGN_PARAGRAPH.CENTER, keep=True)
        set_font(p.add_run(f"< {text} >"), SERIF, 10.5, bold=True)

    def box(self, lines, title=None, code=True, width=COL, keep_next=True, size=None, container=None):
        """코드 상자. lines: [(들여쓰기 단계, 문자열)]. 빈칸 ㉠ 등은 같은 크기의 상자로 그린다.
        긴 코드는 작게 싣고 별지에 다시 싣는다."""
        if container is None and code and len(lines) > LONG:
            key = (title, tuple(lines))
            hit = next((a for a in self.annex if a[1:] == [title, lines]), None)
            if hit is None: self.annex.append([[self.no], title, lines])
            elif self.no not in hit[0]: hit[0].append(self.no)
            size = size or (SMALL, SMALL_LINE)
        t = table(container if container is not None else self.doc, 1, [width])
        c = t.rows[0].cells[0]
        cell_border(c, top=4, left=4, bottom=4, right=4)
        first = c.paragraphs[0]
        size, line = size or ((CODE, CODE_LINE) if code else (BODY, 12))
        if title:
            pfmt(first, line=line + 1, before=1, align=WD_ALIGN_PARAGRAPH.LEFT)
            set_font(first.add_run(f"<{title}>"), SERIF, size + 0.3, bold=True)
        for k, (lv, s) in enumerate(lines):
            p = first if (k == 0 and not title) else c.add_paragraph()
            pfmt(p, line=line, left=3.6 * lv, align=WD_ALIGN_PARAGRAPH.LEFT, hanging=0)
            if k == len(lines) - 1: p.paragraph_format.space_after = Pt(1.5)
            for part in re.split(f"([{BLANK_SYM}])", s):
                if not part: continue
                if part in BLANK_SYM:
                    r = p.add_run("\u2002" * 4 + part + "\u2002" * 4); set_font(r, SERIF, size)
                    rpr = r._element.get_or_add_rPr(); b = OxmlElement("w:bdr")
                    for k2, v in (("w:val", "single"), ("w:sz", "4"), ("w:space", "0"), ("w:color", "000000")): b.set(qn(k2), v)
                    rpr.append(b)
                else:
                    set_font(p.add_run(part), SERIF, size)
        t.rows[0]._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))   # 상자는 쪼개지 않는다(기출과 같음)
        cell_margins(t, top=0.6, left=1.8, bottom=0.6, right=1.5)
        if container is None: self.p(line=3, keep=keep_next)
        return t

    def bogi(self, items):
        t = table(self.doc, 2, [COL / 2 - 9, 18, COL / 2 - 9])
        r0, r1 = t.rows
        for r in t.rows: r._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        a, b, c = r0.cells
        cell_border(a, bottom=4); cell_border(c, bottom=4); cell_border(b)
        for x in (a, b, c): x.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        pfmt(b.paragraphs[0], line=11, align=WD_ALIGN_PARAGRAPH.CENTER)
        set_font(b.paragraphs[0].add_run("< 보 기 >"), SERIF, BODY)
        for x in (a, c): pfmt(x.paragraphs[0], line=5.5, keep=True)
        b.paragraphs[0].paragraph_format.keep_with_next = True
        m = r1.cells[0].merge(r1.cells[1]).merge(r1.cells[2])
        cell_border(m, left=4, right=4, bottom=4)
        first = m.paragraphs[0]
        for k, (ch, text) in enumerate(items):
            p = first if k == 0 else m.add_paragraph()
            pfmt(p, line=LINE, hanging=3.4, before=1.5 if k == 0 else 0, after=1.5 if k == len(items) - 1 else 0, keep=True)
            set_font(p.add_run(f"{ch}. "), SERIF, BODY); inline(p, text)
        cell_margins(t, top=0, left=1.8, bottom=0, right=1.8)
        self.p(line=4, keep=True)

    def options(self, opts):
        w = [est(o) for o in opts]
        if max(w) + 5 <= COL / 5:
            per, tabs = 5, [COL / 5 * k for k in range(1, 5)]
        elif max(w) + 5 <= COL / 3:
            per, tabs = 3, [COL / 3, COL / 3 * 2]
        elif max(w) + 5 <= COL / 2:
            per, tabs = 2, [COL / 2]
        else:
            per, tabs = 1, []
        for i in range(0, len(opts), per):
            p = self.p(line=LINE, hanging=3.6 if per == 1 else 0, tabs=tabs, before=2 if i == 0 else 0, keep=i + per < len(opts))
            for j, o in enumerate(opts[i:i + per]):
                if j: p.add_run("\t")
                set_font(p.add_run(f"{CIRC[i + j]} "), SERIF, BODY); inline(p, o)


def est(s):
    """선지 글자 폭 어림(mm)."""
    s = re.sub(r"[`*]", "", s)
    return sum(2.85 if ord(ch) > 0x2000 else 1.45 for ch in s)


def md_blocks(text):
    """문항 본문을 (종류, 내용) 조각으로 나눈다: para, code, pre, list."""
    out = []
    for m in re.finditer(r"```(\w*)\n(.*?)```|((?:(?!```).)+)", text, re.S):
        if m.group(2) is not None:
            out.append(("code" if m.group(1) == "c" else "pre", m.group(2).rstrip("\n")))
        else:
            for para in re.split(r"\n\s*\n", m.group(3)):
                para = para.strip()
                if not para: continue
                if all(l.strip().startswith("- ") for l in para.split("\n")):
                    out.append(("list", [l.strip()[2:] for l in para.split("\n")]))
                else:
                    out.append(("para", " ".join(l.strip() for l in para.split("\n"))))
    return out


def code_lines(code):
    """탭과 4칸 공백을 들여쓰기 단계로 바꾼다."""
    res = []
    for l in code.split("\n"):
        if not l.strip(): continue
        lead = l[:len(l) - len(l.lstrip())]
        lv = lead.count("\t") + (len(lead.replace("\t", "")) // 4)
        res.append((lv, l.strip()))
    return res


def split_bogi(stem):
    m = re.search(r"(?m)^ㄱ\. ", stem)
    if not m: return stem, []
    head, block = stem[:m.start()].rstrip(), stem[m.start():]
    return head, [(c, t.strip()) for c, t in re.findall(r"(?ms)^([ㄱ-ㅎ])\. (.*?)(?=^[ㄱ-ㅎ]\. |\Z)", block)]


def order(ids):
    q = lambda i: MOCK[int(i[1:]) - 1]
    return sorted(ids, key=lambda i: (q(i)["kind"] == "wr", q(i)["ch"], int(i[1:])))


def answer_text(p):
    return p.get("model") or (p["accept"][0] if p["accept"] else "")


# ---------------------------------------------------------------- 시험지
def exam_docx(st, gap=8):
    ids = order(st["ids"])
    qs = [dict(MOCK[int(i[1:]) - 1], id=i) for i in ids]
    pts = points([(q["id"], q["kind"], q["ch"], q["killer"], len(q.get("parts") or [])) for q in qs])
    n_mc = sum(q["kind"] == "mc" for q in qs)
    E = Exam("자료구조", st["title"]); E.gap = gap
    E.headers(YEAR_LINE)
    E.columns()
    E.notes(["자신이 응시해야 하는 과목의 문제지인지 확인하고, 답안지에 학번, 이름, 과목명, 과목코드([])를 기입하시오.",
             "문제지의 총 면수와 인쇄상태를 확인하시오.",
             "문항 번호와 문항 내 세부 기호를 반드시 기입한 후 답안을 작성하시오(미기입한 서답형 답안은 오답 처리됨)."])
    E.section_title("선택형 문항")
    for k, q in enumerate(qs):
        if q["id"] in GROUPS:
            members, intro = GROUPS[q["id"]]
            idx = [i for i, x in enumerate(qs) if x["id"] in members]
            assert idx == list(range(k, k + len(members))), members
            E.grouped.update(members)
            p = E.p(before=E.gap, keep=True)
            set_font(p.add_run(f"[{k + 1}~{k + len(members)}] {intro} 다음을 읽고 물음에 답하시오."), SERIF, BODY)
            refs = []
            for x in qs[k:k + len(members)]:
                refs += [r for r in x["refs"] if r not in refs]
            E.no = f"{k + 1}~{k + len(members)}"
            for j, n in enumerate(refs):
                E.box(code_lines(class_code(src, n)[1]), title=ref_title(n), keep_next=j == len(refs) - 1)
        if q["kind"] == "wr" and k == n_mc:
            E.section_title("서답형(단답형) 문항", before=18)
            p = E.p(left=2.5, hanging=0, before=0, after=6, keep=True)
            set_font(p.add_run("※ 문항 번호와 문항 내 세부 기호를 반드시 기입한 후 답안을 작성하시오(미기입한 서답형 답안은 오답 처리됨)."), SERIF, BODY, bold=True)
        no = f"{k + 1}." if q["kind"] == "mc" else f"서{k + 1 - n_mc}(단답형)."
        E.no = f"{k + 1}" if q["kind"] == "mc" else f"서{k + 1 - n_mc}"
        question(E, q, no, f"[{pts[q['id']]:.1f}점]", first=(k == 0 or k == n_mc))
    end_box(E)
    return E.doc, qs, pts, E.annex


def ref_title(n):
    name = class_code(src, n)[0]
    pre = n.split(".")[0] if "." in n else None
    return f"수업 코드: {name}" + (f"({KIND[pre]})" if pre in KIND else "")


def question(E, q, no, pt, first=False):
    stem = to_sym(q["stem"])
    head, bogi = split_bogi(stem)
    blocks = md_blocks(head)
    if q["kind"] == "wr":
        # 학교 양식: 발문은 '물음에 답하시오.'로 끝나고 소문항이 따른다
        b0 = blocks[0][1]
        b0 = re.sub(r"빈칸 ㉠ ~ (.)를 채우고, .*?(쓰시오|답하시오)\.", "물음에 답하시오.", b0)
        if "답하시오" not in b0: b0 += " 물음에 답하시오."
        blocks[0] = ("para", b0)
    # 배점은 묻는 문장 끝에 붙인다
    ask = next((i for i, (t, v) in enumerate(blocks) if t == "para" and re.search(r"\?|시오\.", v)), 0)
    gap = E.gap if not first else 4
    if q["id"] in E.grouped and q["id"] in GROUPS: gap = 4
    for i, (kind, v) in enumerate(blocks):
        if kind == "para":
            p = E.p(hanging=3.2 if i == 0 else 0, left=0 if i == 0 else 3.2, before=gap if i == 0 else 2, keep=True)
            if i == 0: set_font(p.add_run(no + " "), SERIF, BODY)
            inline(p, v)
            if i == ask: set_font(p.add_run(" " + pt), SERIF, BODY)
        elif kind == "list":
            for t in v:
                p = E.p(left=5, hanging=2.4, keep=True); set_font(p.add_run("• "), SERIF, BODY); inline(p, t)
        elif kind == "code":
            E.box(code_lines(v), title="C 코드")
        elif kind == "pre":
            figure(E, q["id"], v)
    if bogi: E.bogi(bogi)
    # 문제에서 쓰는 수업 코드는 문항마다 싣는다(앞 문항에 있어도 다시 싣는다). 묶음 문항은 제시문에 있다
    todo = [] if q["id"] in E.grouped else q["refs"]
    for j, n in enumerate(todo):
        # 수업 코드 상자 사이에서는 단을 넘길 수 있다. 마지막 상자는 선지와 붙여 둔다
        E.box(code_lines(class_code(src, n)[1]), title=ref_title(n), keep_next=j == len(todo) - 1)
    if q["kind"] == "mc":
        E.options([to_sym(o) for o in q["options"]])
    else:
        parts = q["parts"]
        blank = [p for p in parts if p["type"] == "code"]
        subs = SUBQ.get(q["id"])
        assert subs is not None and len(subs) == len(parts) - len(blank), q["id"]
        qs = ([f"빈칸 {to_sym(blank[0]['label'])} ~ {to_sym(blank[-1]['label'])}에 들어갈 코드를 각각 쓰시오."] if blank else []) + subs
        for j, t in enumerate(qs):
            p = E.p(left=3.2, hanging=5, before=3 if j == 0 else 1, keep=True)
            set_font(p.add_run(f"({j + 1}) "), SERIF, BODY); inline(p, t)
        p = E.p(left=0, hanging=2.6, before=4, line=12)
        set_font(p.add_run("* 소문항 번호 표기가 없는 경우 첫 번째 작성한 것은 (1), 두 번째 작성한 것은 (2)로 간주한다."), SERIF, BODY - 0.3, bold=True)


def figure(E, qid, text):
    if qid in TREES:
        buf, w = tree_png(TREES[qid])
        p = E.p(line=None, exact=False, align=WD_ALIGN_PARAGRAPH.CENTER, before=3, after=3, keep=True)
        p.add_run().add_picture(buf, width=Mm(min(w, COL - 10)))
        return
    if re.search(r"^\s*\d+\s+\[", text, re.M):
        head, rows = matrix(text)
        n = len(head)
        t = table(E.doc, n + 1, [8] + [7] * n, align=WD_TABLE_ALIGNMENT.CENTER)
        vals = [[""] + head] + [[r] + v for r, v in rows]
        for i, row in enumerate(t.rows):
            for j, c in enumerate(row.cells):
                cell_border(c, top=4 if i == 1 else 0, bottom=4 if i == n else 0, left=4 if j == 1 else 0, right=4 if j == n else 0)
                p = c.paragraphs[0]; pfmt(p, line=12, align=WD_ALIGN_PARAGRAPH.CENTER, keep=i < n)
                set_font(p.add_run(vals[i][j]), SERIF, BODY, bold=(i == 0 or j == 0))
        E.p(line=4)
        return
    E.box([(0, l) for l in text.split("\n") if l.strip()], code=False)


def end_box(E):
    p = E.p(before=20, after=8, line=20, align=WD_ALIGN_PARAGRAPH.CENTER, keep=True)
    set_font(p.add_run("※ 마지막 면입니다."), SANS, 13, bold=True)
    t = table(E.doc, 1, [COL])
    t.rows[0]._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
    c = t.rows[0].cells[0]; cell_border(c, top=4, left=4, bottom=4, right=4)
    p = c.paragraphs[0]; pfmt(p, line=LINE, before=2, keep=True)
    set_font(p.add_run("* 확인 사항"), SERIF, BODY, bold=True)
    p = c.add_paragraph(); pfmt(p, line=LINE, hanging=2.2, after=2, keep=True)
    set_font(p.add_run("◦ 답안지의 해당란에 필요한 내용을 정확히 기입(표기)했는지 확인하시오."), SERIF, BODY)
    cell_margins(t, top=0.5, left=1.8, bottom=0.5, right=1.8)
    E.p(line=6, keep=True)
    t = table(E.doc, 1, [COL])
    t.rows[0]._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
    c = t.rows[0].cells[0]; cell_border(c, top=4, left=4, bottom=4, right=4)
    for k, line in enumerate(["※ 이 문제의 저작권은 충남삼성고등학교에 있으며, 저작권법에 의해 보호를 받습니다. 전재와 복제는 금지되며, 이를 어길 시 법률에 의해 처벌될 수 있습니다.",
                              "※ 교육과정상 선행출제된 문제 없음."]):
        p = c.paragraphs[0] if k == 0 else c.add_paragraph()
        pfmt(p, line=LINE, hanging=3, before=2 if k == 0 else 0, after=2 if k else 0)
        set_font(p.add_run(line), SERIF, BODY)
    cell_margins(t, top=0.5, left=1.8, bottom=0.5, right=1.8)


# ---------------------------------------------------------------- 정답
def plain_doc(left=17, top=25, bottom=26):
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Mm(210), Mm(297)
    sec.left_margin = sec.right_margin = Mm(left); sec.top_margin = Mm(top); sec.bottom_margin = Mm(bottom)
    sec.footer_distance = Mm(9.6)
    st_ = doc.styles["Normal"]; st_.font.size = Pt(9); st_.font.name = SANS
    rpr = st_.element.get_or_add_rPr(); f = OxmlElement("w:rFonts")
    for k in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"): f.set(qn(k), SANS)
    rpr.insert(0, f)
    return doc, sec


def key_docx(st, qs, pts):
    """정답 공개(2024-2-2 기술가정 답안지와 같은 모양)와 해설(따로 된 문서)."""
    n_mc = sum(q["kind"] == "mc" for q in qs)
    doc, sec = plain_doc()
    sec.footer.paragraphs[0].add_run().add_picture(str(ASSETS / "cnsa_footer.png"), width=Mm(27.4))
    sec.footer.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    W = 176
    def put(c, text, size, bold=False, align=WD_ALIGN_PARAGRAPH.CENTER, name=SANS, before=3, after=3):
        p = c.paragraphs[0]; pfmt(p, line=None, exact=False, align=align, before=before, after=after)
        for k, part in enumerate(text.split("\n")):
            if k: p.add_run().add_break()
            set_font(p.add_run(part), name, size, bold)
    # 머리 상자: 바깥 테두리만
    t = table(doc, 2, [14, 20, 52, 26, 18, 46])
    for i, row in enumerate(t.rows):
        for j, c in enumerate(row.cells):
            cell_border(c, top=8 if i == 0 else 0, bottom=8 if i == 1 else 0, left=8 if j == 0 else 0, right=8 if j == 5 else 0)
            c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    a = t.cell(0, 0).merge(t.cell(0, 1)); b = t.cell(0, 2).merge(t.cell(0, 4))
    put(a, f"{GRADE}  학년", 13, True, before=8); put(b, "정답 공개", 21, True, before=8); put(t.cell(0, 5), TERM, 12, True, before=8)
    put(t.cell(1, 0), f"차수\n{st['title'][:-1]}", 10, True, after=6); put(t.cell(1, 1), "과목명", 11, True, after=6)
    put(t.cell(1, 2), "자료구조", 17, True, after=6); put(t.cell(1, 3), "과목코드", 11, True, after=6)
    put(t.cell(1, 4), "", 15, True, after=6); put(t.cell(1, 5), ROUND, 12, True, align=WD_ALIGN_PARAGRAPH.CENTER, after=10)
    for c in t.rows[0].cells: c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.BOTTOM
    p = doc.add_paragraph(); pfmt(p, line=8)
    # 정답표: 왼쪽 선택형, 오른쪽 서답형
    t = table(doc, 1, [44, 6, 126])
    for c in t.rows[0].cells: cell_border(c)
    left, right = t.cell(0, 0), t.cell(0, 2)
    lt = left.add_table(rows=n_mc + 1, cols=2); lt.autofit = False
    left._tc.remove(left.paragraphs[0]._p)
    for i, row in enumerate(lt.rows):
        row_height(row, 7)
        for j, c in enumerate(row.cells):
            c.width = Mm(22)
            cell_border(c, top=12 if i in (6, 11) else 4, bottom=12 if i in (5, 10) else 4, left=4, right=4)
            c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            if i == 0: shade(c, "DCE6F2")
            text = ("선택형 문항", "선택형 정답")[j] if i == 0 else (str(i) if j == 0 else CIRC[qs[i - 1]["answer"] - 1])
            put(c, text, 9.5, i == 0)
    left.add_paragraph()
    rt = right.add_table(rows=len(qs) - n_mc + 1, cols=2); rt.autofit = False
    right._tc.remove(right.paragraphs[0]._p)
    for i, row in enumerate(rt.rows):
        for j, c in enumerate(row.cells):
            c.width = Mm(22 if j == 0 else 104)
            cell_border(c, top=4, bottom=4, left=4, right=4)
            c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            if i == 0:
                shade(c, "E2EFDA"); put(c, ("서답형 문항", "서답형 정답")[j], 9.5, True); continue
            q = qs[n_mc + i - 1]
            if j == 0: put(c, f"서{i}", 9.5); continue
            blank = [(to_sym(p["label"]), answer_text(p)) for p in q["parts"] if p["type"] == "code"]
            other = [answer_text(p) for p in q["parts"] if p["type"] != "code"]
            lines = []
            if blank: lines.append("(1) " + ",  ".join(f"{l} {a}" for l, a in blank))
            lines += [f"({k + 1 + bool(blank)}) {a}" for k, a in enumerate(other)]
            p0 = c.paragraphs[0]
            for k, l in enumerate(lines):
                p = p0 if k == 0 else c.add_paragraph()
                pfmt(p, line=None, exact=False, before=2 if k == 0 else 0, after=2 if k == len(lines) - 1 else 0, align=WD_ALIGN_PARAGRAPH.LEFT)
                set_font(p.add_run(l), SANS, 9)
    right.add_paragraph()
    return doc


def annex_docx(st, annex):
    """별지(생명과학Ⅱ, 고급 생명과학 기출과 같은 모양): 머리 상자, '문항 번호 | 자료' 표, 꼬리말 로고와 '(인)'.
    본문에 작게 실은 긴 코드를 본래 크기로 다시 싣는다."""
    doc, sec = plain_doc(top=20)
    footer(sec, cont=False, right="(인)")
    W = 176
    def put(c, text, size, bold=False, align=WD_ALIGN_PARAGRAPH.CENTER, before=3, after=3):
        p = c.paragraphs[0]; pfmt(p, line=None, exact=False, align=align, before=before, after=after)
        set_font(p.add_run(text), SANS, size, bold)
    t = table(doc, 2, [14, 20, 52, 26, 18, 46])
    for i, row in enumerate(t.rows):
        for j, c in enumerate(row.cells):
            cell_border(c, top=8 if i == 0 else 0, bottom=8 if i == 1 else 0, left=8 if j == 0 else 0, right=8 if j == 5 else 0)
            c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    a = t.cell(0, 0).merge(t.cell(0, 1)); b = t.cell(0, 2).merge(t.cell(0, 4))
    put(a, f"{GRADE}  학년", 13, True, before=8); put(b, "별 지", 21, True, before=8); put(t.cell(0, 5), TERM, 12, True, before=8)
    c = t.cell(1, 0).merge(t.cell(1, 1)); put(c, "과목명", 11, True, after=6)
    c = t.cell(1, 2).merge(t.cell(1, 4)); put(c, "자료구조", 17, True, after=6)
    put(t.cell(1, 5), ROUND, 12, True, after=10)
    for c in t.rows[0].cells: c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.BOTTOM
    p = doc.add_paragraph(); pfmt(p, line=8)
    t = table(doc, 1 + len(annex), [20, W - 20])
    hdr = t.rows[0]._tr.get_or_add_trPr(); e = OxmlElement("w:tblHeader"); hdr.append(e)   # 다음 면에도 머리 행
    for i, row in enumerate(t.rows):
        if i: row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        for j, c in enumerate(row.cells):
            cell_border(c, top=8 if i == 0 else 4, bottom=8 if i == len(annex) else 4, left=8 if j == 0 else 4, right=8 if j == 1 else 4)
            c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    put(t.cell(0, 0), "문항 번호", 9.5); put(t.cell(0, 1), "자료", 9.5)
    E = Exam.__new__(Exam); E.annex = []; E.no = ""; E.doc = doc
    for i, (nos, title, lines) in enumerate(annex, 1):
        put(t.cell(i, 0), ", ".join(nos), 10)
        c = t.cell(i, 1)
        pfmt(c.paragraphs[0], line=4)
        E.box(lines, title=title, width=W - 26, size=(ANNEX, ANNEX_LINE), container=c)
        pfmt(c.add_paragraph(), line=4)
    return doc


def explain_docx(st, qs, pts):
    n_mc = sum(q["kind"] == "mc" for q in qs)
    doc, sec = plain_doc()
    p = doc.add_paragraph(); set_font(p.add_run(f"자료구조 {st['title']} 해설"), SANS, 13, True)
    border(p._p.get_or_add_pPr(), "bottom", sz=10, space=1)
    new = doc.add_section(WD_SECTION.CONTINUOUS)
    cols = new._sectPr.find(qn("w:cols"))
    if cols is None: cols = OxmlElement("w:cols"); new._sectPr.append(cols)
    cols.set(qn("w:num"), "2"); cols.set(qn("w:space"), str(int(8 / 25.4 * 1440))); cols.set(qn("w:sep"), "1")
    for i, q in enumerate(qs):
        no = f"{i + 1}." if i < n_mc else f"서{i + 1 - n_mc}."
        p = doc.add_paragraph(); pfmt(p, line=None, exact=False, before=0, after=5, hanging=4)
        p.paragraph_format.line_spacing = 1.25
        set_font(p.add_run(no + " "), SERIF, 8.5, True)
        if q["kind"] == "mc": set_font(p.add_run(CIRC[q["answer"] - 1] + " "), SERIF, 8.5, True)
        set_font(p.add_run(f"[{pts[q['id']]:.1f}점] "), SERIF, 8.5)
        ex = to_sym(q["explain"]).replace("\n", " ")
        for part in re.split(r"(\*\*.+?\*\*|`[^`]+`)", ex):
            if not part: continue
            if part.startswith("**"): set_font(p.add_run(part[2:-2]), SERIF, 8.5, True)
            elif part.startswith("`"): set_font(p.add_run(part[1:-1]), SERIF, 8.5)
            else: set_font(p.add_run(part), SERIF, 8.5)
    return doc


def shade(cell, color):
    tcpr = cell._tc.get_or_add_tcPr()
    s = OxmlElement("w:shd"); s.set(qn("w:val"), "clear"); s.set(qn("w:color"), "auto"); s.set(qn("w:fill"), color); tcpr.append(s)


# ---------------------------------------------------------------- 글꼴 넣기
def embed_fonts(path, text):
    """쓰인 글자만 남긴 나눔 글꼴을 DOCX에 넣는다(Word의 '파일에 글꼴 포함'과 같은 방식, OFL 글꼴)."""
    from fontTools import subset
    chars = set(text) | set("  .,:;()[]<>{}=+-*/%&|!?'\"_#0123456789") | set(CIRC + BLANK_SYM + "◦•※*ㄱㄴㄷ")
    with zipfile.ZipFile(path) as z:
        files = {n: z.read(n) for n in z.namelist()}
    rels = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">']
    fonts_xml = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<w:fonts xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">']
    k = 0
    for fam, (reg, bold) in FONT_FILES.items():
        emb = []
        for kind, fn in (("Regular", reg), ("Bold", bold)):
            opts = subset.Options(); opts.name_IDs = ["*"]; opts.name_languages = ["*"]; opts.notdef_outline = True
            ft = subset.load_font(str(FONT_DIR / fn), opts)
            s = subset.Subsetter(opts); s.populate(text="".join(chars)); s.subset(ft)
            buf = io.BytesIO(); subset.save_font(ft, buf, opts); data = bytearray(buf.getvalue())
            g = uuid.uuid4(); key = bytes.fromhex(g.hex)[::-1]
            for i in range(32): data[i] ^= key[i % 16]
            k += 1
            files[f"word/fonts/font{k}.odttf"] = bytes(data)
            rels.append(f'<Relationship Id="rIdF{k}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/font" Target="fonts/font{k}.odttf"/>')
            emb.append(f'<w:embed{kind} r:id="rIdF{k}" w:fontKey="{{{str(g).upper()}}}"/>')
        fonts_xml.append(f'<w:font w:name="{fam}"><w:charset w:val="81"/><w:family w:val="{"roman" if fam == SERIF else "swiss"}"/><w:pitch w:val="variable"/>{"".join(emb)}</w:font>')
    rels.append("</Relationships>"); fonts_xml.append("</w:fonts>")
    files["word/fontTable.xml"] = "".join(fonts_xml).encode()
    files["word/_rels/fontTable.xml.rels"] = "\n".join(rels).encode()
    ct = files["[Content_Types].xml"].decode()
    if 'Extension="odttf"' not in ct:
        ct = ct.replace("<Default ", '<Default Extension="odttf" ContentType="application/vnd.openxmlformats-officedocument.obfuscatedFont"/><Default ', 1)
    files["[Content_Types].xml"] = ct.encode()
    s = files["word/settings.xml"].decode()
    s = re.sub(r"<w:zoom(?![^>]*w:percent)", '<w:zoom w:percent="100"', s)
    if "embedTrueTypeFonts" not in s:
        s = re.sub(r"(<w:zoom[^>]*/>)", r"\1<w:embedTrueTypeFonts/><w:saveSubsetFonts/>", s, count=1)
        assert "embedTrueTypeFonts" in s
    files["word/settings.xml"] = s.encode()
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for n, d in files.items(): z.writestr(n, d)


def doc_text(doc):
    parts = []
    def walk(el):
        for t in el.iter(qn("w:t")): parts.append(t.text or "")
    walk(doc.element)
    for s in doc.sections:
        for h in (s.header, s.first_page_header, s.footer, s.first_page_footer): walk(h._element)
    return "".join(parts)


# ---------------------------------------------------------------- 요소 순서
# Word는 스키마 순서가 틀린 파일을 손상된 파일로 본다. 직접 붙인 요소를 스키마 순서로 다시 놓는다.
ORDER = {
    "pPr": "pStyle keepNext keepLines pageBreakBefore framePr widowControl numPr suppressLineNumbers pBdr shd tabs suppressAutoHyphens kinsoku wordWrap overflowPunct topLinePunct autoSpaceDE autoSpaceDN bidi adjustRightInd snapToGrid spacing ind contextualSpacing mirrorIndents suppressOverlap jc textDirection textAlignment textboxTightWrap outlineLvl divId cnfStyle rPr sectPr pPrChange",
    "rPr": "rStyle rFonts b bCs i iCs caps smallCaps strike dstrike outline shadow emboss imprint noProof snapToGrid vanish webHidden color spacing w kern position sz szCs highlight u effect bdr shd fitText vertAlign rtl cs em lang eastAsianLayout specVanish oMath",
    "tcPr": "cnfStyle tcW gridSpan hMerge vMerge tcBorders shd noWrap tcMar textDirection tcFitText vAlign hideMark",
    "tblPr": "tblStyle tblpPr tblOverlap bidiVisual tblStyleRowBandSize tblStyleColBandSize tblW jc tblCellSpacing tblInd tblBorders shd tblLayout tblCellMar tblLook",
    "sectPr": "headerReference footerReference footnotePr endnotePr type pgSz pgMar paperSrc pgBorders lnNumType pgNumType cols formProt vAlign noEndnote titlePg textDirection bidi rtlGutter docGrid printerSettings sectPrChange",
    "pBdr": "top left bottom right between bar",
    "tcBorders": "top start left bottom end right insideH insideV tl2br tr2bl",
}
ORDER = {qn("w:" + k): {qn("w:" + t): i for i, t in enumerate(v.split())} for k, v in ORDER.items()}


def fix_order(root):
    for el in root.iter(*ORDER):
        rank = ORDER[el.tag]
        kids = list(el)
        kids.sort(key=lambda e: rank.get(e.tag, 999))
        for e in kids: el.remove(e)
        for e in kids: el.append(e)


def save(doc, path):
    fix_order(doc.element); fix_order(doc.styles.element)
    for s in doc.sections:
        for h in (s.header, s.first_page_header, s.footer, s.first_page_footer): fix_order(h._element)
    doc.save(path)
    embed_fonts(path, doc_text(doc))


def to_pdf(path):
    with tempfile.TemporaryDirectory() as t:
        subprocess.run(["soffice", f"-env:UserInstallation=file://{t}/u", "--headless", "--convert-to", "pdf", "--outdir", str(path.parent), str(path)],
                       check=True, capture_output=True)
    pdf = path.with_suffix(".pdf")
    mask_last_footer(pdf)
    return pdf


def mask_last_footer(pdf):
    """마지막 면의 '< 다음 면 계속 >'을 지운다. Word는 쪽 번호 조건을 쓸 수 있지만 LibreOffice는 IF 필드를 계산하지 않는다."""
    from pypdf import PdfReader, PdfWriter
    from reportlab.pdfgen import canvas
    from reportlab.lib.units import mm
    r = PdfReader(str(pdf))
    page = r.pages[-1]
    if "다음면계속" not in re.sub(r"\s", "", page.extract_text() or ""): return
    buf = io.BytesIO(); c = canvas.Canvas(buf, pagesize=(210 * mm, 297 * mm))
    c.setFillColorRGB(1, 1, 1)
    c.rect(140 * mm, (297 - 276.0) * mm, 56 * mm, 5.4 * mm, fill=1, stroke=0); c.save()
    buf.seek(0); page.merge_page(PdfReader(buf).pages[0])
    w = PdfWriter()
    for pg in r.pages: w.add_page(pg)
    with open(pdf, "wb") as f: w.write(f)


def print_pdf(parts, out):
    """회차 인쇄본. 양면 인쇄에서 각 문서가 새 장의 앞면에서 시작하도록 홀수 쪽 문서 뒤에 빈 면을 넣는다."""
    from pypdf import PdfReader, PdfWriter
    w = PdfWriter()
    for f in parts:
        r = PdfReader(str(f))
        w.append(r, outline_item=f.stem)
        if len(r.pages) % 2:
            box = r.pages[0].mediabox
            w.add_blank_page(width=box.width, height=box.height)
    with open(out, "wb") as fh: w.write(fh)
    return len(w.pages)


def main():
    SRC.mkdir(parents=True, exist_ok=True)
    from pypdf import PdfReader
    for st in SETS:
        name = f"자료구조 모의고사 {st['title']}"
        # 면 수는 문항에 맞춘다(기출도 과목마다 4~7면). 문항 품질을 면 수보다 앞세운다
        doc, qs, pts, annex = exam_docx(st, 10)
        p = SRC / f"{name}.docx"; save(doc, p)
        files = [p]
        if annex:
            pa = SRC / f"{name} 별지.docx"; save(annex_docx(st, annex), pa); files.append(pa)
        pk = SRC / f"{name} 정답.docx"; save(key_docx(st, qs, pts), pk)
        pe = SRC / f"{name} 해설.docx"; save(explain_docx(st, qs, pts), pe)
        files += [pk, pe]
        if "--docx" in sys.argv: continue
        pdfs = []
        for f in files:
            pdf = to_pdf(f); pdfs.append(pdf)
            print(pdf.name, len(PdfReader(str(pdf)).pages), "쪽")
        out = OUT / f"{name} 인쇄본.pdf"
        print(out.name, print_pdf(pdfs, out), "쪽")


if __name__ == "__main__":
    main()
