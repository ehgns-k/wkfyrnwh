#include <stdio.h>

#define MAX 100 //매크로 상수 정의

// 0. 필요한 변수
int stack[MAX];
int top = -1; // 가장 위 데이터의 위치 (비어 있으면 -1)

// 1. push 함수 (삽입)
void push(int data) {

	// 스택이 가득 찼는지 확인 (overflow 검사)
	if (top == MAX - 1) {
		printf("스택이 가득 찼습니다.\n");
		return;
	}

	// top 증가
	top++;

	// 데이터 저장
	stack[top] = data;
}

// 2. pop 함수 (삭제)
int pop() {

	// 스택이 비어 있는지 확인 (underflow 검사)
	if (top == -1) {
		printf("스택이 비어 있습니다.\n");
		return -1;
	}

	// top 위치의 값 저장
	int data = stack[top];

	// top 감소
	top--;

	// 저장한 값 반환
	return data;
}

// 3. peek 함수 (확인)
int peek() {

	// 스택이 비어 있는지 확인
	if (top == -1) {
		printf("스택이 비어 있습니다.\n");
		return -1;
	}

	// top 위치 값 반환 (삭제x)
	return stack[top];
}

// 4. print 함수
void print() {

	// top부터 0까지 출력
	for (int i = top; i >= 0; i--) {
		printf("[%d] %d\n", i, stack[i]);
	}
	printf("\n");
}

int main() {

	push(10);
	push(20);
	push(30);
	push(40);
	print();

	printf("peek: %d\n", peek());
	printf("pop: %d\n", pop());
	printf("pop: %d\n", pop());
	print();

	printf("pop: %d\n", pop());
	printf("pop: %d\n", pop());

	// 모든 데이터가 삭제된 후 삭제 시도
	pop();

	return 0;
}
