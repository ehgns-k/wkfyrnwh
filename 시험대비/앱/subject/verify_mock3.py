# 모의고사 3회 추적형 정답 확인. 출력 앞의 M 번호는 문항 번호이다.
# 연결 리스트, 배열, 스택 문항은 C로, 트리, 그래프, 정렬 문항은 파이썬으로 따라간다.
# 사용: python3 시험대비/앱/subject/verify_mock3.py (gcc 필요)
import subprocess, tempfile, os

C_SRC = r"""
#include <stdio.h>
#include <stdlib.h>
#define MAX 5
/* ---- array ---- */
void insertArray(int list[], int* count, int value, int index) {
	if (*count == MAX) { printf("[full]"); return; }
	if (index < 0 || index > *count) { printf("[badins]"); return; }
	for (int i = *count - 1; i >= index; i--) list[i + 1] = list[i];
	list[index] = value; (*count)++;
}
int dloops;
void deleteArray(int list[], int* count, int index) {
	if (*count == 0) { printf("[empty]"); return; }
	if (index < 0 || index >= *count) { printf("[baddel]"); return; }
	for (int i = index; i < *count - 1; i++) { list[i] = list[i + 1]; dloops++; }
	(*count)--;
}
void deleteBug(int list[], int* count, int index) {
	if (*count == 0) return;
	if (index < 0 || index >= *count) return;
	for (int i = index; i < *count - 1; i++) list[i] = list[i + 1];
	*count--;
}
void moveToFront(int list[], int* count, int idx) { int v = list[idx]; deleteArray(list, count, idx); insertArray(list, count, v, 0); }
/* ---- doubly ---- */
typedef struct D { struct D* prev; int data; struct D* next; } D;
D* cn(int d) { D* n = calloc(1, sizeof(D)); n->data = d; return n; }
void dInsFront(D** h, int d) { D* n = cn(d); if (!*h) { *h = n; return; } n->next = *h; (*h)->prev = n; *h = n; }
void dInsAfterBug(D* head, int target, int data) {
	D* curr = head; while (curr && curr->data != target) curr = curr->next;
	D* n = cn(data);
	if (curr->next != NULL) { n->prev = curr; n->next = curr->next; curr->next = n; curr->next->prev = n; }
	else { n->prev = curr; n->next = curr->next; curr->next = n; }
}
void dInsAfter(D* head, int target, int data) {
	D* curr = head; while (curr && curr->data != target) curr = curr->next;
	D* n = cn(data);
	if (curr->next != NULL) { n->prev = curr; n->next = curr->next; curr->next->prev = n; curr->next = n; }
	else { n->prev = curr; n->next = curr->next; curr->next = n; }
}
void dprint(D* h) { for (D* c = h; c; c = c->next) printf("%d ", c->data); printf("| "); D* c = h; while (c->next) c = c->next; for (int k = 0; c && k < 8; k++) { printf("%d ", c->data); c = c->prev; } printf("\n"); }
void dInsLast(D** h, int d) { D* n = cn(d); if (!*h) { *h = n; return; } D* c = *h; while (c->next) c = c->next; n->prev = c; c->next = n; }
int msgs;
void dDel(D** head, int target) {
	D* curr = *head; while (curr != NULL && curr->data != target) curr = curr->next;
	if (curr == NULL) { msgs++; return; }
	if (curr->prev == NULL) { *head = curr->next; if (curr->next != NULL) curr->next->prev = curr->prev; }
	else if (curr->next == NULL) curr->prev->next = curr->next;
	else { curr->prev->next = curr->next; curr->next->prev = curr->prev; }
	free(curr);
}
/* ---- singly ---- */
typedef struct S { int data; struct S* next; } S;
void sFront(S** h, int d) { S* n = malloc(sizeof(S)); n->data = d; n->next = *h; *h = n; }
void sAfter(S* h, int t, int d) { for (S* c = h; c; c = c->next) if (c->data == t) { S* n = malloc(sizeof(S)); n->data = d; n->next = c->next; c->next = n; return; } printf("[nf%d]", t); }
void sDel(S** head, int target) { S* prev = NULL; S* curr = *head; while (curr) { if (curr->data == target) { if (!prev) *head = curr->next; else prev->next = curr->next; free(curr); return; } prev = curr; curr = curr->next; } printf("[nf%d]", target); }
void sprint(S* h) { for (; h; h = h->next) printf("%d ", h->data); printf("\n"); }
/* ---- tail circular ---- */
void tFront(S** tail, int d) { S* n = malloc(sizeof(S)); n->data = d; if (!*tail) { n->next = n; *tail = n; return; } n->next = (*tail)->next; (*tail)->next = n; }
void tLast(S** tail, int d) { tFront(tail, d); *tail = (*tail)->next; }
void tDel(S** tail, int target) {
	S* prev = *tail; S* curr = (*tail)->next;
	do { if (curr->data == target) {
		if (curr->next == curr) *tail = NULL;
		else if (curr == (*tail)->next) (*tail)->next = curr->next;
		else if (curr == *tail) { prev->next = curr->next; *tail = prev; }
		else prev->next = curr->next;
		free(curr); return; }
		prev = curr; curr = curr->next; } while (curr != (*tail)->next);
	printf("[nf]");
}
void tprint(S* tail) { S* c = tail->next; do { printf("%d ", c->data); c = c->next; } while (c != tail->next); printf("| tail %d next %d\n", tail->data, tail->next->data); }
/* ---- stack ---- */
int st[5], top = -1;
void push(int d) { if (top == 4) { printf("[sfull]"); return; } st[++top] = d; }
int pop() { if (top == -1) { printf("[sempty]"); return -1; } return st[top--]; }
int peek() { return st[top]; }
int main() {
	/* S2 */
	{ int l[5] = {10, 20, 30, 40}, c = 4; deleteBug(l, &c, 1); deleteBug(l, &c, 1); printf("M64: "); for (int i = 0; i < c; i++) printf("%d ", l[i]); printf("c=%d\n", c); }
	/* W1 */
	{ int l[5] = {10, 20, 30, 40, 50}, c = 5; moveToFront(l, &c, 3); printf("M83 a: "); for (int i = 0; i < 5; i++) printf("%d ", l[i]); dloops = 0; moveToFront(l, &c, 4); printf(" b: "); for (int i = 0; i < 5; i++) printf("%d ", l[i]); printf("c=%d dloops=%d\n", c, dloops); }
	/* S7 */
	{ D* h = NULL; dInsFront(&h, 40); dInsFront(&h, 20); dInsFront(&h, 10); dInsAfterBug(h, 20, 30); printf("M69: "); dprint(h); }
	/* W2 */
	{ D* h = NULL; dInsLast(&h, 10); dInsLast(&h, 20); dInsLast(&h, 30); dInsLast(&h, 40); msgs = 0;
	  dDel(&h, 20); dDel(&h, 40); dDel(&h, 25); dDel(&h, 10); printf("M84: "); dprint(h); printf("M84 msgs %d headprev %p\n", msgs, (void*)h->prev); }
	/* S4 */
	{ S* t = NULL; tLast(&t, 10); tLast(&t, 20); tLast(&t, 30); S* p = t; for (int i = 0; i < 5; i++) p = p->next; printf("M66: %d", p->data); tDel(&t, 30); printf(" %d %d\n", t->data, t->next->data); }
	/* S5 */
	{ S* h = NULL; sFront(&h, 5); sFront(&h, 7); sFront(&h, 5); sAfter(h, 5, 9); sAfter(h, 9, 5); printf("M67: "); sprint(h); }
	/* W3 */
	{ S* h = NULL; for (int i = 1; i <= 4; i++) sFront(&h, i); sDel(&h, 4); sDel(&h, 2); sDel(&h, 5); printf("M85: "); sprint(h); }
	/* W4 */
	{ S* t = NULL; tLast(&t, 1); tLast(&t, 2); tFront(&t, 0); tDel(&t, 2); tLast(&t, 3); tDel(&t, 0); tFront(&t, 4); printf("M86: "); tprint(t); printf("M86 4next %d\n", t->next->next->next->next->data); }
	/* S8 */
	{ for (int i = 1; i <= 6; i++) { if (i % 3 == 0) push(pop() + pop()); else push(i); } printf("M70: peek %d top %d\n", peek(), top); }
	return 0;
}
"""

