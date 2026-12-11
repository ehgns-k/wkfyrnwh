# 최종 모의고사 문항. 추적형 정답은 verify_mock.py로 확인하였다.
# kind: mc(선택형) / wr(서답형)
# part type: seq(값의 순서), code(코드), num(수), kw(핵심어 포함), self(자가 채점)

MOCK = []

from refs import QUEUE

# refs: 문제 아래에 보여 줄 수업 함수 (refs.py의 CODE 이름)
def mc(ch, stem, options, answer, explain, killer=False, refs=()):
    MOCK.append(dict(kind="mc", ch=ch, stem=stem, options=options, answer=answer,
                     explain=explain, killer=killer, refs=list(refs)))

def wr(ch, stem, parts, explain, killer=False, refs=()):
    MOCK.append(dict(kind="wr", ch=ch, stem=stem, parts=parts, explain=explain, killer=killer, refs=list(refs)))

# reject: 실행 결과는 같지만 틀린 코드 답(배열 밖을 읽는 순서 등). 컴파일러 채점보다 먼저 오답 처리한다.
def P(label, type, accept=None, model=None, reject=None):
    d = dict(label=label, type=type, accept=accept or [], model=model)
    if reject: d["reject"] = reject
    return d


# ---------------- 선택형 ----------------

mc("03", """크기가 5인 배열 `list`에 대하여 다음 코드를 실행하였다. 출력 결과로 옳은 것은?

```c
int list[MAX] = {10, 20, 30};   // MAX는 5
int count = 3;
insertArray(list, &count, 15, 1);
insertArray(list, &count, 25, 4);
for (int i = 0; i < count; i++)
    printf("%d ", list[i]);
```""",
   ["`10 15 20 30 25`",
    "`10 15 20 25 30`",
    "`10 15 20 30`",
    "`15 10 20 30 25`",
    "`10 20 15 30 25`"],
   1, "첫 삽입 후 `10 15 20 30`(`count = 4`)이다. 두 번째 삽입의 `index = 4`는 `count`와 같아 맨 뒤 삽입으로 허용되므로(`index > *count`만 거부) 25가 맨 뒤에 들어간다.", refs=["insertArray"])

mc("03", """다음은 배열 삭제 함수의 반복문(★)을 잘못 작성한 것이다. 이때 생길 수 있는 문제로 옳은 것은?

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
	for (int i = index; i < *count; i++) {   // ★
		list[i] = list[i + 1];
	}
	(*count)--;
}
```""",
   ["삭제할 원소가 배열에 그대로 남는다.",
    "`count`가 MAX일 때 배열 범위를 벗어난 위치를 읽는다.",
    "`count`가 2 줄어든다.",
    "첫 번째 원소는 삭제할 수 없게 된다.",
    "컴파일 오류가 발생한다."],
   2, "마지막 반복에서 `i = *count - 1`이면 `list[*count]`를 읽는다. `count`가 MAX이면 `list[MAX]`는 배열 범위 밖이다. 조건은 `i < *count - 1`이어야 한다.", killer=True)

mc("04", """다음은 수업의 `insertAfterValue` 함수에서 두 줄(★)의 순서를 바꾼 것이다. 리스트 `10 → 20 → 30`에서 `insertAfterValue(head, 20, 25)`를 실행한 뒤 `printList(head)`를 실행한 출력으로 옳은 것은?

```c
void insertAfterValue(struct Node *head, int target, int newData) {
	Node* curr = head;
	while (curr != NULL) {
		if (curr->data == target) {
			struct Node *newNode = malloc(sizeof(struct Node));
			newNode->data = newData;
			curr->next = newNode;          // ★
			newNode->next = curr->next;    // ★
			return;
		}
		curr = curr->next;
	}
	printf("%d 값을 가진 노드를 찾지 못했습니다.\\n", target);
}
```""",
   ["`10 20 25 30`",
    "`10 20 25`",
    "`10 20 25 25 25 …`처럼 25가 끝없이 출력된다.",
    "`10 25 20 30`",
    "`10 20 30`"],
   3, "첫 줄 뒤 `curr->next`는 이미 newNode이므로 둘째 줄은 `newNode->next = newNode`가 된다. 25가 자기 자신을 가리키므로 printList는 NULL을 만나지 못하고 25를 계속 출력한다. 원래 20 뒤에 있던 30은 주소를 잃는다. `10 20 25`로 끝나려면 `newNode->next`가 NULL이어야 한다.", killer=True, refs=["단순.printList"])

