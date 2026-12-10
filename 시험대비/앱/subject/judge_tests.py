# 코드 채점용 테스트 프로그램.
# @n@은 빈칸 n번, @p0@ 같은 표시는 문항의 몇 번째 답 칸인지를 뜻한다.
# 수업 코드는 그대로 두고, 결과를 확인하는 출력과 비교 횟수 세기만 덧붙였다.
# build.py가 정답으로 채운 프로그램을 실제로 컴파일해 기대 출력을 만들고,
# 아래 SAME(같은 뜻의 다른 표기)은 통과하고 WRONG(오답)은 걸러지는지 확인한다.

HEAD = "#include <stdio.h>\n#include <stdlib.h>\n"

# 할당 크기가 노드보다 작으면 표시한다(sizeof(Node*) 같은 실수)
CHK_MALLOC = """
static void* chk_malloc(size_t n) {
    if (n < sizeof(Node)) printf("[할당 크기 부족 %d < %d]\\n", (int)n, (int)sizeof(Node));
    return calloc(1, n < 64 ? 64 : n);
}
#define malloc chk_malloc
"""

J = {}

# ---------- Chapter 03 배열 삭제 ----------
J["b1"] = dict(blanks=[1, 2, 3, 4, 5], src=r"""
void deleteArray(int list[], int* count, int index) {
    if (@1@) {
        printf("배열이 비어 있습니다.\n");
        return;
    }
    if (index < 0 || @2@) {
        printf("삭제할 수 없는 위치 입니다.\n");
        return;
    }
    for (int i = index; @3@; i++) {
        list[i] = @4@;
    }
    @5@;
}

struct Box { int list[5]; int guard; };
static void show(const char* t, struct Box* b, int count) {
    printf("%s: list =", t);
    for (int i = 0; i < 5; i++) printf(" %d", b->list[i]);
    printf(", count = %d\n", count);
}
int main(void) {
    struct Box b = { {10, 20, 30, 40, 50}, 999 };
    int c = 5;
    deleteArray(b.list, &c, 0); show("deleteArray(list, &count, 0) · 0번 삭제", &b, c);
    deleteArray(b.list, &c, 3); show("deleteArray(list, &count, 3) · 마지막 삭제", &b, c);
    deleteArray(b.list, &c, 3); show("deleteArray(list, &count, 3) · index == count", &b, c);
    deleteArray(b.list, &c, -1); show("deleteArray(list, &count, -1) · 음수 위치", &b, c);
    deleteArray(b.list, &c, 1); show("deleteArray(list, &count, 1) · 가운데 삭제", &b, c);
    deleteArray(b.list, &c, 0); deleteArray(b.list, &c, 0); show("deleteArray(list, &count, 0) · 모두 삭제", &b, c);
    deleteArray(b.list, &c, 0); show("deleteArray(list, &count, 0) · 빈 배열", &b, c);
    return 0;
}
""", same={3: ["i + 1 < *count", "i <= *count - 2"], 2: ["index > *count - 1"], 1: ["!*count", "*count <= 0"]},
    wrong={3: ["i < *count"], 2: ["index > *count"], 5: ["*count--"], 4: ["list[i - 1]"]})

# ---------- Chapter 04 단순 연결 리스트 ----------
J["b6"] = dict(blanks=[6, 7, 8, 9, 10, 11], src=r"""
typedef struct Node {
    int data;
    @6@;
} Node;
""" + CHK_MALLOC + r"""
void insertFront(Node** head, int data) {
    Node* newNode = (Node*)malloc(@7@);
    newNode->data = data;
    newNode->next = @8@;
    @9@ = newNode;
}

void insertAfterValue(struct Node *head, int target, int newData) {
    Node* curr = head;
    while (curr != NULL) {
        if (curr->data == target) {
            struct Node *newNode = malloc(sizeof(struct Node));
            newNode->data = newData;
            newNode->next = @10@;
            @11@ = newNode;
            return;
        }
        curr = curr->next;
    }
    printf("%d 값을 가진 노드를 찾지 못했습니다.\n", target);
}

static void show(const char* t, Node* h) {
    printf("%s:", t);
    for (int k = 0; h != NULL && k < 20; k++, h = h->next) printf(" %d", h->data);
    printf("\n");
}
int main(void) {
    Node* head = NULL;
    insertFront(&head, 10); show("insertFront(&head, 10) · 앞 삽입 10", head);
    insertFront(&head, 20); insertFront(&head, 30); show("insertFront(&head, 30) · 앞 삽입 20 30", head);
    insertAfterValue(head, 20, 25); show("insertAfterValue(head, 20, 25) · 20 뒤에 25", head);
    insertAfterValue(head, 10, 5); show("insertAfterValue(head, 10, 5) · 10 뒤에 5", head);
    insertAfterValue(head, 99, 1); show("insertAfterValue(head, 99, 1) · 없는 값", head);
    return 0;
}
""", same={6: ["struct Node *next"], 7: ["sizeof(struct Node)", "sizeof(*newNode)", "sizeof *newNode"]},
    wrong={6: ["Node* next"], 7: ["sizeof(Node*)"], 8: ["NULL"], 10: ["curr"], 11: ["curr"]})

# ---------- Chapter 04 원형 연결 리스트 ----------
J["b12"] = dict(blanks=[12, 13, 14, 15, 16, 17], src=r"""
typedef struct Node {
    int data;
    struct Node* next;
} Node;

void printList(Node* head) {
    if (head == NULL) { printf("(빈 리스트)\n"); return; }
    int guard = 0;
    // head 기반 출력
    Node *curr = head;
    @12@ {
        printf("%d ", curr->data);
        curr = curr->next;
        if (++guard > 20) break;
    } while (@13@);
    printf("\n");
}

// tail 기반 맨 뒤 삽입
void insertLast(Node** tail, int data) {
    Node* newNode = (Node*)malloc(sizeof(Node));
    newNode->data = data;

    if (*tail == NULL) {
        *tail = newNode;
        newNode->next = @14@;
        return;
    }
    newNode->next = @15@;
    (*tail)->next = newNode;
    @16@;
}

// tail 기반 삭제
void deleteValue(Node** tail, int target) {
    if (*tail == NULL) return;
    Node* prev = *tail;
    Node* curr = (*tail)->next;
    for (int k = 0; k < 20; k++) {
        if (curr->data == target) {
            if (curr == prev) { free(curr); *tail = NULL; return; }
            if (curr == *tail) {
                // tail 기반 삭제 중 마지막 노드를 지우는 경우
                prev->next = curr->next;
                @17@;
                free(curr);
                return;
            }
            prev->next = curr->next;
            free(curr);
            return;
        }
        prev = curr;
        curr = curr->next;
    }
}

static void show(const char* t, Node* tail) {
    printf("%s: ", t);
    printList(tail == NULL ? NULL : tail->next);
    printf("  tail %d\n", tail == NULL ? -1 : tail->data);
}
int main(void) {
    Node* tail = NULL;
    insertLast(&tail, 10); show("insertLast(&tail, 10) · 10 삽입", tail);
    insertLast(&tail, 20); insertLast(&tail, 30); show("insertLast(&tail, 30) · 20 30 삽입", tail);
    deleteValue(&tail, 30); show("deleteValue(&tail, 30) · 마지막 30 삭제", tail);
    insertLast(&tail, 40); show("insertLast(&tail, 40) · 40 삽입", tail);
    return 0;
}
""", same={13: ["head != curr"], 15: ["(*tail)->next"], 16: ["(*tail) = newNode"], 17: ["(*tail) = prev"]},
    wrong={13: ["curr != NULL"], 14: ["NULL"], 15: ["*tail"], 16: ["tail = &newNode"], 17: ["*tail = curr"]})

