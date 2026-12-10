# 모의고사 회차. 모든 회차는 같은 설계표를 따른다(build.py가 확인한다).
# 학교 정기고사 형식: 50분, 선택형 14문항 + 서답형(단답형) 6문항 = 20문항, 100점, 시험지 6면.
# 배점은 points()가 문항마다 정한다
MINUTES = 50
POINTS = {"mc": 3, "wr": 5}
# 단원별 (선택형, 서답형) 문항 수
BLUEPRINT = {"03": (1, 1), "04": (3, 1), "05": (1, 0), "06": (1, 1), "07": (4, 1), "08": (2, 1), "09": (2, 1)}

M = lambda *ns: ["M%d" % n for n in ns]
# 문항 풀(M1 ~ M95)에서 코드·그림·<보기> 문항을 골라 회차를 만든다. 고르지 않은 문항은 앱의 문항 풀에만 남는다
SETS = [
    dict(title="1회", ids=M(2, 3, 5, 6, 9, 12, 13, 14, 15, 16, 18, 96, 20, 93, 21, 23, 25, 27, 29, 31)),
    dict(title="2회", ids=M(33, 35, 37, 38, 41, 42, 44, 45, 47, 48, 49, 50, 51, 94, 53, 55, 57, 58, 60, 62)),
    dict(title="3회", ids=M(64, 65, 66, 69, 71, 72, 74, 75, 76, 77, 79, 80, 81, 95, 83, 84, 87, 89, 90, 91)),
]


def points(qs):
    """회차 문항 [(id, kind, killer, 답 칸 수)] -> {id: 배점}. 합계 100점, 0.1점 단위.
    학교 정기고사처럼 문항마다 배점을 다르게 준다. 선택형 3, 서답형 5를 기준으로
    어려운 문항(killer)은 0.5, 서답형은 답 칸이 4개를 넘는 만큼 칸마다 0.2를 더한 뒤 100점에 맞춘다."""
    w = {i: (POINTS[k] + (0.5 if kl else 0) + (0.2 * max(0, n - 4) if k == "wr" else 0)) for i, k, kl, n in qs}
    tot = sum(w.values())
    raw = {i: 1000 * v / tot for i, v in w.items()}          # 0.1점 단위
    got = {i: int(r) for i, r in raw.items()}
    for i in sorted(raw, key=lambda i: raw[i] - got[i], reverse=True)[:1000 - sum(got.values())]:
        got[i] += 1
    return {i: g / 10 for i, g in got.items()}
