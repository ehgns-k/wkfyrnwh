# 모의고사 2회 문항 (M33 ~ M62). 1회와 같은 설계표(선택형 20, 서답형 10, 단원별 문항 수)를 따른다.
# 추적형 정답은 verify_mock.py로, 코드 칸은 judge_tests.py의 테스트로 확인하였다.
from mock import mc, wr, P
from refs import QUEUE

# ---------------- 선택형 ----------------

mc("03", """다음은 수업의 `insertArray` 함수에서 이동 반복문(★)을 **앞에서부터** 옮기도록 잘못 바꾼 것이다. `list = {10, 20, 30, 40}`(`count = 4`, `MAX = 5`)에서 `insertArray(list, &count, 99, 1)`을 실행한 뒤 `list[0]`부터 `list[count - 1]`까지 출력한 결과는?

```c
void insertArray(int list[], int* count, int value, int index) {
	if (*count == MAX) {
		printf("배열이 가득 찼습니다.\\n");
		return;
	}
	if (index < 0 || index > *count) {
		printf("잘못된 삽입 위치 입니다.\\n");
		return;
	}
	for (int i = index; i < *count; i++) {   // ★
		list[i + 1] = list[i];
	}
	list[index] = value;
	(*count)++;
}
```""",
   ["`10 99 20 30 40`",
    "`10 99 20 20 20`",
    "`10 99 30 40 40`",
    "`99 10 20 30 40`",
    "`10 99 20 30`"],
   2, "i = 1일 때 `list[2] = list[1]`(20)로 30이 덮어써지고, 이어서 `list[3] = list[2]`(20), `list[4] = list[3]`(20)이 된다. 그다음 `list[1] = 99`. 그래서 삽입할 때는 마지막 원소부터 역순으로 옮긴다.", killer=True)

mc("03", """`MAX = 5`인 배열 `list = {10, 20, 30, 40, 50}`(`count = 5`)에 수업 코드의 함수로 다음을 차례로 실행하였다. 이에 대한 설명으로 옳은 것은?

```c
deleteArray(list, &count, 4);
insertArray(list, &count, 5, 0);
deleteArray(list, &count, 5);
insertArray(list, &count, 60, 5);
```""",
   ["오류 메시지 없이 실행되고 최종 원소는 `5 10 20 30 40 60`이다.",
    "세 번째 줄에서 삭제할 수 없는 위치라는 메시지가, 네 번째 줄에서 배열이 가득 찼다는 메시지가 출력되고 최종 원소는 `5 10 20 30 40`이다.",
    "세 번째 줄에서 마지막 원소 40이 삭제되고, 네 번째 줄에서 60이 맨 뒤에 삽입된다.",
    "두 번째 줄에서 배열이 가득 찼다는 메시지가 출력된다.",
    "네 번째 줄은 `index == count`이므로 맨 뒤 삽입으로 허용된다."],
   2, "첫 줄 뒤 `count = 4`이므로 두 번째 줄은 정상 삽입되어 `5 10 20 30 40`(`count = 5`)이 된다. 세 번째 줄은 `index = 5 >= count`라서 삭제 불가. 네 번째 줄은 위치 검사보다 **가득 참 검사가 먼저**라서 `index == count`여도 가득 찼다는 메시지가 나온다.", killer=True, refs=["insertArray", "deleteArray"])

mc("04", """다음은 수업의 단순 연결 리스트 삭제 함수에서 반복문 끝의 두 줄(★) 순서를 바꾼 것이다. 리스트 `10 → 20 → 30`에서 `deleteNode(&head, 20)`을 실행했을 때의 결과로 옳은 것은?

```c
void deleteNode(Node** head, int target) {
	struct Node* prev = NULL;
	struct Node* curr = *head;
	while (curr != NULL) {
		if (curr->data == target) {
			if (prev == NULL) {
				*head = curr->next;
			}
			else {
				prev->next = curr->next;
			}
			free(curr);
			return;
		}
		curr = curr->next;   // ★
		prev = curr;         // ★
	}
	printf("%d 값을 가진 노드를 찾지 못했습니다.\\n", target);
}
```""",
   ["정상적으로 20이 삭제되어 `10 → 30`이 된다.",
    "10이 삭제된다.",
    "20의 메모리는 해제되지만 10의 next는 해제된 20을 그대로 가리킨다.",
    "30이 삭제된다.",
    "head가 NULL이 된다."],
   3, "curr가 20으로 옮겨질 때 prev도 20이 된다(prev가 항상 curr와 같다). 20을 찾으면 `prev->next = curr->next`는 20 자기 자신의 next를 바꾸는 것이라 10의 next는 바뀌지 않는다. 그 뒤 free(20)을 하므로 10의 next는 해제된 메모리를 가리킨다. 이동은 `prev = curr;` 다음 `curr = curr->next;` 순서여야 한다.", killer=True, refs=["단순.printList"])

