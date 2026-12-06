#include <stdio.h>

// 배열 출력 함수
void printArray(int arr[], int n) {
	for (int i = 0; i < n; i++) {
		printf("%d ", arr[i]);
	}
	printf("\n");
}

// 개선된 버블 정렬 (오름차순)
// 한 회전 동안 데이터 교환이 한 번도 발생하지 않았다면 정렬을 종료
void bubbleSort(int arr[], int n) {

	for (int i = 0; i < n - 1; i++) {

		// 교환 여부를 저장하는 변수 (0: 교환 없음, 1: 교환 발생)
		int swapped = 0;

		for (int j = 0; j < n - 1 - i; j++) {
			if (arr[j] > arr[j + 1]) {
				int temp = arr[j];
				arr[j] = arr[j + 1];
				arr[j + 1] = temp;

				swapped = 1;
			}
		}

		printf("%d회전: ", i + 1);
		printArray(arr, n);

		// 교환이 한 번도 없었다면 이미 정렬된 상태
		if (swapped == 0) {
			break;
		}
	}
}

int main() {

	// 이미 정렬된 배열: 1회전에서 바로 종료
	int arr1[5] = {1, 2, 3, 4, 5};

	printf("정렬 전: ");
	printArray(arr1, 5);
	bubbleSort(arr1, 5);
	printf("\n");

	// 거의 정렬된 배열: 2회전에서 종료
	int arr2[5] = {2, 1, 3, 4, 5};

	printf("정렬 전: ");
	printArray(arr2, 5);
	bubbleSort(arr2, 5);

	return 0;
}
