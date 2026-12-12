# 모의고사 문항 원문. 추적형 정답은 check.c로 확인한다(실행 결과가 check_expected.txt와 같아야 한다).
# mc(회차, 단원, 배점, 발문, 선지, 정답 번호)  wr(회차, 단원, 배점, 발문, [(소문항, 답)])
# 묶음 문항은 첫 문항에 lead(공통 제시문)와 span(문항 수)을 준다.
R1, R2 = [], []

def mc(R, ch, pts, stem, options, answer, lead=None, span=0):
    R.append(dict(kind="mc", ch=ch, pts=pts, stem=stem.strip(), options=options, answer=answer, lead=lead and lead.strip(), span=span))

def wr(R, ch, pts, stem, subs):
    R.append(dict(kind="wr", ch=ch, pts=pts, stem=stem.strip(), subs=subs))

A = ["ㄱ", "ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ"]
B = ["ㄱ", "ㄷ", "ㄱ, ㄴ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ"]
D = ["ㄱ", "ㄱ, ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ"]
E = ["ㄴ", "ㄷ", "ㄱ, ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ"]

# =====================================================================
# 1회
# =====================================================================

mc(R1, "03", 3.0, r"""
순차 자료구조에 대한 설명으로 옳은 것을 <보기>에서 있는 대로 고른 것은?

ㄱ. 논리적 순서와 물리적 저장 순서가 같다.
ㄴ. 원소가 n개일 때 맨 앞에 원소를 삽입하면 원소를 n번 이동해야 한다.
ㄷ. 원소를 삭제하면 배열의 크기가 1 줄어든다.
""", B, 3)

mc(R1, "04", 4.3, r"""
다음은 이중 연결 리스트에서 curr가 가리키는 노드 뒤에 새 노드를 삽입하는 프로그램과 실행 결과이다. ㉠에 들어갈 코드로 옳은 것은?

```c
void insertAfter(Node* curr, int data) {
	Node* newNode = createNode(data);
	newNode->prev = curr;
	newNode->next = curr->next;
	(가)
	curr->next = newNode;
}
int main() {
	Node* head = createNode(10);
	insertAfter(head, 30);
	insertAfter(head, 20);
	insertAfter(head->next->next, 40);
	printList(head);
	printReverse(head);
	return 0;
}
```

```out
10 20 30 40
40 30 20 10
```
""", ["`curr->next->prev = newNode;`",
      "`if (curr->next != NULL) curr->prev = newNode;`",
      "`if (newNode->next != NULL) newNode->prev = curr->next;`",
      "`if (curr->next != NULL) newNode->next = curr->next->prev;`",
      "`if (curr->next != NULL) curr->next->prev = newNode;`"], 5)

mc(R1, "04", 4.1, r"""
다음은 tail 포인터를 사용하는 원형 연결 리스트 프로그램이다. 실행 결과로 옳은 것은?

```c
void deleteFirst(Node** tail) {
	Node* first = (*tail)->next;
	if (first == *tail)
		*tail = NULL;
	else
		(*tail)->next = first->next;
	free(first);
}
int main() {
	Node* tail = NULL;
	for (int i = 1; i <= 5; i++)
		insertLast(&tail, i * 10);
	deleteFirst(&tail);
	tail = tail->next->next;
	insertLast(&tail, 60);
	printList(tail);
	return 0;
}
```
""", ["`20 30 40 50 60`", "`40 50 20 30 60`", "`40 50 60 20 30`", "`20 30 60 40 50`", "`60 40 50 20 30`"], 2)

mc(R1, "05", 3.8, r"""
1, 2, 3, 4를 차례로 스택에 push하는 사이사이에 pop을 할 수 있다. pop한 순서대로 값을 출력할 때, 출력 결과가 될 수 없는 것은?
""", ["`1 3 2 4`", "`3 2 4 1`", "`2 4 1 3`", "`4 3 2 1`", "`2 3 4 1`"], 3)

