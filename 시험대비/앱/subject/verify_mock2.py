# 모의고사 2회 추적형 정답 확인. 출력 앞의 M 번호는 문항 번호이다.
# 사용: python3 시험대비/앱/subject/verify_mock2.py
J=lambda a:" ".join(map(str,a))
# M33 forward-loop insert bug: {10,20,30,40} c4 MAX5 insert 99 at 1
l=[10,20,30,40,0]; c=4; idx=1
for i in range(idx,c): l[i+1]=l[i]
l[idx]=99; c+=1; print("M33", J(l[:c]), c)
# M34 seq ops on full array
l=[10,20,30,40,50]; c=5; msg=[]
def ins(v,i):
    global c
    if c==5: msg.append("full"); return
    if i<0 or i>c: msg.append("pos"); return
    for k in range(c-1,i-1,-1): l[k+1]=l[k]
    l[i]=v; c+=1
def dele(i):
    global c
    if c==0: msg.append("empty"); return
    if i<0 or i>=c: msg.append("dpos"); return
    for k in range(i,c-1): l[k]=l[k+1]
    c-=1
dele(4); ins(5,0); dele(5); ins(60,5); print("M34", J(l[:c]), c, msg, J(l))
# M36 tail circular: insertLast10, insertFront5, insertLast20, insertFront1
L=[]
L.append(10); L.insert(0,5); L.append(20); L.insert(0,1); print("M36", J(L), "tail", L[-1], "tail->next", L[0])
# M53 배열 삽입, 삭제 추적 (메모리 전체)
l=[0]*5; c=0; msg=[]
def ia(v,i):
    global c
    if c==5: msg.append("full"); return
    if i<0 or i>c: msg.append(v); return
    for k in range(c-1,i-1,-1): l[k+1]=l[k]
    l[i]=v; c+=1
def da(i):
    global c
    if c==0 or i<0 or i>=c: msg.append("del"); return
    for k in range(i,c-1): l[k]=l[k+1]
    c-=1
ia(10,0); ia(20,1); ia(30,2); ia(40,3); da(0); ia(50,5); ia(60,1); da(3)
print("M53 오류", msg, "메모리", J(l), "count", c)
# M55 head 원형 리스트 맨 앞 삽입 (마지막 노드를 찾는 반복 횟수)
L=[]; it=[]
for v in [10,20,30]: it.append(max(0,len(L)-1)); L.insert(0,v)
print("M55", J(L), "head에서 next 세 번", L[3%len(L)], "반복", it)
# M40 stack MAX3
st=[]; out=[]
def push(x):
    if len(st)==3: out.append("full"); return
    st.append(x)
def pop():
    if not st: out.append("empty"); return -1
    return st.pop()
for x in [1,2,3,4]: push(x)
a=pop(); push(5); b=st[-1]; cc=pop(); d=pop()
print("M40", out, a,b,cc,d, "top", len(st)-1, st)
# M41 possible stack perms
def possible(seq,n=5):
    s=[]; nxt=1
    for x in seq:
        while nxt<=x: s.append(nxt); nxt+=1
        if not s or s[-1]!=x: return False
        s.pop()
    return True
for q in ["3 2 5 4 1","3 1 2 4 5","5 3 4 2 1","4 5 3 1 2","2 5 3 4 1","1 4 2 3 5"]:
    print("M41", q, possible(list(map(int,q.split()))))
# M42 sequential queue MAX4
Q=[0]*4; f=0; r=-1; out=[]
def enq(x):
    global r
    if r==3: out.append("full"); return
    r+=1; Q[r]=x
def deq():
    global f
    if f>r: out.append("empty"); return -1
    v=Q[f]; f+=1; return v
for x in [10,20,30,40]: enq(x)
v1=deq(); v2=deq(); enq(50); print("M42", v1,v2,out,"front",f,"rear",r,"print",J(Q[f:r+1]))
# M43 circular MAX6 front4 rear1
print("M43 count", (1-4+6)%6, "idx", [(4+k)%6 for k in range(1,4)], "next rear", (1+1)%6)

class N:
    def __init__(s,d): s.d=d; s.l=s.r=None
def ins(r,d):
    if r is None: return N(d)
    if d<r.d: r.l=ins(r.l,d)
    elif d>r.d: r.r=ins(r.r,d)
    return r
def fmin(r):
    while r.l: r=r.l
    return r
def dele(r,d):
    if r is None: return None
    if d<r.d: r.l=dele(r.l,d)
    elif d>r.d: r.r=dele(r.r,d)
    else:
        if not r.l and not r.r: return None
        if not r.l: return r.r
        if not r.r: return r.l
        t=fmin(r.r); r.d=t.d; r.r=dele(r.r,t.d)
    return r
pre=lambda r: [] if r is None else [r.d]+pre(r.l)+pre(r.r)
ino=lambda r: [] if r is None else ino(r.l)+[r.d]+ino(r.r)
def lvl(r):
    q=[r]; o=[]
    while q:
        c=q.pop(0); o.append(c.d)
        if c.l: q.append(c.l)
        if c.r: q.append(c.r)
    return o
# M44 level order queue after printing 5
t=N(1); t.l=N(2); t.r=N(3); t.l.l=N(4); t.l.r=N(5); t.r.r=N(6); t.l.r.l=N(7); t.l.r.r=N(8); t.r.r.l=N(9)
q=[t]; 
while q:
    c=q.pop(0)
    if c.l: q.append(c.l)
    if c.r: q.append(c.r)
    if c.d==5: print("M44 after 5:", J([x.d for x in q])); 
