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

// 특정 데이터 뒤에 노드를 삽입하는 함수
// head 자체를 변경할 필요 없이 target 노드의 next만 변경하면 되기 때문에 struct Node *head만 전달
// ⑥ 현재 노드를 가리키는 curr을 선언하고 head가 가리키는 첫 번째 노드부터 탐색 시작
// ⑦ curr이 NULL이 될 때까지 이동하며 target 값을 가진 노드 탐색
// ⑧ ~ ⑪ target을 가진 노드를 찾으면 새 노드를 생성하여 curr 뒤에 연결
// ⑫ 삽입이 완료되면 함수를 종료하고 main() 함수로 돌아감
// ※ 연결리스트의 끝까지 탐색했는데 값을 찾지 못하면 안내 메시지 출력
void insertAfterValue(struct Node *head, int target, int newData) {
	Node* curr = head;

	while (curr != NULL) {

		if (curr->data == target) {
			// 새 노드 생성
			struct Node *newNode = malloc(sizeof(struct Node));

			// 새 노드에 데이터 저장
			newNode->data = newData;

			// 새 노드를 기존 다음 노드와 연결
			newNode->next = curr->next;

			// 현재 노드를 새 노드와 연결
			curr->next = newNode;

			return;
		}

		curr = curr->next;
	}

	printf("%d 값을 가진 노드를 찾지 못했습니다.\n", target);
}

// 출력 함수
void printList(struct Node *head) {

	// ⑭ 현재 노드를 가리키는 curr을 선언하고 head부터 탐색 시작
	struct Node *curr = head;

	// ⑮ curr이 NULL이 될 때까지 현재 노드의 데이터를 출력하고 다음 노드로 이동
	while (curr != NULL) {
		printf("%d ", curr->data);
		curr = curr->next;
	}
	printf("\n");
}

int main() {

	// ② 연결리스트의 시작을 가리키는 head를 NULL로 초기화
	Node* head = NULL;

	// ③ 맨 앞 삽입 함수로 30, 20, 10을 차례대로 삽입해 10 -> 20 -> 30 연결리스트 생성
	insertFront(&head, 30);
	insertFront(&head, 20);
	insertFront(&head, 10);

	// ④ 삽입 전 데이터 출력
	printList(head);

	// ⑤ 찾을 값 20과 삽입할 값 25를 전달
	insertAfterValue(head, 20, 25);

	// ⑬ 삽입이 완료된 연결리스트 출력
	printList(head);

	// 맨 뒤에 삽입하는 경우 (30 뒤에 35 삽입)
	insertAfterValue(head, 30, 35);
	printList(head);

	// 찾는 값이 없는 경우
	insertAfterValue(head, 99, 100);

	return 0;
}