mc("04", """수업의 tail 원형 연결 리스트 함수 `insertFront(&tail, x)`, `insertLast(&tail, x)`로 빈 리스트에 다음을 차례로 실행하였다. `printList(tail)`의 출력과 `tail->data`로 옳은 것은?

```c
insertLast(&tail, 10);
insertFront(&tail, 5);
insertLast(&tail, 20);
insertFront(&tail, 1);
```""",
   ["`1 5 10 20`, 20",
    "`1 5 10 20`, 1",
    "`5 1 10 20`, 20",
    "`1 5 20 10`, 10",
    "`20 10 5 1`, 1"],
   1, "맨 앞 삽입은 `tail->next`(첫 노드) 자리에 넣고 tail은 그대로, 맨 뒤 삽입은 같은 자리에 넣은 뒤 `*tail = newNode`로 tail을 옮긴다. 10 → 5 10 → 5 10 20(tail 20) → 1 5 10 20(tail 20). printList는 `tail->next`부터 출력한다.", refs=["tail.insertFront", "tail.insertLast", "tail.printList"])

mc("04", """다음은 수업의 tail 원형 연결 리스트 삭제 함수에서 첫 노드 검사(★)를 맨 앞으로 옮긴 것이다. 노드가 10 하나뿐인 리스트에서 `deleteNode(&tail, 10)`을 실행한 결과로 옳은 것은?

```c
void deleteNode(Node** tail, int target) {
	if (*tail == NULL) {
		printf("리스트가 비어 있습니다.\\n");
		return;
	}
	Node *prev = *tail;
	Node *curr = (*tail)->next;
	do {
		if (curr->data == target) {
			if (curr == (*tail)->next) {        // ★
				(*tail)->next = curr->next;
			}
			else if (curr->next == curr) {
				*tail = NULL;
			}
			else if (curr == *tail) {
				prev->next = curr->next;
				*tail = prev;
			}
			else {
				prev->next = curr->next;
			}
			free(curr);
			return;
		}
		prev = curr;
		curr = curr->next;
	} while (curr != (*tail)->next);
	printf("%d 값을 가진 노드를 찾지 못했습니다.\\n", target);
}
```""",
   ["원래 코드와 똑같이 `*tail`이 NULL이 된다.",
    "노드는 해제되지만 `*tail`은 NULL이 되지 않고 해제된 노드를 가리킨다.",
    "'값을 가진 노드를 찾지 못했습니다'가 출력된다.",
    "do-while이 끝나지 않는다.",
    "컴파일 오류가 발생한다."],
   2, "노드가 하나이면 그 노드가 첫 노드(`(*tail)->next`)이면서 자기 자신을 가리킨다. 첫 노드 검사가 먼저 참이 되어 `(*tail)->next = curr->next`(자기 자신)만 실행하고 free한다. `*tail = NULL`은 실행되지 않는다. 그래서 수업 코드는 `curr->next == curr`(노드 1개)를 가장 먼저 검사한다.", killer=True, refs=[])

mc("04", """단순 연결 리스트의 맨 앞 삽입 함수를 다음과 같이 `Node*`로 받도록 작성하였다. main을 실행한 결과로 옳은 것은? (`printList`는 수업 코드와 같다.)

```c
void insertFront(Node* head, int data) {
	Node* newNode = (Node*)malloc(sizeof(Node));
	newNode->data = data;
	newNode->next = head;
	head = newNode;
}

int main() {
	Node* head = NULL;
	insertFront(head, 10);
	insertFront(head, 20);
	printList(head);
}
```""",
   ["`20 10`이 출력된다.",
    "`10 20`이 출력된다.",
    "`20`만 출력된다.",
    "아무 값도 출력되지 않는다.",
    "`head`가 NULL이라 `newNode->next = head`에서 실행 오류가 난다."],
   4, "함수는 head의 값(주소)을 복사해 받으므로 `head = newNode`는 함수 안의 매개변수만 바꾼다. main의 head는 계속 NULL이라 printList는 줄바꿈만 출력한다(만든 노드는 잃어버린다). main의 head를 바꾸려면 `Node** head`로 받고 `*head = newNode`라고 써야 한다. NULL을 next에 저장하는 것은 오류가 아니다.", killer=True, refs=["단순.printList"])

