# 모의고사 3회 문항 (M63 ~ M92). 1, 2회와 같은 설계표를 따른다.
# 학교 정기고사 형식에 맞춰 <보기>(ㄱ, ㄴ, ㄷ) 문항을 섞었다.
# 추적형 정답은 verify_mock3.py로, 코드 칸은 judge_tests.py의 테스트로 확인하였다.
from mock import mc, wr, P
from refs import QUEUE

BOGI = ["ㄱ", "ㄴ", "ㄱ, ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ"]   # <보기> 문항의 기본 선지

# ---------------- 선택형 ----------------

mc("03", """수업의 `insertArray`, `deleteArray` 함수에 대한 설명으로 옳은 것만을 <보기>에서 있는 대로 고른 것은? (`MAX = 5`)

ㄱ. `count = 5`인 배열에 `insertArray(list, &count, 7, 5)`를 실행하면 '잘못된 삽입 위치 입니다.'가 출력된다.
ㄴ. `deleteArray`로 마지막 원소(`index = count - 1`)를 삭제하면 원소를 옮기는 반복문은 한 번도 실행되지 않는다.
ㄷ. `count = 3`일 때 `insertArray(list, &count, 7, 3)`은 실행되지만 `deleteArray(list, &count, 3)`은 거부된다.""",
   ["ㄱ", "ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ"],
   4, "ㄱ: 가득 찼는지를 먼저 검사하므로 '배열이 가득 찼습니다.'가 출력된다. ㄴ: `i = count - 1`에서 `i < count - 1`이 거짓이라 반복 없이 count만 줄어든다. ㄷ: 삽입은 `index == count`(맨 뒤)를 허용하고, 삭제는 `index >= count`를 거부한다.",
   killer=True, refs=["insertArray", "deleteArray"])

mc("03", """다음은 수업의 `deleteArray`에서 마지막 줄(★)을 잘못 쓴 것이다. `list = {10, 20, 30, 40}`(`count = 4`)에서 `deleteArray(list, &count, 1)`을 두 번 실행한 뒤 `list[0]`부터 `list[count - 1]`까지 출력한 결과는?

```c
void deleteArray(int list[], int* count, int index) {
	if (*count == 0) {
		printf("배열이 비어 있습니다.\\n");
		return;
	}
	if (index < 0 || index >= *count) {
		printf("삭제할 수 없는 위치 입니다.\\n");
		return;
	}
	for (int i = index; i < *count - 1; i++) {
		list[i] = list[i + 1];
	}
	*count--;   // ★
}
```""",
   ["`10 40`",
    "`10 30 40`",
    "`10 40 40 40`",
    "`10 30 40 40`",
    "컴파일 오류가 발생한다."],
   3, "`*count--`는 `*(count--)`로 해석되어 함수 안의 포인터 count만 한 칸 옮기고, main의 count 값은 줄지 않는다(컴파일은 된다). 첫 호출로 `10 30 40 40`, 두 번째 호출로 `10 40 40 40`이 되고 count는 4 그대로이다. `(*count)--`로 써야 한다.", killer=True)

mc("04", """head를 사용하는 원형 연결 리스트(수업 코드)에 대한 설명으로 옳은 것만을 <보기>에서 있는 대로 고른 것은?

ㄱ. 리스트가 비어 있지 않을 때 `insertFront`와 `insertLast`는 모두 마지막 노드를 찾은 뒤 새 노드를 마지막 노드 다음에 연결하며, `*head`를 새 노드로 옮기는지만 다르다.
ㄴ. 노드가 n개(n ≥ 1)일 때 `insertLast`에서 마지막 노드를 찾는 while 문의 본문은 n - 1번 실행된다.
ㄷ. `printList`의 do-while 문을 `while (curr != head)`로 바꾸어도 모든 노드가 출력된다.""",
   BOGI, 3, "ㄱ: 두 함수 모두 `newNode->next = *head; curr->next = newNode;`를 실행하고, `insertFront`만 끝에 `*head = newNode;`를 한다. ㄴ: curr가 head에서 시작해 마지막 노드까지 n - 1번 이동한다. ㄷ: 시작할 때 `curr == head`라 조건이 처음부터 거짓이어서 아무것도 출력하지 않는다.",
   refs=["원형.insertFront", "원형.insertLast", "원형.printList"])