mc(R1, "05", 4.2, r"""
다음 프로그램의 실행 결과로 옳은 것은?

```c
int evaluate(char exp[]) {
	for (int i = 0; exp[i] != '\0'; i++) {
		char c = exp[i];
		if (c >= '0' && c <= '9')
			push(c - '0');
		else {
			int b = pop();
			int a = pop();
			if (c == '+') push(a + b);
			else if (c == '-') push(a - b);
			else if (c == '*') push(a * b);
		}
	}
	return pop();
}
int main() {
	printf("%d", evaluate("82-3*45-+"));
	return 0;
}
```
""", ["`-17`", "`-1`", "`13`", "`19`", "`17`"], 5)

mc(R1, "06", 3.9, r"""
다음은 MAX가 5인 원형 큐의 상태이다. 이에 대한 설명으로 옳은 것을 <보기>에서 있는 대로 고른 것은?

```pre
queue front=2 rear=1 : 50 60 20 30 40
```

ㄱ. 큐에 저장된 원소는 4개이다.
ㄴ. `dequeue()`를 실행하면 20을 반환한다.
ㄷ. `enqueue(70)`을 실행하면 queue[2]에 70이 저장된다.
""", B, 1)

mc(R1, "07", 4.0, r"""
어떤 이진 트리를 전위 순회한 결과와 중위 순회한 결과가 다음과 같다. 이 트리를 후위 순회한 결과로 옳은 것은?

- 전위 순회: A B D E G C F H
- 중위 순회: D B G E A C H F
""", ["D G E B H F C A", "D B G E H F C A", "D E G B H F C A", "G D E B F H C A", "D G E B F H C A"], 1)

mc(R1, "07", 4.6, r"""
다음 AVL 트리에 25를 삽입할 때에 대한 설명으로 옳은 것을 <보기>에서 있는 대로 고른 것은?

```pre
tree 50(20(10,30),70)
```

ㄱ. 25를 삽입하면 노드 50의 균형 인수가 2가 된다.
ㄴ. LL 회전으로 균형을 맞춘다.
ㄷ. 균형을 맞춘 뒤 루트 노드는 30이다.
""", E, 4)

mc(R1, "08", 4.1, r"""
다음은 방향 그래프의 인접 행렬이다. 이에 대한 설명으로 옳은 것을 <보기>에서 있는 대로 고른 것은?

```pre
    0 1 2 3 4
0 [ 0 1 1 0 0 ]
1 [ 0 0 0 1 0 ]
2 [ 0 1 0 0 1 ]
3 [ 0 0 0 0 1 ]
4 [ 1 0 0 0 0 ]
```

ㄱ. 정점 4의 진출 차수는 2이다.
ㄴ. 인접 리스트로 나타내면 리스트 노드가 7개 필요하다.
ㄷ. 정점 0에서 시작하여 번호가 작은 정점부터 방문하는 깊이 우선 탐색의 방문 순서는 0, 1, 3, 4, 2이다.
""", B, 4)

mc(R1, "09", 3.8, r"""
정렬에 대한 설명으로 옳은 것을 <보기>에서 있는 대로 고른 것은?

ㄱ. 버블 정렬은 안정 정렬이다.
ㄴ. 삽입 정렬로 이미 정렬된 데이터를 정렬하면 시간 복잡도는 O(n)이다.
ㄷ. 마지막 원소를 피벗으로 하는 퀵 정렬은 이미 정렬된 데이터를 정렬할 때 가장 빠르다.
""", D, 2)

mc(R1, "09", 4.4, r"""
배열 {5, 2, 4, 6, 1, 3}을 선택 정렬, 버블 정렬, 삽입 정렬로 각각 오름차순 정렬하였다. (가) ~ (다)는 각 정렬의 3회전이 끝난 직후의 배열이다. (가) ~ (다)에 해당하는 정렬을 바르게 짝 지은 것은?

- (가): 2 4 5 6 1 3
- (나): 2 1 3 4 5 6
- (다): 1 2 3 6 5 4
""", ["(가) 선택, (나) 버블, (다) 삽입", "(가) 버블, (나) 삽입, (다) 선택", "(가) 삽입, (나) 버블, (다) 선택",
      "(가) 삽입, (나) 선택, (다) 버블", "(가) 선택, (나) 삽입, (다) 버블"], 3)