mc("04", """리스트가 `10 → 20 → 30`일 때 수업 코드의 `deleteNode(&head, 10)`을 실행한다. 10을 찾았을 때 실행되는 코드로 옳은 것은?""",
   ["`prev->next = curr->next;`",
    "`curr = curr->next;`",
    "`*head = NULL;`",
    "`prev = curr;`",
    "`*head = curr->next;`"],
   5, "첫 노드에서 찾았으므로 `prev`는 아직 NULL이다. 이 경우 head 자체를 다음 노드로 옮겨야 하므로 `*head = curr->next;`를 실행한 뒤 `free(curr)`를 한다.", refs=["단순.deleteNode"])

mc("04", """head를 사용하는 원형 연결 리스트(노드 1개 이상)의 출력 함수를 do-while 대신 while 문(★)으로 작성하였다. 출력 결과로 옳은 것은?

```c
void printList(Node* head) {
	if (head == NULL) {
		printf("NULL\\n");
		return;
	}
	Node *curr = head;
	while (curr != head) {   // ★
		printf("%d ", curr->data);
		curr = curr->next;
	}
	printf("\\n");
}
```""",
   ["첫 번째 노드만 출력된다.",
    "모든 노드가 한 번씩 출력된다.",
    "무한 루프가 발생한다.",
    "마지막 노드만 빼고 출력된다.",
    "아무것도 출력되지 않는다."],
   5, "시작할 때 `curr == head`이므로 조건이 처음부터 거짓이다. 원형 리스트는 먼저 출력하고 나중에 검사하는 do-while을 써야 한다.", killer=True)

mc("04", """tail을 사용하는 원형 연결 리스트 `10 → 20 → 30`(tail은 30)에서 `f(&tail)`을 실행하였다. 함수 `f`가 수행한 연산과 결과로 옳은 것은?

```c
void f(Node** tail) {
	Node* curr = (*tail)->next;
	(*tail)->next = curr->next;
	free(curr);
}
```""",
   ["첫 번째 노드 삭제, 결과 `20 → 30`",
    "마지막 노드 삭제, 결과 `10 → 20`",
    "중간 노드 삭제, 결과 `10 → 30`",
    "첫 번째 위치에 삽입",
    "리스트 전체 삭제"],
   1, "`(*tail)->next`는 첫 노드(10)이다. 마지막 노드의 next를 10의 다음 노드(20)로 바꾸고 10을 해제하므로 첫 번째 노드 삭제이다.")

mc("04", """이중 연결 리스트에서 중간 노드 `curr`를 삭제하는 코드로 옳은 것은?""",
   ["`curr->prev->next = curr->prev;` `curr->next->prev = curr->next;`",
    "`curr->next->next = curr->prev;` `curr->prev->prev = curr->next;`",
    "`curr->prev = curr->next;` `curr->next = curr->prev;`",
    "`curr->prev->next = curr->next;` `curr->next->prev = curr->prev;`",
    "`curr->next = NULL;` `curr->prev = NULL;`"],
   4, "앞 노드의 next는 curr의 다음 노드를, 뒤 노드의 prev는 curr의 앞 노드를 가리키도록 바꾼 뒤 `free(curr)`를 한다.")

mc("04", """머리 더미 노드 `head`와 꼬리 더미 노드 `tail`을 사용하는 이중 연결 리스트에 실제 데이터 10, 20, 30이 있다. 실제 데이터 중 마지막 노드(30)를 가리키는 식은?""",
   ["`tail`", "`tail->next`", "`tail->prev`", "`head->prev`", "`head->next`"],
   3, "더미 노드는 데이터를 저장하지 않는다. 첫 실제 노드는 `head->next`, 마지막 실제 노드는 `tail->prev`이다.")