mc("04", """tail을 사용하는 원형 연결 리스트에 `insertLast`로 10, 20, 30을 차례로 넣었다. 다음 코드의 출력 결과는? (`deleteNode`는 아래 수업 코드이다.)

```c
Node* p = tail;
for (int i = 0; i < 5; i++) {
	p = p->next;
}
printf("%d ", p->data);
deleteNode(&tail, 30);
printf("%d %d", tail->data, tail->next->data);
```""",
   ["`20 20 10`", "`20 30 10`", "`10 20 10`", "`30 20 10`", "`20 20 20`"],
   1, "p는 30에서 출발해 10 → 20 → 30 → 10 → 20으로 다섯 번 움직인다. 30은 tail이므로 `prev->next = curr->next; *tail = prev;`가 실행되어 tail은 20, `tail->next`는 첫 노드 10이다.",
   killer=True, refs=["tail.deleteNode"])

mc("04", """다음 코드의 출력 결과는? (함수는 아래 수업 코드이다.)

```c
Node* head = NULL;
insertFront(&head, 5);
insertFront(&head, 7);
insertFront(&head, 5);
insertAfterValue(head, 5, 9);
insertAfterValue(head, 9, 5);
printList(head);
```""",
   ["`5 9 7 5`", "`5 9 5 7 5`", "`5 9 7 5 9 5`", "`5 7 5 9 5`", "`5 9 5 7 5 9`"],
   2, "맨 앞 삽입 세 번으로 `5 7 5`. `insertAfterValue`는 target을 **처음** 만난 노드 뒤에만 넣고 return한다. 첫 5 뒤에 9 → `5 9 7 5`, 9 뒤에 5 → `5 9 5 7 5`.",
   refs=["단순.insertFront", "단순.insertAfterValue", "단순.printList"])

mc("04", """main에 `Node* head;`가 있고 수업의 `void insertFront(Node** head, int data)`를 `insertFront(&head, 10)`으로 호출한다. 이에 대한 설명으로 옳은 것만을 <보기>에서 있는 대로 고른 것은?

ㄱ. 함수 안의 `*head = newNode;`는 main의 변수 head에 저장된 값을 바꾼다.
ㄴ. 함수 안에서 `newNode->next = head;`로 써도 `newNode->next = *head;`와 같은 결과가 나온다.
ㄷ. `insertAfterValue`는 head가 가리키는 첫 노드를 바꾸지 않으므로 `Node*`로 받아도 된다.""",
   BOGI, 4, "ㄱ: head는 main의 head 변수의 주소이므로 `*head`에 저장하면 main의 head가 바뀐다. ㄴ: `head`는 `Node**`(main의 head 변수의 주소)이고 `*head`가 첫 노드의 주소이다. 노드가 아닌 변수의 주소를 next에 넣게 된다. ㄷ: 특정 노드 뒤에 넣을 뿐 첫 노드가 바뀌지 않으므로 head 값만 받으면 된다.",
   refs=["단순.insertFront"])

mc("04", """다음은 수업의 이중 연결 리스트 `insertAfter`에서 두 줄(★)의 순서를 바꾼 것이다. 리스트 `10 ⇄ 20 ⇄ 40`에서 `insertAfter(head, 20, 30)`을 실행한 뒤 `printList(head)`와 `printReverse(head)`의 출력을 차례로 쓴 것은?

```c
void insertAfter(Node* head, int target, int data) {
	Node* curr = head;
	while (curr != NULL && curr->data != target) {
		curr = curr->next;
	}
	if (curr == NULL) {
		printf("%d 값을 가진 노드를 찾지 못했습니다.\\n", target);
		return;
	}
	Node* newNode = createNode(data);
	if (curr->next != NULL) {
		newNode->prev = curr;
		newNode->next = curr->next;
		curr->next = newNode;          // ★
		curr->next->prev = newNode;    // ★
	}
	else {
		newNode->prev = curr;
		newNode->next = curr->next;
		curr->next = newNode;
	}
}

void printReverse(Node* head) {
	if (head == NULL) {
		return;
	}
	Node* curr = head;
	while (curr->next != NULL) {
		curr = curr->next;
	}
	while (curr != NULL) {
		printf("%d ", curr->data);
		curr = curr->prev;
	}
	printf("\\n");
}
```""",
   ["`10 20 30 40` / `40 30 20 10`",
    "`10 20 30 40` / `40 20 10`",
    "`10 20 40` / `40 20 10`",
    "`10 20 30 40` / `40 30 30 30 …` (끝없이 출력)",
    "`10 20 30` / `30 20 10`"],
   2, "★ 첫 줄 뒤 `curr->next`는 30이므로 둘째 줄은 `30->prev = 30`이다. 다음 노드 40의 prev는 고쳐지지 않아 여전히 20을 가리킨다. 앞으로 가면 `10 20 30 40`이지만, 뒤에서 오면 40 → 20 → 10이라 30을 건너뛴다. 순서는 `curr->next->prev = newNode;` 다음 `curr->next = newNode;`이다.",
   killer=True)

