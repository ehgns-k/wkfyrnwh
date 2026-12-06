#include <stdio.h>

#define MAX 4 //매크로 상수 정의

// 0. 필요한 변수
// 1차원 배열을 사용하면서 논리적으로 배열의 처음과 끝이 연결되어 있다고 가정
int queue[MAX];
int front = 0;
int rear = 0;

// 1. isEmpty: 큐가 비어 있는 상태인지 판단
int isEmpty() {
	return front == rear;
}

// 2. isFull: 큐가 가득 찼는지 확인
// 공백 상태와 구분하기 위해 한 칸을 비워 두므로 최대 MAX - 1개 저장
int isFull() {
	return (rear + 1) % MAX == front;
}

// 3. enqueue (삽입)
void enqueue(int data) {

	// 큐가 가득 찼는지 확인
	if (isFull()) {
		printf("큐가 가득 찼습니다.\n");
		return;
	}

	// rear를 한 칸 이동 (원형 이동)
	rear = (rear + 1) % MAX;

	// 해당 위치에 데이터 저장
	queue[rear] = data;
}

// 4. dequeue (삭제)
int dequeue() {

	// 비어 있는지 확인
	if (isEmpty()) {
		printf("큐가 비어 있습니다.\n");
		return -1;
	}

	// front 한 칸 이동
	front = (front + 1) % MAX;

	// 데이터 반환
	return queue[front];
}

// 5. print 함수: 큐에 들어 있는 데이터 출력
void print() {
	int i = front;

	while (i != rear) {
		i = (i + 1) % MAX;
		printf("%d ", queue[i]);
	}
	printf("\n");
}

int main() {

	enqueue(10);
	enqueue(20);
	enqueue(30);
	print();

	// 가득 찬 상태에서 삽입 시도
	enqueue(40);

	printf("dequeue: %d\n", dequeue());
	printf("dequeue: %d\n", dequeue());
	print();

	// 앞부분의 빈 자리를 다시 사용 (순차 큐의 문제점 해결)
	enqueue(40);
	enqueue(50);
	print();

	printf("front: %d, rear: %d\n", front, rear);

	return 0;
}
