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

// ② 정점의 방문 여부 저장 (0: 미방문, 1: 방문)
int visited[MAX] = {0};

// ③ 탐색할 정점을 저장하는 큐 생성
// queue[MAX]: 탐색할 정점 번호 저장
// front: 다음에 삭제할 정점의 위치
// rear: 다음에 삽입할 정점의 위치
int queue[MAX];
int front = 0, rear = 0;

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

// ① 탐색할 시작 정점 설정 — 시작 정점 번호를 함수의 매개변수로 전달받음
// ④ 시작 정점 방문 처리 및 큐 삽입
// ⑤ 큐에 저장된 정점들을 반복적으로 탐색 (front < rear: 탐색 계속, front == rear: 큐가 비어 있음)
// ⑥ 큐에서 탐색할 정점 가져오기 — front 위치의 정점 번호를 v에 저장하고 front 증가, 정점 번호 출력
// ⑦ 현재 정점의 인접 리스트 접근 — adj[v]
// ⑧ 인접 리스트 순회 및 정점 번호 확인
// ⑨ 인접 정점의 방문 여부 확인 — visited[next]가 0인 정점만 큐에 삽입
// ⑩ 방문하지 않은 인접 정점을 방문 처리하고 큐에 삽입
void BFS(int start) {
	visited[start] = 1;
	queue[rear++] = start;

	while (front < rear) {
		int v = queue[front++];
		printf("%d ", v);

		Node* temp = adj[v];

		while (temp != NULL) {
			int next = temp->vertex;

			if (visited[next] == 0) {
				visited[next] = 1;
				queue[rear++] = next;
			}

			temp = temp->next;
		}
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

	printf("BFS: ");
	BFS(0);  // 0 1 2 3
	printf("\n");

	return 0;
}