mc(R1, "09", 4.2, r"""
㉠에 들어갈 코드로 옳은 것은?
""", ["`&arr[i + 1], &arr[high]`", "`&arr[i], &arr[high]`", "`&arr[i + 1], &arr[low]`", "`&arr[i], &arr[j]`", "`&arr[low], &arr[high]`"], 1,
lead=r"""
다음은 퀵 정렬 프로그램이다.

```c
int partition(int arr[], int low, int high) {
	int pivot = arr[high];
	int i = low - 1;
	for (int j = low; j < high; j++) {
		if (arr[j] < pivot) {
			i++;
			swap(&arr[i], &arr[j]);
		}
	}
	swap((가));
	return i + 1;
}
void quickSort(int arr[], int low, int high) {
	if (low < high) {
		int p = partition(arr, low, high);
		printArray(arr, 6);
		quickSort(arr, low, p - 1);
		quickSort(arr, p + 1, high);
	}
}
int main() {
	int arr[6] = {4, 7, 1, 6, 3, 5};
	quickSort(arr, 0, 5);
	return 0;
}
```
""", span=2)

mc(R1, "09", 4.5, r"""
실행 결과의 둘째 줄로 옳은 것은?
""", ["`4 1 3 5 6 7`", "`1 4 3 5 7 6`", "`3 1 4 5 7 6`", "`1 3 4 5 7 6`", "`1 3 4 5 6 7`"], 4)

mc(R1, "09", 4.0, r"""
다음은 병합 정렬 함수이다. 배열 {38, 27, 43, 3, 9, 82, 10}에 대하여 `mergeSort(arr, 0, 6)`을 실행할 때, merge 함수가 다섯 번째로 실행을 마친 직후의 배열로 옳은 것은?

```c
void mergeSort(int arr[], int low, int high) {
	if (low < high) {
		int mid = low + (high - low) / 2;
		mergeSort(arr, low, mid);
		mergeSort(arr, mid + 1, high);
		merge(arr, low, mid, high);
	}
}
```
""", ["`3 27 38 43 9 82 10`", "`27 38 3 43 9 82 10`", "`3 9 27 38 43 82 10`", "`27 38 43 3 9 10 82`", "`3 27 38 43 9 10 82`"], 5)

mc(R1, "10", 3.1, r"""
검색에 대한 설명으로 옳은 것을 <보기>에서 있는 대로 고른 것은?

ㄱ. 이진 검색은 정렬된 데이터에서만 사용할 수 있다.
ㄴ. 크기가 10인 해시 테이블에 해시 함수 `key % 10`과 선형 조사법으로 25, 35, 15, 46을 차례로 저장하면 46은 인덱스 8에 저장된다.
ㄷ. 체이닝은 해시 테이블의 크기보다 많은 데이터를 저장할 수 없다.
""", D, 2)

wr(R1, "04", 7.6, r"""
다음은 단순 연결 리스트의 삭제 함수와 이를 사용하는 프로그램이다.

```c
void deleteNode(Node** head, int data) {
	Node* prev = NULL;
	Node* curr = *head;
	while (curr != NULL) {
		if (curr->data == data) {
			if (prev == NULL)
				(가);
			else
				(나);
			free(curr);
			return;
		}
		(다);
		curr = curr->next;
	}
}
int main() {
	Node* head = NULL;
	insertFront(&head, 30);
	insertFront(&head, 10);
	insertFront(&head, 30);
	insertFront(&head, 20);
	deleteNode(&head, 30);
	deleteNode(&head, 20);
	deleteNode(&head, 40);
	insertFront(&head, 40);
	deleteNode(&head, 30);
	printList(head);
	return 0;
}
```
""", [("빈칸 (가) ~ (다)에 들어갈 코드를 각각 쓰시오.", "(가) *head = curr->next,  (나) prev->next = curr->next,  (다) prev = curr"),
      ("main에서 (가)이 실행되는 deleteNode 호출을 모두 쓰시오.", "deleteNode(&head, 20)"),
      ("실행 결과를 쓰시오.", "40 10")])