mc("05", """`MAX = 5`, `top = -1`로 시작하는 수업의 배열 스택에서 다음 코드를 실행하였다. 이에 대한 설명으로 옳은 것만을 <보기>에서 있는 대로 고른 것은?

```c
for (int i = 1; i <= 6; i++)
    push(i * 10);
printf("%d ", pop());
printf("%d ", peek());
printf("%d", top);
```

ㄱ. 60은 스택에 저장되지 않는다.
ㄴ. 두 번째 printf는 50을 출력한다.
ㄷ. 세 번째 printf는 3을 출력한다.""",
   ["ㄱ", "ㄴ", "ㄱ, ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ"],
   4, "ㄱ: 다섯 번째 push 후 `top = 4 = MAX - 1`이므로 60은 '스택이 가득 찼습니다.'를 출력하고 들어가지 않는다. ㄴ: pop이 50을 꺼내 `top`이 3이 되므로 peek는 40을 반환한다. ㄷ: peek는 `top`을 바꾸지 않는다. 출력은 `50 40 3`이다.", killer=True, refs=["push", "pop", "peek"])

mc("05", """배열로 구현한 수업의 스택(`top = -1`로 시작)에 대한 설명으로 옳은 것만을 <보기>에서 있는 대로 고른 것은?

ㄱ. 나중에 넣은 데이터를 먼저 꺼낸다.
ㄴ. push는 `top`을 1 증가시킨 뒤 그 위치에 저장한다.
ㄷ. peek는 top 위치의 값을 반환하고 `top`을 1 감소시킨다.""",
   ["ㄱ", "ㄴ", "ㄱ, ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ"],
   3, "ㄴ: `top++;` 뒤에 `stack[top] = data;`를 실행한다. ㄷ: peek는 값을 확인만 하고 삭제하지 않으므로 top은 그대로이다.")

mc("06", """`MAX = 5`인 원형 큐에서 `front = 2`, `rear = 4`이다. 큐에 들어 있는 원소의 개수는?""",
   ["1개", "2개", "3개", "4개", "5개"],
   2, "front는 첫 원소의 바로 앞 칸을 가리킨다. 원소는 인덱스 3, 4에 있으므로 2개이다.", killer=True, refs=QUEUE)

mc("06", """`MAX = 5`인 수업의 원형 큐에서 `front = 3`, `rear = 2`이다. 이에 대한 설명으로 옳은 것만을 <보기>에서 있는 대로 고른 것은?

ㄱ. `isFull()`은 1을 반환한다.
ㄴ. 큐에 들어 있는 원소는 4개이다.
ㄷ. 이 상태에서 `dequeue()`를 실행하면 front는 4가 되고 `queue[4]`가 반환된다.""",
   ["ㄱ", "ㄷ", "ㄱ, ㄴ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ"],
   5, "ㄱ: `(2 + 1) % 5 = 3 = front`이다. ㄴ: front는 첫 원소의 바로 앞 칸이므로 원소는 인덱스 4, 0, 1, 2에 있다. 원형 큐는 MAX - 1 = 4개일 때 포화이다. ㄷ: front를 먼저 한 칸 옮긴 뒤 `queue[front]`를 반환한다.", killer=True, refs=QUEUE)

mc("07", r"""다음 이진 트리의 루트로 `func(root)`를 호출하였다. 출력 결과로 옳은 것은?

```
          8
        /   \
       3     10
      / \      \
     1   6      14
        / \    /
       4   7  13
```

```c
void func(Node* root) {
    if (root == NULL)
        return;
    func(root->right);
    printf("%d ", root->data);
    func(root->left);
}
```""",
   ["`1 3 4 6 7 8 10 13 14`",
    "`14 13 10 8 7 6 4 3 1`",
    "`8 10 14 13 3 6 7 4 1`",
    "`13 14 10 7 4 6 1 3 8`",
    "`8 3 1 6 4 7 10 14 13`"],
   2, "오른쪽 → 루트 → 왼쪽 순서이므로 **중위 순회를 거꾸로** 한 것이다. 이진 탐색 트리의 중위 순회는 오름차순이므로 결과는 내림차순이다. ①은 중위, ⑤는 전위 순회이다.")

