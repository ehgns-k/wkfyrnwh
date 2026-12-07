#include <stdio.h>

// 배열 출력 함수
void printArray(int arr[], int n) {
	for (int i = 0; i < n; i++) {
		printf("%d ", arr[i]);
	}
	printf("\n");
}

// 선택 정렬 (오름차순)
void selectionSort(int arr[], int n) {

	// ① 정렬할 배열의 범위 설정: i = 0 ; i < n - 1 (마지막 원소는 자동 정렬)
	for (int i = 0; i < n - 1; i++) {

		// ② 탐색 시작 지점을 최솟값으로 설정
		int minIdx = i;

		// ③ 안쪽 루프로 최솟값 탐색: j = i + 1 ; j < n
		for (int j = i + 1; j < n; j++) {
			if (arr[j] < arr[minIdx]) {
				minIdx = j;
			}
		}

		// ④ 최솟값 데이터 교환하기
		// 1) temp에 i 값 넣기
		int temp = arr[i];

		// 2) arr[i] 위치에 arr[minIdx] 값 넣기
		arr[i] = arr[minIdx];

		// 3) arr[minIdx] 위치에 temp 값 넣기
		arr[minIdx] = temp;

		printf("%d회전: ", i + 1);
		printArray(arr, n);
	}
}

int main() {

	int arr[3] = {29, 10, 14};
	int n = 3;

	printf("정렬 전: ");
	printArray(arr, n);

	selectionSort(arr, n);

	printf("정렬 후: ");
	printArray(arr, n);

	return 0;
}
