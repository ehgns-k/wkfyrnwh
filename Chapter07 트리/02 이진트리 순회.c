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

// ① 전위 순회(Preorder): 루트 -> 왼쪽 -> 오른쪽
// 현재 노드를 출력한 후 왼쪽, 오른쪽 순서로 재귀 호출
void preorder(Node* root) {
	if (root == NULL)
		return;

	printf("%d ", root->data);
	preorder(root->left);
	preorder(root->right);
}

// ② 중위 순회(Inorder): 왼쪽 -> 루트 -> 오른쪽
// 왼쪽 서브트리를 먼저 방문한 후 현재 노드를 출력하고 오른쪽 서브트리를 방문
void inorder(Node* root) {
	if (root == NULL)
		return;

	inorder(root->left);
	printf("%d ", root->data);
	inorder(root->right);
}

// ③ 후위 순회(Postorder): 왼쪽 -> 오른쪽 -> 루트
// 왼쪽과 오른쪽 서브트리를 방문한 후 현재 노드를 출력
void postorder(Node* root) {
	if (root == NULL)
		return;

	postorder(root->left);
	postorder(root->right);
	printf("%d ", root->data);
}

int main() {

	Node* root = createNode(10);

	root->left = createNode(20);
	root->right = createNode(30);

	root->left->left = createNode(40);
	root->left->right = createNode(50);

	printf("전위 순회: ");
	preorder(root);   // 10 20 40 50 30
	printf("\n");

	printf("중위 순회: ");
	inorder(root);    // 40 20 50 10 30
	printf("\n");

	printf("후위 순회: ");
	postorder(root);  // 40 50 20 30 10
	printf("\n");

	return 0;
}