mc("07", r"""다음 이진 탐색 트리에서 수업 코드(자식이 2개이면 오른쪽 서브트리의 최솟값으로 대체)로 3을 삭제한 뒤 전위 순회한 결과는?

```
          8
        /   \
       3     10
      / \      \
     1   6      14
        / \    /
       4   7  13
```""",
   ["8 4 1 6 7 10 14 13",
    "8 1 6 4 7 10 14 13",
    "8 6 1 4 7 10 14 13",
    "8 4 6 1 7 10 14 13",
    "8 7 1 6 4 10 14 13"],
   1, "3의 오른쪽 서브트리(6, 4, 7)의 최솟값은 4이다. 3의 자리에 4를 넣고, 오른쪽 서브트리에서 원래의 4(리프)를 삭제한다.", killer=True, refs=["BST.deleteNode", "BST.findMin"])

mc("07", r"""다음 이진 트리에 대한 설명으로 옳은 것만을 <보기>에서 있는 대로 고른 것은? (수업 기준: 리프 노드 높이 = 1)

```
        A
      /   \
     B     C
    / \     \
   D   E     F
```

ㄱ. 리프 노드는 D, E, F이다.
ㄴ. 완전 이진 트리이다.
ㄷ. 루트 A의 높이는 4이다.""",
   ["ㄱ", "ㄴ", "ㄱ, ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ"],
   1, "ㄴ: 마지막 레벨은 왼쪽부터 채워져야 하는데 C의 왼쪽 자식 없이 오른쪽 자식 F만 있으므로 완전 이진 트리가 아니다. ㄷ: 리프 D, E, F의 높이가 1이므로 B와 C는 2, A는 3이다.")

mc("07", r"""빈 AVL 트리(수업 코드)에 `50, 40, 60, 30`을 차례로 삽입하여 다음 트리를 만들었다. 이어서 20을 삽입할 때, 이에 대한 설명으로 옳은 것만을 <보기>에서 있는 대로 고른 것은? (수업 기준: 균형 인수 = 왼쪽 서브트리 높이 - 오른쪽 서브트리 높이)

```
          50
         /  \
       40    60
      /
    30
```

ㄱ. 20을 삽입하기 전 50의 균형 인수는 -1이다.
ㄴ. 20을 삽입하면 처음으로 불균형이 발생하는 노드는 50이다.
ㄷ. 20을 삽입하고 회전한 뒤 전위 순회 결과는 `50 30 20 40 60`이다.""",
   ["ㄱ", "ㄷ", "ㄱ, ㄴ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ"],
   2, "ㄱ: 왼쪽(40) 높이 2, 오른쪽(60) 높이 1이므로 +1이다. ㄴ: 20을 넣으면 30의 BF는 +1, 40은 +2, 50도 +2가 된다. 삽입 위치에서 올라가며 처음 만나는 BF ±2 노드가 기준이므로 40이다. ㄷ: 40의 왼쪽 자식(30)의 왼쪽에 들어갔으므로 LL이고, 40을 기준으로 오른쪽 회전하면 30(20, 40)이 50의 왼쪽 서브트리가 된다.", killer=True)

mc("07", """AVL 트리와 이진 탐색 트리에 대한 설명으로 옳지 **않은** 것은?""",
   ["AVL 트리의 모든 노드의 균형 인수는 -1, 0, +1 중 하나이다.",
    "한쪽으로 치우친 이진 탐색 트리의 탐색 시간은 O(n)이다.",
    "균형 인수는 오른쪽 서브트리 높이에서 왼쪽 서브트리 높이를 뺀 값이다.",
    "AVL 트리의 탐색·삽입·삭제는 O(log n)이다.",
    "LR 유형은 두 번 회전하여 균형을 맞춘다."],
   3, "수업에서 균형 인수는 왼쪽 서브트리 높이 - 오른쪽 서브트리 높이로 정의한다. 부호를 반대로 쓰면 LL과 RR 판단이 뒤바뀐다.", killer=True)