with tempfile.TemporaryDirectory() as t:
    open(os.path.join(t, "a.c"), "w").write(C_SRC)
    subprocess.run(["gcc", "-w", "-o", os.path.join(t, "a"), os.path.join(t, "a.c")], check=True)
    print(subprocess.run([os.path.join(t, "a")], capture_output=True, text=True).stdout, end="")

J=lambda a:" ".join(map(str,a))
class N:
    def __init__(s,d): s.d=d; s.l=s.r=None; s.h=1
def pre(r): return [] if r is None else [r.d]+pre(r.l)+pre(r.r)
def ino(r): return [] if r is None else ino(r.l)+[r.d]+ino(r.r)
def post(r): return [] if r is None else post(r.l)+post(r.r)+[r.d]
def lvl(r, rf=False):
    q=[r]; out=[]; mx=1
    while q:
        c=q.pop(0); out.append(c.d)
        kids=[c.r,c.l] if rf else [c.l,c.r]
        for k in kids:
            if k: q.append(k)
        mx=max(mx,len(q))
    return out,mx
# M74 rebuild from in/post
def build(i,p):
    if not i: return None
    r=N(p[-1]); k=i.index(p[-1]); r.l=build(i[:k],p[:k]); r.r=build(i[k+1:],p[k:-1]); return r
