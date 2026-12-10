# 모의고사 회차. 모든 회차는 같은 설계표를 따른다(build.py가 확인한다).
# 50분, 선택형 20문항 + 단답형 10문항 = 100점. 배점은 points()가 문항마다 정한다
MINUTES = 50
POINTS = {"mc": 3, "wr": 4}
# 단원별 (선택형, 서답형) 문항 수
BLUEPRINT = {"03": (2, 1), "04": (5, 3), "05": (2, 0), "06": (2, 1), "07": (5, 2), "08": (2, 1), "09": (2, 2)}

M = lambda *ns: ["M%d" % n for n in ns]
# 병합 정렬이 추가되어 Chapter 09 선택형 하나씩을 병합 정렬 문항으로 바꿨다: 1회 M32 → M93, 2회 M52 → M94, 3회 M82 → M95
SETS = [
    dict(title="1회", ids=M(*range(1, 8), *range(9, 28), *range(29, 32), 93)),
    dict(title="2회", ids=M(*range(33, 52), *range(53, 63), 94)),
    dict(title="3회", ids=M(*range(63, 82), *range(83, 93), 95)),
]


def points(qs):
    """회차 문항 [(id, kind, killer, 답 칸 수)] -> {id: 배점}. 합계 100점, 0.1점 단위.
    학교 정기고사처럼 문항마다 배점을 다르게 준다. 선택형 3, 서답형 4를 기준으로
    어려운 문항(killer)은 0.5, 서답형은 답 칸이 4개를 넘는 만큼 칸마다 0.2를 더한 뒤 100점에 맞춘다."""
    w = {i: (POINTS[k] + (0.5 if kl else 0) + (0.2 * max(0, n - 4) if k == "wr" else 0)) for i, k, kl, n in qs}
    tot = sum(w.values())
    raw = {i: 1000 * v / tot for i, v in w.items()}          # 0.1점 단위
    got = {i: int(r) for i, r in raw.items()}
    for i in sorted(raw, key=lambda i: raw[i] - got[i], reverse=True)[:1000 - sum(got.values())]:
        got[i] += 1
    return {i: g / 10 for i, g in got.items()}