mc("08", """다음은 방향 그래프의 인접 행렬이다(`graph[i][j] = 1`이면 i에서 j로 가는 간선이 있다). 다음 코드의 출력 결과로 옳은 것은?

```
     0  1  2  3
0  [ 0  1  1  0 ]
1  [ 0  0  1  0 ]
2  [ 0  0  0  1 ]
3  [ 1  0  0  0 ]
```

```c
int cnt = 0;
for (int i = 0; i < MAX; i++)   // MAX는 4
    if (graph[i][3] == 1) cnt++;
printf("%d ", cnt);
cnt = 0;
for (int j = 0; j < MAX; j++)
    if (graph[0][j] == 1) cnt++;
printf("%d", cnt);
```""",
   ["`1 2`",
    "`2 1`",
    "`1 1`",
    "`2 2`",
    "`0 2`"],
   1, "첫 반복은 **3번 열**을 세므로 정점 3으로 들어오는 간선 수(2 → 3, 1개)이다. 둘째 반복은 **0번 행**을 세므로 정점 0에서 나가는 간선 수(0 → 1, 0 → 2, 2개)이다.")

mc("08", """수업의 DFS와 BFS에 대한 설명으로 옳은 것만을 <보기>에서 있는 대로 고른 것은?

ㄱ. BFS는 큐를 사용하며, 시작 정점에서 가까운 정점부터 방문한다.
ㄴ. BFS는 정점을 큐에서 꺼낼 때 방문 표시를 한다.
ㄷ. DFS는 재귀 호출 대신 스택을 사용하여 구현할 수도 있다.""",
   ["ㄱ", "ㄴ", "ㄱ, ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ"],
   4, "ㄴ: 수업의 BFS는 큐에 넣을 때 `visited`를 1로 바꾼다. 꺼낼 때 표시하면 같은 정점이 큐에 여러 번 들어갈 수 있다. ㄷ: 재귀 호출은 시스템 스택을 쓰는 것이므로 직접 만든 스택으로 바꿀 수 있다.")

mc("09", """배열 `arr = {3, 1, 4, 2, 5}`(`n = 5`)에 대하여 다음 코드를 실행하였다. 출력 결과로 옳은 것은?

```c
int pass = 0, cnt = 0;
for (int i = 0; i < n - 1; i++) {
    int swapped = 0;
    pass++;
    for (int j = 0; j < n - 1 - i; j++) {
        cnt++;
        if (arr[j] > arr[j + 1]) {
            int temp = arr[j];
            arr[j] = arr[j + 1];
            arr[j + 1] = temp;
            swapped = 1;
        }
    }
    if (swapped == 0)
        break;
}
printf("%d %d", pass, cnt);
```""",
   ["`2 7`",
    "`3 9`",
    "`3 10`",
    "`4 10`",
    "`2 9`"],
   2, "1회전 후 `1 3 2 4 5`(비교 4번), 2회전 후 `1 2 3 4 5`(비교 3번)이다. 2회전에도 교환이 있었으므로 3회전을 한 번 더 확인하고(비교 2번) 교환이 없어 끝난다.", killer=True)

# ---------------- 서답형 ----------------

wr("03", r"""다음은 배열 삭제 함수이다. 빈칸 (가) ~ (라)를 채우고, 실행 결과를 쓰시오.

```c
void deleteArray(int list[], int* count, int index) {
    if ( (가) ) {
        printf("배열이 비어 있습니다.\n");
        return;
    }
    if (index < 0 || (나) ) {
        printf("삭제할 수 없는 위치 입니다.\n");
        return;
    }
    for (int i = index; i < *count - 1; i++) {
        list[i] = (다) ;
    }
     (라) ;
}
```""",
   [P("(가)", "code", ["*count == 0", "*count <= 0"]),
    P("(나)", "code", ["index >= *count", "index > *count - 1"]),
    P("(다)", "code", ["list[i + 1]"]),
    P("(라)", "code", ["(*count)--", "--(*count)", "*count -= 1", "*count = *count - 1"]),
    P("`{5, 10, 15, 20}`(`count = 4`)에서 `deleteArray(list, &count, 1)` 후 앞의 `count`개 원소", "seq", ["5 15 20"])],
   "삭제한 자리 뒤의 원소를 **앞에서부터** 한 칸씩 당긴다. `index == count`인 자리는 비어 있으므로 삽입과 달리 삭제할 수 없다. `*count--`는 포인터를 줄이므로 `(*count)--`로 써야 한다.")

