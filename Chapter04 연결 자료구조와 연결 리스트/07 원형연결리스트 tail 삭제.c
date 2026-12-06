#include <stdio.h>
#include <stdlib.h>

// 노드 구조체 정의
typedef struct Node {
	int data;
	struct Node* next;
} Node;


// [tail] 마지막 위치에 노드를 삽입하는 함수
void insertLast(Node** tail, int data) {
	Node* newNode = (Node*)malloc(sizeof(Node));
	newNode->data = data;

	if (*tail == NULL) {
		*tail = newNode;
		newNode->next = newNode;
		return;
	}

	newNode->next = (*tail)->next;
	(*tail)->next = newNode;
	*tail = newNode;
}

// [tail] 특정 데이터를 가진 노드를 삭제하는 함수
void deleteNode(Node** tail, int target) {
	if (*tail == NULL) {
		printf("리스트가 비어 있습니다.\n");
		return;
	}

	// prev는 curr의 바로 이전 노드
	// 첫 번째 노드의 이전 노드는 마지막 노드(tail)
	Node *prev = *tail;
	Node *curr = (*tail)->next;

	do {
		if (curr->data == target) {

			// ① 노드가 하나일 때 삭제하기
			if (curr->next == curr) {
				// 1. tail을 NULL로 만들기
				*tail = NULL;
			}
			// ② 첫 번째 노드를 삭제할 때
			else if (curr == (*tail)->next) {
				// 1. 마지막 노드의 next를 삭제할 노드의 다음 노드와 연결
				(*tail)->next = curr->next;
			}
			// ④ 마지막 노드 삭제
			else if (curr == *tail) {
				// 1. 삭제할 노드의 이전 노드와 첫 번째 노드 연결
				prev->next = curr->next;
				// 2. 삭제할 노드의 이전 노드와 tail 연결
				*tail = prev;
			}
			// ③ 중간 노드를 삭제할 때
			else {
				// 1. 삭제할 노드의 이전 노드와 다음 노드 연결
				prev->next = curr->next;
			}

			// 메모리 해제
			free(curr);
			return;
		}

		prev = curr;
		curr = curr->next;
	} while (curr != (*tail)->next);

	printf("%d 값을 가진 노드를 찾지 못했습니다.\n", target);
}

// [tail] 원형연결리스트에서의 출력
void printList(Node* tail) {
	if (tail == NULL) {
		printf("NULL\n");
		return;
	}

	Node *curr = tail->next;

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
	insertLast(&tail, 50);
	printList(tail);

	// 첫 번째 노드 삭제
	deleteNode(&tail, 20);
	printList(tail);

	// 중간 노드 삭제
	deleteNode(&tail, 40);
	printList(tail);

	// 마지막 노드 삭제
	deleteNode(&tail, 50);
	printList(tail);

	// 노드가 하나일 때 삭제
	deleteNode(&tail, 30);
	printList(tail);

	// 빈 리스트에서 삭제
	deleteNode(&tail, 10);

	return 0;
}
