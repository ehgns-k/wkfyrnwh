#include <stdio.h>
#include <stdlib.h>

// 이중연결리스트 노드 구조체 정의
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

// 맨 뒤에 노드를 삽입하는 함수
void insertLast(Node** head, int data) {
	Node* newNode = createNode(data);

	if (*head == NULL) {
		*head = newNode;
		return;
	}

	Node* curr = *head;
	while (curr->next != NULL) {
		curr = curr->next;
	}

	newNode->prev = curr;
	curr->next = newNode;
}

// 특정 데이터를 가진 노드를 삭제하는 함수
// prev를 이용해 이전 노드에 바로 접근할 수 있으므로 prev 포인터를 따로 두지 않음
void deleteNode(Node** head, int target) {
	Node* curr = *head;

	// 삭제할 노드 탐색
	while (curr != NULL && curr->data != target) {
		curr = curr->next;
	}

	if (curr == NULL) {
		printf("%d 값을 가진 노드를 찾지 못했습니다.\n", target);
		return;
	}

	// ① 첫 번째 노드 삭제
	if (curr->prev == NULL) {
		// 1. head가 삭제할 노드의 다음 노드를 가리키도록 변경
		*head = curr->next;

		// 2. 다음 노드의 prev를 삭제할 노드의 이전 노드와 연결
		if (curr->next != NULL) {
			curr->next->prev = curr->prev;
		}
	}
	// ③ 마지막 노드 삭제
	else if (curr->next == NULL) {
		// 1. 이전 노드의 next를 NULL로 변경
		curr->prev->next = curr->next;
	}
	// ② 중간 노드 삭제
	else {
		// 1. 이전 노드의 next를 다음 노드와 연결
		curr->prev->next = curr->next;

		// 2. 다음 노드의 prev를 이전 노드와 연결
		curr->next->prev = curr->prev;
	}

	// 메모리 해제
	free(curr);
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

int main() {

	Node* head = NULL;

	insertLast(&head, 10);
	insertLast(&head, 20);
	insertLast(&head, 30);
	insertLast(&head, 40);
	insertLast(&head, 50);
	printList(head);

	// 첫 번째 노드 삭제
	deleteNode(&head, 10);
	printList(head);

	// 중간 노드 삭제
	deleteNode(&head, 30);
	printList(head);

	// 마지막 노드 삭제
	deleteNode(&head, 50);
	printList(head);

	// 없는 데이터 삭제
	deleteNode(&head, 99);

	return 0;
}
