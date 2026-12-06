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

// 더미 노드로 빈 리스트 만들기
// 더미 노드는 실제 데이터를 저장하지 않으므로 data 값은 사용하지 않음
void initList(Node** head, Node** tail) {
	*head = createNode(0);
	*tail = createNode(0);

	(*head)->next = *tail;
	(*tail)->prev = *head;
}

// curr 노드 뒤에 삽입하는 함수
// 더미 노드가 있으므로 빈 리스트, 맨 앞, 중간, 맨 뒤 삽입이 모두 같은 코드로 처리됨
void insertAfter(Node* curr, int data) {
	Node* newNode = createNode(data);

	newNode->prev = curr;
	newNode->next = curr->next;
	curr->next->prev = newNode;
	curr->next = newNode;
}

// curr 노드를 삭제하는 함수
// 첫 번째, 중간, 마지막 노드 삭제가 모두 같은 코드로 처리됨
void deleteNode(Node* curr) {
	curr->prev->next = curr->next;
	curr->next->prev = curr->prev;
	free(curr);
}

// 특정 데이터를 가진 노드를 찾는 함수
Node* findNode(Node* head, Node* tail, int target) {
	Node* curr = head->next;

	while (curr != tail) {
		if (curr->data == target) {
			return curr;
		}
		curr = curr->next;
	}

	return NULL;
}

// 출력 함수 (첫 번째 노드: head->next / 마지막 노드: tail->prev)
void printList(Node* head, Node* tail) {
	Node* curr = head->next;

	while (curr != tail) {
		printf("%d ", curr->data);
		curr = curr->next;
	}
	printf("\n");
}

int main() {

	Node* head;
	Node* tail;
	initList(&head, &tail);

	// ① 빈 리스트 삽입 / 맨 앞 삽입 (curr = head)
	insertAfter(head, 30);
	insertAfter(head, 10);
	printList(head, tail);

	// ② 특정 노드 뒤에 삽입(중간): 10 뒤에 20 삽입
	insertAfter(findNode(head, tail, 10), 20);
	printList(head, tail);

	// ② 특정 노드 뒤에 삽입(맨 뒤): tail->prev 뒤에 40 삽입
	insertAfter(tail->prev, 40);
	printList(head, tail);

	// 삭제: 첫 번째 노드
	deleteNode(findNode(head, tail, 10));
	printList(head, tail);

	// 삭제: 중간 노드
	deleteNode(findNode(head, tail, 30));
	printList(head, tail);

	// 삭제: 마지막 노드
	deleteNode(findNode(head, tail, 40));
	printList(head, tail);

	return 0;
}
