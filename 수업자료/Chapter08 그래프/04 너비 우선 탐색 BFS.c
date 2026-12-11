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

void BFS(int start) {

	// 방문할 정점을 저장하기 위한 큐 배열
	int queue[MAX];

	// front: 다음에 꺼낼 데이터의 인덱스
	// rear: 다음에 데이터를 삽입할 인덱스
	int front = 0, rear = 0;

	// 시작 정점을 방문 처리
	visited[start] = 1;

	// 시작 정점을 큐에 삽입한 후 rear를 1 증가
	queue[rear++] = start;

	// 큐에 처리하지 않은 정점이 남아 있는 동안 반복
	while (front < rear) {

		// 큐에서 정점을 하나 꺼내고 front를 1 증가
		int v = queue[front++];

		// 큐에서 꺼낸 정점 출력
		printf("%d ", v);

		// 현재 정점 v의 인접 리스트 시작 주소를 저장
		Node* temp = adj[v];

		// 현재 정점의 모든 인접 정점을 확인
		while (temp != NULL) {

			// 현재 연결 리스트 노드에 저장된 정점 번호
			int next = temp->vertex;

			// 해당 인접 정점이 미방문 상태인지 확인
			if (visited[next] == 0) {

				// 인접 정점을 방문 처리
				// 동일한 정점이 큐에 중복 삽입되는 것을 방지
				visited[next] = 1;

				// 방문 처리한 인접 정점을 큐에 삽입
				// 삽입 후 rear를 1 증가
				queue[rear++] = next;
			}

			// 연결 리스트의 다음 노드로 이동하여
			// 다음 인접 정점을 확인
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
