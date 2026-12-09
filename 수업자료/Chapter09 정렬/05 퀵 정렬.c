#include <stdio.h>

// 배열 출력 함수
void printArray(int arr[], int n) {
	for (int i = 0; i < n; i++) {
		printf("%d ", arr[i]);
	}
	printf("\n");
}

// 두 원소의 값 교환
void swap(int* a, int* b) {
	int temp = *a;
	*a = *b;
	*b = temp;
}

// 배열 분할 및 피벗의 최종 인덱스 반환 (로무토 파티션, 마지막 원소가 피벗)
// low   : 정렬할 영역의 시작 인덱스
// high  : 정렬할 영역의 마지막 인덱스
// pivot : 분할의 기준값
// i     : 피벗보다 작은 원소가 저장된 영역의 마지막 인덱스
// j     : 현재 비교할 원소의 인덱스
int partition(int arr[], int low, int high) {

	// ① 피벗 선택 및 변수 초기화
	// 아직 피벗보다 작은 원소를 하나도 발견하지 않았으므로 i = low - 1
	int pivot = arr[high];
	int i = low - 1;

	// ② 피벗과 비교할 원소 선택
	// 마지막 원소는 피벗이므로 비교 대상에서 제외한다 (j <= high가 아닌 j < high)
	for (int j = low; j < high; j++) {

		// ③ 피벗보다 작은 원소 확인: i를 증가시킨 후 arr[i]와 arr[j]를 교환
		if (arr[j] < pivot) {
			i++;
			swap(&arr[i], &arr[j]);
		}
	}

	// ④ 피벗의 최종 위치 확정 후 반환
	// 작은 원소 영역의 바로 다음 위치인 i + 1에 피벗을 배치한다
	swap(&arr[i + 1], &arr[high]);
	return i + 1;
}

// 분할된 영역을 재귀적으로 정렬
void quickSort(int arr[], int low, int high) {

	// ① 재귀 호출 조건 확인: 원소가 2개 이상일 때만 정렬
	if (low < high) {

		// ② 분할 함수 호출, 피벗의 최종 인덱스를 p에 저장
		int p = partition(arr, low, high);

		// ③ 피벗을 제외한 왼쪽 영역과 오른쪽 영역 재귀 호출
		quickSort(arr, low, p - 1);
		quickSort(arr, p + 1, high);
	}
}

int main() {

	int arr[6] = {6, 2, 5, 1, 3, 4};
	int n = 6;

	printf("정렬 전: ");
	printArray(arr, n);

	quickSort(arr, 0, n - 1);

	printf("정렬 후: ");
	printArray(arr, n);

	return 0;
}
