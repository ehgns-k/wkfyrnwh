import csv, html, sys, genanki

OUT = sys.argv[1]

# (태그, 앞면, 뒷면). 코드는 ```로 감싸면 <pre>로 변환한다.
C = []
def c(tag, q, a):
    C.append((tag, q, a))

# ---------- Ch01~02 ----------
c("Ch01", "10만 명 중 한 명의 이름 찾기: 배열에 저장한 경우와 해시테이블에 저장한 경우의 시간 복잡도", "배열(앞에서부터 확인): O(n)\n해시테이블(이름으로 바로 찾음): O(1)\n데이터는 같아도 자료구조가 다르면 성능이 달라진다.")
c("Ch01", "자료구조를 선택할 때 효율을 비교하는 5가지 연산", "검색, 접근, 삽입, 삭제, 메모리 사용")
c("Ch02", "```\nvoid change(int a) { a = 20; }\nint a = 10; change(a); printf(\"%d\", a);\n```\n출력과 이유, main의 a를 20으로 바꾸는 방법", "출력 10. main의 a와 change의 a는 다른 변수이다(값 복사).\n바꾸려면 주소를 넘긴다:\n```\nvoid change(int *p) { *p = 20; }\nchange(&a);\n```")
c("Ch02", "main 함수의 return 0;의 의미와 생략 가능 여부", "운영체제에 0(정상 종료)을 반환한다. 생략해도 끝까지 정상 실행되면 컴파일러가 return 0을 수행한 것으로 처리한다.")
c("Ch02", "재귀 함수의 두 요소와 재귀 호출 시 메모리 구조", "자기 호출(행동), 탈출 조건(종료, 무한 루프 방지).\n호출된 함수는 스택에 층층이 쌓였다가 탈출 후 역순으로 복귀한다.")
c("Ch02", "포인터 변수의 크기는 무엇에 따라 정해지는가? 32bit / 64bit에서의 크기", "가리키는 자료형이 아니라 주소의 크기. 32bit: 4바이트, 64bit: 8바이트. 어떤 타입의 포인터든 같다.")
c("Ch02", "구조체 멤버 접근: 구조체 변수 s1과 구조체 포인터 p의 경우", "s1.age (. 연산자)\np->age (-> 연산자) = (*p).age")
c("Ch02", "int score[5]의 시작 주소가 1000번지일 때 score[4]의 주소", "1016번지 (시작 주소 + 4바이트 x 4)")

# ---------- Ch03 ----------
c("Ch03", "선형 리스트와 순차 자료구조의 차이", "선형 리스트: 데이터를 어떤 순서 관계로 구성할 것인가(논리적 순서).\n순차 자료구조: 그 데이터를 메모리의 연속된 공간에 순서대로 저장하는 방식. 논리적 순서 = 물리적 순서. 대표 구현 수단은 배열.")
c("Ch03", "배열 삽입이 가능한 위치의 조건 (count: 현재 원소 수)", "0 <= index <= count\nindex > count이면 중간에 빈 공간이 생겨 순서를 유지할 수 없다.")
c("Ch03", "배열 삭제가 가능한 위치의 조건", "0 <= index < count\n삭제 불가: index < 0 || index >= count")
c("Ch03", "배열이 가득 찬 조건 / 비어 있는 조건", "가득 참: count == MAX(배열 길이)\n비어 있음: count == 0")
c("Ch03", "배열 삽입 시 원소를 마지막 원소부터 역순으로 옮기는 이유", "앞에서부터 옮기면 아직 옮기지 않은 뒤 원소가 덮어써지기 때문이다.")
c("Ch03", "배열 삽입 함수의 이동 반복문", "```\nfor (int i = *count - 1; i >= index; i--) {\n\tlist[i + 1] = list[i];\n}\nlist[index] = value;\n(*count)++;\n```")
c("Ch03", "배열 삭제 함수의 이동 반복문", "```\nfor (int i = index; i < *count - 1; i++) {\n\tlist[i] = list[i + 1];\n}\n(*count)--;\n```")
c("Ch03", "자료구조에서 '삭제'의 의미 (배열 [10,20,30,40]에서 0번 삭제 후 메모리 상태)", "값을 물리적으로 없애는 것이 아니라 원소로 취급하지 않게 만드는 것.\n메모리: [20,30,40,40], count = 3. 마지막 40은 남아 있지만 유효 범위 밖이다.")
c("Ch03", "배열 삽입과 삭제 비교: 해결 방법, 처리 방향, length 변화", "삽입: 뒤로 밀기, 뒤→앞, length++\n삭제: 앞으로 당기기, 앞→뒤, length--")
c("Ch03", "(*count)++ 대신 *count++를 쓰면?", "후위 ++가 *보다 먼저 적용되어 포인터 count가 증가한다. 원소 수는 바뀌지 않는다. 괄호가 필요하다.")
c("Ch03", "배열(순차 자료구조)의 단점과 그 원인", "중간 삽입·삭제 시 원소들을 이동해야 한다(데이터가 많을수록 오래 걸림). 데이터의 연속성을 유지해야 하기 때문이다.")
c("Ch03", "메뉴 선택에서 if-else와 switch-case가 각각 적합한 경우", "if-else: 범위나 복잡한 조건 (score >= 80)\nswitch-case: 하나의 값에 따른 분기 (menu == 1, 2, -1)")