# ---------- Chapter 04 이중 연결 리스트 ----------
J["b18"] = dict(blanks=[18, 19, 20, 21, 22], src=r"""
typedef struct Node {
    int data;
    struct Node* prev;
    struct Node* next;
} Node;

Node* createNode(int data) { Node* n = (Node*)calloc(1, sizeof(Node)); n->data = data; return n; }

void insertFront(Node** head, int data) {
    Node* newNode = createNode(data);
    if (*head == NULL) {
        *head = newNode;
        return;
    }
    newNode->next = *head;
    @18@ = newNode;
    *head = newNode;
}

void insertAfter(Node* head, int target, int data) {
    Node* curr = head;
    while (curr != NULL && curr->data != target) {
        curr = curr->next;
    }
    if (curr == NULL) {
        printf("%d 값을 가진 노드를 찾지 못했습니다.\n", target);
        return;
    }
    Node* newNode = createNode(data);
    if (curr->next != NULL) {
        newNode->prev = curr;
        newNode->next = curr->next;
        @19@ = newNode;
        @20@ = newNode;
    }
    else {
        newNode->prev = curr;
        newNode->next = curr->next;
        curr->next = newNode;
    }
}

void deleteNode(Node** head, int target) {
    Node* curr = *head;
    while (@21@) {
        curr = curr->next;
    }
    if (curr == NULL) {
        printf("%d 값을 가진 노드를 찾지 못했습니다.\n", target);
        return;
    }
    if (curr->prev == NULL) {
        @22@;
        if (curr->next != NULL) {
            curr->next->prev = curr->prev;
        }
    }
    else if (curr->next == NULL) {
        curr->prev->next = curr->next;
    }
    else {
        curr->prev->next = curr->next;
        curr->next->prev = curr->prev;
    }
    free(curr);
}

static void show(const char* t, Node* head) {
    Node* last = NULL;
    printf("%s: 앞으로", t);
    for (int k = 0; head != NULL && k < 20; k++) { printf(" %d", head->data); last = head; head = head->next; }
    printf(" / 뒤로");
    for (int k = 0; last != NULL && k < 20; k++) { printf(" %d", last->data); last = last->prev; }
    printf("\n");
}
int main(void) {
    Node* head = NULL;
    insertFront(&head, 40); insertFront(&head, 20); insertFront(&head, 10); show("insertFront 40, 20, 10", head);
    insertAfter(head, 20, 30); show("insertAfter(head, 20, 30)", head);
    insertAfter(head, 40, 50); show("insertAfter(head, 40, 50)", head);
    deleteNode(&head, 30); show("deleteNode(&head, 30)", head);
    deleteNode(&head, 10); show("deleteNode(&head, 10)", head);
    deleteNode(&head, 99); show("deleteNode(&head, 99)", head);
    deleteNode(&head, 50); show("deleteNode(&head, 50)", head);
    return 0;
}
""", same={18: ["(**head).prev", "newNode->next->prev"], 19: ["newNode->next->prev"], 20: ["newNode->prev->next"], 21: ["curr && curr->data != target"]},
    wrong={19: ["curr->next"], 20: ["curr->next->prev"], 22: ["*head = curr->prev"]})

# ---------- Chapter 05 스택 ----------
J["b23"] = dict(blanks=[23, 24, 25, 26], src=r"""
#define MAX 3
int stack[MAX];
int top = @23@;

void push(int data) {
    if (@24@) {
        printf("스택이 가득 찼습니다.\n");
        return;
    }
    @25@;
    stack[top] = data;
}

int peek() {
    if (top == -1) {
        printf("스택이 비어 있습니다.\n");
        return -1;
    }
    return @26@;
}

int main(void) {
    printf("빈 스택 peek %d\n", peek());
    push(1); printf("push 1 -> peek %d, top %d\n", peek(), top);
    push(2); push(3); printf("push 2 3 -> peek %d, top %d\n", peek(), top);
    push(4); printf("push 4 -> peek %d, top %d\n", peek(), top);
    printf("칸 %d %d %d\n", stack[0], stack[1], stack[2]);
    return 0;
}
""", same={24: ["top + 1 == MAX", "MAX - 1 <= top"], 25: ["top = 1 + top"]},
    wrong={23: ["0"], 24: ["top == MAX"], 25: ["top--"], 26: ["stack[top - 1]"]})

# ---------- Chapter 06 원형 큐 ----------
J["b27"] = dict(blanks=[27, 28, 29, 30, 31], src=r"""
#define MAX 4
int queue[MAX];
int front = 0;
int rear = 0;

int isEmpty() {
    return @27@;
}

int isFull() {
    return @28@;
}

void enqueue(int data) {
    if (isFull()) {
        printf("큐가 가득 찼습니다.\n");
        return;
    }
    rear = @29@;
    queue[rear] = data;
}

int dequeue() {
    if (isEmpty()) {
        printf("큐가 비어 있습니다.\n");
        return -1;
    }
    front = @30@;
    return @31@;
}

static void st(const char* t) { printf("%s: front %d rear %d\n", t, front, rear); }
int main(void) {
    printf("빈 큐 %d\n", dequeue());
    enqueue(10); enqueue(20); enqueue(30); st("10 20 30 삽입");
    enqueue(40); st("40 삽입");
    printf("꺼냄 %d", dequeue()); printf(" %d\n", dequeue()); st("두 번 삭제");
    enqueue(50); enqueue(60); st("50 60 삽입");
    enqueue(70); st("70 삽입");
    for (int k = 0; k < 4; k++) printf("꺼냄 %d\n", dequeue());
    st("모두 삭제");
    return 0;
}
""", same={28: ["front == (rear + 1) % MAX", "(1 + rear) % MAX == front"], 29: ["(1 + rear) % MAX"]},
    wrong={27: ["front == 0"], 28: ["rear == MAX - 1", "(rear + 1) == front"], 29: ["rear + 1"], 30: ["front + 1"], 31: ["queue[rear]"]})

# ---------- Chapter 07 이진 트리 ----------
J["b32"] = dict(blanks=[32, 33, 34, 35, 36], src=r"""
typedef struct Node {
    int data;
    struct Node* left;
    struct Node* right;
} Node;

Node* createNode(int data) {
    Node* newNode = malloc(sizeof(Node));

    newNode->data = data;
    newNode->left = @32@;
    newNode->right = NULL;

    return @33@;
}

void inorder(Node* root) {
    if (@34@)
        return;

    @35@;
    printf("%d ", root->data);
    @36@;
}

int main(void) {
    Node* r = createNode(1);
    r->left = createNode(2); r->right = createNode(3);
    r->left->left = createNode(4); r->left->right = createNode(5);
    r->right->right = createNode(6);
    printf("중위: "); inorder(r); printf("\n");
    printf("빈 트리: "); inorder(NULL); printf("\n");
    Node* s = createNode(9);
    printf("노드 하나: "); inorder(s); printf("\n");
    return 0;
}
""", same={32: ["0"], 34: ["NULL == root", "root == 0"]},
    wrong={34: ["root != NULL"], 35: ["inorder(root->right)"], 36: ["inorder(root->left)"]})

