#include <stdio.h>

// 배열 출력 함수
void printArray(int arr[], int n) {
	for (int i = 0; i < n; i++) {
		printf("%d ", arr[i]);
	}
	printf("\n");
}

// 버블 정렬 (오름차순)
void bubbleSort(int arr[], int n) {

	// 데이터가 n개일 경우 최대 n-1회전 수행
	for (int i = 0; i < n - 1; i++) {

		// 정렬된 뒤쪽 부분은 제외: 비교는 n-1-i번
		for (int j = 0; j < n - 1 - i; j++) {

			// 앞의 값이 더 크면 교환
			if (arr[j] > arr[j + 1]) {
				// ① arr[j] 값을 temp에 복사
				int temp = arr[j];

				// ② arr[j+1] 값을 arr[j]에 복사
				arr[j] = arr[j + 1];

				// ③ temp 값을 arr[j+1]에 복사
				arr[j + 1] = temp;
			}
		}

		printf("%d회전: ", i + 1);
		printArray(arr, n);
	}
}

int main() {

	int arr[5] = {5, 3, 8, 4, 2};
	int n = 5;

	printf("정렬 전: ");
	printArray(arr, n);

	bubbleSort(arr, n);

	printf("정렬 후: ");
	printArray(arr, n);

	return 0;
}
