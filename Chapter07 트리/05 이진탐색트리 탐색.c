#include <stdio.h>
#include <stdlib.h>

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

// 삽입 함수
Node* insertNode(Node* root, int data) {
	if (root == NULL) {
		return createNode(data);
	}

	if (data < root->data) {
		root->left = insertNode(root->left, data);
	}
	else if (data > root->data) {
		root->right = insertNode(root->right, data);
	}
	return root;
}

// 탐색 함수
// 찾으려는 데이터와 현재 노드의 데이터를 비교하여 이동 방향을 결정
// 찾는 값이 현재 노드와 같으면 -> 탐색 성공
// 찾는 값이 현재 노드보다 작으면 -> 왼쪽 이동
// 찾는 값이 현재 노드보다 크면 -> 오른쪽 이동
// 끝(NULL)까지 내려갔는데 찾지 못하면 -> 탐색 실패
Node* searchNode(Node* root, int data) {
	if (root == NULL) {
		return NULL;
	}

	if (data == root->data) {
		return root;
	}
	else if (data < root->data) {
		return searchNode(root->left, data);
	}
	else {
		return searchNode(root->right, data);
	}
}

// 중위 순회: 이진 탐색 트리를 중위 순회하면 오름차순으로 출력됨
void inorder(Node* root) {
	if (root == NULL)
		return;

	inorder(root->left);
	printf("%d ", root->data);
	inorder(root->right);
}

int main() {
	Node* root = NULL;

	root = insertNode(root, 50);
	root = insertNode(root, 30);
	root = insertNode(root, 70);
	root = insertNode(root, 20);
	root = insertNode(root, 40);
	root = insertNode(root, 60);
	root = insertNode(root, 80);

	inorder(root);
	printf("\n");

	// 35 삽입: 35 < 50 왼쪽, 35 > 30 오른쪽, 35 < 40 왼쪽 -> 40의 왼쪽 자리가 비어 있으므로 삽입
	root = insertNode(root, 35);
	inorder(root);
	printf("\n");

	// 40 탐색: 40 < 50 왼쪽, 40 > 30 오른쪽, 40 = 40 탐색 성공
	Node* result = searchNode(root, 40);

	if (result != NULL) {
		printf("%d 탐색 성공\n", result->data);
	}
	else {
		printf("40 탐색 실패\n");
	}

	// 없는 값 탐색
	result = searchNode(root, 65);

	if (result != NULL) {
		printf("%d 탐색 성공\n", result->data);
	}
	else {
		printf("65 탐색 실패\n");
	}

	return 0;
}