# ---------- Chapter 07 이진 탐색 트리 ----------
J["b37"] = dict(blanks=[37, 38, 39, 40, 41, 42, 43], src=r"""
typedef struct Node {
    int data;
    struct Node* left;
    struct Node* right;
} Node;

Node* createNode(int data) {
    Node* newNode = malloc(sizeof(Node));
    newNode->data = data;
    newNode->left = NULL;
    newNode->right = NULL;
    return newNode;
}

Node* insertNode(Node* root, int data) {
    if (root == NULL) {
        return @37@;
    }
    if (data < root->data) {
        @38@ = insertNode(root->left, data);
    }
    else if (data > root->data) {
        root->right = @39@;
    }
    return @40@;
}

Node* findMin(Node* root) {
    while (@41@) {
        root = root->left;
    }
    return root;
}

Node* deleteNode(Node* root, int data) {
    if (root == NULL)
        return NULL;

    if (data < root->data)
        root->left = deleteNode(root->left, data);
    else if (data > root->data)
        root->right = deleteNode(root->right, data);
    else {
        // 자식이 0개, 1개, 2개인 경우 처리 (예상 문제 32번 참고)
    }
    return @42@;
}

void preorder(Node* r) { if (r == NULL) return; printf("%d ", r->data); preorder(r->left); preorder(r->right); }

int main() {
    Node* root = NULL;
    @43@ insertNode(root, 50);
    int v[] = {30, 70, 20, 40, 60, 80, 30};
    for (int k = 0; k < 7; k++) root = insertNode(root, v[k]);
    printf("전위: "); preorder(root); printf("\n");
    printf("최솟값 %d, 오른쪽 최솟값 %d\n", findMin(root)->data, findMin(root->right)->data);
    root = deleteNode(root, 99);
    printf("없는 값 삭제 후: "); preorder(root); printf("\n");
    return 0;
}
""", same={41: ["NULL != root->left", "root->left != 0"], 43: ["root="]},
    wrong={38: ["root->right"], 39: ["insertNode(root->left, data)"], 40: ["NULL"], 41: ["root != NULL"], 42: ["NULL"]})

# ---------- Chapter 08 그래프 인접 리스트 ----------
J["b44"] = dict(blanks=[44, 45, 46, 47], src=r"""
#define MAX 5
typedef struct Node {
    int vertex;
    struct Node* next;
} Node;

Node* createNode(int v) {
    Node* n = (Node*)malloc(sizeof(Node));
    n->vertex = v;
    n->next = NULL;
    return n;
}

Node* adj[MAX] = @44@;

void addEdge(int u, int v) {
    Node* newNode = createNode(v);

    if (@45@) {
        adj[u] = newNode;
    }
    else {
        Node* temp = adj[u];
        while (@46@) {
            temp = temp->next;
        }
        @47@;
    }
}

int main(void) {
    addEdge(0, 1); addEdge(0, 2); addEdge(0, 3);
    addEdge(1, 0); addEdge(2, 4); addEdge(2, 0);
    for (int u = 0; u < MAX; u++) {
        printf("%d:", u);
        Node* t = adj[u];
        for (int k = 0; t != NULL && k < 10; k++, t = t->next) printf(" %d", t->vertex);
        printf("\n");
    }
    return 0;
}
""", same={44: ["{0}", "{ NULL }"], 46: ["NULL != temp->next"]},
    wrong={44: ["NULL"], 46: ["temp != NULL"], 47: ["temp = newNode"]})

# ---------- Chapter 08 DFS ----------
J["b48"] = dict(blanks=[48, 49, 50, 51], src=r"""
#define MAX 6
typedef struct Node {
    int vertex;
    struct Node* next;
} Node;
Node* adj[MAX] = {NULL};
Node* createNode(int v) { Node* n = (Node*)malloc(sizeof(Node)); n->vertex = v; n->next = NULL; return n; }
void addEdge(int u, int v) {
    Node* newNode = createNode(v);
    if (adj[u] == NULL) adj[u] = newNode;
    else { Node* t = adj[u]; while (t->next != NULL) t = t->next; t->next = newNode; }
}

int visited[MAX] = {0};

void DFS(int v) {
    @48@;
    printf("%d ", v);

    Node* temp = @49@;
    while (temp != NULL) {
        int next = @50@;
        if (visited[next] == 0) {
            @51@;
        }
        temp = temp->next;
    }
}

int main(void) {
    int e[][2] = {{0, 1}, {0, 2}, {1, 3}, {1, 4}, {2, 4}, {3, 5}, {4, 5}};
    for (int k = 0; k < 7; k++) { addEdge(e[k][0], e[k][1]); addEdge(e[k][1], e[k][0]); }
    printf("DFS(0): "); DFS(0); printf("\n");
    for (int k = 0; k < MAX; k++) visited[k] = 0;
    printf("DFS(3): "); DFS(3); printf("\n");
    return 0;
}
""", same={48: ["visited[v]=1"]},
    wrong={48: ["visited[v] = 0"], 50: ["v"], 51: ["DFS(v)"]})

# ---------- Chapter 09 정렬 ----------
J["b52"] = dict(blanks=list(range(52, 61)), src=r"""
int cmp;
static void show(const char* t, int arr[], int n) { printf("%s:", t); for (int k = 0; k < n; k++) printf(" %d", arr[k]); printf(", 비교 %d번\n", cmp); }

void selection(int arr[], int n) {
    cmp = 0;
    // 선택 정렬
    for (int i = 0; i < n - 1; i++) {
        int minIdx = @52@;
        for (int j = @53@; j < n; j++) {
            cmp++;
            if (arr[j] < arr[minIdx]) {
                minIdx = j;
            }
        }
        int temp = arr[i];
        arr[i] = @54@;
        arr[minIdx] = temp;
    }
}

void bubble(int arr[], int n) {
    cmp = 0;
    // 개선된 버블 정렬
    for (int i = 0; i < n - 1; i++) {
        int swapped = 0;
        for (int j = 0; j < @55@; j++) {
            cmp++;
            if (@56@) {
                int temp = arr[j];
                arr[j] = arr[j + 1];
                arr[j + 1] = temp;
                @57@;
            }
        }
        if (@58@) {
            break;
        }
    }
}

void insertion(int arr[], int n) {
    cmp = 0;
    // 삽입 정렬
    for (int i = 1; i < n; i++) {
        int key = arr[i];
        int j = @59@;
        while (j >= 0 && arr[j] > key) {
            cmp++;
            arr[j + 1] = arr[j];
            j--;
        }
        @60@;
    }
}

int main(void) {
    int a[] = {5, 3, 8, 1, 2}; selection(a, 5); show("선택 5 3 8 1 2", a, 5);
    int b[] = {2, 1, 3, 4, 5}; bubble(b, 5); show("버블 2 1 3 4 5", b, 5);
    int c[] = {4, 1, 5, 2, 8}; bubble(c, 5); show("버블 4 1 5 2 8", c, 5);
    int d[] = {5, 2, 4, 6, 1, 3}; insertion(d, 6); show("삽입 5 2 4 6 1 3", d, 6);
    int e[] = {1, 2, 3}; insertion(e, 3); show("삽입 1 2 3", e, 3);
    return 0;
}
""", same={53: ["1 + i"], 55: ["n - i - 1", "n - (i + 1)"], 56: ["arr[j + 1] < arr[j]"], 58: ["swapped != 1"], 59: ["-1 + i"]},
    wrong={53: ["i"], 55: ["n - 1"], 56: ["arr[j] < arr[j + 1]"], 58: ["swapped == 1"], 59: ["i"], 60: ["arr[j] = key"]})