mc("04", """이중 연결 리스트의 맨 앞 삽입 함수를 다음과 같이 작성하였다(수업 코드의 `if (*head == NULL)` 처리를 뺐다). 빈 리스트(`head = NULL`)에서 `insertFront(&head, 10)`을 실행한 결과로 옳은 것은?

```c
void insertFront(Node** head, int data) {
	Node* newNode = createNode(data);
	newNode->next = *head;
	(*head)->prev = newNode;
	*head = newNode;
}
```""",
   ["정상적으로 10이 첫 노드가 된다.",
    "newNode의 prev가 자기 자신을 가리킨다.",
    "`*head`가 NULL이므로 `(*head)->prev`에서 NULL 포인터에 접근하여 실행 오류가 난다.",
    "head는 NULL로 남고 오류는 없다.",
    "컴파일 오류가 발생한다."],
   3, "빈 리스트에서 `*head`는 NULL이다. NULL이 가리키는 노드는 없으므로 `(*head)->prev`는 NULL 포인터 접근이다. 그래서 수업 코드는 비어 있을 때 `*head = newNode`만 하고 끝낸다.", refs=["이중.insertFront"])

mc("05", """`MAX = 3`, `top = -1`로 시작하는 수업의 배열 스택에서 다음을 실행하였다. 출력 결과로 옳은 것은? (메시지는 줄을 바꿔 출력된다.)

```c
push(1); push(2); push(3); push(4);
printf("%d ", pop());
push(5);
printf("%d ", peek());
printf("%d ", pop());
printf("%d ", pop());
printf("%d", top);
```""",
   ["`스택이 가득 찼습니다.` 다음 `3 5 5 2 0`",
    "`스택이 가득 찼습니다.` 다음 `4 5 5 3 1`",
    "`3 5 5 2 0` (메시지 없음)",
    "`스택이 가득 찼습니다.` 다음 `3 5 2 1 -1`",
    "`스택이 가득 찼습니다.` 다음 `3 5 5 2 1`"],
   1, "push(4)는 `top == MAX - 1`이라 무시된다. pop → 3, push(5), peek → 5(top 그대로), pop → 5, pop → 2. 남은 것은 1뿐이므로 top = 0.", refs=["push", "pop", "peek"])

mc("05", "1, 2, 3, 4, 5를 이 순서대로 스택에 push하며, 중간에 언제든 pop할 수 있다. pop한 순서로 **나올 수 있는** 것은?",
   ["`3 2 5 4 1`",
    "`3 1 2 4 5`",
    "`5 3 4 2 1`",
    "`4 5 3 1 2`",
    "`2 5 3 4 1`"],
   1, "1 2 3 push → 3, 2 pop → 4 5 push → 5, 4 pop → 1 pop. ② 3 다음 스택 맨 위는 2라서 1이 먼저 나올 수 없다. ③ 5 다음 맨 위는 4. ④ 3 다음 맨 위는 2. ⑤ 5 다음 맨 위는 4.")

mc("06", """수업의 순차 큐(`MAX = 4`, `front = 0`, `rear = -1`로 시작)에서 다음을 실행하였다. 이에 대한 설명으로 옳은 것은?

```c
enQueue(10); enQueue(20); enQueue(30); enQueue(40);
deQueue(); deQueue();
enQueue(50);
print();
```""",
   ["50은 인덱스 0에 저장되고 `30 40 50`이 출력된다.",
    "앞에 빈 칸이 2개 있지만 `rear == MAX - 1`이라서 '큐가 가득 찼습니다.'가 출력되고, `30 40`이 출력된다.",
    "`front == rear`이므로 큐가 비어 있다고 판단한다.",
    "마지막 front는 1, rear는 3이다.",
    "deQueue 두 번 뒤 front는 0, rear는 1이다."],
   2, "순차 큐는 삭제해도 앞 칸을 다시 쓰지 않는다. 두 번 삭제 뒤 `front = 2`, `rear = 3`이고, `rear == MAX - 1`이므로 빈 칸이 있어도 가득 찼다고 판단한다. 이 문제를 해결한 것이 원형 큐이다.", refs=["순차큐.enQueue", "순차큐.deQueue", "순차큐.print"])