wr(R1, "05", 8.0, r"""
다음은 MAX가 4인 배열 스택에 대하여 실행한 코드이다.

```c
push(5);
push(3);
printf("%d ", pop());
push(7);
push(9);
push(1);
push(4);
printf("%d ", peek());
int a = pop();
int b = pop();
push(a - b);
printf("%d ", pop());
printf("%d ", pop());
printf("%d ", pop());
printf("%d ", pop());
```
""", [("printf로 출력되는 수를 출력 순서대로 쓰시오.", "3 1 -8 7 5 -1"),
      ("'스택이 가득 찼습니다.'와 '스택이 비어 있습니다.'가 출력되는 횟수를 차례로 쓰시오.", "1, 1"),
      ("실행이 끝난 뒤 top의 값과 stack[1]에 저장된 값을 차례로 쓰시오.", "-1, 7")])

wr(R1, "06", 8.1, r"""
다음은 원형 큐 프로그램이다.

```c
#define MAX 5
int queue[MAX];
int front = 0;
int rear = 0;
int isEmpty() {
	return (가);
}
int isFull() {
	return (나);
}
void enqueue(int data) {
	if (isFull()) {
		printf("큐가 가득 찼습니다.\n");
		return;
	}
	(다);
	queue[rear] = data;
}
int dequeue() {
	if (isEmpty())
		return -1;
	front = (front + 1) % MAX;
	return queue[front];
}
int main() {
	for (int i = 1; i <= 6; i++)
		enqueue(i * 10);
	dequeue();
	dequeue();
	enqueue(70);
	enqueue(80);
	printf("%d\n", dequeue());
	enqueue(90);
	return 0;
}
```
""", [("빈칸 (가) ~ (다)에 들어갈 코드를 각각 쓰시오.", "(가) front == rear,  (나) (rear + 1) % MAX == front,  (다) rear = (rear + 1) % MAX"),
      ("'큐가 가득 찼습니다.'가 출력되는 횟수를 쓰시오.", "2"),
      ("실행이 끝난 뒤 front와 rear의 값을 차례로 쓰시오.", "3, 2"),
      ("실행이 끝난 뒤 큐에 남아 있는 값을 dequeue되는 순서대로 쓰시오.", "40 70 80 90")])

wr(R1, "07", 8.4, r"""
다음은 이진 탐색 트리의 삭제 함수와 이진 탐색 트리이다. 그림의 트리에 대하여 `root = deleteNode(root, 30);`과 `root = deleteNode(root, 50);`을 차례로 실행하였다.

```c
Node* deleteNode(Node* root, int data) {
	if (root == NULL)
		return NULL;
	if (data < root->data)
		root->left = deleteNode(root->left, data);
	else if (data > root->data)
		root->right = deleteNode(root->right, data);
	else {
		if (root->left == NULL && root->right == NULL) {
			free(root);
			return NULL;
		}
		else if (root->left == NULL) {
			Node* temp = root->right;
			free(root);
			return temp;
		}
		else if (root->right == NULL) {
			Node* temp = root->left;
			free(root);
			return temp;
		}
		else {
			Node* temp = (가);
			root->data = temp->data;
			root->right = (나);
		}
	}
	return root;
}
```

```pre
tree 50(30(20,40(35,45)),70(60(,65),80))
```
""", [("빈칸 (가), (나)에 들어갈 코드를 각각 쓰시오.", "(가) findMin(root->right),  (나) deleteNode(root->right, temp->data)"),
      ("`deleteNode(root, 50)`을 실행할 때 free로 메모리가 해제되는 노드에 원래 저장되어 있던 값을 쓰시오.", "60"),
      ("두 번의 삭제가 끝난 트리를 전위 순회한 결과를 쓰시오.", "60 35 20 40 45 70 65 80")])

wr(R1, "08", 7.9, r"""
다음은 무방향 그래프의 인접 리스트와 너비 우선 탐색 함수이다.

```pre
adj
0: 2 1
1: 0 3 4
2: 0 4
3: 1 5
4: 1 2 5
5: 3 4
```

```c
void BFS(int start) {
	int queue[MAX];
	int front = 0, rear = 0;
	visited[start] = 1;
	queue[rear++] = start;
	while ((가)) {
		int v = (나);
		printf("%d ", v);
		Node* temp = adj[v];
		while (temp != NULL) {
			int next = temp->vertex;
			if (visited[next] == 0) {
				(다);
				queue[rear++] = next;
			}
			temp = temp->next;
		}
	}
}
```
""", [("빈칸 (가) ~ (다)에 들어갈 코드를 각각 쓰시오.", "(가) front < rear,  (나) queue[front++],  (다) visited[next] = 1"),
      ("`BFS(0)`의 실행 결과를 쓰시오.", "0 2 1 4 3 5"),
      ("같은 그래프에서 정점 0부터 깊이 우선 탐색을 할 때 방문 순서를 쓰시오.", "0 2 4 1 3 5")])

