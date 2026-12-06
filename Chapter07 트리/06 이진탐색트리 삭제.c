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

// 자식이 2개인 경우 - 최솟값 찾기
// 왼쪽 자식이 더 이상 없을 때까지 이동하면 최솟값을 찾을 수 있음
Node* findMin(Node* root) {
	while (root->left != NULL) {

		root = root->left;
	}
	return root;
}

// 삭제 함수
// 1. 삭제할 노드 탐색: 작으면 왼쪽, 크면 오른쪽으로 이동
// 2. 자식이 0개인 경우: 메모리를 해제하고 NULL 반환 (부모 노드의 포인터가 NULL로 바뀜)
// 3. 자식이 1개인 경우: 자식 주소를 임시 변수에 저장 -> 메모리 해제 -> 자식 노드 주소 반환
// 4. 자식이 2개인 경우: 오른쪽 서브트리의 최솟값(중위 후속자)으로 데이터 변경 -> 최솟값 노드를 재귀적으로 삭제
// 5. 변경된 트리의 루트 주소 반환
Node* deleteNode(Node* root, int data) {
	if (root == NULL) {
		return NULL;
	}

	// 삭제할 노드 탐색
	if (data < root->data) {
		root->left = deleteNode(root->left, data);
	}
	else if (data > root->data) {
		root->right = deleteNode(root->right, data);
	}
	else {
		// 경우 1: 자식이 없는 경우
		if (root->left == NULL && root->right == NULL) {
			free(root);
			return NULL;
		}

		// 경우 2-1: 오른쪽 자식만 있는 경우
		else if (root->left == NULL) {
			Node* temp = root->right;
			free(root);
			return temp;
		}

		// 경우 2-2: 왼쪽 자식만 있는 경우
		else if (root->right == NULL) {
			Node* temp = root->left;
			free(root);
			return temp;
		}

		// 경우 3: 자식이 두 개인 경우
		else {
			Node* temp = findMin(root->right);

			root->data = temp->data;

			root->right = deleteNode(root->right, temp->data);
		}
	}

	return root;
}

// 중위 순회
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

	// 자식 노드가 없는 경우 (리프 노드 20 삭제)
	root = deleteNode(root, 20);
	inorder(root);
	printf("\n");

	// 자식 노드가 1개인 경우 (30 삭제, 30에는 오른쪽 자식 40만 남아 있음)
	root = deleteNode(root, 30);
	inorder(root);
	printf("\n");

	// 자식 노드가 2개인 경우 (루트 50 삭제, 오른쪽 서브트리의 최솟값 60으로 대체)
	root = deleteNode(root, 50);
	inorder(root);
	printf("\n");

	printf("root: %d\n", root->data);

	return 0;
}