# ---------- Ch04 ----------
c("Ch04", "typedef struct Node { ... } Node; 의 의미", "struct Node라는 자료형을 앞으로 그냥 Node라고 부르겠다는 뜻. typedef(별칭 지정) / struct Node(원래 자료형) / Node(새 이름)")
c("Ch04", "(Node*)malloc(sizeof(Node))의 각 부분 의미", "sizeof(Node): Node 1개에 필요한 메모리 크기\nmalloc(): 그만큼 동적 할당 후 시작 주소 반환(반환형 void*)\n(Node*): Node* 형으로 형 변환. C에서는 void*가 자동 변환되므로 생략 가능")
c("Ch04", "단순 연결 리스트의 장점 3가지와 단점 2가지", "장점: 구조 간단, 삽입·삭제 시 데이터 이동 불필요, 크기 동적 조절\n단점: 한 방향으로만 이동, 접근 속도가 느림(처음부터 따라가야 함)")
c("Ch04", "insertFront(head, 30)처럼 head 값만 넘기면 생기는 일", "head에 저장된 주소만 복사된다. 함수 안에서 head를 새 노드로 바꿔도 main의 head는 그대로이다. 그래서 &head를 넘기고 Node** head로 받는다.")
c("Ch04", "insertAfterValue는 왜 Node**가 아니라 struct Node *head로 받는가?", "head 자체를 바꿀 필요 없이 head로 리스트에 접근해 찾은 노드의 next만 바꾸면 되기 때문.")
c("Ch04", "main에서 head / *head / &head의 값과 자료형", "head: 첫 노드 주소, struct Node*\n*head: 첫 노드 그 자체, struct Node\n&head: head 변수의 주소, struct Node**")
c("Ch04", "insertFront(Node** head, ...) 안에서 head / *head / **head의 값과 자료형", "head: main head 변수의 주소, Node**\n*head: main head에 저장된 값(첫 노드 주소), Node*\n**head: 첫 노드 그 자체, Node\n멤버 접근: (*head)->data, (**head).data")
c("Ch04", "단순 연결 리스트 맨 앞 삽입 함수 전체", "```\nvoid insertFront(Node** head, int data) {\n\tNode* newNode = (Node*)malloc(sizeof(Node));\n\tnewNode->data = data;\n\tnewNode->next = *head;\n\t*head = newNode;\n}\n```")
c("Ch04", "맨 앞 삽입에서 newNode->next = *head; 와 *head = newNode;의 순서를 바꾸면?", "*head가 먼저 newNode가 되므로 newNode->next = newNode가 되어 자기 자신을 가리키고 기존 리스트를 잃어버린다.")
c("Ch04", "curr 노드 뒤에 newNode를 삽입하는 두 줄과 순서", "```\nnewNode->next = curr->next;\ncurr->next = newNode;\n```\n순서가 바뀌면 curr의 원래 다음 노드 주소를 잃는다. 맨 뒤 삽입이면 curr->next가 NULL이므로 newNode->next도 NULL이 된다.")
c("Ch04", "단순 연결 리스트 삭제: prev, curr의 초기값과 이동 방법", "```\nstruct Node* prev = NULL;\nstruct Node* curr = *head;\n...\nprev = curr;          // ① prev를 curr 위치로\ncurr = curr->next;    // ② curr를 다음 노드로\n```")
c("Ch04", "단순 연결 리스트 삭제: 맨 앞 노드 / 중간·마지막 노드", "맨 앞(prev == NULL): *head = curr->next;\n중간·마지막: prev->next = curr->next;\n그 다음 free(curr);")
c("Ch04", "원형 연결 리스트의 정의", "마지막 노드의 next가 NULL이 아니라 첫 노드(head)를 가리켜 리스트 전체가 원형으로 이어진 구조")
c("Ch04", "원형 연결 리스트의 장점, 단점, 활용 예", "장점: 어떤 노드에서든 전체 순회, 반복 처리 작업(라운드 로빈)에 적합\n단점: 구현·디버깅이 복잡, 무한 루프 위험\n활용: OS 라운드 로빈 스케줄링, 음악 플레이어 반복 재생")
c("Ch04", "원형 연결 리스트를 출력할 때 do-while을 쓰는 이유와 코드", "NULL이 없으므로 '처음 노드로 돌아왔는가'로 종료해야 한다. while로 쓰면 시작부터 curr == head라 한 번도 실행되지 않는다. do는 조건 검사 전에 한 번 실행되어 첫 노드를 출력한다.\n```\nNode *curr = head;\ndo {\n\tprintf(\"%d \", curr->data);\n\tcurr = curr->next;\n} while (curr != head);\n```")
c("Ch04", "head 기반 원형 연결 리스트: 처음으로 노드를 삽입할 때(*head == NULL)", "```\nnewNode->next = newNode;\n*head = newNode;\n```")
c("Ch04", "head 기반 원형 연결 리스트 맨 앞 삽입 4단계", "1. 마지막 노드 찾기: curr = *head; while (curr->next != *head) curr = curr->next;\n2. newNode->next = *head;\n3. curr->next = newNode;\n4. *head = newNode;  (head 변경은 마지막에)")
c("Ch04", "head 기반 원형 연결 리스트 삽입의 문제점과 해결책", "맨 앞·맨 뒤 삽입 모두 매번 마지막 노드를 찾아야 하므로 O(n).\ntail(마지막 노드 주소)을 쓰면 첫 노드는 tail->next로 바로 접근 → O(1).")
c("Ch04", "tail 기반 원형 연결 리스트: 맨 앞 삽입", "```\nnewNode->next = (*tail)->next;\n(*tail)->next = newNode;\n```\ntail은 그대로(마지막 노드는 변하지 않음).")
c("Ch04", "tail 기반 원형 연결 리스트: 맨 뒤 삽입", "```\nnewNode->next = (*tail)->next;\n(*tail)->next = newNode;\n*tail = newNode;\n```\n맨 앞 삽입 + tail 이동")
c("Ch04", "tail 기반 원형 연결 리스트 삭제 4가지 경우", "노드 1개: *tail = NULL; free(curr);\n첫 노드: (*tail)->next = curr->next; free(curr);\n중간: prev->next = curr->next; free(curr);\n마지막: prev->next = curr->next; *tail = prev; free(curr);")
c("Ch04", "이중 연결 리스트의 특징과 첫 노드의 prev, 마지막 노드의 next", "노드 = prev + data + next. 양방향 탐색 가능. 일반적으로 첫 노드의 prev와 마지막 노드의 next는 NULL.")
c("Ch04", "이중 연결 리스트의 장점·단점·활용 예", "장점: 양방향 이동, 이전 노드에 바로 접근, 특정 노드를 알면 삽입·삭제에 유리\n단점: 포인터 2개라 메모리 더 사용, 연결 과정 복잡, 잘못 연결하면 관계가 깨짐\n활용: 브라우저 뒤로/앞으로 가기, 실행 취소/다시 실행")
c("Ch04", "이중 연결 리스트 맨 앞 삽입 (리스트가 비어 있지 않을 때)", "```\nnewNode->next = *head;\n(*head)->prev = newNode;\n*head = newNode;\n```")
c("Ch04", "이중 연결 리스트 curr 뒤 삽입(중간) 4단계", "```\nnewNode->prev = curr;\nnewNode->next = curr->next;\ncurr->next->prev = newNode;\ncurr->next = newNode;\n```")
c("Ch04", "이중 연결 리스트 중간 삽입에서 curr->next = newNode;를 curr->next->prev = newNode;보다 먼저 하면?", "curr->next가 이미 newNode이므로 newNode->prev = newNode가 되고, 원래 다음 노드의 prev는 여전히 curr을 가리킨다. 연결이 깨진다.")
c("Ch04", "이중 연결 리스트 맨 뒤 삽입에서 중간 삽입과 다른 점", "다음 노드가 없으므로 curr->next->prev = newNode; 단계가 없다.\nnewNode->prev = curr; newNode->next = curr->next(NULL); curr->next = newNode;")
c("Ch04", "이중 연결 리스트 첫 노드 삭제", "```\n*head = curr->next;\ncurr->next->prev = curr->prev;  // NULL\nfree(curr);\n```")
c("Ch04", "이중 연결 리스트 중간 노드 삭제", "```\ncurr->prev->next = curr->next;\ncurr->next->prev = curr->prev;\nfree(curr);\n```\nprev 포인터가 있으므로 이전 노드를 따로 찾지 않는다.")
c("Ch04", "더미 노드의 개념과 사용 이유", "실제 데이터를 저장하지 않고 맨 앞(head)·맨 뒤(tail)에 두는 노드.\n첫 번째·마지막 노드의 예외 처리를 줄이고, 삽입·삭제를 위치와 관계없이 같은 코드로 처리할 수 있다.")
c("Ch04", "더미 노드가 있는 이중 연결 리스트에서 첫 노드와 마지막 노드의 위치", "첫 노드: head->next\n마지막 노드: tail->prev")

