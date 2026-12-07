#include <stdio.h>

// 배열 출력 함수
void printArray(int arr[], int n) {
	for (int i = 0; i < n; i++) {
		printf("%d ", arr[i]);
	}
	printf("\n");
}

// 삽입 정렬 (오름차순)
// i   : 정렬되지 않은 영역에서 선택할 원소의 인덱스
// j   : 정렬된 영역에서 비교할 원소의 인덱스
// key : 삽입할 원소를 임시로 저장하는 변수
void insertionSort(int arr[], int n) {

	// 2. 정렬할 원소 선택
	// 첫 번째 원소는 이미 정렬되어 있다고 가정하므로 인덱스 1부터 반복 (총 n-1회)
	for (int i = 1; i < n; i++) {

		// 3. 삽입할 원소 저장 및 비교 위치 설정
		int key = arr[i];
		int j = i - 1;

		// 4. 정렬된 영역의 원소와 비교
		// 배열의 범위를 벗어나지 않고(j >= 0), arr[j]가 key보다 큰 동안 반복
		while (j >= 0 && arr[j] > key) {

			// 5. key보다 큰 원소를 오른쪽으로 한 칸 이동
			arr[j + 1] = arr[j];

			// 그 다음 왼쪽 원소와 비교
			j--;
		}

		// 6. 반복문이 종료되면 알맞은 위치에 key 값 삽입
		arr[j + 1] = key;

		printf("%d회전: ", i);
		printArray(arr, n);
	}
}

int main() {

	int arr[7] = {3, 1, 4, 2, 5, 8, 9};
	int n = 7;

	printf("정렬 전: ");
	printArray(arr, n);

	insertionSort(arr, n);

	printf("정렬 후: ");
	printArray(arr, n);

	return 0;
}
