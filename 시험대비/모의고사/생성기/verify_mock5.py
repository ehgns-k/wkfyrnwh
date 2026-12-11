# mock5.py(M112 ~ M114)의 정답 확인. 연결 리스트와 검색 함수는 수업 코드를 gcc로 실행하고, 해시는 파이썬으로 따라간다.
import subprocess, tempfile, pathlib, re
from config import CLASS_CODE

def run_c(src):
    d = pathlib.Path(tempfile.mkdtemp()); (d / "t.c").write_text(src)
    subprocess.run(["gcc", "-w", "-o", str(d / "t"), str(d / "t.c")], check=True)
    return subprocess.run([str(d / "t")], capture_output=True, text=True).stdout

# M112: 수업 파일의 main만 바꿔 실행한다
f = next(CLASS_CODE.glob("Chapter04*/10 이중연결리스트 더미노드.c")).read_text(encoding="utf-8-sig")
body = f[:f.index("int main()")] + r"""int main() {
    Node* head; Node* tail; initList(&head, &tail);
    insertAfter(head, 30); insertAfter(head, 10); insertAfter(tail->prev, 50);
    insertAfter(findNode(head, tail, 10), 20); deleteNode(findNode(head, tail, 30));
    insertAfter(head->next->next, 40);
    printList(head, tail); printf("%d\n", tail->prev->prev->data);
    Node* h2; Node* t2; initList(&h2, &t2); printf("%d\n", t2->next == NULL);
    return 0;
}"""
out = run_c(body).split("\n")
print("M112", out[:3]); assert out[0].strip() == "10 20 40 50" and out[1] == "40" and out[2] == "1"

# M113
SEQ = r"""#include <stdio.h>
int cnt = 0;
int search(int arr[], int n, int key) { for (int i = 0; i < n; i++) { cnt++; if (arr[i] == key) return i; } return -1; }
int main() { int arr[] = {8, 3, 5, 3, 9}; int r = search(arr, 5, 7); printf("%d %d", r, cnt); }"""
print("M113 ㄱ", run_c(SEQ)); assert run_c(SEQ) == "-1 5"

def put(table, key, step):
    i, k = key % 10, 0
    while table[(i + k * step(key)) % 10] is not None: k += 1
    table[(i + k * step(key)) % 10] = key
    return (i + k * step(key)) % 10

t = [None] * 10; pos = [put(t, k, lambda key: 1) for k in (12, 22, 13, 32)]
print("M113 ㄴ", pos); assert pos[-1] == 5

# M114
BIN = r"""#include <stdio.h>
int it = 0;
int binarySearch(int arr[], int n, int key) {
    int low = 0, high = n - 1;
    while (low <= high) { if (++it > 100) return -99; int mid = (low + high) / 2;
        if (arr[mid] == key) return mid; else if (arr[mid] < key) low = mid; else high = mid - 1; }
    return -1; }
int main() { int arr[] = {2, 4, 6, 8, 10, 12, 14, 16};
    printf("%d ", binarySearch(arr, 8, 8)); it = 0; printf("%d", binarySearch(arr, 8, 16)); }"""
o = run_c(BIN); print("M114 ㄱㄴ", o); assert o == "3 -99"
t = [None] * 10; pos = [put(t, k, lambda key: 7 - key % 7) for k in (13, 23, 33)]
print("M114 ㄷ", pos); assert pos == [3, 8, 5]
