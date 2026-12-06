#include <stdio.h>
#include <stdlib.h>

// 노드 구조체 정의
typedef struct Node {
	int data;
	struct Node* next;
} Node;


// 첫 번째 위치에 노드를 삽입하는 함수
void insertFront(Node** head, int data) {
	Node* newNode = (Node*)malloc(sizeof(Node));
	newNode->data = data;

	// ① 처음으로 노드를 삽입할 때
	if (*head == NULL) {
		// 1. 새 노드의 next가 자기 자신을 가리키게 함
		newNode->next = newNode;
		// 2. head가 새 노드를 가리키게 함
		*head = newNode;
		return;
	}

	// ② 리스트에 노드가 있을 때 첫 번째 위치에 노드 삽입
	// 1. 마지막 노드 찾기
	Node *curr = *head;
	while (curr->next != *head) {
		curr = curr->next;
	}

	// 2. 새 노드를 기존 head 앞에 배치
	newNode->next = *head;

	// 3. 마지막 노드의 연결을 새 노드로 변경
	curr->next = newNode;

	// 4. head 포인터를 새 노드로 이동
	// ※ 기존 연결을 먼저 보존하고, head 변경은 마지막에
	*head = newNode;
}

// 마지막 위치에 노드를 삽입하는 함수
void insertLast(Node** head, int data) {
	Node* newNode = (Node*)malloc(sizeof(Node));
	newNode->data = data;

	// ① 처음으로 노드를 삽입할 때
	if (*head == NULL) {
		newNode->next = newNode;
		*head = newNode;
		return;
	}

	// ③ 리스트에 노드가 있을 때 마지막 위치에 노드 삽입
	// 1. 마지막 노드 찾기
	Node *curr = *head;
	while (curr->next != *head) {
		curr = curr->next;
	}

	// 2. 새 노드를 첫 번째 노드와 연결
	newNode->next = *head;

	// 3. 기존 마지막 노드를 새 노드와 연결
	curr->next = newNode;
}

// 원형연결리스트의 출력
// NULL이 존재하지 않으므로 다시 첫 번째 노드로 돌아왔는지를 기준으로 반복 종료
void printList(Node* head) {
	if (head == NULL) {
		printf("NULL\n");
		return;
	}

	Node *curr = head;

	do {
		printf("%d ", curr->data);
		curr = curr->next;
	} while (curr != head);

	printf("\n");
}

int main() {

	Node* head = NULL;

	insertLast(&head, 20);
	insertLast(&head, 30);
	insertLast(&head, 40);
	printList(head);

	// 첫 번째 위치에 10 삽입
	insertFront(&head, 10);
	printList(head);

	// 마지막 위치에 50 삽입
	insertLast(&head, 50);
	printList(head);

	// 마지막 노드의 next가 첫 번째 노드를 가리키는지 확인
	Node *curr = head;
	while (curr->next != head) {
		curr = curr->next;
	}
	printf("%d -> %d\n", curr->data, curr->next->data);

	return 0;
}
