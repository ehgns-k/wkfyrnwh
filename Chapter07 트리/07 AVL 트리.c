#include <stdio.h>
#include <stdlib.h>

// AVL 트리 노드 구조체 정의
// 균형 인수를 계산하기 위해 노드마다 높이(height)를 저장
typedef struct Node {
	int data;
	struct Node* left;
	struct Node* right;
	int height;
} Node;


// 높이 반환 (NULL 높이 = 0)
int getHeight(Node* node) {
	if (node == NULL) {
		return 0;
	}
	return node->height;
}

// 두 값 중 큰 값 반환
int getMax(int a, int b) {
	if (a > b) {
		return a;
	}
	return b;
}

// 높이 갱신: 높이(h) = 1 + max(left_height, right_height)
void updateHeight(Node* node) {
	node->height = 1 + getMax(getHeight(node->left), getHeight(node->right));
}

// 균형 인수(BF) = (왼쪽 서브트리의 높이) - (오른쪽 서브트리의 높이)
int getBalance(Node* node) {
	if (node == NULL) {
		return 0;
	}
	return getHeight(node->left) - getHeight(node->right);
}

// 새로운 노드 생성 (단말 노드 높이 = 1)
Node* createNode(int data) {
	Node* newNode = malloc(sizeof(Node));

	newNode->data = data;
	newNode->left = NULL;
	newNode->right = NULL;
	newNode->height = 1;

	return newNode;
}

// 오른쪽 회전
// 왼쪽 자식 노드를 위로 올리고, 기존 부모 노드를 오른쪽 아래로 내려보냄
Node* rightRotate(Node* node) {
	Node* child = node->left;

	node->left = child->right;
	child->right = node;

	// 아래로 내려간 node의 높이를 먼저 갱신
	updateHeight(node);
	updateHeight(child);

	return child;
}

// 왼쪽 회전
// 오른쪽 자식 노드를 위로 올리고, 기존 부모 노드를 왼쪽 아래로 내려보냄
Node* leftRotate(Node* node) {
	Node* child = node->right;

	node->right = child->left;
	child->left = node;

	updateHeight(node);
	updateHeight(child);

	return child;
}

// AVL 트리 삽입
Node* insertNode(Node* root, int data) {

	// 이진 탐색 트리와 같은 방법으로 삽입
	if (root == NULL) {
		return createNode(data);
	}

	if (data < root->data) {
		root->left = insertNode(root->left, data);
	}
	else if (data > root->data) {
		root->right = insertNode(root->right, data);
	}
	else {
		return root;
	}

	// 삽입한 노드부터 루트 방향으로 올라가며 높이와 BF 계산
	updateHeight(root);
	int bf = getBalance(root);

	// LL 유형: 왼쪽 자식의 왼쪽에 삽입 -> 오른쪽 회전
	if (bf > 1 && data < root->left->data) {
		return rightRotate(root);
	}

	// RR 유형: 오른쪽 자식의 오른쪽에 삽입 -> 왼쪽 회전
	if (bf < -1 && data > root->right->data) {
		return leftRotate(root);
	}

	// LR 유형: 왼쪽 자식의 오른쪽에 삽입
	// 왼쪽 자식을 먼저 왼쪽 회전 -> 불균형 노드를 오른쪽 회전
	if (bf > 1 && data > root->left->data) {
		root->left = leftRotate(root->left);
		return rightRotate(root);
	}

	// RL 유형: 오른쪽 자식의 왼쪽에 삽입
	// 오른쪽 자식을 먼저 오른쪽 회전 -> 불균형 노드를 왼쪽 회전
	if (bf < -1 && data < root->right->data) {
		root->right = rightRotate(root->right);
		return leftRotate(root);
	}

	return root;
}

// 전위 순회: 노드 데이터와 BF 출력
void preorder(Node* root) {
	if (root == NULL)
		return;

	printf("%d(BF %d) ", root->data, getBalance(root));
	preorder(root->left);
	preorder(root->right);
}

int main() {

	// LL 유형: 30 -> 20 -> 10 순서로 삽입
	Node* ll = NULL;
	ll = insertNode(ll, 30);
	ll = insertNode(ll, 20);
	ll = insertNode(ll, 10);
	printf("LL: ");
	preorder(ll);
	printf("\n");

	// RR 유형: 10 -> 20 -> 30 순서로 삽입
	Node* rr = NULL;
	rr = insertNode(rr, 10);
	rr = insertNode(rr, 20);
	rr = insertNode(rr, 30);
	printf("RR: ");
	preorder(rr);
	printf("\n");

	// LR 유형: 30 -> 10 -> 20 순서로 삽입
	Node* lr = NULL;
	lr = insertNode(lr, 30);
	lr = insertNode(lr, 10);
	lr = insertNode(lr, 20);
	printf("LR: ");
	preorder(lr);
	printf("\n");

	// RL 유형: 10 -> 30 -> 20 순서로 삽입
	Node* rl = NULL;
	rl = insertNode(rl, 10);
	rl = insertNode(rl, 30);
	rl = insertNode(rl, 20);
	printf("RL: ");
	preorder(rl);
	printf("\n");

	// 여러 값을 차례대로 삽입해도 모든 노드의 BF가 -1, 0, +1 범위로 유지됨
	Node* root = NULL;
	for (int i = 1; i <= 7; i++) {
		root = insertNode(root, i * 10);
	}
	printf("10~70: ");
	preorder(root);
	printf("\n");

	return 0;
}