# ---------- Ch05 ----------
c("Ch05", "스택의 정의와 예시", "마지막에 저장한 데이터를 가장 먼저 꺼내는 선형 자료구조(LIFO). 삽입·삭제가 한쪽 끝(top)에서만 일어난다.\n예: 웹 브라우저 뒤로 가기, 함수 호출 관리")
c("Ch05", "배열 스택의 초기 top 값과 overflow / underflow 조건", "top = -1\noverflow(가득 참): top == MAX - 1\nunderflow(비어 있음): top == -1")
c("Ch05", "push 함수의 순서", "1. overflow 검사\n2. top 증가 (top++)\n3. 데이터 저장 (stack[top] = data)")
c("Ch05", "pop 함수의 순서", "1. underflow 검사\n2. top 위치의 값 저장 (int data = stack[top])\n3. top 감소 (top--)\n4. 저장한 값 반환")
c("Ch05", "pop과 peek의 차이", "pop: top 값을 반환하고 삭제(top 감소)\npeek: top 값을 반환만 하고 삭제하지 않음")
c("Ch05", "1,2,3,4를 순서대로 push할 때 4 1 2 3 순서로 pop할 수 없는 이유", "4가 먼저 나오려면 1,2,3,4를 모두 쌓아야 하고, 그러면 3,2,1 순서로만 꺼낼 수 있다.")
c("Ch05", "빈 스택: push(1) push(2) push(3) pop() push(4) peek() pop() pop() → 마지막 pop 값과 top", "마지막 pop: 2, top = 0 (스택에 1만 남음)")

