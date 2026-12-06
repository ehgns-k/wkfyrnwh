#include <stdio.h>
#include <stdlib.h>

// 1) 노드 구조체 정의
typedef struct Node {
	int data;
	struct Node* left;
	struct Node* right;
} Node;


// 2) 새로운 노드 생성
Node* createNode(int data) {
	Node* newNode = malloc(sizeof(Node));

	newNode->data = data;
	newNode->left = NULL;
	newNode->right = NULL;

	return newNode;
}

int main() {

	// 3) 노드 연결하기
	Node* root = createNode(10);

	root->left = createNode(20);
	root->right = createNode(30);

	root->left->left = createNode(40);
	root->left->right = createNode(50);

	// 4) 출력하기
	printf("%d ", root->data);
	printf("%d ", root->left->data);
	printf("%d ", root->right->data);
	printf("%d ", root->left->left->data);
	printf("%d ", root->left->right->data);

	return 0;
}