mc("06", "`MAX = 6`인 수업의 원형 큐에서 `front = 4`, `rear = 1`이다. 이에 대한 설명으로 옳은 것은?",
   ["원소는 3개이고 인덱스 5, 0, 1에 저장되어 있다.",
    "원소는 3개이고 인덱스 4, 5, 0에 저장되어 있다.",
    "`front > rear`이므로 큐가 비어 있다.",
    "원소는 4개이다.",
    "다음 enqueue는 인덱스 1에 저장된다."],
   1, "front는 첫 원소의 바로 앞 칸이다. 원소 수는 `(rear - front + MAX) % MAX = (1 - 4 + 6) % 6 = 3`, 위치는 front 다음 칸부터 5, 0, 1. 다음 enqueue는 `(rear + 1) % MAX = 2`에 저장된다.", refs=QUEUE)

mc("07", """다음 이진 트리를 수업의 `levelorder` 함수(큐 사용, 왼쪽 자식을 먼저 넣음)로 순회한다. 5를 출력하고 5의 자식을 큐에 넣은 직후 큐에 들어 있는 노드를 앞에서부터 쓴 것은?

```
        1
      /   \\
     2     3
    / \\     \\
   4   5     6
      / \\   /
     7   8 9
```""",
   ["`6 7 8`",
    "`7 8`",
    "`6 7 8 9`",
    "`3 6 7 8`",
    "`6`"],
   1, "출력 순서는 1 2 3 4 5 …이다. 5를 꺼낼 때 큐에는 6이 남아 있고(3이 넣음), 5의 자식 7, 8이 뒤에 들어간다. 9는 6을 꺼낼 때 들어간다.", refs=["levelorder"])

mc("07", "어떤 이진 탐색 트리를 전위 순회한 결과가 `50 30 20 40 35 70 60 80`이다. 이 트리를 후위 순회한 결과로 옳은 것은?",
   ["`20 35 40 30 60 80 70 50`",
    "`20 40 35 30 60 80 70 50`",
    "`20 30 35 40 50 60 70 80`",
    "`35 20 40 30 60 80 70 50`",
    "`20 35 30 40 60 70 80 50`"],
   1, "이진 탐색 트리의 중위 순회는 오름차순(`20 30 35 40 50 60 70 80`)이다. 전위의 첫 값 50이 루트이고, 50보다 작은 `30 20 40 35`가 왼쪽, 큰 `70 60 80`이 오른쪽 서브트리이다. 같은 방법으로 30의 왼쪽은 20, 오른쪽은 40이고 35는 40의 왼쪽 자식이다. 후위 순회는 20 35 40 30 60 80 70 50.", killer=True)

mc("07", "빈 이진 탐색 트리에 `50, 30, 70, 20, 40, 60, 80, 35, 45`를 차례로 삽입하였다. 이 트리에서 42를 탐색할 때 비교하는 노드와 결과로 옳은 것은?",
   ["50, 30, 40, 45를 비교하고 탐색에 실패한다.",
    "50, 30, 40, 35를 비교하고 탐색에 실패한다.",
    "50, 30, 40을 비교하고 탐색에 실패한다.",
    "50, 70, 60을 비교하고 탐색에 실패한다.",
    "9개 노드를 모두 비교하고 탐색에 실패한다."],
   1, "42 < 50 왼쪽, 42 > 30 오른쪽, 42 > 40 오른쪽(45), 42 < 45 왼쪽인데 NULL이므로 실패. 비교한 노드는 50, 30, 40, 45의 4개이다.", refs=["searchNode"])

mc("07", "빈 AVL 트리에 `30, 20, 40, 50, 60`을 차례로 삽입하였다. 처음으로 불균형이 생긴 노드, 유형, 회전 후 전위 순회로 옳은 것은?",
   ["30, RR, `40 30 20 50 60`",
    "40, RR, `30 20 50 40 60`",
    "40, RL, `30 20 50 40 60`",
    "30, RL, `40 30 20 50 60`",
    "50, RR, `30 20 40 50 60`"],
   2, "60을 넣으면 40의 BF = 0 - 2 = -2, 30의 BF = 1 - 3 = -2이다. 아래에서부터 올라가며 처음 만나는 노드 40이 기준이다. 60이 40의 오른쪽 자식(50)의 오른쪽에 들어갔으므로 RR, 40 기준 왼쪽 회전. 결과는 30(20, 50(40, 60)).", killer=True)