# ---------- Ch06 ----------
c("Ch06", "큐의 정의, 삽입·삭제 위치, 예시", "먼저 들어온 데이터가 먼저 나가는 선형 자료구조(FIFO).\n삽입 enQueue: rear(끝), 삭제 deQueue: front(앞)\n예: 프린터 인쇄 작업, 콜센터 대기")
c("Ch06", "순차 큐의 초기값과 삽입·삭제 시 포인터 이동", "front = 0, rear = -1\n삽입: rear++ 후 저장\n삭제: front++\n모두 삭제되면 처음 상태와 같은 관계가 된다(front = rear + 1).")
c("Ch06", "순차 큐의 잘못된 포화 상태 인식", "삽입·삭제를 반복하면 앞부분에 빈 자리가 있어도 rear == n-1이면 포화 상태로 인식하여 더 이상 삽입하지 못한다.")
c("Ch06", "순차 큐 문제의 해결 방법 2가지", "1. 저장된 원소를 배열 앞부분으로 이동 → 이동 작업이 복잡하여 비효율적\n2. 원형 큐: 1차원 배열의 처음과 끝이 논리적으로 연결되어 있다고 가정")
c("Ch06", "원형 큐의 초기값, 공백 조건, 포화 조건", "front = rear = 0\n공백: front == rear\n포화: (rear + 1) % MAX == front")
c("Ch06", "원형 큐 enqueue와 dequeue 코드", "```\n// enqueue\nrear = (rear + 1) % MAX;\nqueue[rear] = data;\n\n// dequeue\nfront = (front + 1) % MAX;\nreturn queue[front];\n```")
c("Ch06", "MAX = 5인 원형 큐에 저장할 수 있는 최대 원소 수와 이유", "4개(MAX - 1). front == rear를 공백으로 쓰므로, 공백과 포화를 구분하려고 한 칸을 비워 둔다.")
c("Ch06", "MAX=4 원형 큐: enqueue 10,20,30 → dequeue → enqueue 40 → enqueue 50. 최종 front, rear와 50의 결과", "front = 1, rear = 0. enqueue(40)은 rear가 3→0으로 돈다. enqueue(50)은 (0+1)%4 == 1 == front라서 포화, 삽입 실패. 큐에는 20,30,40.")