mc("05", """`MAX = 5`, `top = -1`로 시작하는 수업의 배열 스택에서 다음 코드를 실행하였다. 출력 결과는?

```c
for (int i = 1; i <= 6; i++) {
	if (i % 3 == 0) push(pop() + pop());
	else push(i);
}
printf("%d %d", peek(), top);
```""",
   ["`9 1`", "`9 2`", "`6 1`", "`3 1`", "`5 3`"],
   1, "1, 2를 넣고 i = 3에서 2와 1을 꺼내 3을 넣는다(스택: 3). 4, 5를 넣고 i = 6에서 5와 4를 꺼내 9를 넣는다(스택: 3 9). 맨 위는 9, 원소가 2개이므로 top = 1.",
   refs=["push", "pop", "peek"])

mc("05", """수업의 배열 스택에 대한 설명으로 옳은 것만을 <보기>에서 있는 대로 고른 것은?

ㄱ. 빈 스택에서 `pop()`을 호출하면 메시지를 출력하고 -1을 반환하며, top은 -1 그대로이다.
ㄴ. `push(x)` 직후 `pop()`을 호출하면 top은 항상 push 전의 값과 같다.
ㄷ. top의 값은 스택에 들어 있는 원소 수보다 1 작다.""",
   BOGI, 4, "ㄴ: 스택이 가득 차 있으면 push는 메시지만 출력하고 무시되므로, 이어지는 pop이 top을 1 줄인다. '항상'은 틀리다. ㄷ: 원소가 k개이면 top = k - 1이다(빈 스택 top = -1).",
   killer=True, refs=["push", "pop"])

mc("06", """`MAX = 4`인 수업의 원형 큐에서 `front = 2`, `rear = 1`이고 인덱스 3, 0, 1에 3, 4, 5가 저장되어 있다. `print` 함수를 다음과 같이 바꾸어 실행한 결과는?

```c
void print() {
	for (int i = front + 1; i <= rear; i++) {
		printf("%d ", queue[i]);
	}
	printf("\\n");
}
```""",
   ["`3 4 5`", "`4 5`", "`3`", "아무 값도 출력되지 않는다.", "끝없이 출력된다."],
   4, "i = 3에서 시작하는데 `3 <= 1`이 거짓이라 반복문이 실행되지 않는다. 원형 큐는 rear가 MAX - 1 다음에 0으로 돌아오므로 크기 비교로는 범위를 알 수 없다. 수업 코드처럼 `i != rear`인 동안 `i = (i + 1) % MAX`로 옮겨야 한다.",
   killer=True)

mc("06", """수업의 순차 큐(`front = 0`, `rear = -1`로 시작)와 원형 큐(`front = rear = 0`으로 시작)에 대한 설명으로 옳은 것만을 <보기>에서 있는 대로 고른 것은?

ㄱ. 순차 큐는 `front > rear`이면 비어 있다고 판단한다.
ㄴ. 순차 큐에서 enQueue가 '큐가 가득 찼습니다.'를 출력했다면 큐에는 MAX개의 원소가 들어 있다.
ㄷ. `MAX = 4`인 원형 큐에서 `front = 3`, `rear = 2`이면 포화 상태이다.""",
   BOGI, 4, "ㄴ: 순차 큐는 `rear == MAX - 1`이면 가득 찼다고 판단하므로, 앞에서 deQueue를 했다면 원소가 MAX개보다 적어도 메시지가 나온다. ㄷ: `(2 + 1) % 4 = 3 = front`이므로 포화 상태(원소 3개)이다.",
   killer=True, refs=["순차큐.enQueue", "순차큐.deQueue"])