mc("07", """다음 트리에 대한 설명으로 옳은 것은? (수업 기준: 리프 노드 높이 = 1)

```
        A
      /   \\
     B     C
    / \\   /
   D   E F
```""",
   ["포화 이진 트리이다.",
    "완전 이진 트리이다.",
    "E와 F는 형제 노드이다.",
    "리프 노드는 D, E, C이다.",
    "A의 높이는 4이다."],
   2, "마지막 레벨이 왼쪽부터 D, E, F로 채워져 있으므로 완전 이진 트리이다. C의 오른쪽 자식이 없으므로 포화 이진 트리는 아니다. 형제는 부모가 같은 노드라서 E(부모 B)와 F(부모 C)는 형제가 아니다. 리프는 D, E, F이고, A의 높이는 3이다.")

mc("08", """다음은 방향 그래프의 인접 행렬이다(`graph[i][j] = 1`이면 i에서 j로 가는 간선이 있다). 옳은 것은?

```
     0  1  2  3
0  [ 0  1  1  0 ]
1  [ 0  0  0  1 ]
2  [ 0  1  0  0 ]
3  [ 1  0  0  0 ]
```""",
   ["`graph[1][3] = 1`이므로 3에서 1로 가는 간선이 있다.",
    "행렬이 대각선을 기준으로 대칭이므로 무방향 그래프이다.",
    "정점 2에서 나가는 간선은 2 → 1 하나뿐이다.",
    "정점 0으로 들어오는 간선은 없다.",
    "간선은 모두 6개이다."],
   3, "행이 출발, 열이 도착이다. 2행에는 1열만 1이므로 2 → 1 하나. ① 1 → 3이다. ② `graph[0][1] = 1`이지만 `graph[1][0] = 0`이라 대칭이 아니다. ④ `graph[3][0] = 1`이므로 3 → 0이 있다. ⑤ 1의 개수는 5개이다.")

mc("08", """다음 인접 리스트로 수업의 BFS를 정점 0에서 시작한다(큐에 넣을 때 방문 표시). 정점 2를 꺼내 처리한 직후 큐에 들어 있는 정점을 앞에서부터 쓴 것은?

```
0: 1 → 2 → 3
1: 0 → 4
2: 0 → 4 → 5
3: 0 → 5
4: 1 → 2 → 6
5: 2 → 3 → 6
6: 4 → 5
```""",
   ["`3 4 5`",
    "`3 4 4 5`",
    "`4 5`",
    "`3 4 5 6`",
    "`1 3 4 5`"],
   1, "0을 꺼내 1, 2, 3을 넣는다. 1을 꺼내 4를 넣는다. 2를 꺼낼 때 4는 이미 방문 표시가 되어 있어 넣지 않고 5만 넣는다. 그래서 큐는 3 4 5이다. 꺼낼 때 방문 표시를 하면 4가 두 번 들어가 `3 4 4 5`가 된다.", killer=True, refs=["BFS"])

mc("09", "배열 `[2, 1, 3, 4, 5]`를 수업의 개선된 버블 정렬(swapped 사용, 오름차순)로 정렬한다. 수행하는 회전 수와 전체 비교 횟수로 옳은 것은?",
   ["1회전, 4번",
    "2회전, 7번",
    "2회전, 4번",
    "4회전, 10번",
    "1회전, 7번"],
   2, "1회전에서 2와 1을 교환하므로(비교 4번) swapped = 1이다. 배열은 이미 정렬되었지만, 교환이 없는 회전을 한 번 더 해야(비교 3번) 멈춘다. 2회전, 4 + 3 = 7번.", killer=True, refs=["bubbleSort"])

mc("09", "배열 `[1, 3, 2, 4, 5]`를 수업의 선택 정렬 코드로 정렬한다. 교환하는 세 줄(`temp`를 쓰는 코드)이 실행되는 횟수와 전체 비교 횟수로 옳은 것은?",
   ["1번, 10번",
    "4번, 10번",
    "1번, 4번",
    "4번, 4번",
    "2번, 10번"],
   2, "수업 코드는 `minIdx == i`인지 확인하지 않고 회전마다 교환 세 줄을 실행한다(자기 자신과 교환해도 실행된다). 그래서 n - 1 = 4번. 비교 횟수는 데이터와 관계없이 4 + 3 + 2 + 1 = 10번이다.", killer=True, refs=["selectionSort"])

# ---------------- 서답형 ----------------

