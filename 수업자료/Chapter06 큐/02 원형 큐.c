#include <stdio.h>

#define MAX 5

// 큐의 데이터를 저장하는 배열
int queue[MAX];

// 첫 번째 유효한 데이터의 바로 이전 위치
int front = 0;

// 마지막으로 삽입된 데이터의 위치
int rear = 0;

// 큐의 공백 상태 확인
int isEmpty() {

	// front와 rear의 위치가 같으면 공백 상태
	return front == rear;
}

// 큐의 포화 상태 확인
int isFull() {

	// rear의 다음 위치가 front와 같으면 포화 상태
	// 공백 상태와 포화 상태를 구분하기 위해
	// 배열의 한 공간은 항상 비워 둠
	return (rear + 1) % MAX == front;
}

// 큐의 삽입 연산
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

// 큐의 삭제 연산
int dequeue() {

	// 큐가 비어 있는지 확인
	if (isEmpty())

		// 삭제할 데이터가 없으므로 -1 반환
		return -1;

	// front를 다음 위치로 이동
	// 나머지 연산을 이용하여 인덱스를 순환시킴
	front = (front + 1) % MAX;

	// 이동한 front 위치의 데이터를 반환
	return queue[front];
}

// 큐에 들어 있는 데이터 출력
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
	enqueue(40);
	print();

	// 가득 찬 상태에서 삽입 시도
	enqueue(50);

	printf("dequeue: %d\n", dequeue());
	printf("dequeue: %d\n", dequeue());
	print();

	// 앞부분의 빈 자리를 다시 사용 (순차 큐의 문제점 해결)
	enqueue(50);
	enqueue(60);
	print();

	printf("front: %d, rear: %d\n", front, rear);

	return 0;
}