t=build([4,2,7,5,1,3,8,6,9],[4,7,5,2,8,9,6,3,1]); print("M74 pre",J(pre(t)))
# BST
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
        m=fmin(r.r); r.d=m.d; r.r=dele(r.r,m.d)
    return r
r=None
for v in [40,20,60,10,30,50,70,45,55]: r=ins(r,v)
r=dele(r,40); print("M75 after del40",J(pre(r))); r=dele(r,45); print("M75 after del45",J(pre(r)))
# M78 insertion orders
for o in [[50,30,70,20,40],[50,70,30,40,20],[50,30,20,40,70],[50,30,40,70,20],[50,20,30,70,40]]:
    r=None
    for v in o: r=ins(r,v)
    print("M78",o,J(pre(r)))
# AVL (class)
H=lambda n: n.h if n else 0
def upd(n): n.h=1+max(H(n.l),H(n.r))
bal=lambda n: H(n.l)-H(n.r) if n else 0
log=[]
def rr(n): c=n.l; n.l=c.r; c.r=n; upd(n); upd(c); return c
def lr_(n): c=n.r; n.r=c.l; c.l=n; upd(n); upd(c); return c
def ains(r,d):
    if r is None: return N(d)
    if d<r.d: r.l=ains(r.l,d)
    elif d>r.d: r.r=ains(r.r,d)
    else: return r
    upd(r); b=bal(r)
    if b>1 and d<r.l.d: log.append((r.d,"LL")); return rr(r)
    if b<-1 and d>r.r.d: log.append((r.d,"RR")); return lr_(r)
    if b>1 and d>r.l.d: log.append((r.d,"LR")); r.l=lr_(r.l); return rr(r)
    if b<-1 and d<r.r.d: log.append((r.d,"RL")); r.r=rr(r.r); return lr_(r)
    return r
def avl(seq):
    global log; log=[]; r=None
    for v in seq: r=ains(r,v)
    return r,log
r,l=avl([20,10,40,30,50,35]); print("M76",l,J(pre(r)))
r,l=avl([50,40,30,45,47]); print("M88",l,J(pre(r)), [ (x,bal(x)) for x in []])
def prebf(r): return [] if r is None else [f"{r.d}({bal(r)})"]+prebf(r.l)+prebf(r.r)
print("M88 bf", J(prebf(r)))
# tree for S15/W7
A=N('A');B=N('B');C=N('C');D=N('D');E=N('E');F=N('F');G=N('G')
A.l=B;A.r=C;B.l=D;B.r=E;E.l=G;C.r=F
print("M89 level",lvl(A),"rightfirst",lvl(A,True)[0])
# graphs
def mk(V,edges,und=True):
    adj={i:[] for i in range(V)}
    for u,v in edges:
        adj[u].append(v)
        if und: adj[v].append(u)
    return adj
def dfs(adj,s):
    vis=set(); out=[]
    def go(v):
        vis.add(v); out.append(v)
        for w in adj[v]:
            if w not in vis: go(w)
    go(s); return out
def bfs(adj,s,mark_on_pop=False):
    vis={s} if not mark_on_pop else set(); q=[s]; out=[]; pushes=1
    while q:
        v=q.pop(0)
        if mark_on_pop:
            if v in vis: continue
            vis.add(v)
        out.append(v)
        for w in adj[v]:
            if w not in vis:
                if not mark_on_pop: vis.add(w)
                q.append(w); pushes+=1
    return out,pushes