# ---------- Ch07 ----------
c("Ch07", "트리의 특징 5가지", "계층적 구조, 하나의 루트, 루트를 제외한 모든 노드는 부모가 하나, 순환 구조 없음, 비선형 자료구조")
c("Ch07", "형제(Sibling), 리프(Leaf), 서브트리(Subtree)", "형제: 부모가 같은 노드\n리프: 자식이 없는 노드\n서브트리: 특정 노드를 루트로 하는 작은 트리")
c("Ch07", "포화 이진 트리와 완전 이진 트리의 차이", "포화: 모든 내부 노드가 자식 2개, 모든 리프가 같은 깊이\n완전: 마지막 레벨을 제외하고 모두 채워져 있고, 마지막 레벨은 왼쪽부터 채워짐")
c("Ch07", "이진 트리와 이진 탐색 트리의 차이", "이진 트리: 자식 최대 2개, 데이터 크기와 관계없이 연결\n이진 탐색 트리: 왼쪽 서브트리 < 부모 < 오른쪽 서브트리 규칙으로 배치(중복 불허 가정)")
c("Ch07", "이진 트리 createNode 함수", "```\nNode* createNode(int data) {\n\tNode* newNode = malloc(sizeof(Node));\n\tnewNode->data = data;\n\tnewNode->left = NULL;\n\tnewNode->right = NULL;\n\treturn newNode;\n}\n```")
c("Ch07", "전위·중위·후위·레벨 순회의 순서와 탐색 방식", "전위: 루트→왼쪽→오른쪽\n중위: 왼쪽→루트→오른쪽\n후위: 왼쪽→오른쪽→루트\n레벨: 위→아래, 왼→오\n전위·중위·후위는 DFS, 레벨은 BFS(큐 사용)")
c("Ch07", "트리 10(20(40,50),30)의 전위/중위/후위/레벨 순회", "전위: 10 20 40 50 30\n중위: 40 20 50 10 30\n후위: 40 50 20 30 10\n레벨: 10 20 30 40 50")
c("Ch07", "후위 순회 함수", "```\nvoid postorder(Node* root) {\n\tif (root == NULL)\n\t\treturn;\n\tpostorder(root->left);\n\tpostorder(root->right);\n\tprintf(\"%d \", root->data);\n}\n```")
c("Ch07", "전위 1 2 4 5 3 6, 중위 4 2 5 1 6 3인 트리의 후위 순회", "4 5 2 6 3 1\n(전위 첫 값이 루트, 중위에서 루트 왼쪽이 왼쪽 서브트리)")
c("Ch07", "이진 탐색 트리를 중위 순회하면?", "오름차순으로 출력된다.")
c("Ch07", "이진 탐색 트리 탐색 규칙", "같으면 탐색 성공, 작으면 왼쪽 이동, 크면 오른쪽 이동. NULL에 도달하면 실패.")
c("Ch07", "BST 삽입 규칙 5가지", "1. 트리가 비어 있으면 새 노드 생성\n2. 작으면 왼쪽 이동\n3. 크면 오른쪽 이동\n4. 자식이 없는 위치에 삽입\n5. 중복 데이터는 삽입하지 않음")
c("Ch07", "BST insertNode 함수와 main에서의 호출", "```\nNode* insertNode(Node* root, int data) {\n\tif (root == NULL) {\n\t\treturn createNode(data);\n\t}\n\tif (data < root->data) {\n\t\troot->left = insertNode(root->left, data);\n\t}\n\telse if (data > root->data) {\n\t\troot->right = insertNode(root->right, data);\n\t}\n\treturn root;\n}\n// main\nroot = insertNode(root, 50);\n```")
c("Ch07", "main에서 insertNode(root, 50);처럼 반환값을 저장하지 않으면?", "새 노드의 주소가 main의 root에 저장되지 않아 root가 계속 NULL이다. 반드시 root = insertNode(root, 50);")
c("Ch07", "BST 삭제의 3가지 경우와 처리 방법", "자식 0개: free 후 NULL 반환(부모 포인터가 NULL)\n자식 1개: 자식 주소를 temp에 저장 → free → temp 반환(부모와 자식 직접 연결)\n자식 2개: 오른쪽 서브트리 최솟값(중위 후속자)으로 데이터 변경 → 그 노드를 재귀 삭제")
c("Ch07", "BST 삭제: 자식이 2개일 때 대체할 수 있는 값 2가지", "왼쪽 서브트리의 최댓값 또는 오른쪽 서브트리의 최솟값(수업 코드는 오른쪽 최솟값)")
c("Ch07", "findMin 함수", "```\nNode* findMin(Node* root) {\n\twhile (root->left != NULL) {\n\t\troot = root->left;\n\t}\n\treturn root;\n}\n```\n작은 값은 왼쪽에 있으므로 왼쪽 끝까지 이동")
c("Ch07", "BST 삭제 함수: 자식이 2개인 경우의 코드", "```\nNode* temp = findMin(root->right);\nroot->data = temp->data;\nroot->right = deleteNode(root->right, temp->data);\n```")
c("Ch07", "BST 45,25,60,15,30,50,70,55 삽입 후 45 삭제 → 전위 순회", "50 25 15 30 60 55 70\n45를 오른쪽 최솟값 50으로 바꾸고, 원래 50(오른쪽 자식 55)을 삭제하여 60의 왼쪽이 55가 된다.")
c("Ch07", "일반 이진 탐색 트리의 문제점", "삽입 순서에 따라 한쪽으로 치우친 편향 트리가 될 수 있다(예: 10,20,30,40,50). 그러면 탐색이 O(n)까지 느려진다.")
c("Ch07", "AVL 트리의 정의와 시간 복잡도", "모든 노드에서 왼쪽·오른쪽 서브트리 높이 차이가 1 이하가 되도록 유지하는 자기 균형 이진 탐색 트리. 깨지면 회전으로 회복. 탐색·삽입·삭제 O(log n).")
c("Ch07", "높이 h와 균형 인수 BF 공식 (수업 기준)", "h = 1 + max(왼쪽 높이, 오른쪽 높이). 리프 높이 = 1, NULL 높이 = 0\nBF = 왼쪽 서브트리 높이 - 오른쪽 서브트리 높이. AVL은 모든 노드가 -1, 0, +1")
c("Ch07", "BF +2와 -2의 의미", "+2: 왼쪽 서브트리가 2 높음(불균형)\n-2: 오른쪽 서브트리가 2 높음(불균형)")
c("Ch07", "LL, RR 유형과 회전", "LL: 왼쪽 자식의 왼쪽에 삽입 → 불균형 노드 기준 오른쪽 회전 (예: 30→20→10)\nRR: 오른쪽 자식의 오른쪽에 삽입 → 불균형 노드 기준 왼쪽 회전 (예: 10→20→30)")
c("Ch07", "LR, RL 유형과 회전", "LR: 왼쪽 자식의 오른쪽 → 왼쪽 자식에서 왼쪽 회전 → 불균형 노드에서 오른쪽 회전 (예: 30→10→20)\nRL: 오른쪽 자식의 왼쪽 → 오른쪽 자식에서 오른쪽 회전 → 불균형 노드에서 왼쪽 회전 (예: 10→30→20)")
c("Ch07", "오른쪽 회전과 왼쪽 회전의 동작", "오른쪽 회전: 왼쪽 자식을 위로 올리고 기존 부모를 오른쪽 아래로\n왼쪽 회전: 오른쪽 자식을 위로 올리고 기존 부모를 왼쪽 아래로")
c("Ch07", "AVL 불균형 해결 3단계", "1. 삽입한 노드부터 루트 방향으로 올라가며 BF 계산, 처음 만난 ±2 노드가 기준\n2. 유형(LL/RR/LR/RL) 판단\n3. 회전 후 모든 노드의 BF가 -1~+1인지 확인")
c("Ch07", "AVL에 50,30,70,20,40,10 삽입: 불균형 노드, 유형, 결과", "50(BF +2), LL → 50 기준 오른쪽 회전. 결과 루트 30, 왼쪽 20(10), 오른쪽 50(40,70)")
c("Ch07", "AVL에 50,30,70,20,40,35 삽입: 불균형 노드, 유형, 결과", "50(BF +2), LR(35가 30의 오른쪽 서브트리에) → 30 기준 왼쪽 회전 → 50 기준 오른쪽 회전. 결과 루트 40, 왼쪽 30(20,35), 오른쪽 50(-,70)")