# =====================================================================
# 2회
# =====================================================================

mc(R2, "03", 3.0, r"""
다음은 배열에서 index 위치의 원소를 삭제하는 함수이다. ㉠에 들어갈 코드로 옳은 것은?

```c
void deleteArray(int list[], int* count, int index) {
	if (index < 0 || index >= *count)
		return;
	for (int i = index; (가); i++)
		list[i] = list[i + 1];
	(*count)--;
}
```
""", ["`i < *count`", "`i <= *count`", "`i < *count - 1`", "`i > index`", "`i < MAX`"], 3)

mc(R2, "04", 4.1, r"""
그림과 같은 이중 연결 리스트에 대하여 다음 코드를 실행하였다. 이에 대한 설명으로 옳은 것을 <보기>에서 있는 대로 고른 것은?

```pre
list double head 10 20 30 40 50
```

```c
Node* p = head->next->next;
p->prev->next = p->next;
p->next->prev = p->prev;
```

ㄱ. `head->next->next->data`는 40이다.
ㄴ. `p->next->prev->data`는 30이다.
ㄷ. `p->prev->next->data`는 40이다.
""", A, 3)

mc(R2, "04", 4.5, r"""
그림과 같은 원형 연결 리스트에 대하여 `func(head)`를 실행하였다. 실행 결과로 옳은 것은?

```pre
list circular head 1 2 3 4 5 6
```

```c
void func(Node* head) {
	Node* curr = head;
	while (curr->next != curr) {
		Node* del = curr->next;
		printf("%d ", del->data);
		curr->next = del->next;
		free(del);
		curr = curr->next;
	}
	printf("%d", curr->data);
}
```
""", ["`2 4 6 1 3 5`", "`2 4 6 3 5 1`", "`1 3 5 2 6 4`", "`2 4 6 5 3 1`", "`2 4 6 3 1 5`"], 5)

mc(R2, "05", 3.8, r"""
top이 -1에서 시작하는 배열 스택에 대한 설명으로 옳은 것을 <보기>에서 있는 대로 고른 것은?

ㄱ. top이 -1이면 스택은 비어 있다.
ㄴ. `peek()`을 실행해도 top의 값은 바뀌지 않는다.
ㄷ. 빈 스택에 `push(1)`, `push(2)`, `pop()`, `push(3)`을 실행한 뒤 `peek()`은 3을 반환한다.
""", A, 5)

mc(R2, "05", 4.2, r"""
다음 프로그램의 실행 결과로 옳은 것은?

```c
int check(char s[]) {
	top = -1;
	for (int i = 0; s[i] != '\0'; i++) {
		if (s[i] == '(' || s[i] == '[')
			push(s[i]);
		else if (s[i] == ')') {
			if (top == -1 || pop() != '(')
				return 0;
		}
		else if (s[i] == ']') {
			if (top == -1 || pop() != '[')
				return 0;
		}
	}
	return top == -1;
}
int main() {
	printf("%d ", check("([()])"));
	printf("%d ", check("([)]"));
	printf("%d", check("(()"));
	return 0;
}
```
""", ["`1 0 0`", "`1 1 0`", "`1 0 1`", "`1 1 1`", "`0 0 0`"], 1)

mc(R2, "06", 3.9, r"""
큐에 대한 설명으로 옳은 것을 <보기>에서 있는 대로 고른 것은?

ㄱ. 순차 큐는 삭제로 생긴 앞쪽 빈 공간을 다시 사용하지 못한다.
ㄴ. MAX가 5인 원형 큐에는 원소를 최대 5개 저장할 수 있다.
ㄷ. MAX가 5인 원형 큐에서 front가 3, rear가 1이면 저장된 원소는 2개이다.
""", A, 1)