wr("04", """다음은 tail을 사용하는 원형 연결 리스트의 맨 뒤 삽입 함수이다. 빈칸을 채우시오.

```c
void insertLast(Node** tail, int data) {
	Node* newNode = (Node*)malloc(sizeof(Node));
	newNode->data = data;

	if (*tail == NULL) {
		*tail = newNode;
		 (가) ;
		return;
	}
	 (나) ;
	(*tail)->next = newNode;
	 (다) ;
}
```""",
   [P("(가)", "code", ["newNode->next = newNode"]),
    P("(나)", "code", ["newNode->next = (*tail)->next"]),
    P("(다)", "code", ["*tail = newNode"])],
   "첫 노드는 자기 자신을 가리켜 원형을 만든다. 맨 뒤 삽입은 맨 앞 삽입의 두 줄((나)와 그 다음 줄)에 tail을 새 노드로 옮기는 (다)를 더한 것이다.", killer=True)

wr("04", """수업 코드의 단순 연결 리스트 함수로 다음을 실행하였다.

```c
Node* head = NULL;
insertFront(&head, 5);
insertFront(&head, 15);
insertFront(&head, 25);
insertAfterValue(head, 5, 35);
insertAfterValue(head, 40, 45);
deleteNode(&head, 25);
printList(head);
```""",
   [P("`insertAfterValue(head, 40, 45)`가 출력하는 메시지", "kw", ["찾지못"], "40 값을 가진 노드를 찾지 못했습니다."),
    P("`printList`의 출력", "seq", ["15 5 35"])],
   "맨 앞 삽입 세 번으로 `25 15 5`, 5 뒤에 35를 넣어 `25 15 5 35`가 된다. 40은 없으므로 메시지만 출력한다. 25를 삭제하면 `15 5 35`이다.", refs=["단순.insertFront", "단순.insertAfterValue", "단순.deleteNode", "단순.printList"])

wr("04", """이중 연결 리스트에서 `curr` 노드 뒤(중간)에 `newNode`를 삽입하는 코드 4줄을 올바른 순서로 쓰시오.""",
   [P("코드 4줄", "self", model="newNode->prev = curr;\nnewNode->next = curr->next;\ncurr->next->prev = newNode;\ncurr->next = newNode;")],
   "앞의 두 줄은 newNode 자신의 포인터이므로 순서를 바꿔도 된다. 셋째 줄 `curr->next->prev = newNode`는 반드시 넷째 줄보다 먼저 와야 한다. 넷째 줄을 먼저 하면 `curr->next`가 이미 newNode라서 원래 다음 노드의 prev를 고칠 수 없다.", killer=True)

wr("06", """`MAX = 5`인 원형 큐(`front = rear = 0`으로 시작)에서 다음을 차례로 실행하였다.

```
enqueue(A); enqueue(B); enqueue(C); enqueue(D);
dequeue(); dequeue();
enqueue(E); enqueue(F); enqueue(G);
```""",
   [P("마지막 연산 후 front", "num", ["2"]),
    P("마지막 연산 후 rear", "num", ["1"]),
    P("enqueue(G)의 결과", "kw", ["실패", "가득", "포화", "못"], "큐가 가득 차서 삽입하지 못한다.")],
   "A ~ D 삽입 후 rear = 4, dequeue 두 번으로 front = 2. E는 (4+1)%5 = 0, F는 1에 들어간다. G는 (1+1)%5 = 2 = front이므로 포화 상태가 되어 삽입하지 못한다.", killer=True, refs=QUEUE)

