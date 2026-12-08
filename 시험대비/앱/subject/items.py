# 핵심 문항 37개. 시험에 나올 가능성이 높거나 헷갈리기 쉬운 것만 골랐다.
# 개념은 수업 프린트로 읽고, 앱에서는 이 문항만 직접 풀어 익힌다.
#
# id     P: 원고 02 예상 문제, M: mock.py, b: 원고 04 코드 빈칸 묶음(첫 빈칸 번호)
# page   수업 프린트 쪽 (그 단원 PDF 기준)
# point  풀고 나서 바로 보여 주는 한 줄 요점. 틀리기 쉬운 부분만 적는다
# stem   문항 본문을 바꿀 때만 (원고의 본문 대신 그대로 쓴다)
# drop   빼는 답 칸 번호(0부터)

ITEMS = [
    # ---------- Chapter 03 ----------
    dict(id="P22", page="p.7–9",
         point="삽입은 `index == *count`(맨 뒤)도 된다. 그래서 오류는 `index > *count`. 이동은 마지막 원소부터 `i >= index`까지, 증가는 `(*count)++`."),
    dict(id="b1", page="p.18–21", stem="배열 삭제 함수의 빈칸을 채우시오.",
         point="삭제 오류는 `index >= *count`(삽입과 다름). 반복은 `i < *count - 1`. `*count--`는 포인터를 줄이므로 괄호가 필요하다."),
    dict(id="M2", page="p.20–21",
         point="`i < *count`로 쓰면 마지막 반복의 `list[i + 1]`이 `list[*count]`가 되어 count가 MAX일 때 배열 밖을 읽는다."),
    dict(id="P4", page="p.21",
         point="삭제는 값을 지우지 않는다. 앞으로 한 칸씩 복사하고 count만 줄이므로 마지막 칸의 값은 메모리에 남는다."),

    # ---------- Chapter 04 ----------
    dict(id="P6", page="p.49–50",
         point="C는 값을 복사해 넘긴다. head를 바꾸는 함수는 `&head`를 넘기고 `Node** head`로 받는다."),
    dict(id="P7", page="p.49–50",
         point="`Node** head` 안에서 `head`는 main head의 주소(Node**), `*head`는 첫 노드 주소(Node*), `**head`는 첫 노드(Node)."),
    dict(id="P2", page="p.18–56",
         point="맨 앞 삽입은 넣은 순서의 역순으로 쌓인다. 10, 20, 30을 넣으면 30 20 10."),
    dict(id="M3", page="p.35–48",
         point="삽입은 새 노드 쪽(`newNode->next`)을 먼저 연결한다. `curr->next`를 먼저 바꾸면 원래 다음 노드 주소를 잃는다."),
    dict(id="P24", page="p.51–56",
         point="맨 앞 노드(`prev == NULL`)를 지울 때만 `*head`가 바뀐다. 이동은 `prev = curr` 다음 `curr = curr->next`."),
    dict(id="b12", page="p.59, 65–72",
         point="원형 리스트에는 NULL이 없어 do-while로 출력한다. tail 맨 뒤 삽입은 맨 앞 삽입에 `*tail = newNode`만 더한 것이다. 마지막 노드를 지우면 `*tail = prev`."),
    dict(id="b18", page="p.76–80",
         point="중간 삽입은 새 노드의 prev, next를 먼저 정하고 `curr->next->prev`를 `curr->next`보다 먼저 바꾼다. 거꾸로 하면 `newNode->prev = newNode`가 된다."),
    dict(id="M8", page="p.82–85",
         point="더미 노드에는 데이터가 없다. 첫 실제 노드는 `head->next`, 마지막 실제 노드는 `tail->prev`."),

    # ---------- Chapter 05 ----------
    dict(id="b23", page="p.5–6",
         point="top은 -1에서 시작하고 가득 참은 `top == MAX - 1`. push는 top을 먼저 올린 뒤 저장한다. peek는 top을 바꾸지 않는다."),
    dict(id="P12", page="p.2–4",
         point="큰 수가 먼저 나오면 그보다 먼저 들어간 수는 역순으로만 나온다. 4가 처음이면 나머지는 3 2 1."),
    dict(id="M9", page="p.5–6",
         point="가득 찬 상태의 push는 메시지만 출력하고 무시된다. pop은 top을 줄이고 peek는 줄이지 않는다."),

    # ---------- Chapter 06 ----------
    dict(id="b27", page="p.6",
         point="front는 첫 원소의 바로 앞 칸이다. 공백 `front == rear`, 포화 `(rear + 1) % MAX == front`. 삽입, 삭제 모두 인덱스를 먼저 옮긴다."),
    dict(id="M11", page="p.6",
         point="원소 수는 `(rear - front + MAX) % MAX`. front 칸 자체는 비어 있다."),
    dict(id="M12", page="p.6",
         point="원형 큐는 한 칸을 비워 두므로 MAX - 1개가 들어 있으면 포화이다."),
    dict(id="M25", page="p.6",
         point="rear는 MAX - 1 다음에 0으로 돌아간다. 옮길 자리가 front와 같으면 포화라서 삽입하지 못한다."),

    # ---------- Chapter 07 ----------
    dict(id="b32", page="p.12, 20–22",
         point="중위 순회는 왼쪽 → 루트 → 오른쪽. 재귀는 `root == NULL`이면 바로 return한다."),
    dict(id="M26", page="p.15–18",
         point="전위의 첫 값이 루트이고, 중위에서 루트의 왼쪽과 오른쪽이 각 서브트리이다. 서브트리마다 같은 방법을 되풀이한다."),
    dict(id="P31", page="p.26–48",
         stem="빈 이진 탐색 트리에 다음 순서로 데이터를 삽입하였다.\n\n45, 25, 60, 15, 30, 50, 70, 55\n\n(2) 55를 탐색할 때 비교하는 노드를 순서대로 쓰시오. (3) deleteNode 함수(자식이 2개이면 오른쪽 서브트리의 최솟값으로 대체)로 45를 삭제한 뒤의 전위 순회 결과를 쓰시오.",
         drop=[0],
         point="자식이 2개인 노드를 지울 때는 오른쪽 서브트리의 최솟값(가장 왼쪽)으로 데이터를 바꾸고, 그 최솟값 노드를 오른쪽 서브트리에서 지운다."),
    dict(id="P32", page="p.36–48",
         point="자식 0개면 NULL, 1개면 그 자식을 반환한다. 2개면 `findMin(root->right)`의 값으로 덮어쓰고 오른쪽 서브트리에서 그 값을 지운다."),
    dict(id="P33", page="p.51–53, 59",
         point="수업 기준: 리프 높이 1, NULL 높이 0, BF = 왼쪽 높이 - 오른쪽 높이. BF가 +2나 -2면 불균형이다."),
    dict(id="P34", page="p.55–62",
         point="새 노드에서 위로 올라가며 처음 BF가 ±2가 된 노드가 기준이다. 기준의 왼쪽 자식의 오른쪽에 들어가면 LR: 자식 기준 왼쪽 회전 후 기준 오른쪽 회전."),
    dict(id="P35", page="p.55–62",
         point="RL은 기준의 오른쪽 자식의 왼쪽에 들어간 경우이다. 자식 기준 오른쪽 회전 후 기준 왼쪽 회전."),
    dict(id="M28", page="p.55–62",
         point="회전 기준은 루트가 아니라 처음으로 불균형이 된(가장 아래쪽) 노드이다."),
    dict(id="M17", page="p.49–52",
         point="BF는 왼쪽 높이 - 오른쪽 높이이다. 부호를 거꾸로 쓰면 LL과 RR 판단이 뒤바뀐다."),

    # ---------- Chapter 08 ----------
    dict(id="P37", page="p.31–43",
         point="BFS는 큐에 넣을 때 `visited = 1`로 표시한다. 꺼낼 때 표시하면 같은 정점이 큐에 여러 번 들어간다. 큐가 빈 조건은 `front == rear`."),
    dict(id="b48", page="p.19–30",
         point="DFS는 들어오자마자 방문 표시를 하고, 방문하지 않은 이웃을 만나면 바로 재귀 호출한다."),
    dict(id="M29", page="p.19–43",
         point="DFS는 리스트에서 처음 만난 미방문 정점으로 바로 깊이 들어간다. BFS는 현재 정점의 이웃을 모두 큐에 넣은 뒤 다음 정점으로 간다."),
    dict(id="P19", page="p.7–9",
         point="인접 행렬은 공간 O(V²), 연결 확인 O(1). 인접 리스트는 공간 O(V + E). 간선이 적으면 리스트가 효율적이다."),

    # ---------- Chapter 09 ----------
    dict(id="M30", page="p.7–12",
         point="선택 정렬의 비교 횟수는 데이터와 관계없이 n(n-1)/2. j는 `i + 1`부터, 교환은 회전마다 한 번."),
    dict(id="P39", page="p.13–19",
         point="개선된 버블 정렬은 교환이 없는 회전까지 수행한 뒤 멈춘다. 그 마지막 회전의 비교도 횟수에 들어간다."),
    dict(id="P40", page="p.20–29",
         point="`j >= 0`을 먼저 써야 j가 -1일 때 `arr[-1]`을 읽지 않는다(&&는 왼쪽이 거짓이면 오른쪽을 보지 않는다). 끝에 `arr[j + 1] = key`."),
    dict(id="b52", page="p.12, 17–19, 23–28",
         point="버블 정렬 안쪽 반복은 `j < n - 1 - i`: 회전마다 맨 뒤가 하나씩 확정된다. 삽입 정렬의 j는 `i - 1`부터 시작한다."),
    dict(id="P20", page="p.6, 13, 20",
         point="버블은 회전마다 최댓값이 뒤에 확정되고 안정 정렬이다. 선택은 최솟값이 앞에 확정된다. 삽입은 거의 정렬된 데이터에 유리하다. 셋 다 공간 O(1), 최대 n-1회전."),
]