mc("07", """어떤 이진 트리의 중위 순회와 후위 순회 결과가 다음과 같다. 이 트리의 전위 순회 결과는?

- 중위 순회: 4 2 7 5 1 3 8 6 9
- 후위 순회: 4 7 5 2 8 9 6 3 1""",
   ["`1 2 4 5 7 3 6 8 9`",
    "`1 2 4 7 5 3 6 8 9`",
    "`1 2 4 5 7 3 8 6 9`",
    "`1 2 5 4 7 3 6 8 9`",
    "`1 4 2 7 5 3 8 6 9`"],
   1, "후위의 마지막 1이 루트이다. 중위에서 1의 왼쪽 `4 2 7 5`, 오른쪽 `3 8 6 9`. 왼쪽 서브트리의 후위 `4 7 5 2`에서 루트 2, 왼쪽 4, 오른쪽 `7 5`(루트 5, 왼쪽 7). 오른쪽 서브트리는 루트 3, 왼쪽 없음, 오른쪽 `8 6 9`(루트 6). 전위: 1 2 4 5 7 3 6 8 9.",
   killer=True)

mc("07", """빈 이진 탐색 트리에 `40, 20, 60, 10, 30, 50, 70, 45, 55`를 차례로 삽입한 뒤, 수업의 `deleteNode`로 40을 삭제하고 이어서 45를 삭제하였다. 최종 트리의 전위 순회 결과는?""",
   ["`50 20 10 30 60 55 70`",
    "`45 20 10 30 60 50 55 70`",
    "`50 20 10 30 55 60 70`",
    "`30 20 10 60 50 55 70`",
    "`55 20 10 30 60 50 70`"],
   1, "40은 자식이 2개이므로 오른쪽 서브트리의 최솟값 45로 바꾸고, 리프인 원래 45를 지운다(루트 45). 다음에 지우는 45는 이제 루트이다. 오른쪽 서브트리(60, 50, 55, 70)의 최솟값 50으로 바꾸고, 원래 50 자리에는 오른쪽 자식 55가 올라온다.",
   killer=True, refs=["BST.deleteNode", "BST.findMin"])

mc("07", """빈 AVL 트리(수업 코드)에 `20, 10, 40, 30, 50, 35`를 차례로 삽입하였다. 불균형이 생긴 노드, 유형, 회전 후 전위 순회로 옳은 것은?""",
   ["20, RL, `30 20 10 40 35 50`",
    "20, RR, `40 20 10 30 35 50`",
    "40, RL, `20 10 35 30 40 50`",
    "20, LR, `30 20 10 40 35 50`",
    "30, RL, `30 20 10 35 40 50`"],
   1, "35를 넣으면 30의 BF는 -1, 40은 +1, 20은 1 - 3 = -2이다. 35는 20의 오른쪽 자식(40)의 왼쪽 서브트리에 들어갔으므로 RL: 40 기준 오른쪽 회전 뒤 20 기준 왼쪽 회전. 루트는 30이 되고 30의 왼쪽 자식이던 것은 없으며, 오른쪽 자식이던 35는 40의 왼쪽으로 간다.",
   killer=True)

mc("07", """다음 이진 트리에 대한 설명으로 옳은 것만을 <보기>에서 있는 대로 고른 것은? (수업 기준: 리프 노드 높이 = 1, NULL 높이 = 0, BF = 왼쪽 높이 - 오른쪽 높이)

```
        A
      /   \\
     B     C
    / \\     \\
   D   E     F
      /
     G
```

ㄱ. A의 높이는 4이다.
ㄴ. B의 균형 인수(BF)는 1이다.
ㄷ. 모든 노드의 BF가 -1, 0, +1 중 하나이다.""",
   BOGI, 4, "높이: G, D, F는 1, E는 2, C는 2, B는 3, A는 4. BF: B = 1 - 2 = -1, A = 3 - 2 = 1, C = 0 - 1 = -1, E = 1 - 0 = 1이므로 모든 노드가 -1 ~ 1이다.")

mc("07", "빈 이진 탐색 트리에 다음 순서로 데이터를 삽입하였다. 만들어지는 트리의 모양이 나머지와 **다른** 것은?",
   ["`50, 30, 70, 20, 40`",
    "`50, 70, 30, 40, 20`",
    "`50, 30, 20, 40, 70`",
    "`50, 30, 40, 70, 20`",
    "`50, 20, 30, 70, 40`"],
   5, "①~④는 모두 루트 50, 50의 왼쪽 30(자식 20, 40), 오른쪽 70이다. 부모가 자식보다 먼저 들어오기만 하면 순서와 관계없이 같은 트리가 된다. ⑤는 20이 30보다 먼저 들어와 50의 왼쪽 자식이 20, 20의 오른쪽 자식이 30, 30의 오른쪽 자식이 40이 된다.")

