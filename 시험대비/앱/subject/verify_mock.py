# 모의고사 추적형 문항의 정답을 수업 코드와 같은 로직으로 계산한다.
class N:
    def __init__(s, d): s.d, s.l, s.r, s.h = d, None, None, 1

def ins(r, d):
    if r is None: return N(d)
    if d < r.d: r.l = ins(r.l, d)
    elif d > r.d: r.r = ins(r.r, d)
    return r

def fmin(r):
    while r.l: r = r.l
    return r

def dele(r, d):
    if r is None: return None
    if d < r.d: r.l = dele(r.l, d)
    elif d > r.d: r.r = dele(r.r, d)
    else:
        if not r.l and not r.r: return None
        if not r.l: return r.r
        if not r.r: return r.l
        t = fmin(r.r); r.d = t.d; r.r = dele(r.r, t.d)
    return r

def pre(r): return [] if r is None else [r.d] + pre(r.l) + pre(r.r)
def ino(r): return [] if r is None else ino(r.l) + [r.d] + ino(r.r)
def post(r): return [] if r is None else post(r.l) + post(r.r) + [r.d]
def path(r, d):
    p = []
    while r:
        p.append(r.d)
        if d == r.d: break
        r = r.l if d < r.d else r.r
    return p

def H(n): return n.h if n else 0
def up(n): n.h = 1 + max(H(n.l), H(n.r))
def bf(n): return H(n.l) - H(n.r)
def rr(y):
    x = y.l; y.l = x.r; x.r = y; up(y); up(x); return x
def lr(x):
    y = x.r; x.r = y.l; y.l = x; up(x); up(y); return y
LOG = []
def avl(n, d):
    if n is None: return N(d)
    if d < n.d: n.l = avl(n.l, d)
    else: n.r = avl(n.r, d)
    up(n); b = bf(n)
    if b > 1 and d < n.l.d: LOG.append((n.d, "LL")); return rr(n)
    if b < -1 and d > n.r.d: LOG.append((n.d, "RR")); return lr(n)
    if b > 1: LOG.append((n.d, "LR")); n.l = lr(n.l); return rr(n)
    if b < -1: LOG.append((n.d, "RL")); n.r = rr(n.r); return lr(n)
    return n

def build_from(prel, inl):
    if not prel: return None
    n = N(prel[0]); k = inl.index(prel[0])
    n.l = build_from(prel[1:k+1], inl[:k]); n.r = build_from(prel[k+1:], inl[k+1:])
    return n

def dfs(adj, s):
    out, vis = [], set()
    def go(v):
        vis.add(v); out.append(v)
        for w in adj[v]:
            if w not in vis: go(w)
    go(s); return out

def bfs(adj, s):
    out, vis, q = [], {s}, [s]
    while q:
        v = q.pop(0); out.append(v)
        for w in adj[v]:
            if w not in vis: vis.add(w); q.append(w)
    return out

def bubble(a):
    a = a[:]; n = len(a); comps = 0; passes = []
    for i in range(n - 1):
        sw = 0
        for j in range(n - 1 - i):
            comps += 1
            if a[j] > a[j+1]: a[j], a[j+1] = a[j+1], a[j]; sw = 1
        passes.append(a[:])
        if not sw: break
    return passes, comps

def insertion(a):
    a = a[:]; out = []
    for i in range(1, len(a)):
        key = a[i]; j = i - 1
        while j >= 0 and a[j] > key: a[j+1] = a[j]; j -= 1
        a[j+1] = key; out.append(a[:])
    return out

def cq(ops, MAX):
    f = r = 0; res = []
    for op in ops:
        if op == "X":
            if f == r: res.append("empty")
            else: f = (f + 1) % MAX
        else:
            if (r + 1) % MAX == f: res.append(f"full {op}")
            else: r = (r + 1) % MAX
    return f, r, res

def J(x): return " ".join(map(str, x))

if __name__ == "__main__":
    # M13, M14
    t = None
    for v in [8, 3, 10, 1, 6, 14, 4, 7, 13]: t = ins(t, v)
    print("M13 right-root-left", J(list(reversed(ino(t)))))
    t = dele(t, 3); print("M14 pre after del 3", J(pre(t)))
    # M16
    LOG.clear(); t = None
    for v in [50, 40, 60, 30, 20]: t = avl(t, v)
    print("M16", LOG, J(pre(t)))
    # M20
    print("M20", bubble([3, 1, 4, 2, 5]))
    # M26
    t = build_from([1, 2, 4, 7, 3, 5, 6, 8], [4, 7, 2, 1, 5, 3, 8, 6])
    print("M26 post", J(post(t)), "ino check", J(ino(t)))
    # M27
    t = None
    for v in [40, 20, 60, 10, 30, 50, 70, 35]: t = ins(t, v)
    print("M27 path35", J(path(t, 35)))
    t = dele(t, 20); print("M27 pre after del 20", J(pre(t)))
    # M28
    LOG.clear(); t = None
    for v in [10, 20, 30, 40, 50]: t = avl(t, v)
    print("M28", LOG, J(pre(t)))
    # M29
    adj = {0: [1, 3], 1: [0, 2, 4], 2: [1, 5], 3: [0, 4], 4: [1, 3, 5], 5: [2, 4]}
    print("M29 dfs", J(dfs(adj, 0)), "bfs", J(bfs(adj, 0)))
    # M30
    a = [6, 2, 8, 1, 4]; rows = []; cmp = 0
    for i in range(len(a) - 1):
        m = i
        for j in range(i + 1, len(a)):
            cmp += 1
            if a[j] < a[m]: m = j
        a[i], a[m] = a[m], a[i]; rows.append(list(a))
    print("M30 sel", rows, cmp)
    # M25
    print("M25", cq(["A", "B", "C", "D", "X", "X", "E", "F", "G"], 5))
    # M31
    a = [7, 2, 9, 4, 1, 5]; log = []
    def part(lo, hi):
        piv, i = a[hi], lo - 1
        for j in range(lo, hi):
            if a[j] < piv: i += 1; a[i], a[j] = a[j], a[i]
        a[i + 1], a[hi] = a[hi], a[i + 1]; log.append((lo, hi, i + 1, list(a))); return i + 1
    def qs(lo, hi):
        if lo < hi: p = part(lo, hi); qs(lo, p - 1); qs(p + 1, hi)
    qs(0, 5)
    print("M31 first", J(log[0][3]), "ret", log[0][2], "calls", len(log), J(a))