# ---------- 서답형 문항 ----------
J["P22"] = dict(parts=[0, 1, 2, 3], src=r"""
#define MAX 5
void insertArray(int list[], int* count, int value, int index) {
    if (@p0@) {
        printf("배열이 가득 찼습니다.\n");
        return;
    }
    if (index < 0 || @p1@) {
        printf("잘못된 삽입 위치 입니다.\n");
        return;
    }
    for (int i = *count - 1; @p2@; i--) {
        list[i + 1] = list[i];
    }
    list[index] = value;
    @p3@;
}
static void show(const char* t, int l[], int c) { printf("%s:", t); printf(" list ="); for (int k = 0; k < MAX; k++) printf(" %d", l[k]); printf(", count = %d\n", c); }
int main(void) {
    int l[MAX] = {0}; int c = 0;
    insertArray(l, &c, 10, 0); show("insertArray(list, &count, 10, 0) · 빈 배열에 10", l, c);
    insertArray(l, &c, 30, 1); show("insertArray(list, &count, 30, 1) · 끝(index == count)에 30", l, c);
    insertArray(l, &c, 20, 1); show("insertArray(list, &count, 20, 1) · 가운데에 20", l, c);
    insertArray(l, &c, 5, 0); show("insertArray(list, &count, 5, 0) · 맨 앞에 5", l, c);
    insertArray(l, &c, 9, 6); show("insertArray(list, &count, 9, 6) · 범위 밖", l, c);
    insertArray(l, &c, 40, 4); show("insertArray(list, &count, 40, 4) · 끝에 40", l, c);
    insertArray(l, &c, 50, 0); show("insertArray(list, &count, 50, 0) · 가득 참", l, c);
    return 0;
}
""", same={0: ["*count >= MAX"], 2: ["i > index - 1"]},
    wrong={0: ["*count == MAX - 1"], 1: ["index >= *count"], 2: ["i > index"], 3: ["*count++"]})

J["P24"] = dict(parts=[0, 1, 2, 3, 4], src=r"""
typedef struct Node {
    int data;
    struct Node* next;
} Node;
void deleteNode(Node** head, int target) {
    struct Node* prev = NULL;
    struct Node* curr = *head;

    while (curr != NULL) {
        if (curr->data == target) {
            if (@p0@) {
                @p1@;
            }
            else {
                @p2@;
            }
            free(curr);
            return;
        }
        @p3@;
        @p4@;
    }
    printf("%d 값을 가진 노드를 찾지 못했습니다.\n", target);
}
static void show(const char* t, Node* h) { printf("%s:", t); for (int k = 0; h != NULL && k < 20; k++, h = h->next) printf(" %d", h->data); printf("\n"); }
int main(void) {
    Node* head = NULL;
    for (int v = 50; v >= 10; v -= 10) { Node* n = (Node*)malloc(sizeof(Node)); n->data = v; n->next = head; head = n; }
    deleteNode(&head, 10); show("deleteNode(&head, 10) · 첫 노드 10 삭제", head);
    deleteNode(&head, 30); show("deleteNode(&head, 30) · 가운데 30 삭제", head);
    deleteNode(&head, 50); show("deleteNode(&head, 50) · 마지막 50 삭제", head);
    deleteNode(&head, 99); show("deleteNode(&head, 99) · 없는 값", head);
    return 0;
}
""", same={0: ["curr == *head"], 4: ["curr = prev->next"]},
    wrong={0: ["prev != NULL"], 1: ["*head = curr"], 2: ["prev->next = curr"], 3: ["curr = prev"]})

J["P28"] = dict(parts=[0, 1, 2], src=r"""
#define MAX 5
int stack[MAX];
int top = -1;
int pop() {
    if (@p0@) {
        printf("스택이 비어 있습니다.\n");
        return -1;
    }
    int data = @p1@;
    @p2@;
    return data;
}
int main(void) {
    stack[++top] = 1; stack[++top] = 2; stack[++top] = 3;
    for (int k = 0; k < 4; k++) printf("pop %d, top %d\n", pop(), top);
    return 0;
}
""", same={0: ["top <= -1"]},
    wrong={0: ["top == 0"], 1: ["stack[top - 1]"], 2: ["top++"]})

J["P32"] = dict(parts=[0, 1, 2, 3], src=r"""
typedef struct Node {
    int data;
    struct Node* left;
    struct Node* right;
} Node;
Node* createNode(int d) { Node* n = (Node*)malloc(sizeof(Node)); n->data = d; n->left = n->right = NULL; return n; }
Node* insertNode(Node* root, int data) {
    if (root == NULL) return createNode(data);
    if (data < root->data) root->left = insertNode(root->left, data);
    else if (data > root->data) root->right = insertNode(root->right, data);
    return root;
}
Node* findMin(Node* root) { while (root->left != NULL) root = root->left; return root; }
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
            return @p0@;
        }
        else if (root->left == NULL) {
            Node* temp = @p1@;
            free(root);
            return temp;
        }
        else if (root->right == NULL) {
            Node* temp = root->left;
            free(root);
            return temp;
        }
        else {
            Node* temp = findMin(@p2@);
            root->data = temp->data;
            root->right = deleteNode(root->right, @p3@);
        }
    }
    return root;
}
void preorder(Node* r) { if (r == NULL) return; printf("%d ", r->data); preorder(r->left); preorder(r->right); }
int main(void) {
    Node* root = NULL;
    int v[] = {50, 30, 70, 20, 40, 60, 80, 65};
    for (int k = 0; k < 8; k++) root = insertNode(root, v[k]);
    root = deleteNode(root, 20); printf("잎 20 삭제: "); preorder(root); printf("\n");
    root = deleteNode(root, 60); printf("자식 하나 60 삭제: "); preorder(root); printf("\n");
    root = deleteNode(root, 50); printf("자식 둘 50 삭제: "); preorder(root); printf("\n");
    root = deleteNode(root, 30); printf("30 삭제: "); preorder(root); printf("\n");
    return 0;
}
""", same={0: ["0"]},
    wrong={1: ["root->left"], 2: ["root->left"], 3: ["root->data + 1"]})

