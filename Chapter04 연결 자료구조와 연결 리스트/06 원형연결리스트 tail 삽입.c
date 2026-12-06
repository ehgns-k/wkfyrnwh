#include <stdio.h>
#include <stdlib.h>

// 노드 구조체 정의
typedef struct Node {
	int data;
	struct Node* next;
} Node;


// [tail] 첫 번째 위치에 노드를 삽입하는 함수
// tail->next가 첫 번째 노드이므로 마지막 노드를 탐색하지 않아도 됨
void insertFront(Node** tail, int data) {
	Node* newNode = (Node*)malloc(sizeof(Node));
	newNode->data = data;

	// ① 처음으로 노드를 삽입할 때
	if (*tail == NULL) {
		// 1. tail을 newNode와 연결
		*tail = newNode;
		// 2. newNode가 스스로를 가리켜 원형으로 만듦
		newNode->next = newNode;
		return;
	}

	// ② 리스트에 노드가 있을 때 첫 번째 위치에 노드 삽입
	// 1. 새 노드와 기존의 첫 번째 노드를 연결
	newNode->next = (*tail)->next;

	// 2. 마지막 노드를 새 노드와 연결(원형)
	(*tail)->next = newNode;
}

// [tail] 마지막 위치에 노드를 삽입하는 함수
void insertLast(Node** tail, int data) {
	Node* newNode = (Node*)malloc(sizeof(Node));
	newNode->data = data;

	// ① 처음으로 노드를 삽입할 때
	if (*tail == NULL) {
		*tail = newNode;
		newNode->next = newNode;
		return;
	}

	// ③ 리스트에 노드가 있을 때 마지막 위치에 노드 삽입
	// 1. 새 노드와 첫 번째 노드 연결
	newNode->next = (*tail)->next;

	// 2. 기존 마지막 노드와 새 노드 연결
	(*tail)->next = newNode;

	// 3. tail을 새 노드로 변경
	*tail = newNode;
}

// [tail] 원형연결리스트에서의 출력
void printList(Node* tail) {
	if (tail == NULL) {
		printf("NULL\n");
		return;
	}

	// 1. 첫 번째 노드부터 출력을 시작하기 위해 curr이 첫 번째 노드를 가리키게 함
	Node *curr = tail->next;

	// 2. 처음 출발했던 첫 번째 노드로 다시 돌아오면 종료 => do-while 문 사용
	do {
		printf("%d ", curr->data);
		curr = curr->next;
	} while (curr != tail->next);
	printf("(다시 head로)\n");
}

int main() {

	Node* tail = NULL;

	insertLast(&tail, 20);
	insertLast(&tail, 30);
	insertLast(&tail, 40);
	printList(tail);

	// 첫 번째 위치에 10 삽입
	insertFront(&tail, 10);
	printList(tail);

	// 마지막 위치에 50 삽입
	insertLast(&tail, 50);
	printList(tail);

	// tail은 마지막 노드, tail->next는 첫 번째 노드
	printf("tail: %d\n", tail->data);
	printf("tail->next: %d\n", tail->next->data);

	return 0;
}
