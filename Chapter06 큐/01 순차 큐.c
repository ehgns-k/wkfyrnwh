#include <stdio.h>

#define MAX 3 //매크로 상수 정의

// ① 공백 큐 생성
int queue[MAX];
int front = 0;  // 가장 먼저 나갈 데이터 위치
int rear = -1;  // 가장 최근에 들어온 데이터 위치

// 삽입: enQueue (rear에서 이루어짐)
void enQueue(int data) {

	// rear가 배열의 끝(n-1)이면 포화 상태로 인식
	if (rear == MAX - 1) {
		printf("큐가 가득 찼습니다.\n");
		return;
	}

	rear++;
	queue[rear] = data;
}

// 삭제: deQueue (front에서 이루어짐)
int deQueue() {

	// front가 rear보다 크면 비어 있는 상태
	if (front > rear) {
		printf("큐가 비어 있습니다.\n");
		return -1;
	}

	int data = queue[front];
	front++;
	return data;
}

// 큐에 들어 있는 데이터 출력
void print() {
	for (int i = front; i <= rear; i++) {
		printf("%d ", queue[i]);
	}
	printf("\n");
}

int main() {

	// ② ③ 원소 삽입 (rear++)
	enQueue(10);
	enQueue(20);
	enQueue(30);
	print();

	// ④ 원소 삭제 (front++)
	printf("deQueue: %d\n", deQueue());
	printf("deQueue: %d\n", deQueue());
	printf("deQueue: %d\n", deQueue());

	printf("front: %d, rear: %d\n", front, rear);

	// 순차 큐의 잘못된 포화 상태 인식
	// 앞부분에 빈 자리가 있지만 rear = n-1 이므로 삽입 불가
	enQueue(40);

	return 0;
}
