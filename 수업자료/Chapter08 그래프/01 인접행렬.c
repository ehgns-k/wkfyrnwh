#include <stdio.h>

#define MAX 3 //매크로 상수 정의 (정점의 개수)

// 순차 자료구조를 이용한 그래프의 구현: 인접 행렬
// 정점의 개수가 V개일 때, V x V 크기의 2차원 배열 사용
// graph[i][j] = 1 이면 i(출발 정점)에서 j(도착 정점)로 간선이 있다는 의미
int graph[MAX][MAX] = {0};

// 간선 추가 (방향 그래프: u -> v)
void addEdge(int u, int v) {
	graph[u][v] = 1;
}

// 인접 행렬 출력
void printMatrix() {
	printf("   ");
	for (int j = 0; j < MAX; j++) {
		printf("%d ", j);
	}
	printf("\n");

	for (int i = 0; i < MAX; i++) {
		printf("%d: ", i);
		for (int j = 0; j < MAX; j++) {
			printf("%d ", graph[i][j]);
		}
		printf("\n");
	}
}

int main() {

	// 0 -> 1, 1 -> 2
	addEdge(0, 1);
	addEdge(1, 2);

	printMatrix();

	// 두 정점이 연결되어 있는지 확인하는 속도가 매우 빠름 O(1)
	if (graph[0][1] == 1) {
		printf("0 -> 1 연결\n");
	}
	if (graph[1][0] == 0) {
		printf("1 -> 0 연결 없음\n");
	}

	return 0;
}
