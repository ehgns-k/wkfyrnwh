#include <stdio.h>

#define SIZE 8

// 병합 과정에서 정렬된 원소를 임시로 저장하는 배열 (모든 재귀 호출이 같은 배열을 쓰도록 전역 변수)
int temp[SIZE];

// 배열 출력 함수
void printArray(int arr[], int n) {
	for (int i = 0; i < n; i++) {
		printf("%d ", arr[i]);
	}
	printf("\n");
}

// 정렬된 두 영역 arr[low ~ mid], arr[mid + 1 ~ high]를 하나로 병합
void merge(int arr[], int low, int mid, int high) {

	// ① 탐색 및 저장 인덱스 초기화
	// i: 왼쪽 영역에서 비교할 원소, j: 오른쪽 영역에서 비교할 원소, k: 임시 배열에 저장할 위치
	int i = low;
	int j = mid + 1;
	int k = low;

	// ② 두 영역에 비교할 원소가 모두 남아 있는 동안 반복
	while (i <= mid && j <= high) {

		// ③ 두 영역의 원소를 비교하여 더 작은 원소를 임시 배열에 저장
		if (arr[i] <= arr[j]) {
			temp[k++] = arr[i++];
		}
		else {
			temp[k++] = arr[j++];
		}
	}

	// ④ 왼쪽 영역에 남은 원소 처리
	while (i <= mid) {
		temp[k++] = arr[i++];
	}

	// ⑤ 오른쪽 영역에 남은 원소 처리
	while (j <= high) {
		temp[k++] = arr[j++];
	}

	// ⑥ 임시 배열을 원본 배열에 복사 (현재 병합 대상인 low ~ high만)
	for (int t = low; t <= high; t++) {
		arr[t] = temp[t];
	}
}

// 병합 정렬
void mergeSort(int arr[], int low, int high) {

	// ① 정렬 대상 영역에 원소가 2개 이상일 때만 정렬
	if (low < high) {

		// ② 중간 인덱스 계산
		int mid = low + (high - low) / 2;

		// ③ 왼쪽 영역 재귀 호출
		mergeSort(arr, low, mid);

		// ④ 오른쪽 영역 재귀 호출
		mergeSort(arr, mid + 1, high);

		// ⑤ 정렬된 두 영역 병합
		merge(arr, low, mid, high);
	}
}

int main() {

	int arr[SIZE] = {50, 80, 20, 90, 40, 10, 30, 60};
	int n = SIZE;

	printf("정렬 전: ");
	printArray(arr, n);

	mergeSort(arr, 0, n - 1);

	printf("정렬 후: ");
	printArray(arr, n);

	return 0;
}
