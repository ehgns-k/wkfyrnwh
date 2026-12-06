#include <stdio.h>
#include <stdlib.h>

#define MAX 5 //매크로 상수 정의 (정점 번호 1 ~ 4 사용)

// 1. 노드 구조체 정의 — 연결 리스트에 사용할 노드의 형태를 정의
// int vertex; : 연결된 정점의 번호를 저장하는 변수
// struct Node* next; : 다음 노드의 주소를 저장하는 포인터 변수
typedef struct Node {
	int vertex;
	struct Node* next;
} Node;

// 2. 인접 리스트 배열 선언 — 각 정점의 연결 리스트 시작 주소를 저장
Node* adj[MAX] = {NULL};

// 3. 노드 생성 — 새로운 정점 연결 정보를 저장할 메모리를 할당
Node* createNode(int vertex) {
	Node* newNode = malloc(sizeof(Node));

	newNode->vertex = vertex;
	newNode->next = NULL;

	return newNode;
}

// 4. 간선 추가 — 해당 정점의 연결 리스트에 노드를 삽입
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

// 5. 그래프 출력 — 각 정점에 연결된 노드들을 순서대로 출력
void printGraph() {
	for (int i = 1; i < MAX; i++) {
		Node* temp = adj[i];

		printf("%d: ", i);

		while (temp != NULL) {
			printf("%d -> ", temp->vertex);
			temp = temp->next;
		}

		printf("NULL\n");
	}
}

// 6. 메인 함수
int main() {
	addEdge(1, 2);
	addEdge(2, 1);
	addEdge(2, 3);

	printGraph();

	return 0;
}