# ---------- Ch08 ----------
c("Ch08", "그래프의 정점과 간선", "정점: 데이터가 저장되는 기본 위치\n간선: 두 정점을 연결하는 선, 두 정점 간의 관계")
c("Ch08", "방향·무방향·가중치 그래프와 예시", "방향: A→B만 이동(인스타 팔로우, 웹 링크)\n무방향: A–B 양방향(맞팔로우)\n가중치: 간선에 비용·거리·시간(지도의 도시 간 거리)")
c("Ch08", "인접 행렬의 정의와 graph[i][j] = 1의 의미", "V개 정점일 때 V×V 2차원 배열로 연결 여부 표기. graph[i][j] = 1이면 i(출발, 행)에서 j(도착, 열)로 간선이 있다.")
c("Ch08", "인접 행렬과 인접 리스트의 장단점 (시간·공간 복잡도)", "인접 행렬: 연결 확인 O(1) / 공간 O(V²), 간선이 적으면 낭비\n인접 리스트: 공간 O(V+E) / 연결 확인 시 리스트를 처음부터 찾아야 해서 느림")
c("Ch08", "인접 리스트 배열 선언과 의미", "```\nNode* adj[MAX] = {NULL};\n```\nNode를 가리키는 포인터 배열. adj[i]에 정점 i의 연결 리스트 시작 주소 저장.")
c("Ch08", "그래프 addEdge 함수 (리스트 맨 뒤에 추가)", "```\nvoid addEdge(int u, int v) {\n\tNode* newNode = createNode(v);\n\tif (adj[u] == NULL) {\n\t\tadj[u] = newNode;\n\t}\n\telse {\n\t\tNode* temp = adj[u];\n\t\twhile (temp->next != NULL) {\n\t\t\ttemp = temp->next;\n\t\t}\n\t\ttemp->next = newNode;\n\t}\n}\n```")
c("Ch08", "무방향 그래프를 인접 리스트로 만들 때 간선 하나를 추가하는 방법", "addEdge(u, v)와 addEdge(v, u)를 둘 다 호출한다. 무방향 그래프의 인접 행렬은 대칭이다.")
c("Ch08", "DFS와 BFS 비교: 탐색 방식, 자료구조, 활용", "DFS: 한 경로를 최대한 깊이, 스택 또는 재귀, 경로 탐색·사이클 검사\nBFS: 시작 정점과 가까운 정점부터, 큐, 비가중치 그래프의 최단 경로")
c("Ch08", "DFS 함수 전체", "```\nvoid DFS(int v) {\n\tvisited[v] = 1;\n\tprintf(\"%d \", v);\n\tNode* temp = adj[v];\n\twhile (temp != NULL) {\n\t\tint next = temp->vertex;\n\t\tif (visited[next] == 0) {\n\t\t\tDFS(next);\n\t\t}\n\t\ttemp = temp->next;\n\t}\n}\n```")
c("Ch08", "DFS에서 visited 배열이 필요한 이유", "한 정점이 여러 정점과 연결될 수 있어 이미 방문한 정점에 다시 도달한다. 확인하지 않으면 같은 정점을 반복 방문하거나 탐색이 끝나지 않는다.")
c("Ch08", "DFS에서 더 방문할 정점이 없을 때 일어나는 일", "반복문이 끝나 현재 DFS 함수가 종료되고, 호출한 이전 DFS로 복귀하여 아직 확인하지 않은 인접 정점의 탐색을 이어간다.")
c("Ch08", "BFS 함수 전체", "```\nvoid BFS(int start) {\n\tvisited[start] = 1;\n\tqueue[rear++] = start;\n\twhile (front < rear) {\n\t\tint v = queue[front++];\n\t\tprintf(\"%d \", v);\n\t\tNode* temp = adj[v];\n\t\twhile (temp != NULL) {\n\t\t\tint next = temp->vertex;\n\t\t\tif (visited[next] == 0) {\n\t\t\t\tvisited[next] = 1;\n\t\t\t\tqueue[rear++] = next;\n\t\t\t}\n\t\t\ttemp = temp->next;\n\t\t}\n\t}\n}\n```")
c("Ch08", "BFS에서 front, rear의 의미와 큐가 빈 조건", "front: 다음에 삭제할 위치, rear: 다음에 삽입할 위치\nfront < rear: 탐색 계속, front == rear: 큐가 비어 있음")
c("Ch08", "BFS에서 큐를 사용하는 이유", "0에서 1, 2를 발견했을 때 1을 탐색하다 3을 발견해도, 시작점에 더 가까운 2를 먼저 탐색해야 한다. 발견한 순서대로 탐색하려고 FIFO인 큐에 저장한다.")
c("Ch08", "BFS에서 큐에 넣을 때 방문 처리하는 이유", "꺼낼 때 처리하면 큐에서 기다리는 정점이 다시 발견되어 큐에 중복으로 들어간다.")
c("Ch08", "간선 (0,1)(0,2)(1,3)(1,4)(2,4)(3,5)(4,5) 무방향, 맨 뒤 추가. 0에서 DFS와 BFS", "인접 리스트: 0:1,2 / 1:0,3,4 / 2:0,4 / 3:1,5 / 4:1,2,5 / 5:3,4\nDFS: 0 1 3 5 4 2\nBFS: 0 1 2 3 4 5")