mc("08", """다음은 무방향 그래프의 인접 행렬이다. 이에 대한 설명으로 옳은 것만을 <보기>에서 있는 대로 고른 것은? (DFS와 BFS는 번호가 작은 정점부터 확인한다.)

```
     0  1  2  3  4
0  [ 0  1  1  0  0 ]
1  [ 1  0  0  1  1 ]
2  [ 1  0  0  0  1 ]
3  [ 0  1  0  0  0 ]
4  [ 0  1  1  0  0 ]
```

ㄱ. 간선은 모두 5개이다.
ㄴ. 정점 0에서 시작한 DFS의 방문 순서는 0 1 3 4 2이다.
ㄷ. 정점 0에서 시작한 BFS의 방문 순서는 0 1 2 4 3이다.""",
   BOGI, 3, "ㄱ: 1의 개수 10을 2로 나눈다(무방향이라 한 간선이 두 번 표시된다). ㄴ: 0 → 1 → 3(더 갈 곳 없음) → 4 → 2. ㄷ: 0을 꺼내 1, 2를 넣고, 1을 꺼내 3, 4를 넣는다. 방문 순서는 0 1 2 3 4이다.",
   killer=True)

mc("08", """방향 그래프의 인접 리스트가 다음과 같다. 수업의 DFS(0)과 BFS(0)의 출력을 차례로 쓴 것은?

```
0: 1 → 2
1: 3
2: 1
3:
4: 0
```""",
   ["`0 1 3 2` / `0 1 2 3`",
    "`0 1 3 2 4` / `0 1 2 3 4`",
    "`0 1 2 3` / `0 1 2 3`",
    "`0 2 1 3` / `0 1 2 3`",
    "`0 1 3 2` / `0 1 3 2`"],
   1, "방향 그래프에서 4 → 0은 있지만 0에서 4로 가는 경로는 없어 4는 방문하지 않는다. DFS: 0 → 1 → 3, 돌아와 2(2의 이웃 1은 방문함). BFS: 0을 꺼내 1, 2를 넣고, 1을 꺼내 3을 넣는다.",
   refs=["DFS", "BFS"])

mc("09", """정렬에 대한 설명으로 옳은 것만을 <보기>에서 있는 대로 고른 것은? (A, B는 값이 2로 같고 A가 B보다 앞에 있다.)

ㄱ. 수업의 버블 정렬은 `arr[j] > arr[j + 1]`일 때만 교환하므로 A, B의 순서가 유지된다.
ㄴ. 수업의 선택 정렬 코드로 `[A, B, 1]`을 정렬하면 결과는 `[1, B, A]`가 된다.
ㄷ. 삽입 정렬의 while 조건을 `arr[j] >= key`로 바꾸어도 A, B의 순서는 유지된다.""",
   BOGI, 3, "ㄴ: 첫 회전에서 최솟값 1과 맨 앞의 A를 교환하여 `[1, B, A]`, 이후 교환해도 순서는 그대로이다. ㄷ: 같은 값도 앞으로 넘어가므로 B가 A 앞으로 온다. 버블(p.14)과 삽입(p.20)이 안정 정렬인 것은 같은 값을 넘지 않기 때문이다.",
   killer=True, refs=["selectionSort"])

mc("09", """이미 정렬된 배열 `{1, 2, 3, 4, 5}`를 수업의 퀵 정렬(마지막 원소 피벗)로 `quickSort(arr, 0, 4)` 정렬한다. partition 호출 횟수와 `arr[j] < pivot` 비교 횟수로 옳은 것은?""",
   ["2번, 6번", "4번, 10번", "5번, 10번", "4번, 14번", "3번, 7번"],
   2, "피벗이 항상 가장 큰 값이라 분할이 한쪽(원소 n - 1개)으로만 생긴다. partition은 [0, 4], [0, 3], [0, 2], [0, 1]에서 4번, 비교는 4 + 3 + 2 + 1 = 10번이다. 이것이 최악의 경우 O(n²)이 되는 이유이다.",
   killer=True, refs=["partition", "quickSort"])

# ---------------- 서답형 ----------------

