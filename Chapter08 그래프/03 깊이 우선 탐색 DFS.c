#include <stdio.h>
#include <stdlib.h>

#define MAX 4 //매크로 상수 정의 (정점 번호 0 ~ 3 사용)

// 노드 구조체 정의
typedef struct Node {
	int vertex;
	struct Node* next;
} Node;

// 인접 리스트 배열 선언
Node* adj[MAX] = {NULL};

// 노드 생성
Node* createNode(int vertex) {
	Node* newNode = malloc(sizeof(Node));

	newNode->vertex = vertex;
	newNode->next = NULL;

	return newNode;
}

// 간선 추가
void addEdge(int u, int v) {
	Node* newNode = createNode(v);

	if (adj[u] == NULL) {
		adj[u] = newNode;
	}
	else {
		Node* temp = adj[u];

		while (temp->next != NULL) {
			temp = temp->next;
		}

		temp->next = newNode;
	}
}

// ② 정점의 방문 여부 저장 (0: 미방문, 1: 방문)
// 탐색 시작 전 모든 정점을 미방문 상태로 초기화

// ① 탐색할 정점 설정 — 정점 번호를 함수의 매개변수로 전달받음
// ③ 현재 정점 방문 처리 — visited[v]를 1로 변경하고 정점 번호 출력
// ④ 현재 정점의 인접 리스트 접근 — 첫 번째 노드의 주소를 temp에 저장
// ⑤ 인접 리스트 순회 — temp가 NULL이 될 때까지 반복
// ⑥ 인접 정점 번호 확인 — temp->vertex를 next에 저장
// ⑦ 미방문 정점 구분 — visited[next]가 0인 경우에만 탐색
// ⑧ 재귀호출로 깊이 탐색 — DFS(next) 호출
// ⑨ 이전 정점으로 복귀 — 반복문이 끝나면 함수가 종료되어 이전 DFS로 돌아감
int visited[MAX] = {0};

void DFS(int v) {
	visited[v] = 1;
	printf("%d ", v);

	Node* temp = adj[v];

	while (temp != NULL) {
		int next = temp->vertex;

		if (visited[next] == 0) {
			DFS(next);
		}

		temp = temp->next;
	}
}

int main() {

	// 간선: 0 - 1, 0 - 2, 1 - 3
	// 무방향 그래프이므로 양쪽 방향으로 간선 추가
	addEdge(0, 1);
	addEdge(1, 0);
	addEdge(0, 2);
	addEdge(2, 0);
	addEdge(1, 3);
	addEdge(3, 1);

	printf("DFS: ");
	DFS(0);  // 0 1 3 2
	printf("\n");

	return 0;
}
