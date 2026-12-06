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

int main() {

	// ② 연결리스트의 시작을 가리키는 head를 NULL로 초기화
	Node* head = NULL;

	// ③ head의 주소와 삽입할 데이터를 삽입 함수에 전달
	insertFront(&head, 30);

	// ⑧ 같은 방법으로 20, 10을 차례대로 삽입
	insertFront(&head, 20);
	insertFront(&head, 10);

	// ⑨ 연결리스트 순회 및 출력
	Node* current = head;

	while (current != NULL) {
		printf("%d ", current->data);
		current = current->next;
	}

	return 0;

}