# ---------- Ch09 ----------
c("Ch09", "정렬을 해야 하는 이유 5가지", "1. 탐색 효율 향상(이진 탐색 O(log n))\n2. 가독성·관리 용이\n3. 중복 제거·데이터 전처리\n4. 다른 알고리즘의 전제 조건\n5. 효율적인 압축·저장")
c("Ch09", "수업에서 쓰는 점근 표기법 3가지", "최선: Big-Ω(오메가)\n보통: Big-θ(세타)\n최악: Big-O(빅오)")
c("Ch09", "시간 복잡도를 작은 것부터 순서대로", "O(1) < O(log n) < O(n) < O(n log n) < O(n²) < O(2ⁿ)")
c("Ch09", "선택 정렬의 원리, 시간·공간 복잡도, 장단점", "정렬되지 않은 영역에서 최솟값을 골라 그 영역의 맨 앞과 교환. O(n²), O(1).\n장점: 구현 간단, 교환 횟수가 적음 / 단점: 비교가 많아 느림. 원소 수가 매우 적을 때 추천")
c("Ch09", "선택 정렬 코드", "```\nfor (int i = 0; i < n - 1; i++) {\n\tint minIdx = i;\n\tfor (int j = i + 1; j < n; j++) {\n\t\tif (arr[j] < arr[minIdx]) {\n\t\t\tminIdx = j;\n\t\t}\n\t}\n\tint temp = arr[i];\n\tarr[i] = arr[minIdx];\n\tarr[minIdx] = temp;\n}\n```")
c("Ch09", "선택 정렬에서 바깥 반복이 i < n - 1인 이유", "마지막 원소는 앞의 원소가 모두 확정되면 자동으로 마지막 자리에 정렬되므로 비교할 필요가 없다.")
c("Ch09", "[5,3,8,1,2] 선택 정렬 회전별 결과와 비교 횟수", "1회전 1 3 8 5 2\n2회전 1 2 8 5 3\n3회전 1 2 3 5 8\n4회전 1 2 3 5 8\n비교 4+3+2+1 = 10번")
c("Ch09", "버블 정렬의 원리와 특징", "인접한 두 데이터를 비교해 기준에 맞지 않으면 교환. 한 회전마다 가장 큰 값이 맨 뒤에 확정, 정렬 영역은 뒤에서 앞으로 확장. n개면 최대 n-1회전. 안정 정렬이며 제자리 정렬. O(n²), O(1).")
c("Ch09", "버블 정렬 코드 (안쪽 반복 범위 주의)", "```\nfor (int i = 0; i < n - 1; i++) {\n\tfor (int j = 0; j < n - 1 - i; j++) {\n\t\tif (arr[j] > arr[j + 1]) {\n\t\t\tint temp = arr[j];\n\t\t\tarr[j] = arr[j + 1];\n\t\t\tarr[j + 1] = temp;\n\t\t}\n\t}\n}\n```\ni회전의 비교 횟수는 n-1-i번(뒤의 i개는 이미 정렬)")
c("Ch09", "버블 정렬의 문제점과 개선 방법", "이미 정렬된 배열에서도 불필요한 비교를 계속한다. 한 회전 동안 교환이 한 번도 없으면 종료하도록 swapped 변수를 추가한다.")
c("Ch09", "[5,3,8,4,2] 버블 정렬 회전별 결과", "1회전 3 5 4 2 8\n2회전 3 4 2 5 8\n3회전 3 2 4 5 8\n4회전 2 3 4 5 8")
c("Ch09", "[5,1,4,2,8] 개선된 버블 정렬: 종료 회전과 비교 횟수", "1회전 1 4 2 5 8, 2회전 1 2 4 5 8, 3회전 교환 없음 → 종료.\n비교 4+3+2 = 9번 (개선 전 10번)")
c("Ch09", "삽입 정렬의 원리와 장단점", "앞에서부터 각 원소를 이미 정렬된 앞부분과 비교해 알맞은 위치에 삽입. O(n²), O(1).\n장점: 직관적, 제자리, 안정 정렬, 거의 정렬된 배열에서 매우 효율적\n단점: 길고 무작위일수록 성능이 크게 떨어짐")
c("Ch09", "삽입 정렬 변수 i, j, key의 역할", "i: 정렬되지 않은 영역에서 선택할 원소의 인덱스\nj: 정렬된 영역에서 비교할 원소의 인덱스\nkey: 삽입할 원소를 임시로 저장")
c("Ch09", "삽입 정렬 코드", "```\nfor (int i = 1; i < n; i++) {\n\tint key = arr[i];\n\tint j = i - 1;\n\twhile (j >= 0 && arr[j] > key) {\n\t\tarr[j + 1] = arr[j];\n\t\tj--;\n\t}\n\tarr[j + 1] = key;\n}\n```")
c("Ch09", "삽입 정렬이 인덱스 1부터 시작하는 이유와 반복 횟수", "첫 번째 원소는 이미 정렬되어 있다고 가정하기 때문. 원소가 n개면 n-1회 반복한다.")
c("Ch09", "삽입 정렬 while 조건에서 j >= 0을 먼저 쓰는 이유", "&&는 앞 조건이 거짓이면 뒤를 검사하지 않는다. j가 -1일 때 arr[-1]에 접근하지 않게 하려면 범위 검사를 먼저 해야 한다.")
c("Ch09", "[5,2,4,6,1,3] 삽입 정렬 회전별 결과", "i=1: 2 5 4 6 1 3\ni=2: 2 4 5 6 1 3\ni=3: 2 4 5 6 1 3\ni=4: 1 2 4 5 6 3\ni=5: 1 2 3 4 5 6")
c("Ch09", "2,3이 정렬되어 있고 key가 1일 때 삽입 정렬 동작 ([2,3,1])", "① 3 > 1 → 3을 오른쪽으로 복사: [2,3,3]\n② 2 > 1 → 2를 오른쪽으로 복사: [2,2,3]\n③ j가 범위를 벗어나 종료, arr[j+1] = key: [1,2,3]")
c("Ch09", "선택·버블·삽입 정렬 중 한 회전마다 맨 앞이 확정되는 것과 맨 뒤가 확정되는 것", "선택 정렬: 앞쪽부터 최솟값이 확정(정렬된 영역이 앞에서 뒤로)\n버블 정렬: 뒤쪽부터 최댓값이 확정(정렬된 영역이 뒤에서 앞으로)")