J["P37"] = dict(parts=[0, 1, 2, 3], src=r"""
#define MAX 6
typedef struct Node {
    int vertex;
    struct Node* next;
} Node;
Node* adj[MAX] = {NULL};
int visited[MAX] = {0};
int queue[MAX * MAX];
int front = 0, rear = 0;
Node* createNode(int v) { Node* n = (Node*)malloc(sizeof(Node)); n->vertex = v; n->next = NULL; return n; }
void addEdge(int u, int v) {
    Node* newNode = createNode(v);
    if (adj[u] == NULL) adj[u] = newNode;
    else { Node* t = adj[u]; while (t->next != NULL) t = t->next; t->next = newNode; }
}
void BFS(int start) {
    visited[start] = 1;
    queue[rear++] = start;

    while (@p0@) {
        int v = @p1@;
        printf("%d ", v);

        Node* temp = adj[v];
        int guard = 0;
        while (temp != NULL) {
            if (++guard > 20) break;
            int next = temp->vertex;
            if (visited[next] == 0) {
                @p2@;
                queue[rear++] = next;
            }
            @p3@;
        }
        if (rear >= MAX * MAX) break;
    }
}
int main(void) {
    int e[][2] = {{0, 1}, {0, 2}, {1, 3}, {1, 4}, {2, 4}, {3, 5}, {4, 5}};
    for (int k = 0; k < 7; k++) { addEdge(e[k][0], e[k][1]); addEdge(e[k][1], e[k][0]); }
    printf("BFS(0): "); BFS(0); printf("\n");
    printf("큐에 넣은 수 %d\n", rear);
    return 0;
}
""", same={1: ["queue[front]; front++"]},
    wrong={0: ["front <= rear"], 1: ["queue[++front]"], 2: ["visited[v] = 1"], 3: ["temp = adj[next]"]})

J["P40"] = dict(parts=[0, 1], src=r"""
int cmp;
void insertion(int arr[], int n) {
    cmp = 0;
    for (int i = 1; i < n; i++) {
        int key = arr[i];
        int j = i - 1;
        while (@p0@ && arr[j] > key) {
            cmp++;
            arr[j + 1] = arr[j];
            j--;
        }
        @p1@ = key;
        printf("i = %d:", i); for (int k = 0; k < n; k++) printf(" %d", arr[k]); printf("\n");
    }
}
int main(void) {
    struct { int pad; int a[6]; } s = { 777, {5, 2, 4, 6, 1, 3} };
    insertion(s.a, 6);
    printf("비교 %d, 앞칸 %d\n", cmp, s.pad);
    return 0;
}
""", same={0: ["-1 < j", "j != -1"]},
    wrong={0: ["j > 0"], 1: ["arr[j]"]})

J["M22"] = dict(parts=[0, 1, 2], src=r"""
typedef struct Node {
    int data;
    struct Node* next;
} Node;
void insertLast(Node** tail, int data) {
    Node* newNode = (Node*)malloc(sizeof(Node));
    newNode->data = data;

    if (*tail == NULL) {
        *tail = newNode;
        @p0@;
        return;
    }
    @p1@;
    (*tail)->next = newNode;
    @p2@;
}
static void show(const char* t, Node* tail) {
    printf("%s:", t);
    if (tail != NULL) { Node* c = tail->next; for (int k = 0; k < 10; k++) { printf(" %d", c->data); c = c->next; if (c == tail->next) break; } }
    printf(" / tail %d\n", tail ? tail->data : -1);
}
int main(void) {
    Node* tail = NULL;
    insertLast(&tail, 10); show("insertLast(&tail, 10) · 10", tail);
    insertLast(&tail, 20); show("insertLast(&tail, 20) · 20", tail);
    insertLast(&tail, 30); show("insertLast(&tail, 30) · 30", tail);
    return 0;
}
""", same={0: ["(*tail)->next = newNode", "newNode->next = *tail"], 2: ["*tail = (*tail)->next"]},
    wrong={0: ["newNode->next = NULL"], 1: ["newNode->next = *tail"], 2: ["tail = &newNode"]})

J["M21"] = dict(parts=[0, 1, 2, 3], src=r"""
void deleteArray(int list[], int* count, int index) {
    if (@p0@) {
        printf("배열이 비어 있습니다.\n");
        return;
    }
    if (index < 0 || @p1@) {
        printf("삭제할 수 없는 위치 입니다.\n");
        return;
    }
    for (int i = index; i < *count - 1; i++) {
        list[i] = @p2@;
    }
    @p3@;
}
struct Box { int list[5]; int guard; };
static void show(const char* t, struct Box* b, int count) {
    printf("%s: list =", t);
    for (int i = 0; i < 5; i++) printf(" %d", b->list[i]);
    printf(", count = %d\n", count);
}
int main(void) {
    struct Box b = { {10, 20, 30, 40, 50}, 999 };
    int c = 5;
    deleteArray(b.list, &c, 0); show("deleteArray(list, &count, 0) · 0번 삭제", &b, c);
    deleteArray(b.list, &c, 3); show("deleteArray(list, &count, 3) · 마지막 삭제", &b, c);
    deleteArray(b.list, &c, 3); show("deleteArray(list, &count, 3) · index == count", &b, c);
    deleteArray(b.list, &c, 1); show("deleteArray(list, &count, 1) · 가운데 삭제", &b, c);
    deleteArray(b.list, &c, 0); deleteArray(b.list, &c, 0); show("deleteArray(list, &count, 0) · 모두 삭제", &b, c);
    deleteArray(b.list, &c, 0); show("deleteArray(list, &count, 0) · 빈 배열", &b, c);
    return 0;
}
""", same={0: ["!*count"], 1: ["*count <= index"], 3: ["*count = *count - 1"]},
    wrong={1: ["index > *count"], 2: ["list[i - 1]"], 3: ["*count--"]})

J["M30"] = dict(parts=[0, 1, 2], src=r"""
int cmp;
void selection(int arr[], int n) {
    cmp = 0;
    for (int i = 0; i < n - 1; i++) {
        int minIdx = i;
        for (int j = @p0@; j < n; j++) {
            cmp++;
            if (@p1@) {
                minIdx = j;
            }
        }
        int temp = arr[i];
        arr[i] = arr[minIdx];
        @p2@ = temp;
    }
}
static void show(const char* t, int arr[], int n) { printf("%s:", t); for (int k = 0; k < n; k++) printf(" %d", arr[k]); printf(", 비교 %d번\n", cmp); }
int main(void) {
    int a[] = {6, 2, 8, 1, 4}; selection(a, 5); show("6 2 8 1 4", a, 5);
    int b[] = {5, 4, 3, 2, 1}; selection(b, 5); show("5 4 3 2 1", b, 5);
    int c[] = {2, 2, 1, 3, 1}; selection(c, 5); show("2 2 1 3 1", c, 5);
    return 0;
}
""", same={1: ["arr[minIdx] > arr[j]", "arr[j] <= arr[minIdx]"]},
    wrong={0: ["i"], 1: ["arr[j] > arr[minIdx]"], 2: ["arr[i]"]})