wr("07", """어떤 이진 트리의 순회 결과가 다음과 같다.

- 전위 순회: 1 2 4 7 3 5 6 8
- 중위 순회: 4 7 2 1 5 3 8 6""",
   [P("후위 순회 결과", "seq", ["7 4 2 5 8 6 3 1"])],
   """전위의 첫 값 1이 루트이다. 중위에서 1의 왼쪽 `4 7 2`, 오른쪽 `5 3 8 6`이 각 서브트리이다. 왼쪽은 루트 2, 2의 왼쪽에 4, 4의 오른쪽에 7이다. 오른쪽은 루트 3, 3의 왼쪽 5, 오른쪽 6, 6의 왼쪽 8이다.

```
        1
      /   \\
     2     3
    /     / \\
   4     5   6
    \\       /
     7     8
```""", killer=True)

wr("07", """빈 이진 탐색 트리에 `40, 20, 60, 10, 30, 50, 70, 35`를 차례로 삽입하였다.""",
   [P("35를 탐색할 때 비교하는 노드의 순서", "seq", ["40 20 30 35"]),
    P("수업 코드로 20을 삭제한 뒤의 전위 순회", "seq", ["40 30 10 35 60 50 70"])],
   "20은 자식이 2개이므로 오른쪽 서브트리(30, 35)의 최솟값 30으로 데이터를 바꾼다. 그 다음 오른쪽 서브트리에서 30을 삭제하는데, 30은 오른쪽 자식 35만 있으므로 35가 그 자리로 올라온다.", killer=True, refs=["searchNode", "BST.deleteNode", "BST.findMin"])

wr("07", """빈 AVL 트리에 `10, 20, 30, 40, 50`을 차례로 삽입하였다.""",
   [P("두 번째 회전의 기준 노드", "num", ["30"]),
    P("두 번째 회전의 유형", "kw", ["rr"], "RR"),
    P("모든 삽입 후 전위 순회", "seq", ["20 10 40 30 50"])],
   "30을 넣으면 10이 BF -2(RR)로 왼쪽 회전하여 루트가 20이 된다. 50을 넣으면 30이 처음으로 BF -2가 되므로 30을 기준으로 RR 왼쪽 회전한다. 결과는 20(10, 40(30, 50))이다.", killer=True)

wr("08", """다음 그래프의 인접 리스트로 탐색한다(리스트 순서대로 인접 정점을 확인한다).

```
0: 1 → 3
1: 0 → 2 → 4
2: 1 → 5
3: 0 → 4
4: 1 → 3 → 5
5: 2 → 4
```""",
   [P("정점 0에서 시작한 DFS 방문 순서", "seq", ["0 1 2 5 4 3"]),
    P("정점 0에서 시작한 BFS 방문 순서", "seq", ["0 1 3 2 4 5"])],
   "DFS: 0 → 1 → 2 → 5 → 4(5의 리스트에서 2는 방문, 4) → 3(4의 리스트에서 1은 방문, 3). BFS: 0을 꺼내 1, 3을 넣고, 1을 꺼내 2, 4를 넣고, 3을 꺼내면 4는 이미 방문 처리됨, 2를 꺼내 5를 넣는다.", killer=True, refs=["DFS", "BFS"])

wr("09", """다음은 선택 정렬 코드이다. 빈칸 (가) ~ (다)를 채우고, 배열 `{6, 2, 8, 1, 4}`(`n = 5`)를 정렬할 때 물음에 답하시오.

```c
void selectionSort(int arr[], int n) {
    for (int i = 0; i < n - 1; i++) {
        int minIdx = i;
        for (int j = (가) ; j < n; j++) {
            if ( (나) ) {
                minIdx = j;
            }
        }
        int temp = arr[i];
        arr[i] = arr[minIdx];
         (다) = temp;
    }
}
```""",
   [P("(가)", "code", ["i + 1"]),
    P("(나)", "code", ["arr[j] < arr[minIdx]", "arr[minIdx] > arr[j]"]),
    P("(다)", "code", ["arr[minIdx]"]),
    P("i = 0 회전 후", "seq", ["1 2 8 6 4"]),
    P("i = 2 회전 후", "seq", ["1 2 4 6 8"]),
    P("전체 비교 횟수", "num", ["10"])],
   "매 회전 `i` 뒤에서 최솟값의 위치를 찾아 `arr[i]`와 교환한다. i = 1에서는 최솟값 2가 이미 제자리라 변화가 없다. 비교 횟수는 데이터와 관계없이 4 + 3 + 2 + 1 = **n(n-1)/2 = 10**번이다.")