def fmt(s):
    out, parts = [], s.split("```")
    for i, p in enumerate(parts):
        if i % 2 == 1:
            code = p.strip("\n").replace("\t", "    ")
            out.append('<pre style="text-align:left;font-family:Consolas,monospace;font-size:14px">' + html.escape(code) + "</pre>")
        else:
            t = html.escape(p.strip("\n")).replace("\n", "<br>")
            if t:
                out.append("<div>" + t + "</div>")
    return "".join(out)


model = genanki.Model(
    1607392319,
    "자료구조 기본",
    fields=[{"name": "앞면"}, {"name": "뒷면"}],
    templates=[{
        "name": "카드 1",
        "qfmt": "{{앞면}}",
        "afmt": "{{FrontSide}}<hr id=answer>{{뒷면}}",
    }],
    css=".card{font-family:'Malgun Gothic',sans-serif;font-size:18px;text-align:left;color:#000;background:#fff;line-height:1.5}",
)
deck = genanki.Deck(2059400110, "자료구조 2회고사")
for tag, q, a in C:
    deck.add_note(genanki.Note(model=model, fields=[fmt(q), fmt(a)], tags=[tag],
                               guid=genanki.guid_for(q)))
genanki.Package(deck).write_to_file(OUT + "/자료구조_2회고사.apkg")

with open(OUT + "/자료구조_2회고사.tsv", "w", encoding="utf-8", newline="") as f:
    f.write("#separator:tab\n#html:true\n#tags column:3\n")
    w = csv.writer(f, delimiter="\t", quoting=csv.QUOTE_MINIMAL)
    for tag, q, a in C:
        w.writerow([fmt(q), fmt(a), tag])

from collections import Counter
print(len(C), Counter(t for t, _, _ in C))
