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

// 특정 데이터를 가진 노드를 삭제하는 함수
// 맨 앞 노드를 삭제하면 head가 바뀌므로 &head(이중 포인터)를 전달
void deleteNode(Node** head, int target) {

	// prev는 항상 curr의 바로 이전 노드를 가리킴
	struct Node* prev = NULL;
	struct Node* curr = *head;

	// ① 삭제할 노드 찾기
	while (curr != NULL) {

		if (curr->data == target) {

			// ② 삭제할 노드의 이전 노드와 다음 노드를 연결
			if (prev == NULL) {
				// 맨 앞 노드를 삭제할 때: head를 삭제할 노드의 다음 노드로 연결
				*head = curr->next;
			}
			else {
				// 중간 노드, 마지막 노드를 삭제할 때
				prev->next = curr->next;
			}

			// ③ 삭제할 노드를 메모리에서 해제
			free(curr);
			return;
		}

		// prev를 현재 curr 위치로 이동한 후 curr를 다음 노드로 이동
		prev = curr;
		curr = curr->next;
	}

	printf("%d 값을 가진 노드를 찾지 못했습니다.\n", target);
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

	// 없는 데이터 삭제
	deleteNode(&head, 99);

	return 0;
}
