#include <stdio.h>
#include <stdlib.h>

// 노드 구조체 정의
typedef struct Node {
	int data;
	struct Node* left;
	struct Node* right;
} Node;


// ③ createNode(data) 함수 실행 -> ④ newNode의 주소값 반환
Node* createNode(int data) {
	Node* newNode = malloc(sizeof(Node));

	newNode->data = data;
	newNode->left = NULL;
	newNode->right = NULL;

	return newNode;
}

// ② insertNode() 함수 실행
// 1. 트리가 비어 있으면 새로운 노드를 생성한다.
// 2. 삽입할 값이 현재 노드보다 작으면 왼쪽으로 이동한다.
// 3. 삽입할 값이 현재 노드보다 크면 오른쪽으로 이동한다.
// 4. 자식 노드가 없는 위치에 새로운 노드를 삽입한다.
// 5. 중복 데이터는 삽입하지 않는다. (같은 값이면 아무것도 하지 않고 root 반환)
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

// ① main 함수에서 삽입 함수 호출
// ⑤ main()으로 복귀하여 root에 노드의 주소를 저장
int main() {
	Node* root = NULL;

	root = insertNode(root, 50);
	root = insertNode(root, 30);
	root = insertNode(root, 70);

	return 0;
}