wr("03", """`MAX = 5`이고 `insertArray`, `deleteArray`는 아래 수업 코드와 같다. main을 실행한 뒤 물음에 답하시오.

```c
int list[MAX] = {0};
int count = 0;
insertArray(list, &count, 10, 0);
insertArray(list, &count, 20, 1);
insertArray(list, &count, 30, 2);
insertArray(list, &count, 40, 3);
deleteArray(list, &count, 0);
insertArray(list, &count, 50, 5);
insertArray(list, &count, 60, 1);
deleteArray(list, &count, 3);
```""",
   [P("오류 메시지를 출력하는 호출의 value", "num", ["50"]),
    P("배열 메모리 list[0] ~ list[4]", "seq", ["20 60 30 40 0"]),
    P("count", "num", ["3"])],
   "삽입 4번 뒤 `10 20 30 40 0`(`count = 4`). 0번 삭제는 앞으로 당기고 count만 줄이므로 `20 30 40 40 0`(`count = 3`). 50은 `index = 5 > count`라서 거부된다. 60을 1번에 넣으면 뒤에서부터 옮겨 `20 60 30 40 0`(`count = 4`). 3번 삭제는 마지막 원소라 옮길 것이 없고 count만 3이 된다. 메모리의 40은 그대로 남는다.", killer=True, refs=["insertArray", "deleteArray"])

wr("04", """다음은 단순 연결 리스트의 특정 데이터 뒤 삽입 함수이다. 빈칸 (가) ~ (마)를 채우고, main의 출력 결과를 쓰시오.

```c
void insertAfterValue(struct Node *head, int target, int newData) {
	Node* curr = head;
	while ( (가) ) {
		if ( (나) ) {
			struct Node *newNode = malloc(sizeof(struct Node));
			newNode->data = newData;
			 (다) ;
			 (라) ;
			return;
		}
		 (마) ;
	}
	printf("%d 값을 가진 노드를 찾지 못했습니다.\\n", target);
}

int main() {
	Node* head = NULL;
	insertFront(&head, 5);
	insertAfterValue(head, 5, 15);
	insertFront(&head, 1);
	insertAfterValue(head, 15, 20);
	insertAfterValue(head, 1, 3);
	printList(head);
}
```""",
   [P("(가)", "code", ["curr != NULL"]),
    P("(나)", "code", ["curr->data == target"]),
    P("(다)", "code", ["newNode->next = curr->next"]),
    P("(라)", "code", ["curr->next = newNode"]),
    P("(마)", "code", ["curr = curr->next"]),
    P("출력", "seq", ["1 3 5 15 20"])],
   "(다), (라)는 순서가 중요하다. (라)를 먼저 하면 curr 뒤 노드의 주소를 잃는다. 실행: 5 → 5 15 → 1 5 15 → 1 5 15 20 → 1 3 5 15 20.", refs=["단순.insertFront", "단순.printList"])

wr("04", """다음은 head를 사용하는 원형 연결 리스트의 맨 앞 삽입 함수이다. 빈칸 (가) ~ (라)를 채우고, main을 실행한 뒤 물음에 답하시오.

```c
void insertFront(Node** head, int data) {
	Node* newNode = (Node*)malloc(sizeof(Node));
	newNode->data = data;
	if (*head == NULL) {
		newNode->next = newNode;
		*head = newNode;
		return;
	}
	Node *curr = *head;
	while ( (가) ) {
		curr = curr->next;
	}
	 (나) ;
	 (다) ;
	 (라) ;
}

int main() {
	Node* head = NULL;
	insertFront(&head, 10);
	insertFront(&head, 20);
	insertFront(&head, 30);
	printList(head);
	printf("%d", head->next->next->next->data);
}
```""",
   [P("(가)", "code", ["curr->next != *head"]),
    P("(나)", "code", ["newNode->next = *head"]),
    P("(다)", "code", ["curr->next = newNode"]),
    P("(라)", "code", ["*head = newNode"]),
    P("printList 출력", "seq", ["30 20 10"]),
    P("마지막 printf 출력", "num", ["30"]),
    P("세 번째 insertFront에서 while 본문이 실행되는 횟수", "num", ["1"])],
   "head만 있으면 마지막 노드의 next도 새 노드로 바꿔야 하므로 마지막 노드를 찾는 반복이 필요하다(tail을 쓰면 이 반복이 없다). (라)는 마지막에 해야 한다. 먼저 하면 (나), (다)에서 `*head`가 새 노드가 되어 연결이 틀어진다. 세 번째 호출 때 리스트는 `20 10`이라 curr가 20에서 10으로 한 번 이동한다. 원형이므로 head에서 next를 세 번 가면 다시 30이다.", killer=True, refs=["원형.printList"])