J["M31"] = dict(parts=[0, 1, 2, 3, 4, 5], src=r"""
int calls;
void swap(int* a, int* b) { int temp = *a; *a = *b; *b = temp; }
static void show(const char* t, int arr[], int n) { printf("%s:", t); for (int k = 0; k < n; k++) printf(" %d", arr[k]); printf("\n"); }
int A[16], N;
int partition(int arr[], int low, int high) {
    calls++;
    int pivot = arr[high];
    int i = @p0@;
    for (int j = low; @p1@; j++) {
        if (@p2@) {
            i++;
            swap(&arr[i], &arr[j]);
        }
    }
    swap(@p3@, &arr[high]);
    printf("partition(%d, %d) -> %d,", low, high, i + 1); show("", A, N);
    return i + 1;
}
void quickSort(int arr[], int low, int high) {
    if (@p4@) {
        int p = partition(arr, low, high);
        quickSort(arr, low, p - 1);
        quickSort(arr, @p5@, high);
    }
}
static void run(const int* src, int n) {
    N = n; calls = 0; for (int k = 0; k < n; k++) A[k] = src[k];
    quickSort(A, 0, n - 1); printf("호출 %d,", calls); show(" 결과", A, n);
}
int main(void) {
    int a[] = {7, 2, 9, 4, 1, 5}; run(a, 6);
    int b[] = {6, 2, 5, 1, 3, 4}; run(b, 6);
    int c[] = {1, 2, 3, 4, 5}; run(c, 5);
    int d[] = {3, 1, 3, 2, 3, 1, 2}; run(d, 7);
    int e[] = {9}; run(e, 1);
    return 0;
}
""", same={1: ["j <= high - 1", "j <= high"], 2: ["pivot > arr[j]"], 3: ["arr + i + 1", "&arr[1 + i]"], 4: ["high > low", "low + 1 <= high"], 5: ["1 + p"]},
    wrong={0: ["-1", "low"], 2: ["arr[j] <= pivot", "arr[j] > pivot"], 3: ["&arr[i]"], 4: ["low <= high"], 5: ["p"]})

# ---------- 모의고사 2회 ----------
J["M54"] = dict(parts=[0, 1, 2, 3, 4], src=r"""
typedef struct Node {
    int data;
    struct Node* next;
} Node;
void insertFront(Node** head, int data) {
    Node* newNode = (Node*)malloc(sizeof(Node));
    newNode->data = data;
    newNode->next = *head;
    *head = newNode;
}
void insertAfterValue(struct Node *head, int target, int newData) {
    Node* curr = head;
    while (@p0@) {
        if (@p1@) {
            struct Node *newNode = malloc(sizeof(struct Node));
            newNode->data = newData;
            @p2@;
            @p3@;
            return;
        }
        @p4@;
    }
    printf("%d 값을 가진 노드를 찾지 못했습니다.\n", target);
}
static void show(const char* t, Node* head) {
    printf("%s: list =", t);
    for (int k = 0; head != NULL && k < 12; k++) { printf(" %d", head->data); head = head->next; }
    printf("\n");
}
int main(void) {
    Node* head = NULL;
    insertAfterValue(head, 5, 1); show("insertAfterValue(head, 5, 1) · 빈 리스트", head);
    insertFront(&head, 5);
    insertAfterValue(head, 5, 15); show("insertAfterValue(head, 5, 15) · 마지막 노드 뒤", head);
    insertFront(&head, 1);
    insertAfterValue(head, 15, 20); show("insertAfterValue(head, 15, 20) · 마지막 노드 뒤", head);
    insertAfterValue(head, 1, 3); show("insertAfterValue(head, 1, 3) · 첫 노드 뒤", head);
    insertAfterValue(head, 5, 7); show("insertAfterValue(head, 5, 7) · 가운데", head);
    insertAfterValue(head, 99, 0); show("insertAfterValue(head, 99, 0) · 없는 값", head);
    return 0;
}
""", same={0: ["curr", "NULL != curr"], 1: ["target == curr->data"]},
    wrong={0: ["curr->next != NULL"], 2: ["curr->next = newNode"], 3: ["newNode->next = curr->next"], 4: ["curr++"]})

J["M55"] = dict(parts=[0, 1, 2, 3], src=r"""
typedef struct Node {
    int data;
    struct Node* next;
} Node;
void insertFront(Node** head, int data) {
    Node* newNode = (Node*)malloc(sizeof(Node));
    newNode->data = data;
    if (*head == NULL) {
        newNode->next = newNode;
        *head = newNode;
        return;
    }
    Node *curr = *head;
    while (@p0@) {
        curr = curr->next;
    }
    @p1@;
    @p2@;
    @p3@;
}
static void show(const char* t, Node* head) {
    printf("%s: list =", t);
    Node* c = head;
    for (int k = 0; c != NULL && k < 8; k++) { printf(" %d", c->data); c = c->next; if (c == head) break; }
    Node* x = head;
    for (int k = 0; x != NULL && x->next != head && k < 8; k++) x = x->next;
    printf(", 마지막 노드의 next = %d\n", x && x->next ? x->next->data : -1);
}
int main(void) {
    Node* head = NULL;
    insertFront(&head, 10); show("insertFront(&head, 10)", head);
    insertFront(&head, 20); show("insertFront(&head, 20)", head);
    insertFront(&head, 30); show("insertFront(&head, 30)", head);
    insertFront(&head, 40); show("insertFront(&head, 40)", head);
    return 0;
}
""", same={0: ["*head != curr->next"]},
    wrong={0: ["curr->next != NULL", "curr != *head"], 3: ["head = &newNode"], 2: ["curr = newNode"]})

J["M56"] = dict(parts=[0, 1, 2, 3, 4, 5], src=r"""
typedef struct Node {
    int data;
    struct Node* prev;
    struct Node* next;
} Node;
Node* createNode(int data) {
    Node* newNode = (Node*)malloc(sizeof(Node));
    newNode->data = data;
    newNode->prev = NULL;
    newNode->next = NULL;
    return newNode;
}
void initList(Node** head, Node** tail) {
    *head = createNode(0);
    *tail = createNode(0);
    (*head)->next = *tail;
    (*tail)->prev = *head;
}
void insertAfter(Node* curr, int data) {
    Node* newNode = createNode(data);
    newNode->prev = @p0@;
    newNode->next = @p1@;
    @p2@ = newNode;
    @p3@ = newNode;
}
void deleteNode(Node* curr) {
    @p4@ = curr->next;
    @p5@ = curr->prev;
    free(curr);
}
static void show(const char* t, Node* head, Node* tail) {
    printf("%s: 앞에서 =", t);
    Node* c = head->next;
    for (int k = 0; c != tail && c && k < 10; k++) { printf(" %d", c->data); c = c->next; }
    printf(" / 뒤에서 =");
    c = tail->prev;
    for (int k = 0; c != head && c && k < 10; k++) { printf(" %d", c->data); c = c->prev; }
    printf("\n");
}
int main(void) {
    Node *head, *tail;
    initList(&head, &tail);
    insertAfter(head, 30); show("insertAfter(head, 30)", head, tail);
    insertAfter(head, 10); show("insertAfter(head, 10)", head, tail);
    insertAfter(tail->prev, 50); show("insertAfter(tail->prev, 50)", head, tail);
    insertAfter(head->next, 20); show("insertAfter(head->next, 20)", head, tail);
    deleteNode(head->next->next); show("deleteNode(20 노드)", head, tail);
    deleteNode(head->next); show("deleteNode(첫 노드)", head, tail);
    deleteNode(tail->prev); show("deleteNode(마지막 노드)", head, tail);
    return 0;
}
""", same={2: ["newNode->next->prev"], 3: ["newNode->prev->next"]},
    wrong={0: ["curr->next"], 2: ["curr->prev"], 4: ["curr->next"], 5: ["curr->prev->next"]})