wr("03", """`MAX = 5`이고 `insertArray`, `deleteArray`는 아래 수업 코드와 같다. 다음 함수와 main을 실행한 뒤 물음에 답하시오.

```c
void moveToFront(int list[], int* count, int idx) {
	int v = list[idx];
	deleteArray(list, count, idx);
	insertArray(list, count, v, 0);
}

int main() {
	int list[MAX] = {10, 20, 30, 40, 50};
	int count = 5;
	moveToFront(list, &count, 3);
	moveToFront(list, &count, 4);
}
```""",
   [P("main 실행 뒤 list[0] ~ list[4]", "seq", ["50 40 10 20 30"]),
    P("두 번째 호출의 deleteArray에서 원소를 옮기는 횟수", "num", ["0"]),
    P("두 번째 호출의 insertArray에서 원소를 옮기는 횟수", "num", ["4"])],
   "첫 호출: 40을 지워 `10 20 30 50`(count 4), 맨 앞에 넣어 `40 10 20 30 50`. 두 번째 호출: 50은 마지막 원소라 deleteArray는 옮기지 않고 count만 4로 줄인다. insertArray는 i = 3부터 0까지 4번 옮긴 뒤 맨 앞에 50을 넣는다.",
   killer=True, refs=["insertArray", "deleteArray"])

wr("04", """다음은 이중 연결 리스트의 삭제 함수이다. 빈칸 (가) ~ (라)를 채우고, main의 실행 결과에 답하시오.

```c
void deleteNode(Node** head, int target) {
	Node* curr = *head;
	while ( (가) ) {
		curr = curr->next;
	}
	if (curr == NULL) {
		printf("%d 값을 가진 노드를 찾지 못했습니다.\\n", target);
		return;
	}
	if (curr->prev == NULL) {
		 (나) ;
		if (curr->next != NULL) {
			curr->next->prev = curr->prev;
		}
	}
	else if (curr->next == NULL) {
		 (다) ;
	}
	else {
		curr->prev->next = curr->next;
		 (라) ;
	}
	free(curr);
}

int main() {
	Node* head = NULL;
	insertLast(&head, 10);
	insertLast(&head, 20);
	insertLast(&head, 30);
	insertLast(&head, 40);
	deleteNode(&head, 20);
	deleteNode(&head, 40);
	deleteNode(&head, 25);
	deleteNode(&head, 10);
	printList(head);
}
```""",
   [P("(가)", "code", ["curr != NULL && curr->data != target"]),
    P("(나)", "code", ["*head = curr->next"]),
    P("(다)", "code", ["curr->prev->next = curr->next", "curr->prev->next = NULL"]),
    P("(라)", "code", ["curr->next->prev = curr->prev"]),
    P("printList 출력", "seq", ["30"]),
    P("이때 head->prev의 값", "kw", ["NULL"], "NULL")],
   "(가)는 `curr != NULL`을 먼저 써야 끝까지 못 찾았을 때 NULL의 data를 읽지 않는다. 첫 노드를 지우면 head를 옮기고 다음 노드의 prev를 NULL로 만든다. 실행: 10 30 40 → 10 30 → 25는 없음 → 30. 30의 prev는 10을 지울 때 NULL이 되었다.",
   killer=True)

wr("04", """다음은 단순 연결 리스트의 삭제 함수이다. 빈칸 (가) ~ (마)를 채우고, main의 출력 결과를 쓰시오.

```c
void deleteNode(Node** head, int target) {
	struct Node* prev = NULL;
	struct Node* curr = *head;
	while (curr != NULL) {
		if (curr->data == target) {
			if ( (가) ) {
				 (나) ;
			}
			else {
				 (다) ;
			}
			free(curr);
			return;
		}
		 (라) ;
		 (마) ;
	}
	printf("%d 값을 가진 노드를 찾지 못했습니다.\\n", target);
}

int main() {
	Node* head = NULL;
	for (int i = 1; i <= 4; i++) {
		insertFront(&head, i);
	}
	deleteNode(&head, 4);
	deleteNode(&head, 2);
	deleteNode(&head, 5);
	printList(head);
}
```""",
   [P("(가)", "code", ["prev == NULL", "!prev"]),
    P("(나)", "code", ["*head = curr->next"]),
    P("(다)", "code", ["prev->next = curr->next"]),
    P("(라)", "code", ["prev = curr"]),
    P("(마)", "code", ["curr = curr->next"]),
    P("printList 출력", "seq", ["3 1"])],
   "prev가 NULL이면 첫 노드이므로 head 자체를 옮긴다. (라), (마)의 순서를 바꾸면 prev가 curr와 같아진다. 실행: `4 3 2 1` → 4(첫 노드) 삭제 `3 2 1` → 2 삭제 `3 1` → 5는 없어 메시지 출력.",
   refs=["단순.insertFront", "단순.printList"])

