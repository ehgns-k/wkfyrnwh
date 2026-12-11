#include <stdio.h>
#include <stdlib.h>  // malloc() 함수를 사용하기 위해 필요한 헤더 파일

// 노드 구조체 정의
typedef struct Node {
	int data;
	struct Node* next;
} Node;


// 맨 앞에 노드를 삽입하는 함수
void insertFront(Node** head, int data) {

	// ④ 새로운 노드를 동적으로 생성
	Node* newNode = (Node*)malloc(sizeof(Node));

	// ⑤ 새 노드에 데이터 저장
	newNode->data = data;

	// ⑥ 새 노드가 기존 첫 번째 노드를 가리키도록 연결
	newNode->next = *head;

	// ⑦ head가 새 노드를 가리키도록 변경
	*head = newNode;
}

void deleteNode(Node** head, int data) {

	// 현재 노드의 이전 노드를 가리키는 포인터
	Node* prev = NULL;

	// 현재 탐색 중인 노드를 가리키는 포인터
	// 첫 번째 노드부터 탐색 시작
	Node* curr = *head;

	// 현재 노드가 존재하는 동안 반복
	while (curr != NULL) {

		// 현재 노드의 데이터가 삭제할 데이터와 일치하는 경우
		if (curr->data == data) {

			// 이전 노드가 없다면 첫 번째 노드를 삭제하는 경우
			if (prev == NULL)

				// head가 삭제할 노드의 다음 노드를 가리키도록 변경
				*head = curr->next;

			// 첫 번째 노드가 아닌 노드를 삭제하는 경우
			else

				// 이전 노드와 삭제할 노드의 다음 노드를 연결
				prev->next = curr->next;

			// 삭제할 노드의 동적 할당 메모리 해제
			free(curr);

			// 삭제가 완료되었으므로 함수 종료
			return;
		}

		// 다음 노드로 이동하기 전에 현재 노드의 주소를 저장
		// 이전 노드의 주소를 잃어버리지 않도록 함
		prev = curr;

		// 현재 노드를 다음 노드로 이동
		curr = curr->next;
	}
}

// 출력 함수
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

	// 10 -> 20 -> 30 -> 40 -> 50 연결리스트 생성
	insertFront(&head, 50);
	insertFront(&head, 40);
	insertFront(&head, 30);
	insertFront(&head, 20);
	insertFront(&head, 10);
	printList(head);

	// 맨 앞 노드 삭제
	deleteNode(&head, 10);
	printList(head);

	// 중간 노드 삭제
	deleteNode(&head, 30);
	printList(head);

	// 마지막 노드 삭제
	deleteNode(&head, 50);
	printList(head);

	// 없는 데이터 삭제: 리스트가 바뀌지 않는다
	deleteNode(&head, 99);
	printList(head);

	return 0;
}
