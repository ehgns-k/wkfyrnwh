#define _CRT_SECURE_NO_WARNINGS
#include <stdio.h>

#define MAX 5 //매크로 상수 정의

// 배열 삽입 함수
// 필요한 값: ① 데이터를 저장하고 있는 배열 ② 현재 저장되어 있는 원소의 수 ③ 사용자가 입력한 삽입 값 ④ 사용자가 입력한 삽입 위치
void insertArray(int list[], int* count, int value, int index) {

	// ⑥ 배열이 가득 찬 경우 메시지 출력
	if (*count == MAX) {
		printf("배열이 가득 찼습니다.\n");
		return;
	}

	// ④ 현재 원소의 순서를 유지할 수 없는 위치인 경우 메시지 출력
	// 삽입 가능한 위치: 0 <= 삽입 위치 <= 현재 원소 수
	if (index < 0 || index > *count) {
		printf("잘못된 삽입 위치 입니다.\n");
		return;
	}

	// ⑤ 삽입할 위치부터 뒤에 있는 원소들을 마지막 원소부터 역순으로 한 칸씩 뒤로 이동
	for (int i = *count - 1; i >= index; i--) {
		list[i + 1] = list[i];
	}

	// ⑤ 이동이 끝나면 삽입 위치에 새로운 값 저장
	list[index] = value;

	// ⑤ 현재 원소 수 1 증가
	(*count)++;
}

// ① 크기가 5인 정수형 배열 선언 (int list[MAX];)
int main() {

	int list[MAX];
	int count = 0; // 현재 저장되어 있는 원소의 수

	int value; // 삽입할 값
	int index; // 삽입할 위치

	// ② 삽입할 값과 삽입할 위치를 입력 받기 (삽입 값이 -1일 경우 입력 종료)
	while (1) {
		printf("삽입할 값: ");
		scanf("%d", &value);

		if (value == -1) {
			break;
		}

		printf("삽입할 위치: ");
		scanf("%d", &index);

		// ③ 삽입에 필요한 값들을 전달하여 삽입 함수 호출
		insertArray(list, &count, value, index);

		// ⑦ 삽입 후 현재 배열의 값을 순서대로 출력
		for (int i = 0; i < count; i++) {
			printf("%d ", list[i]);
		}
		printf("\n");
	}

	return 0;
}