J["M58"] = dict(parts=[0, 1, 2, 3, 4], src=r"""
typedef struct Node {
    int data;
    struct Node* left;
    struct Node* right;
} Node;
Node* createNode(int data) {
    Node* newNode = (Node*)malloc(sizeof(Node));
    newNode->data = data;
    newNode->left = NULL;
    newNode->right = NULL;
    return newNode;
}
Node* insertNode(Node* root, int data) {
    if (@p0@) {
        return @p1@;
    }
    if (data < root->data) {
        @p2@;
    }
    else if (data > root->data) {
        root->right = insertNode(root->right, data);
    }
    return @p3@;
}
static void pre(Node* r) { if (!r) return; printf(" %d", r->data); pre(r->left); pre(r->right); }
static void in(Node* r) { if (!r) return; in(r->left); printf(" %d", r->data); in(r->right); }
int main(void) {
    Node* root = NULL;
    int v[8] = {50, 30, 70, 30, 60, 20, 40, 80};
    for (int i = 0; i < 8; i++) {
        @p4@ insertNode(root, v[i]);
    }
    printf("50 30 70 30 60 20 40 80 삽입: 전위 ="); pre(root); printf(" / 중위 ="); in(root); printf("\n");
    return 0;
}
""", same={0: ["!root", "NULL == root"], 2: ["root->left = insertNode(root->left, data)"]},
    wrong={2: ["insertNode(root->left, data)", "root->right = insertNode(root->left, data)"], 3: ["NULL", "createNode(data)"], 4: ["root =="]})

J["M62"] = dict(parts=[0, 1, 2, 3], src=r"""
int moves;
void insertionSort(int arr[], int n) {
    moves = 0;
    for (int i = 1; i < n; i++) {
        @p0@;
        int j = i - 1;
        while (@p1@) {
            @p2@;
            moves++;
            j--;
        }
        @p3@;
    }
}
static void show(const char* t, int arr[], int n) { printf("%s:", t); for (int k = 0; k < n; k++) printf(" %d", arr[k]); printf(", 이동 %d번\n", moves); }
int main(void) {
    // 배열 바로 앞에 큰 값을 두어 arr[-1]을 읽으면 결과가 달라지게 한다
    struct { int guard; int a[5]; } A = {1000, {7, 4, 5, 1, 3}}, B = {1000, {5, 4, 3, 2, 1}}, C = {1000, {1, 2, 3, 4, 5}}, E = {1000, {2, 1, 2, 1, 0}};
    insertionSort(A.a, 5); show("insertionSort({7, 4, 5, 1, 3})", A.a, 5);
    insertionSort(B.a, 5); show("insertionSort({5, 4, 3, 2, 1})", B.a, 5);
    insertionSort(C.a, 5); show("insertionSort({1, 2, 3, 4, 5})", C.a, 5);
    insertionSort(E.a, 4); show("insertionSort({2, 1, 2, 1})", E.a, 4);
    return 0;
}
""", same={1: ["j >= 0 && key < arr[j]", "0 <= j && arr[j] > key"]},
    wrong={1: ["j > 0 && arr[j] > key", "j >= 0 && arr[j] >= key"], 2: ["arr[j] = arr[j + 1]"], 3: ["arr[j] = key"]})

# ---------- 모의고사 3회 ----------
J["M84"] = dict(parts=[0, 1, 2, 3], src=r"""
typedef struct Node {
    int data;
    struct Node* prev;
    struct Node* next;
} Node;
void insertLast(Node** head, int data) {
    Node* n = (Node*)calloc(1, sizeof(Node));
    n->data = data;
    if (*head == NULL) { *head = n; return; }
    Node* c = *head;
    while (c->next) c = c->next;
    c->next = n; n->prev = c;
}
void deleteNode(Node** head, int target) {
    Node* curr = *head;
    while (@p0@) {
        curr = curr->next;
    }
    if (curr == NULL) {
        printf("%d 값을 가진 노드를 찾지 못했습니다.\n", target);
        return;
    }
    if (curr->prev == NULL) {
        @p1@;
        if (curr->next != NULL) {
            curr->next->prev = curr->prev;
        }
    }
    else if (curr->next == NULL) {
        @p2@;
    }
    else {
        curr->prev->next = curr->next;
        @p3@;
    }
    free(curr);
}
static void show(const char* t, Node* head) {
    printf("%s: 앞으로", t);
    Node* c = head; Node* last = NULL;
    for (int k = 0; c && k < 8; k++) { printf(" %d", c->data); last = c; c = c->next; }
    printf(", 뒤로");
    for (int k = 0; last && k < 8; k++) { printf(" %d", last->data); last = last->prev; }
    printf(", head->prev %s\n", head && head->prev ? "NULL 아님" : "NULL");
}
int main(void) {
    Node* head = NULL;
    for (int i = 1; i <= 5; i++) insertLast(&head, i * 10);
    deleteNode(&head, 30); show("deleteNode(30)", head);
    deleteNode(&head, 50); show("deleteNode(50)", head);
    deleteNode(&head, 10); show("deleteNode(10)", head);
    deleteNode(&head, 99); show("deleteNode(99)", head);
    deleteNode(&head, 20); show("deleteNode(20)", head);
    deleteNode(&head, 40); show("deleteNode(40)", head);
    return 0;
}
""", same={0: ["curr && curr->data != target"]},
    wrong={1: ["*head = curr->prev"], 3: ["curr->next->prev = curr->next"]})

J["M85"] = dict(parts=[0, 1, 2, 3, 4], src=r"""
typedef struct Node {
    int data;
    struct Node* next;
} Node;
void insertFront(Node** head, int data) {
    Node* n = (Node*)calloc(1, sizeof(Node));
    n->data = data; n->next = *head; *head = n;
}
void deleteNode(Node** head, int target) {
    struct Node* prev = NULL;
    struct Node* curr = *head;
    while (curr != NULL) {
        if (curr->data == target) {
            if (@p0@) {
                @p1@;
            }
            else {
                @p2@;
            }
            free(curr);
            return;
        }
        @p3@;
        @p4@;
    }
    printf("%d 값을 가진 노드를 찾지 못했습니다.\n", target);
}
static void show(const char* t, Node* head) {
    printf("%s:", t);
    for (int k = 0; head && k < 8; k++) { printf(" %d", head->data); head = head->next; }
    printf("\n");
}
int main(void) {
    Node* head = NULL;
    for (int i = 1; i <= 5; i++) insertFront(&head, i);
    deleteNode(&head, 5); show("deleteNode(5)", head);
    deleteNode(&head, 3); show("deleteNode(3)", head);
    deleteNode(&head, 1); show("deleteNode(1)", head);
    deleteNode(&head, 9); show("deleteNode(9)", head);
    deleteNode(&head, 4); show("deleteNode(4)", head);
    return 0;
}
""", same={0: ["NULL == prev"]},
    wrong={1: ["*head = prev"], 3: ["prev = curr->next"]})

