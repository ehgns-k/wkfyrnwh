#include <stdio.h>
#include <stdlib.h>

#define MAX 100 //매크로 상수 정의

// 노드 구조체 정의
typedef struct Node {
	int data;
	struct Node* left;
	struct Node* right;
} Node;


// 새로운 노드 생성
Node* createNode(int data) {
	Node* newNode = malloc(sizeof(Node));

	newNode->data = data;
	newNode->left = NULL;
	newNode->right = NULL;

	return newNode;
}

// ④ 레벨 순회(Level-order): 위에서 아래로, 왼쪽에서 오른쪽으로
// 너비 우선 탐색(BFS) 방식이므로 큐를 사용
// 먼저 방문할 노드를 큐에 저장해 두고, 먼저 저장한 노드부터 꺼내어 방문
void levelorder(Node* root) {
	Node* queue[MAX];
	int front = 0, rear = 0;

	if (root == NULL)
		return;

	// 루트 노드를 큐에 삽입
	queue[rear++] = root;

	// 큐에 노드가 남아 있는 동안 반복
	while (front < rear) {

		// 큐에서 노드를 하나 꺼내 방문
		Node* curr = queue[front++];
		printf("%d ", curr->data);

		// 왼쪽 자식, 오른쪽 자식 순서로 큐에 삽입
		if (curr->left != NULL) {
			queue[rear++] = curr->left;
		}
		if (curr->right != NULL) {
			queue[rear++] = curr->right;
		}
	}
}

int main() {

	Node* root = createNode(10);

	root->left = createNode(20);
	root->right = createNode(30);

	root->left->left = createNode(40);
	root->left->right = createNode(50);

	printf("레벨 순회: ");
	levelorder(root);  // 10 20 30 40 50
	printf("\n");

	return 0;
}
