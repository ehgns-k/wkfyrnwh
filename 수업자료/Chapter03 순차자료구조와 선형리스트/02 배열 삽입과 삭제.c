#define _CRT_SECURE_NO_WARNINGS
#include <stdio.h>

#define MAX 5 //매크로 상수 정의

// 배열 삽입 함수
void insertArray(int list[], int* count, int value, int index) {

	// 배열이 가득 찬 경우
	if (*count == MAX) {
		printf("배열이 가득 찼습니다.\n");
		return;
	}

	// 현재 원소의 순서를 유지할 수 없는 위치인 경우
	if (index < 0 || index > *count) {
		printf("잘못된 삽입 위치 입니다.\n");
		return;
	}

	// 뒤의 원소를 뒤로 밀기 (처리 방향: 뒤 -> 앞)
	for (int i = *count - 1; i >= index; i--) {
		list[i + 1] = list[i];
	}

	list[index] = value;

	// length++
	(*count)++;
}

// 배열 삭제 함수
void deleteArray(int list[], int* count, int index) {

	// ⑦ 데이터가 하나도 없는 상태에서 삭제하려는 경우
	// 현재 배열의 원소의 개수가 0 일때
	if (*count == 0) {
		printf("배열이 비어 있습니다.\n");
		return;
	}

	// ⑥ 현재 데이터가 저장되어 있지 않은 위치를 입력한 경우
	// 0 > 삭제 인덱스 || 삭제 인덱스 >= 현재 배열의 원소의 개수 (삭제 불가)
	if (index < 0 || index >= *count) {
		printf("삭제할 수 없는 위치 입니다.\n");
		return;
	}

	// ⑧ 삭제할 위치 다음의 데이터 값을 한 칸씩 앞으로 복사 (처리 방향: 앞 -> 뒤)
	for (int i = index; i < *count - 1; i++) {
		list[i] = list[i + 1];
	}

	// ⑧ 배열의 현재 길이를 1 감소 (length--)
	(*count)--;
}

// ⑨ 현재 배열에 저장된 값을 인덱스 순서대로 출력하는 함수
void printArray(int list[], int count) {
	for (int i = 0; i < count; i++) {
		printf("[%d] %d\n", i, list[i]);
	}
}

// ① 크기가 5인 정수형 배열 선언 (int list[MAX];)
int main() {

	int list[MAX];
	int count = 0; // 현재 저장되어 있는 원소의 수

	int menu = 0;
	int value;
	int index;

	// ② 수행할 작업 입력 받기 (1 : 삽입 / 2 : 삭제 / -1 : 프로그램 종료)
	// ③ 삽입을 선택한 경우 삽입할 값과 삽입할 위치(인덱스) 입력
	// ④ 삭제를 선택한 경우 삭제할 위치(인덱스) 입력
	// ⑤ 삽입 또는 삭제에 필요한 값들을 각각의 함수로 전달하여 호출
	while (menu != -1) {
		printf("1: 삽입 / 2: 삭제 / -1: 종료\n");
		printf("선택: ");
		scanf("%d", &menu);

		switch (menu) {
			case 1:
				// 삽입할 값 입력
				printf("삽입할 값: ");
				scanf("%d", &value);
				// 삽입할 위치 입력
				printf("삽입할 위치: ");
				scanf("%d", &index);
				// 삽입함수 실행
				insertArray(list, &count, value, index);

				break;

			case 2:
				// 삭제할 위치 입력
				printf("삭제할 위치: ");
				scanf("%d", &index);
				// 삭제함수 실행
				deleteArray(list, &count, index);
				break;

			case -1:
				// 종료
				break;

			default:
				// 잘못된 입력
				printf("잘못된 입력 입니다.\n");
				break;
		}

		// ⑨ 삽입 또는 삭제 후 printArray() 함수를 통해 현재 배열에 저장된 값을 인덱스 순서대로 출력
		if (menu == 1 || menu == 2) {
			printArray(list, count);
		}
		printf("\n");
	}

	return 0;
}