J["M87"] = dict(parts=[0, 1, 2, 3, 4], src=r"""
#define MAX 5
int queue[MAX];
int front = 0, rear = 0;
int isEmpty() {
    return @p0@;
}
int isFull() {
    return @p1@;
}
void enqueue(int data) {
    if (isFull()) {
        printf("큐가 가득 찼습니다.\n");
        return;
    }
    @p2@;
    queue[rear] = data;
}
int dequeue() {
    if (isEmpty()) {
        printf("큐가 비어 있습니다.\n");
        return -1;
    }
    @p3@;
    return @p4@;
}
void print() {
    int i = front;
    while (i != rear) {
        i = (i + 1) % MAX;
        printf("%d ", queue[i]);
    }
    printf("\n");
}
int main(void) {
    for (int i = 1; i <= 5; i++) enqueue(i);
    printf("dequeue %d\n", dequeue());
    printf("dequeue %d\n", dequeue());
    enqueue(6); enqueue(7);
    print();
    printf("front %d, rear %d\n", front, rear);
    for (int i = 0; i < 5; i++) printf("dequeue %d\n", dequeue());
    enqueue(8); print();
    return 0;
}
""", same={0: ["rear == front"], 1: ["front == (rear + 1) % MAX"]},
    wrong={1: ["rear + 1 == front"], 2: ["rear = rear + 1"], 3: ["front = front + 1"]})

J["M89"] = dict(parts=[0, 1, 2, 3], src=r"""
typedef struct Node {
    char data;
    struct Node* left;
    struct Node* right;
} Node;
Node* mk(char d, Node* l, Node* r) { Node* n = (Node*)malloc(sizeof(Node)); n->data = d; n->left = l; n->right = r; return n; }
void levelorder(Node* root) {
    Node* queue[100];
    int front = 0, rear = 0;
    if (root == NULL) return;
    @p0@;
    while (@p1@) {
        Node* curr = @p2@;
        printf("%c ", curr->data);
        if (curr->left != NULL) {
            @p3@;
        }
        if (curr->right != NULL) {
            queue[rear++] = curr->right;
        }
    }
}
int main(void) {
    Node* t = mk('A', mk('B', mk('D', 0, 0), mk('E', mk('G', 0, 0), 0)), mk('C', 0, mk('F', 0, 0)));
    printf("트리 1: "); levelorder(t); printf("\n");
    Node* u = mk('P', 0, mk('Q', mk('R', 0, 0), mk('S', 0, mk('T', 0, 0))));
    printf("트리 2: "); levelorder(u); printf("\n");
    printf("트리 3: "); levelorder(mk('X', 0, 0)); printf("\n");
    return 0;
}
""", same={1: ["rear > front", "front != rear"]},
    wrong={3: ["queue[rear++] = curr->right"]})

J["M91"] = dict(parts=[0, 1, 2], src=r"""
int swaps;
void bubble(int arr[], int n) {
    swaps = 0;
    for (int i = 0; i < @p0@; i++) {
        for (int j = 0; j < @p1@; j++) {
            if (@p2@) {
                int temp = arr[j];
                arr[j] = arr[j + 1];
                arr[j + 1] = temp;
                swaps++;
            }
        }
    }
}
static void show(const char* t, int arr[], int n) { printf("%s:", t); for (int k = 0; k < n; k++) printf(" %d", arr[k]); printf(", 교환 %d번\n", swaps); }
int main(void) {
    // 배열 바로 뒤에 작은 값을 두어 arr[n]을 읽으면 결과가 달라지게 한다
    struct { int a[5]; int guard; } A = {{4, 6, 2, 5, 1}, -1000}, B = {{5, 4, 3, 2, 1}, -1000}, C = {{1, 2, 3, 4, 5}, -1000}, E = {{2, 1, 2, 1, 0}, -1000};
    bubble(A.a, 5); show("bubble({4, 6, 2, 5, 1})", A.a, 5);
    bubble(B.a, 5); show("bubble({5, 4, 3, 2, 1})", B.a, 5);
    bubble(C.a, 5); show("bubble({1, 2, 3, 4, 5})", C.a, 5);
    bubble(E.a, 4); show("bubble({2, 1, 2, 1})", E.a, 4);
    return 0;
}
""", same={1: ["n - (i + 1)"]},
    wrong={1: ["n - i"], 2: ["arr[j] >= arr[j + 1]", "arr[j] < arr[j + 1]"]})

# ---------- Chapter 09 병합 정렬 ----------
J["b61"] = dict(blanks=[61, 62, 63, 64, 65, 66], src=r"""
#define SIZE 8
int temp[SIZE];
int calls;

void merge(int arr[], int low, int mid, int high) {
    int i = low;
    int j = @61@;
    int k = low;
    calls++;
    while (@62@) {
        if (arr[i] <= arr[j]) {
            temp[k++] = arr[i++];
        }
        else {
            temp[k++] = arr[j++];
        }
    }
    while (i <= mid) {
        temp[k++] = arr[i++];
    }
    while (j <= high) {
        temp[k++] = arr[j++];
    }
    for (int t = low; t <= high; t++) {
        @63@;
    }
}

void mergeSort(int arr[], int low, int high) {
    if (@64@) {
        int mid = low + (high - low) / 2;
        mergeSort(arr, low, mid);
        @65@;
        @66@;
    }
}
static void run(const char* t, int arr[], int n) {
    calls = 0;
    mergeSort(arr, 0, n - 1);
    printf("%s:", t); for (int k = 0; k < n; k++) printf(" %d", arr[k]); printf(", merge %d번\n", calls);
}
int main(void) {
    // 배열 앞뒤에 값을 두어 범위 밖을 읽거나 쓰면 결과가 달라지게 한다
    struct { int lo; int a[8]; int hi; } A = {-1, {50, 80, 20, 90, 40, 10, 30, 60}, 1000};
    struct { int lo; int a[5]; int hi; } B = {-1, {3, 1, 3, 2, 1}, 1000};
    struct { int lo; int a[1]; int hi; } C = {-1, {7}, 1000};
    run("mergeSort({50, 80, 20, 90, 40, 10, 30, 60})", A.a, 8);
    run("mergeSort({3, 1, 3, 2, 1})", B.a, 5);
    run("mergeSort({7})", C.a, 1);
    printf("범위 밖 값: %d %d %d %d\n", A.lo, A.hi, B.lo, B.hi);
    return 0;
}
""", same={62: ["i <= mid && high >= j"], 64: ["high > low"]},
    wrong={61: ["mid"], 62: ["i < mid && j < high", "i <= mid || j <= high"], 63: ["arr[t] = temp[t - low]"], 64: ["low < high - 1"], 65: ["mergeSort(arr, mid + 1, high - 1)"]})