wr("09", """다음은 수업의 퀵 정렬 코드(마지막 원소를 피벗으로 하는 로무토 파티션)이다. 빈칸 (가) ~ (바)를 채우고, 배열 `{7, 2, 9, 4, 1, 5}`를 `quickSort(arr, 0, 5)`로 정렬할 때 물음에 답하시오.

```c
int partition(int arr[], int low, int high) {
    int pivot = arr[high];
    int i = (가) ;
    for (int j = low; (나) ; j++) {
        if ( (다) ) {
            i++;
            swap(&arr[i], &arr[j]);
        }
    }
    swap( (라) , &arr[high]);
    return i + 1;
}

void quickSort(int arr[], int low, int high) {
    if ( (마) ) {
        int p = partition(arr, low, high);
        quickSort(arr, low, p - 1);
        quickSort(arr, (바) , high);
    }
}
```""",
   [P("(가)", "code", ["low - 1"]),
    P("(나)", "code", ["j < high", "high > j", "j <= high - 1"]),
    P("(다)", "code", ["arr[j] < pivot", "pivot > arr[j]"]),
    P("(라)", "code", ["&arr[i + 1]"]),
    P("(마)", "code", ["low < high", "high > low"]),
    P("(바)", "code", ["p + 1"]),
    P("첫 partition 직후 배열", "seq", ["2 4 1 5 9 7"]),
    P("첫 partition의 반환값", "num", ["3"]),
    P("정렬이 끝날 때까지 partition 호출 횟수", "num", ["4"])],
   """`i`는 피벗보다 작은 원소 영역의 마지막 인덱스라서 빈 영역을 뜻하는 `low - 1`에서 시작한다(오른쪽 영역에서는 low가 0이 아니므로 `-1`이면 틀린다). `j`는 피벗 자리 앞(`j < high`)까지 본다.

첫 partition(피벗 5): 7 건너뜀 → 2 교환 `2 7 9 4 1 5` → 9 건너뜀 → 4 교환 `2 4 9 7 1 5` → 1 교환 `2 4 1 7 9 5` → 마지막으로 `arr[i + 1]`(7)과 피벗 교환 `2 4 1 5 9 7`, 3 반환.

partition은 원소가 2개 이상인 영역에서만 호출된다: [0, 5], [0, 2], [1, 2], [4, 5]로 **4번**.""", killer=True)

mc("09", "퀵 정렬(마지막 원소를 피벗으로 하는 수업의 로무토 파티션)에 대한 설명으로 옳지 **않은** 것은?",
   ["피벗을 기준으로 두 영역으로 나눈 뒤 각 영역을 같은 방법으로 재귀 정렬하는 분할 정복 방식이다.",
    "마지막 원소를 피벗으로 쓰면 이미 정렬된 배열에서 분할이 한쪽으로 치우쳐 O(n²)이 된다.",
    "교환 과정에서 값이 같은 원소들의 상대적 순서가 바뀔 수 있다.",
    "partition이 한 번 끝나면 피벗의 왼쪽 영역은 이미 오름차순으로 정렬되어 있다.",
    "정렬용 배열을 따로 만들지 않지만 재귀 호출을 위한 스택 공간은 필요하다."],
   4, "partition이 끝나면 **피벗의 위치만** 확정된다. 왼쪽에는 피벗보다 작은 원소가 모여 있을 뿐 정렬된 것은 아니다(p.41). 예: `[6, 2, 5, 1, 3, 4]` → `2 1 3 4 5 6`에서 왼쪽 영역 `2 1 3`은 정렬되지 않았다.")