wr("04", """tail을 사용하는 원형 연결 리스트에 수업 코드의 함수로 다음을 차례로 실행하였다.

```c
Node* tail = NULL;
insertLast(&tail, 1);
insertLast(&tail, 2);
insertFront(&tail, 0);
deleteNode(&tail, 2);
insertLast(&tail, 3);
deleteNode(&tail, 0);
insertFront(&tail, 4);
```""",
   [P("printList(tail)의 출력", "seq", ["4 1 3"]),
    P("tail->data", "num", ["3"]),
    P("tail->next->next->next->next->data", "num", ["4"])],
   "1 → 1 2(tail 2) → 0 1 2 → 2는 tail이라 지우면 tail이 1: 0 1 → 0 1 3(tail 3) → 0은 첫 노드라 `tail->next`만 바뀜: 1 3 → 맨 앞 삽입: 4 1 3(tail 3). tail->next = 4이고, 거기서 세 번 더 가면 1 → 3 → 4.",
   killer=True, refs=["tail.insertFront", "tail.insertLast", "tail.deleteNode", "tail.printList"])

wr("06", """다음은 원형 큐 코드이다. 빈칸 (가) ~ (마)를 채우고, `MAX = 5`일 때 main을 실행한 뒤 물음에 답하시오.

```c
int isEmpty() {
	return (가) ;
}
int isFull() {
	return (나) ;
}
void enqueue(int data) {
	if (isFull()) {
		printf("큐가 가득 찼습니다.\\n");
		return;
	}
	 (다) ;
	queue[rear] = data;
}
int dequeue() {
	if (isEmpty()) {
		printf("큐가 비어 있습니다.\\n");
		return -1;
	}
	 (라) ;
	return (마) ;
}

int main() {
	for (int i = 1; i <= 5; i++) enqueue(i);
	dequeue();
	dequeue();
	enqueue(6);
	enqueue(7);
	print();
}
```""",
   [P("(가)", "code", ["front == rear"]),
    P("(나)", "code", ["(rear + 1) % MAX == front"]),
    P("(다)", "code", ["rear = (rear + 1) % MAX"]),
    P("(라)", "code", ["front = (front + 1) % MAX"]),
    P("(마)", "code", ["queue[front]"]),
    P("print 출력", "seq", ["3 4 6 7"]),
    P("마지막 front, rear", "seq", ["2 1"])],
   "한 칸을 비워 두므로 4개(1 ~ 4)가 들어가면 포화, 5는 거부된다(rear 4). 두 번 꺼내면 front 2. 6은 인덱스 0, 7은 인덱스 1에 들어간다(rear 1). front는 첫 원소의 바로 앞 칸이라 dequeue는 front를 먼저 옮긴 뒤 그 칸을 반환한다.",
   killer=True, refs=["원형큐.print"])

wr("07", """빈 AVL 트리(수업 코드)에 `50, 40, 30, 45, 47`을 차례로 삽입하였다.""",
   [P("첫 번째 회전의 기준 노드와 유형", "seq", ["50 LL"]),
    P("두 번째 회전의 기준 노드와 유형", "seq", ["50 LR"]),
    P("모든 삽입 후 전위 순회", "seq", ["40 30 47 45 50"]),
    P("모든 삽입 후 루트의 BF", "num", ["-1"])],
   "30을 넣으면 50의 BF가 +2, 30은 50의 왼쪽 자식(40)의 왼쪽이므로 LL: 50 기준 오른쪽 회전 → 40(30, 50). 45는 50의 왼쪽, 47은 45의 오른쪽에 들어가 50의 BF가 +2가 된다. 47은 50의 왼쪽 자식(45)의 오른쪽이므로 LR: 45 기준 왼쪽 회전 뒤 50 기준 오른쪽 회전 → 47(45, 50). 루트 40의 BF = 1 - 2 = -1.",
   killer=True)

wr("07", """다음은 큐를 사용한 레벨 순회 함수이다. 빈칸 (가) ~ (라)를 채우고, 아래 트리로 실행할 때 물음에 답하시오.

```c
void levelorder(Node* root) {
	Node* queue[100];
	int front = 0, rear = 0;
	if (root == NULL) return;
	 (가) ;
	while ( (나) ) {
		Node* curr = (다) ;
		printf("%c ", curr->data);
		if (curr->left != NULL) {
			 (라) ;
		}
		if (curr->right != NULL) {
			queue[rear++] = curr->right;
		}
	}
}
```

```
        A
      /   \\
     B     C
    / \\     \\
   D   E     F
      /
     G
```""",
   [P("(가)", "code", ["queue[rear++] = root"]),
    P("(나)", "code", ["front < rear"]),
    P("(다)", "code", ["queue[front++]"]),
    P("(라)", "code", ["queue[rear++] = curr->left"]),
    P("출력", "seq", ["A B C D E F G"]),
    P("C를 출력한 직후 큐에 있는 노드", "seq", ["D E F"])],
   "꺼낸 노드를 출력하고 왼쪽, 오른쪽 자식 순서로 넣는다. A 출력 뒤 큐 B C, B 출력 뒤 C D E, C 출력 뒤 D E F. G는 E를 꺼낼 때 들어간다.",
   killer=True)

