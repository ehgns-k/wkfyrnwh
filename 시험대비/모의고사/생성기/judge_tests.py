# 코드 채점용 테스트 프로그램.
# @p0@ 같은 표시는 문항의 몇 번째 답 칸인지를 뜻한다.
# 수업 코드는 그대로 두고, 결과를 확인하는 출력과 비교 횟수 세기만 덧붙였다.
# check.py가 정답으로 채운 프로그램을 실제로 컴파일해 기대 출력을 만들고,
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
void deleteNode(Node** head, int data) {
    Node* prev = NULL;
    Node* curr = *head;
    while (curr != NULL) {
        if (curr->data == data) {
            if (@p0@)
                @p1@;
            else
                @p2@;
            free(curr);
            return;
        }
        @p3@;
        @p4@;
    }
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
    if (isEmpty())
        return -1;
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