mc(R2, "07", 4.4, r"""
다음 이진 트리의 루트에 대하여 `func(root)`를 실행하였다. 출력 결과와 반환값을 바르게 짝 지은 것은?

```pre
tree 1(2(4,5(7,)),3(,6))
```

```c
int func(Node* root) {
	if (root == NULL)
		return 0;
	int r = func(root->right);
	printf("%d ", root->data);
	int l = func(root->left);
	if (l == 0 && r == 0)
		return 1;
	return l + r;
}
```
""", ["`6 3 1 5 7 2 4`, 7", "`4 2 7 5 1 3 6`, 3", "`6 3 1 7 5 2 4`, 3", "`6 3 1 5 7 2 4`, 3", "`6 3 5 7 2 4 1`, 4"], 4)

mc(R2, "07", 4.6, r"""
다음 AVL 트리에 25와 27을 차례로 삽입하였다. 이에 대한 설명으로 옳은 것을 <보기>에서 있는 대로 고른 것은?

```pre
tree 40(20(10,30),60(50,70))
```

ㄱ. 25를 삽입하면 회전이 일어나지 않는다.
ㄴ. 27을 삽입하면 노드 20을 기준으로 회전한다.
ㄷ. 27을 삽입하여 균형을 맞춘 뒤 노드 30의 부모 노드는 27이다.
""", E, 4)

mc(R2, "08", 4.0, r"""
다음은 무방향 그래프를 인접 리스트로 만드는 프로그램이다. 이 그래프에서 정점 0부터 깊이 우선 탐색을 할 때 방문 순서로 옳은 것은?

```c
void addUndirected(int u, int v) {
	addEdge(u, v);
	addEdge(v, u);
}
int main() {
	addUndirected(0, 3);
	addUndirected(0, 1);
	addUndirected(1, 2);
	addUndirected(3, 2);
	addUndirected(1, 4);
	DFS(0);
	return 0;
}
```
""", ["`0 1 2 3 4`", "`0 3 2 1 4`", "`0 1 4 2 3`", "`0 3 1 2 4`", "`0 1 2 4 3`"], 2)

mc(R2, "09", 3.8, r"""
정렬에 대한 설명으로 옳은 것을 <보기>에서 있는 대로 고른 것은?

ㄱ. 병합 정렬로 이미 정렬된 데이터를 정렬하면 시간 복잡도는 O(n)이다.
ㄴ. 선택 정렬은 값이 같은 원소의 상대적 순서가 항상 유지된다.
ㄷ. 퀵 정렬은 피벗을 기준으로 데이터를 나눈 뒤 각 부분을 재귀적으로 정렬한다.
""", B, 2)

mc(R2, "09", 4.1, r"""
다음은 삽입 정렬 프로그램과 실행 결과이다. ㉠에 들어갈 코드로 옳은 것은?

```c
void insertionSort(int arr[], int n) {
	for (int i = 1; i < n; i++) {
		int key = arr[i];
		int j = i - 1;
		while ((가)) {
			arr[j + 1] = arr[j];
			j--;
		}
		arr[j + 1] = key;
		printf("%d회전: ", i);
		printArray(arr, n);
	}
}
int main() {
	int arr[5] = {5, 1, 4, 2, 3};
	insertionSort(arr, 5);
	return 0;
}
```

```out
1회전: 1 5 4 2 3
2회전: 1 4 5 2 3
3회전: 1 2 4 5 3
4회전: 1 2 3 4 5
```
""", ["`j >= 0 && arr[j] > key`", "`j > 0 && arr[j] > key`", "`j >= 0 && arr[j] < key`", "`j >= 0 && arr[j] > arr[i]`", "`j >= 0 && arr[j + 1] > key`"], 1)