wr("08", """정점 0 ~ 5로 이루어진 무방향 그래프에 다음 순서로 간선을 추가하였다. 수업 코드의 `addEdge`는 새 노드를 리스트의 **맨 뒤**에 붙이며, 간선 하나마다 `addEdge(u, v)`, `addEdge(v, u)`를 차례로 호출한다.

```
(3,1), (3,0), (1,0), (1,4), (0,2), (4,2), (4,5), (2,5)
```""",
   [P("정점 0의 인접 리스트 순서", "seq", ["3 1 2"]),
    P("정점 3에서 시작한 DFS 방문 순서", "seq", ["3 1 0 2 4 5"]),
    P("정점 3에서 시작한 BFS 방문 순서", "seq", ["3 1 0 4 2 5"])],
   "인접 리스트: 0: 3 → 1 → 2, 1: 3 → 0 → 4, 2: 0 → 4 → 5, 3: 1 → 0, 4: 1 → 2 → 5, 5: 4 → 2. DFS: 3 → 1 → 0(1의 리스트에서 3 다음) → 2(0의 리스트에서 3, 1 다음) → 4 → 5. BFS: 3을 꺼내 1, 0을 넣고, 1을 꺼내 4를, 0을 꺼내 2를, 4를 꺼내 5를 넣는다.",
   killer=True, refs=["addEdge", "DFS", "BFS"])

wr("09", """다음은 버블 정렬 코드이다. 빈칸 (가) ~ (다)를 채우고, 배열 `{4, 6, 2, 5, 1}`(`n = 5`)을 정렬할 때 물음에 답하시오.

```c
void bubbleSort(int arr[], int n) {
	for (int i = 0; i < (가) ; i++) {
		for (int j = 0; j < (나) ; j++) {
			if ( (다) ) {
				int temp = arr[j];
				arr[j] = arr[j + 1];
				arr[j + 1] = temp;
			}
		}
	}
}
```""",
   [P("(가)", "code", ["n - 1"]),
    P("(나)", "code", ["n - 1 - i", "n - i - 1"]),
    P("(다)", "code", ["arr[j] > arr[j + 1]", "arr[j + 1] < arr[j]"]),
    P("2회전(i = 1) 후 배열", "seq", ["2 4 1 5 6"]),
    P("교환 총 횟수", "num", ["7"]),
    P("swapped를 쓰는 개선된 버블 정렬로 정렬하면 수행하는 회전 수", "num", ["4"])],
   "회전별: `4 2 5 1 6`(교환 3) → `2 4 1 5 6`(2) → `2 1 4 5 6`(1) → `1 2 4 5 6`(1), 모두 7번. 네 번째 회전까지 매번 교환이 있었으므로 개선된 버블 정렬도 일찍 끝나지 않고 n - 1 = 4회전을 모두 한다.",
   killer=True)

wr("09", """배열 `{6, 2, 9, 1, 7, 3}`을 수업의 퀵 정렬(마지막 원소 피벗, 로무토 파티션)로 `quickSort(arr, 0, 5)` 정렬한다.""",
   [P("첫 partition 직후 배열", "seq", ["2 1 3 6 7 9"]),
    P("첫 partition의 반환값", "num", ["2"]),
    P("첫 partition에서 swap 함수 호출 횟수", "num", ["3"]),
    P("정렬이 끝날 때까지 partition 호출 횟수", "num", ["4"])],
   "피벗 3. 6 건너뜀 → 2: i = 0, 6과 교환 `2 6 9 1 7 3` → 9 건너뜀 → 1: i = 1, 6과 교환 `2 1 9 6 7 3` → 7 건너뜀 → `arr[2]`(9)와 피벗 교환 `2 1 3 6 7 9`, 2 반환. swap은 2 + 1 = 3번. partition은 [0, 5], [0, 1], [3, 5], [3, 4]에서 4번 호출된다.",
   killer=True, refs=["swap", "partition", "quickSort"])