print("M44 level", J(lvl(t)), "pre", J(pre(t)), "in", J(ino(t)))
# M45 전위 순회로 이진 탐색 트리를 만든 뒤 후위 순회
r=None
for v in [50,30,20,40,35,70,60,80]: r=ins(r,v)
def post(r): return [] if r is None else post(r.l)+post(r.r)+[r.d]
print("M45 pre", J(pre(r)), "post", J(post(r)))
# M46 search 42
r=None
for v in [50,30,70,20,40,60,80,35,45]: r=ins(r,v)
c=r; path=[]
while c: 
    path.append(c.d)
    if 42==c.d: break
    c=c.l if 42<c.d else c.r
print("M46", J(path), len(path))
# M47 AVL
def h(n): return 0 if n is None else 1+max(h(n.l),h(n.r))
LOG=[]
def rr(y): x=y.l; y.l=x.r; x.r=y; return x
def rl(x): y=x.r; x.r=y.l; y.l=x; return y
def avl(n,d):
    if n is None: return N(d)
    if d<n.d: n.l=avl(n.l,d)
    elif d>n.d: n.r=avl(n.r,d)
    else: return n
    b=h(n.l)-h(n.r)
    if b>1 and d<n.l.d: LOG.append((n.d,"LL")); return rr(n)
    if b<-1 and d>n.r.d: LOG.append((n.d,"RR")); return rl(n)
    if b>1 and d>n.l.d: LOG.append((n.d,"LR")); n.l=rl(n.l); return rr(n)
    if b<-1 and d<n.r.d: LOG.append((n.d,"RL")); n.r=rr(n.r); return rl(n)
    return n
t=None
for v in [30,20,40,50,60]: t=avl(t,v)
print("M47", LOG, J(pre(t)))
# M59 BST delete
r=None
for v in [60,30,80,20,45,70,90,40,50,42]: r=ins(r,v)
r=dele(r,30); print("M59 pre", J(pre(r)), "lvl", J(lvl(r)))
# M58
r=None
for v in [50,30,70,30,60]: r=ins(r,v)
print("M58 in", J(ino(r)), "pre", J(pre(r)))
# graphs
def dfs(adj,s):
    v=set(); o=[]
    def go(x):
        v.add(x); o.append(x)
        for y in adj[x]:
            if y not in v: go(y)
    go(s); return o
def bfs(adj,s,watch=None):
    v={s}; q=[s]; o=[]
    while q:
        x=q.pop(0); o.append(x)
        for y in adj[x]:
            if y not in v: v.add(y); q.append(y)
        if x==watch: print("M50 queue after",x,":",J(q))
    return o
adj={i:[] for i in range(6)}
for u,w in [(0,2),(0,1),(1,3),(2,3),(2,4),(3,5),(4,5)]: adj[u].append(w); adj[w].append(u)
print("M60 adj", adj, "dfs2", J(dfs(adj,2)), "bfs2", J(bfs(adj,2)))
adj2={0:[1,2,3],1:[0,4],2:[0,4,5],3:[0,5],4:[1,2,6],5:[2,3,6],6:[4,5]}
print("M50 bfs0", J(bfs(adj2,0,watch=2)))
# sorts
a=[2,1,3,4,5]; comp=0; passes=0; sw=0
for i in range(4):
    s=0; passes+=1
    for j in range(4-i):
        comp+=1
        if a[j]>a[j+1]: a[j],a[j+1]=a[j+1],a[j]; s=1; sw+=1
    if not s: break
print("M51 passes", passes, "comp", comp, "swaps", sw)
a=[1,3,2,4,5]; comp=0; ex=0; rows=[]
for i in range(4):
    m=i
    for j in range(i+1,5):
        comp+=1
        if a[j]<a[m]: m=j
    a[i],a[m]=a[m],a[i]; ex+=1; rows.append(J(a))
print("M52 comp", comp, "exch", ex, rows)
a=[4,9,2,7,5,1,8,6]; log=[]; sw=[0]
def part(lo,hi):
    p=a[hi]; i=lo-1; s=0
    for j in range(lo,hi):
        if a[j]<p: i+=1; a[i],a[j]=a[j],a[i]; s+=1
    a[i+1],a[hi]=a[hi],a[i+1]; s+=1
    log.append((lo,hi,i+1,J(a),s)); return i+1
def qs(lo,hi):
    if lo<hi: p=part(lo,hi); qs(lo,p-1); qs(p+1,hi)
qs(0,7); print("M61", log, J(a))
a=[7,4,5,1,3]; sh=0; rows=[]
for i in range(1,5):
    k=a[i]; j=i-1
    while j>=0 and a[j]>k: a[j+1]=a[j]; j-=1; sh+=1
    a[j+1]=k; rows.append(J(a))
print("M62", rows, "shifts", sh)
# M57 circular MAX4
Q=[0]*4; f=r=0; out=[]
def en(x):
    global r
    if (r+1)%4==f: out.append("full"+str(x)); return
    r=(r+1)%4; Q[r]=x
def de():
    global f
    if f==r: out.append("empty"); return -1
    f=(f+1)%4; return Q[f]
vals=[]
vals.append(de())
for x in [1,2,3,4]: en(x)
vals.append(de()); vals.append(de())
for x in [5,6,7]: en(x)
i=f; pr=[]
while i!=r: i=(i+1)%4; pr.append(Q[i])
print("M57", vals, out, "front", f, "rear", r, "print", J(pr))