mc(R2, "09", 4.5, r"""
다음은 피벗을 고르는 방법을 바꾼 퀵 정렬의 partition 함수이다. 이에 대한 설명으로 옳은 것을 <보기>에서 있는 대로 고른 것은?

```c
int partition(int arr[], int low, int high) {
	int mid = (low + high) / 2;
	swap(&arr[mid], &arr[high]);
	int pivot = arr[high];
	int i = low - 1;
	for (int j = low; j < high; j++) {
		if (arr[j] < pivot) {
			i++;
			swap(&arr[i], &arr[j]);
		}
	}
	swap(&arr[i + 1], &arr[high]);
	return i + 1;
}
```

ㄱ. {1, 2, 3, 4, 5, 6, 7}을 정렬하면 partition은 3번 호출된다.
ㄴ. {5, 1, 4, 2, 3}에 대하여 `partition(arr, 0, 4)`를 실행한 직후 배열은 1 3 2 4 5이다.
ㄷ. 이 방법을 쓰면 최악의 시간 복잡도가 O(n log n)이 된다.
""", D, 2)

mc(R2, "09", 4.3, r"""
배열 {29, 10, 14, 37, 13}을 선택 정렬로 오름차순 정렬할 때, 3회전이 끝난 직후의 배열로 옳은 것은?
""", ["`10 13 14 29 37`", "`10 13 29 37 14`", "`10 13 14 37 29`", "`10 14 13 37 29`", "`10 13 37 14 29`"], 3)

mc(R2, "09", 3.7, r"""
다음은 병합 정렬 함수이다. 배열 {6, 3, 8, 1, 5, 2, 7, 4}에 대하여 `mergeSort(arr, 0, 7)`을 실행할 때, 원소 4개짜리 구간을 처음으로 병합한 직후의 배열로 옳은 것은?

```c
void mergeSort(int arr[], int low, int high) {
	if (low < high) {
		int mid = low + (high - low) / 2;
		mergeSort(arr, low, mid);
		mergeSort(arr, mid + 1, high);
		merge(arr, low, mid, high);
	}
}
```
""", ["`3 6 1 8 2 5 4 7`", "`1 3 6 8 2 4 5 7`", "`1 3 6 8 2 5 4 7`", "`3 6 1 8 5 2 7 4`", "`1 3 6 8 5 2 7 4`"], 5)

mc(R2, "10", 3.1, r"""
검색에 대한 설명으로 옳은 것을 <보기>에서 있는 대로 고른 것은?

ㄱ. 순차 검색은 정렬된 데이터에서만 사용할 수 있다.
ㄴ. 크기가 10인 해시 테이블에 첫 번째 해시 함수 `key % 10`, 두 번째 해시 함수 `7 - (key % 7)`인 이중 해싱으로 15, 25, 35를 차례로 저장하면 35는 인덱스 2에 저장된다.
ㄷ. 배열 {3, 7, 11, 15, 19, 23, 27}에서 이진 검색으로 19를 찾으면 15, 23, 19를 차례로 비교한다.
""", A, 4)

wr(R2, "04", 7.6, r"""
다음은 오름차순으로 정렬된 단순 연결 리스트에 정렬 순서가 유지되도록 노드를 삽입하는 함수이다.

```c
void insertSorted(Node** head, int data) {
	Node* newNode = malloc(sizeof(Node));
	newNode->data = data;
	if (*head == NULL || data < (*head)->data) {
		newNode->next = (가);
		(나);
		return;
	}
	Node* curr = *head;
	while (curr->next != NULL && (다))
		curr = curr->next;
	newNode->next = curr->next;
	curr->next = newNode;
}
```
""", [("빈칸 (가) ~ (다)에 들어갈 코드를 각각 쓰시오.", "(가) *head,  (나) *head = newNode,  (다) curr->next->data < data 또는 curr->next->data <= data"),
      ("리스트가 10 → 20 → 30 → 40 → 50일 때 `insertSorted(&head, 25)`를 실행하면, while 반복문이 끝난 직후 curr가 가리키는 노드의 데이터를 쓰시오.", "20"),
      ("빈 리스트에 `insertSorted(&head, 30)`, `insertSorted(&head, 10)`, `insertSorted(&head, 20)`을 차례로 실행할 때, (나)이 실행되는 호출을 모두 쓰시오.", "insertSorted(&head, 30), insertSorted(&head, 10)")])