M=[[0,1,1,0,0],[1,0,0,1,1],[1,0,0,0,1],[0,1,0,0,0],[0,1,1,0,0]]
adjm={i:[j for j in range(5) if M[i][j]] for i in range(5)}
print("M79 edges",sum(map(sum,M))//2,"deg",[sum(r) for r in M],"dfs0",dfs(adjm,0),"bfs0",bfs(adjm,0)[0])
dg={0:[1,2],1:[3],2:[1],3:[],4:[0]}
print("M80 dfs0",dfs(dg,0),"bfs0",bfs(dg,0)[0])
E8=[(3,1),(3,0),(1,0),(1,4),(0,2),(4,2),(4,5),(2,5)]
a8=mk(6,E8); print("M90 adj",a8,"dfs3",dfs(a8,3),"bfs3",bfs(a8,3),"bfs pop-mark",bfs(a8,3,True))
# sorts
def bubble(a):
    a=a[:]; n=len(a); rows=[]; sw=0
    for i in range(n-1):
        for j in range(n-1-i):
            if a[j]>a[j+1]: a[j],a[j+1]=a[j+1],a[j]; sw+=1
        rows.append(J(a))
    return rows,sw
print("M91",bubble([4,6,2,5,1]))
def ibubble(a):
    a=a[:]; n=len(a); p=0
    for i in range(n-1):
        p+=1; s=0
        for j in range(n-1-i):
            if a[j]>a[j+1]: a[j],a[j+1]=a[j+1],a[j]; s=1
        if not s: break
    return p
print("M91 improved passes",ibubble([4,6,2,5,1]))
def sel(a):
    a=a[:]
    for i in range(len(a)-1):
        m=i
        for j in range(i+1,len(a)):
            if a[j][0]<a[m][0]: m=j
        a[i],a[m]=a[m],a[i]
    return a
print("M81 sel",sel([(2,'a'),(2,'b'),(1,'')]))
def qsort(a):
    a=a[:]; log=[]; st={"cmp":0,"swap":0}
    def part(lo,hi):
        piv=a[hi]; i=lo-1
        for j in range(lo,hi):
            st["cmp"]+=1
            if a[j]<piv: i+=1; a[i],a[j]=a[j],a[i]; st["swap"]+=1
        a[i+1],a[hi]=a[hi],a[i+1]; st["swap"]+=1; log.append((lo,hi,i+1,J(a))); return i+1
    def qs(lo,hi):
        if lo<hi: p=part(lo,hi); qs(lo,p-1); qs(p+1,hi)
    qs(0,len(a)-1); return log,st,a
print("M82",qsort([1,2,3,4,5]))
print("M92",qsort([6,2,9,1,7,3]))

# ---------- 병합 정렬 (M93 ~ M95, 예상 문제 41) ----------
MERGE_SRC = r"""
#include <stdio.h>
#define SIZE 8
int temp[SIZE]; int calls, cmps, bugk; int *A, N;
void merge(int arr[], int low, int mid, int high) {
    int i = low, j = mid + 1, k = bugk ? 0 : low;
    while (i <= mid && j <= high) { cmps++; if (arr[i] <= arr[j]) temp[k++] = arr[i++]; else temp[k++] = arr[j++]; }
    while (i <= mid) temp[k++] = arr[i++];
    while (j <= high) temp[k++] = arr[j++];
    for (int t = low; t <= high; t++) arr[t] = temp[t];
    calls++; printf("  merge %d (%d,%d,%d) 비교 누계 %d:", calls, low, mid, high, cmps);
    for (int t = 0; t < N; t++) printf(" %d", A[t]); printf("\n");
}
void mergeSort(int arr[], int low, int high) {
    if (low < high) { int mid = low + (high - low) / 2; mergeSort(arr, low, mid); mergeSort(arr, mid + 1, high); merge(arr, low, mid, high); }
}
void run(const char* t, int* a, int n, int bk) { A = a; N = n; calls = cmps = 0; bugk = bk; for (int i = 0; i < SIZE; i++) temp[i] = 0; printf("%s\n", t); mergeSort(a, 0, n - 1); }
int main(void) {
    int a[] = {50, 80, 20, 90, 40, 10, 30, 60}; run("P41, M93(8개면 merge 7번)", a, 8, 0);
    int b[] = {5, 2, 7, 1, 6, 3}; run("M94", b, 6, 0);
    int c[] = {4, 3, 2, 1}; run("M95 (k = 0)", c, 4, 1);
    return 0;
}
"""
with tempfile.TemporaryDirectory() as t:
    open(os.path.join(t, "m.c"), "w").write(MERGE_SRC)
    subprocess.run(["gcc", "-w", "-o", os.path.join(t, "m"), os.path.join(t, "m.c")], check=True)
    print(subprocess.run([os.path.join(t, "m")], capture_output=True, text=True).stdout, end="")