wr("04", """다음은 머리·꼬리 더미 노드를 사용하는 이중 연결 리스트의 삽입과 삭제 함수이다. 빈칸 (가) ~ (바)를 채우시오.

```c
void insertAfter(Node* curr, int data) {
	Node* newNode = createNode(data);
	newNode->prev = (가) ;
	newNode->next = (나) ;
	 (다) = newNode;
	 (라) = newNode;
}

void deleteNode(Node* curr) {
	 (마) = curr->next;
	 (바) = curr->prev;
	free(curr);
}
```""",
   [P("(가)", "code", ["curr"]),
    P("(나)", "code", ["curr->next"]),
    P("(다)", "code", ["curr->next->prev"]),
    P("(라)", "code", ["curr->next"]),
    P("(마)", "code", ["curr->prev->next"]),
    P("(바)", "code", ["curr->next->prev"])],
   "더미 노드가 있으므로 curr의 앞뒤에 항상 노드가 있어 NULL 검사가 없다. (다)(`curr->next->prev`)는 (라)(`curr->next`)보다 먼저 바꿔야 한다. (라)를 먼저 하면 `curr->next`가 newNode가 되어 `newNode->prev = newNode`가 된다. (마), (바)는 서로 순서를 바꿔도 된다.", killer=True)

wr("06", """수업의 원형 큐(`MAX = 4`, `front = rear = 0`으로 시작)에서 다음을 차례로 실행하였다.

```c
dequeue();
enqueue(1); enqueue(2); enqueue(3); enqueue(4);
dequeue(); dequeue();
enqueue(5); enqueue(6); enqueue(7);
print();
```""",
   [P("'가득 찼습니다'가 출력되는 enqueue의 값", "seq", ["4 7"]),
    P("두 번째, 세 번째 dequeue가 반환한 값", "seq", ["1 2"]),
    P("마지막 front", "num", ["2"]),
    P("마지막 rear", "num", ["1"]),
    P("print 출력", "seq", ["3 5 6"])],
   "첫 dequeue는 비어 있어 메시지 후 -1을 반환한다. 한 칸을 비워 두므로 3개(1, 2, 3)가 들어가면 포화, 4는 거부된다(`rear = 3`). 두 번 꺼내면 1, 2(`front = 2`). 5는 인덱스 0, 6은 인덱스 1에 저장되고(`rear = 1`), 7은 `(1 + 1) % 4 == front`라서 거부된다.", killer=True, refs=QUEUE + ["원형큐.print"])

wr("07", """다음은 이진 탐색 트리의 삽입 함수와 main이다. 빈칸 (가) ~ (마)를 채우고, main 실행 뒤 중위 순회 결과를 쓰시오.

```c
Node* insertNode(Node* root, int data) {
	if ( (가) ) {
		return (나) ;
	}
	if (data < root->data) {
		 (다) ;
	}
	else if (data > root->data) {
		root->right = insertNode(root->right, data);
	}
	return (라) ;
}

int main() {
	Node* root = NULL;
	int v[5] = {50, 30, 70, 30, 60};
	for (int i = 0; i < 5; i++) {
		 (마) insertNode(root, v[i]);
	}
	inorder(root);
}
```""",
   [P("(가)", "code", ["root == NULL", "!root"]),
    P("(나)", "code", ["createNode(data)"]),
    P("(다)", "code", ["root->left = insertNode(root->left, data)"]),
    P("(라)", "code", ["root"]),
    P("(마)", "code", ["root ="]),
    P("중위 순회", "seq", ["30 50 60 70"])],
   "insertNode는 그 서브트리의 루트 주소를 반환하고, 부르는 쪽이 그 값을 다시 저장한다. main에서 `root =`를 빠뜨리면 root가 계속 NULL이다. 같은 값(30)은 어느 조건에도 맞지 않아 삽입되지 않는다.", killer=True)