wr(R2, "05", 8.0, r"""
다음은 MAX가 3인 배열 스택에 대하여 실행한 코드이다.

```c
for (int i = 1; i <= 9; i++) {
	if (i % 3 == 0)
		printf("%d ", pop());
	else
		push(i);
}
printf("%d\n", peek());
print();
```
""", [("print 함수를 제외하고 printf로 출력되는 수를 출력 순서대로 쓰시오.", "2 5 7 4"),
      ("'스택이 가득 찼습니다.'가 출력되는 횟수를 쓰시오.", "1"),
      ("print()의 출력 결과를 쓰시오.", "[1] 4 / [0] 1"),
      ("실행이 끝난 뒤 stack[2]에 저장된 값을 쓰시오.", "7")])

wr(R2, "06", 8.1, r"""
다음은 MAX가 5인 원형 큐에 size 함수와 print 함수를 추가한 프로그램이다.

```c
int size() {
	return (가);
}
void print() {
	int i = front;
	while (i != rear) {
		i = (나);
		printf("%d ", queue[i]);
	}
}
int main() {
	for (int i = 1; i <= 4; i++)
		enqueue(i);
	for (int i = 0; i < 3; i++)
		dequeue();
	for (int i = 5; i <= 8; i++)
		enqueue(i);
	printf("%d\n", size());
	print();
	return 0;
}
```
""", [("빈칸 (가), (나)에 들어갈 코드를 각각 쓰시오.", "(가) (rear - front + MAX) % MAX,  (나) (i + 1) % MAX"),
      ("`printf(\"%d\\n\", size());`의 실행 결과를 쓰시오.", "4"),
      ("print()의 실행 결과를 쓰시오.", "4 5 6 7"),
      ("실행이 끝난 뒤 queue[0] ~ queue[4]에 저장된 값을 차례로 쓰시오.", "5 6 7 3 4")])

wr(R2, "07", 8.4, r"""
다음은 이진 탐색 트리의 삽입 함수와 이를 사용하는 프로그램이다.

```c
Node* insertNode(Node* root, int data) {
	if (root == NULL)
		return (가);
	if (data < root->data)
		root->left = (나);
	else if (data > root->data)
		root->right = insertNode(root->right, data);
	return root;
}
int main() {
	int a[] = {45, 25, 65, 15, 35, 55, 75, 30, 40, 25, 60};
	Node* root = NULL;
	for (int i = 0; i < 11; i++)
		root = insertNode(root, a[i]);
	return 0;
}
```
""", [("빈칸 (가), (나)에 들어갈 코드를 각각 쓰시오.", "(가) createNode(data),  (나) insertNode(root->left, data)"),
      ("main 실행 후 트리에서 40을 탐색할 때 비교하는 노드의 값을 순서대로 쓰시오.", "45 25 35 40"),
      ("main 실행 후 `root = deleteNode(root, 25);`를 실행한 트리를 전위 순회한 결과를 쓰시오.", "45 30 15 35 40 65 55 60 75"),
      ("(3)에 이어 `root = deleteNode(root, 65);`를 실행한 뒤 루트의 오른쪽 자식에 저장된 값을 쓰시오.", "75")])

wr(R2, "08", 7.9, r"""
다음은 방향 그래프의 인접 리스트와 너비 우선 탐색 함수이다.

```pre
adj
0: 1 4
1: 3
2: 0 5
3: 4 2
4: 1
5: 0 3
6: 5
```

```c
void BFS(int start) {
	int queue[MAX];
	int front = 0, rear = 0;
	visited[start] = 1;
	(가);
	while (front < rear) {
		int v = queue[front++];
		printf("%d ", v);
		Node* temp = adj[v];
		while (temp != NULL) {
			int next = temp->vertex;
			if ((나)) {
				visited[next] = 1;
				queue[rear++] = next;
			}
			(다);
		}
	}
}
```
""", [("빈칸 (가) ~ (다)에 들어갈 코드를 각각 쓰시오.", "(가) queue[rear++] = start,  (나) visited[next] == 0,  (다) temp = temp->next"),
      ("`BFS(2)`의 실행 결과를 쓰시오.", "2 0 5 1 4 3"),
      ("`BFS(2)`에서 방문하지 않는 정점을 쓰시오.", "6"),
      ("`BFS(2)`의 실행이 끝났을 때 rear의 값을 쓰시오.", "6")])

SETS = [dict(title="1회", items=R1), dict(title="2회", items=R2)]
