# mock4.py(M97 ~ M111)의 정답 확인. 수업 코드와 같은 C 코드를 gcc로 실행한다.
# 실행: python3 verify_mock4.py
import subprocess, tempfile, pathlib

STACK = r"""#include <stdio.h>
#ifndef MAX
#define MAX 4
#endif
int stack[MAX]; int top = -1; int full=0, empty=0;
void push(int data){ if(top==MAX-1){printf("<F>");full++;return;} top++; stack[top]=data; }
int pop(){ if(top==-1){printf("<E>");empty++;return -1;} int d=stack[top]; top--; return d; }
int peek(){ if(top==-1){printf("<E>");empty++;return -1;} return stack[top]; }
void dump(){ printf("\n top=%d full=%d empty=%d arr:",top,full,empty); for(int i=0;i<MAX;i++)printf(" %d",stack[i]); printf("\n"); }
int main(){
#if T==1
    push(10); push(20); push(30);
    printf("%d ", pop());
    push(40); push(50); push(60);
    printf("%d ", peek());
    printf("%d ", pop());
    printf("%d ", pop());
    push(70);
    printf("%d\n", top);
#elif T==2
    int a[6] = {5, 1, 4, 2, 6, 3};
    for (int i = 0; i < 6; i++) {
        if (a[i] > peek()) push(a[i]);
        else printf("%d ", pop());
    }
#else
    for (int i = 1; i <= 7; i++) {
        push(i);
        if (i % 2 == 0) {
            int x = pop();
            int y = pop();
            push(x * 10 + y);
        }
    }
    while (top >= 1) printf("%d ", pop());
    printf("%d %d", peek(), top);
#endif
    dump();
}
"""
SORT = r"""#include <stdio.h>
void pa(int a[], int n){for(int i=0;i<n;i++)printf("%d ",a[i]);printf("\n");}
void swap(int* a, int* b){int t=*a;*a=*b;*b=t;}
int partition(int arr[], int low, int high) {
	int pivot = arr[high]; int i = low - 1;
	for (int j = low; j < high; j++) if (arr[j] < pivot) { i++; swap(&arr[i], &arr[j]); }
	swap(&arr[i + 1], &arr[high]); return i + 1;
}
int first=1; int N;
void quickSort(int arr[], int low, int high) {
	if (low < high) { int p = partition(arr, low, high); printf("%d ", p);
	if(first){printf("[");pa(arr,N);first=0;}
	quickSort(arr, low, p - 1); quickSort(arr, p + 1, high); }
}
int depth=0;
int bug(int arr[], int low, int high){ if(++depth>50) return 1; int r=0;
	if (low < high) { int p = partition(arr, low, high); r|=bug(arr, low, p); if(!r) r|=bug(arr, p + 1, high);} depth--; return r;}
int main(){
 int a[7]={5,3,8,1,9,2,7}; N=7; quickSort(a,0,6); printf("\n"); pa(a,7);
 // insertion S1
 {int arr[6]={5,2,4,6,1,3},n=6,mv=0; for(int i=1;i<n;i++){int key=arr[i],j=i-1; while(j>=0&&arr[j]>key){arr[j+1]=arr[j];j--;mv++;} arr[j+1]=key; printf("%d회전: ",i);pa(arr,n);} printf("mv %d\n",mv);}
 // insertion S2 desc
 {int arr[5]={3,1,4,1,5},n=5,mv=0; for(int i=1;i<n;i++){int key=arr[i],j=i-1; while(j>=0&&arr[j]<key){arr[j+1]=arr[j];j--;mv++;} arr[j+1]=key; printf("%d회전: ",i);pa(arr,n);} printf("mv %d\n",mv);}
 // bug quick
 int t1[3]={3,1,2}; depth=0; printf("bug312 %d\n",bug(t1,0,2));
 int t2[3]={2,3,1}; depth=0; printf("bug231 %d ",bug(t2,0,2)); pa(t2,3);
 int t3[4]={4,3,2,1}; depth=0; printf("bug4321 %d ",bug(t3,0,3)); pa(t3,4);
 int t4[4]={1,2,3,4}; depth=0; printf("bug1234 %d\n",bug(t4,0,3));
 int t5[3]={3,2,1}; depth=0; printf("bug321 %d ",bug(t5,0,2)); pa(t5,3);
 int t6[4]={2,4,1,3}; depth=0; printf("bug2413 %d ",bug(t6,0,3)); pa(t6,4);
}
"""
SEARCH = r"""#include <stdio.h>
int it;
int binarySearch(int arr[], int n, int key) {
    int low = 0, high = n - 1;
    while (low <= high) {
        int mid = (low + high) / 2;
        printf("%d ", arr[mid]);
        if (arr[mid] == key) return mid;
        else if (arr[mid] < key) low = mid + 1;
        else high = mid - 1;
    }
    return -1;
}
int bug(int arr[], int n, int key) {
    int low = 0, high = n - 1; it=0;
    while (low <= high) { if(++it>30) return -99;
        int mid = (low + high) / 2;
        if (arr[mid] == key) return mid;
        else if (arr[mid] < key) low = mid;
        else high = mid - 1;
    }
    return -1;
}
int seq(int arr[], int n, int key){ it=0; for(int i=0;i<n;i++){ it++; if(arr[i]==key) return i;} return -1;}
int main(){
 int a[9]={3,8,12,17,21,25,30,34,40};
 printf("-> %d\n", binarySearch(a,9,26));
 int b[8]={2,4,6,8,10,12,14,16};
 int r;
 r = bug(b,8,8); printf("key 8: %d, 반복 %d\n", r, it);
 r = bug(b,8,16); printf("key 16: %d, 반복 %d\n", r, it);
 r = bug(b,8,1); printf("key 1: %d, 반복 %d\n", r, it);
 int c[5]={8,3,5,3,9};
 r = seq(c,5,3); printf("seq 3: %d, 비교 %d\n", r, it);
 r = seq(c,5,7); printf("seq 7: %d, 비교 %d\n", r, it);
}
"""