wr("07", """빈 이진 탐색 트리에 `60, 30, 80, 20, 45, 70, 90, 40, 50, 42`를 차례로 삽입한 뒤, 수업의 deleteNode(자식이 2개이면 오른쪽 서브트리의 최솟값으로 대체)로 30을 삭제하였다.""",
   [P("30을 대체한 값", "num", ["40"]),
    P("삭제 후 전위 순회", "seq", ["60 40 20 45 42 50 80 70 90"]),
    P("삭제 후 레벨 순회", "seq", ["60 40 80 20 45 70 90 42 50"])],
   "30의 오른쪽 서브트리(45)에서 가장 왼쪽 노드는 40이다. 30의 자리에 40을 쓰고, 오른쪽 서브트리에서 40을 지운다. 40은 오른쪽 자식 42가 있으므로(자식 1개) 42가 45의 왼쪽 자식이 된다.", killer=True, refs=["BST.deleteNode", "BST.findMin"])

wr("08", """정점 0 ~ 5로 이루어진 무방향 그래프에 다음 순서로 간선을 추가하였다. 수업 코드의 `addEdge`는 새 노드를 리스트의 **맨 뒤**에 붙이며, 간선 하나마다 `addEdge(u, v)`, `addEdge(v, u)`를 차례로 호출한다.

```
(0,2), (0,1), (1,3), (2,3), (2,4), (3,5), (4,5)
```""",
   [P("정점 2에서 시작한 DFS 방문 순서", "seq", ["2 0 1 3 5 4"]),
    P("정점 2에서 시작한 BFS 방문 순서", "seq", ["2 0 3 4 1 5"])],
   "인접 리스트: 0: 2 → 1, 1: 0 → 3, 2: 0 → 3 → 4, 3: 1 → 2 → 5, 4: 2 → 5, 5: 3 → 4. 0의 리스트는 (0,2)를 먼저 추가했으므로 2가 앞이다. DFS: 2 → 0 → 1 → 3 → 5 → 4. BFS: 2를 꺼내 0, 3, 4를 넣고, 0을 꺼내 1, 3을 꺼내 5를 넣는다.", killer=True, refs=["addEdge", "DFS", "BFS"])

wr("09", """배열 `{4, 9, 2, 7, 5, 1, 8, 6}`을 수업의 퀵 정렬(마지막 원소 피벗, 로무토 파티션)로 `quickSort(arr, 0, 7)` 정렬한다.""",
   [P("첫 partition 직후 배열", "seq", ["4 2 5 1 6 7 8 9"]),
    P("첫 partition의 반환값", "num", ["4"]),
    P("첫 partition에서 swap 함수 호출 횟수", "num", ["5"]),
    P("정렬이 끝날 때까지 partition 호출 횟수", "num", ["5"])],
   "피벗 6. 4 < 6: i = 0, 자기 자신과 교환. 9 건너뜀. 2: i = 1, 9와 교환. 7 건너뜀. 5: i = 2, 9와 교환. 1: i = 3, 7과 교환. 8 건너뜀. 마지막에 `arr[4]`(9)와 피벗 교환 → `4 2 5 1 6 7 8 9`, 4 반환. swap은 작은 원소 4번(자기 자신과의 교환 포함) + 피벗 1번 = 5번. partition은 [0, 7], [0, 3], [1, 3], [5, 7], [5, 6]에서 5번 호출된다.", killer=True, refs=["swap", "partition", "quickSort"])

wr("09", """다음은 삽입 정렬 코드이다. 빈칸 (가) ~ (라)를 채우고, 배열 `{7, 4, 5, 1, 3}`(`n = 5`)을 정렬할 때 물음에 답하시오.

```c
void insertionSort(int arr[], int n) {
	for (int i = 1; i < n; i++) {
		 (가) ;
		int j = i - 1;
		while ( (나) ) {
			 (다) ;
			j--;
		}
		 (라) ;
	}
}
```""",
   [P("(가)", "code", ["int key = arr[i]"]),
    P("(나)", "code", ["j >= 0 && arr[j] > key"], reject=["arr[j] > key && j >= 0", "key < arr[j] && j >= 0", "arr[j] > key && 0 <= j", "arr[j] > key && j > -1"]),
    P("(다)", "code", ["arr[j + 1] = arr[j]"]),
    P("(라)", "code", ["arr[j + 1] = key"]),
    P("i = 3 회전 후 배열", "seq", ["1 4 5 7 3"]),
    P("(다)가 실행되는 전체 횟수", "num", ["8"])],
   "(나)에서 `j >= 0`을 먼저 써야 j가 -1일 때 `arr[-1]`을 읽지 않는다. 회전별: `4 7 5 1 3`(1번 이동) → `4 5 7 1 3`(1번) → `1 4 5 7 3`(3번) → `1 3 4 5 7`(3번). 이동은 모두 8번이다.", killer=True)
