#include <stdio.h>
#include <stdlib.h>

// 이중연결리스트 노드 구조체 정의
// prev는 이전 노드, next는 다음 노드를 가리킴
typedef struct Node {
	struct Node* prev;
	int data;
	struct Node* next;
} Node;


// 새로운 노드를 생성하는 함수
Node* createNode(int data) {
	Node* newNode = (Node*)malloc(sizeof(Node));
	newNode->prev = NULL;
	newNode->data = data;
	newNode->next = NULL;
	return newNode;
}

// 맨 앞에 노드를 삽입하는 함수
void insertFront(Node** head, int data) {
	Node* newNode = createNode(data);

	// ① 빈 리스트에 삽입
	if (*head == NULL) {
		// 1. head를 newNode와 연결
		*head = newNode;
		return;
	}

	// ② 맨 앞에 삽입
	// 1. newNode의 다음 노드를 기존 첫 번째 노드와 연결
	newNode->next = *head;

	// 2. 기존 첫 번째 노드의 이전 노드를 newNode와 연결
	(*head)->prev = newNode;

	// 3. head가 newNode를 가리키도록 변경
	*head = newNode;
}

// 특정 노드 뒤에 삽입하는 함수
void insertAfter(Node* head, int target, int data) {
	Node* curr = head;

	// target 값을 가진 노드 탐색
	while (curr != NULL && curr->data != target) {
		curr = curr->next;
	}

	if (curr == NULL) {
		printf("%d 값을 가진 노드를 찾지 못했습니다.\n", target);
		return;
	}

	Node* newNode = createNode(data);

	// ③ 특정 노드 뒤에 삽입(중간)
	if (curr->next != NULL) {
		// 1. newNode의 prev 연결
		newNode->prev = curr;

		// 2. newNode의 next 연결
		newNode->next = curr->next;

		// 3. target 다음 노드의 prev 수정
		curr->next->prev = newNode;

		// 4. target의 next 수정
		curr->next = newNode;
	}
	// ④ 특정 노드 뒤에 삽입(맨 뒤)
	else {
		// 1. newNode의 prev 연결
		newNode->prev = curr;

		// 2. newNode의 next 연결
		newNode->next = curr->next;

		// 3. 마지막 노드의 next 연결
		curr->next = newNode;
	}
}

// 앞에서 뒤로 출력
void printList(Node* head) {
	Node* curr = head;

	while (curr != NULL) {
		printf("%d ", curr->data);
		curr = curr->next;
	}
	printf("\n");
}

// 뒤에서 앞으로 출력 (양방향 탐색)
void printReverse(Node* head) {
	if (head == NULL) {
		return;
	}

	// 마지막 노드까지 이동
	Node* curr = head;
	while (curr->next != NULL) {
		curr = curr->next;
	}

	// prev를 따라 앞으로 이동
	while (curr != NULL) {
		printf("%d ", curr->data);
		curr = curr->prev;
	}
	printf("\n");
}

int main() {

	Node* head = NULL;

	// 빈 리스트에 삽입
	insertFront(&head, 20);
	printList(head);

	// 맨 앞에 삽입
	insertFront(&head, 10);
	printList(head);

	// 맨 뒤에 삽입 (20 뒤에 40 삽입)
	insertAfter(head, 20, 40);
	printList(head);

	// 중간에 삽입 (20 뒤에 30 삽입)
	insertAfter(head, 20, 30);
	printList(head);

	// 역방향 출력
	printReverse(head);

	return 0;
}