def run(code, *flags):
    with tempfile.TemporaryDirectory() as t:
        c, exe = pathlib.Path(t) / "a.c", pathlib.Path(t) / "a"
        c.write_text(code)
        subprocess.run(["gcc", "-w", *flags, str(c), "-o", str(exe)], check=True)
        return subprocess.run([str(exe)], capture_output=True, text=True).stdout


# <F>, <E>는 가득 참, 비어 있음 메시지. 마지막 줄은 top, 메시지 횟수, 배열 전체
print("M99 ", run(STACK, "-DT=1", "-DMAX=4"))
print("M100", run(STACK, "-DT=2", "-DMAX=3"))
print("M101", run(STACK, "-DT=3", "-DMAX=3"))
# M102: p 출력, [첫 partition 뒤 배열] / M103, M104: 회전별 배열과 이동 횟수 / M105: bug... 1이면 끝나지 않음
print(run(SORT))
# M110: 출력과 반환값 / M111: bug(key) 반환값(-99는 끝나지 않음) / M109: 순차 검색
print(run(SEARCH))


# M106: 선택 정렬 회전별 배열(교환은 조건 없이 n - 1번)
a = [4, 2, 4, 1, 3]
for i in range(len(a) - 1):
    m = min(range(i, len(a)), key=lambda j: (a[j], j))
    a[i], a[m] = a[m], a[i]
    print("M106 %d회전:" % (i + 1), *a)

# M108: 가중치 그래프 간선 수와 0 → 2 경로의 가중치 합
G = [[0, 4, 0, 2], [4, 0, 5, 0], [0, 5, 0, 1], [2, 0, 1, 0]]
print("M108 대칭", all(G[i][j] == G[j][i] for i in range(4) for j in range(4)),
      "간선", sum(x > 0 for r in G for x in r) // 2, "0-1-2", G[0][1] + G[1][2], "0-3-2", G[0][3] + G[3][2])
