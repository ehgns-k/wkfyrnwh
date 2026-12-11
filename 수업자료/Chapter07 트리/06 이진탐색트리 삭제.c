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

Node* deleteNode(Node* root, int data) {

	// 현재 노드가 존재하지 않는 경우
	// 삭제할 데이터를 찾지 못했으므로 NULL 반환
	if (root == NULL)
		return NULL;

	// 삭제할 데이터가 현재 노드의 데이터보다 작은 경우
	if (data < root->data) {

		// 왼쪽 서브트리에서 삭제할 노드를 탐색
		// 삭제 연산 후 반환된 주소로 왼쪽 자식 연결 갱신
		root->left = deleteNode(root->left, data);
	}

	// 삭제할 데이터가 현재 노드의 데이터보다 큰 경우
	else if (data > root->data) {

		// 오른쪽 서브트리에서 삭제할 노드를 탐색
		// 삭제 연산 후 반환된 주소로 오른쪽 자식 연결 갱신
		root->right = deleteNode(root->right, data);
	}

	// 삭제할 데이터와 현재 노드의 데이터가 일치하는 경우
	else {

		// CASE 1. 자식 노드가 없는 경우
		if (root->left == NULL &&
			root->right == NULL) {

			// 현재 노드의 메모리 해제
			free(root);

			// 부모 노드와의 연결을 끊기 위해 NULL 반환
			return NULL;
		}

		// CASE 2-1. 오른쪽 자식 노드만 존재하는 경우
		else if (root->left == NULL) {

			// 현재 노드를 삭제하기 전에
			// 오른쪽 자식 노드의 주소를 임시 저장
			Node* temp = root->right;

			// 현재 노드의 메모리 해제
			free(root);

			// 오른쪽 자식 노드의 주소를 반환하여
			// 부모 노드와 오른쪽 자식 노드를 연결
			return temp;
		}

		// CASE 2-2. 왼쪽 자식 노드만 존재하는 경우
		else if (root->right == NULL) {

			// 왼쪽 자식 노드의 주소를 임시 저장
			Node* temp = root->left;

			// 현재 노드의 메모리 해제
			free(root);

			// 왼쪽 자식 노드의 주소를 반환하여
			// 부모 노드와 왼쪽 자식 노드를 연결
			return temp;
		}

		// CASE 3. 자식 노드가 두 개 존재하는 경우
		else {

			// 오른쪽 서브트리에서 최솟값을 가진 노드 탐색
			// 해당 노드의 주소를 temp에 저장
			Node* temp = findMin(root->right);

			// 최솟값을 현재 노드의 데이터 영역에 복사
			root->data = temp->data;

			// 데이터 복사로 인해 동일한 값이 존재하므로
			// 오른쪽 서브트리에서 기존 최솟값 노드를 삭제
			// 삭제 후 오른쪽 자식의 연결 관계 갱신
			root->right = deleteNode(
				root->right, temp->data);
		}
	}

	// 삭제 연산이 반영된 현재 서브트리의 루트 주소 반환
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
