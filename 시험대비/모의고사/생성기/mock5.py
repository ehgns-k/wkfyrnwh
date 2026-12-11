# 수업자료 Chapter10 검색과 출제경향 갱신(연결 리스트: 이중, 원형)에 맞춘 문항 (M112 ~ M114).
# 정답은 verify_mock5.py로 확인하였다.
from mock import mc

# M112 이중 연결 리스트(더미 노드)
mc("04", """수업의 더미 노드 이중 연결 리스트 코드로 다음을 실행하였다. 이에 대한 설명으로 옳은 것만을 <보기>에서 있는 대로 고른 것은?

```c
Node* head;
Node* tail;
initList(&head, &tail);
insertAfter(head, 30);
insertAfter(head, 10);
insertAfter(tail->prev, 50);
insertAfter(findNode(head, tail, 10), 20);
deleteNode(findNode(head, tail, 30));
insertAfter(head->next->next, 40);
```

ㄱ. 실행 뒤 `printList(head, tail)`의 출력은 `10 20 40 50`이다.
ㄴ. 실행 뒤 `tail->prev->prev->data`는 40이다.
ㄷ. `initList` 직후의 빈 리스트에서 `deleteNode(head->next)`를 실행하면 아무 노드도 삭제되지 않고 정상적으로 끝난다.""",
   ["ㄱ", "ㄷ", "ㄱ, ㄴ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ"],
   3, "삽입과 삭제를 따라가면 `30` → `10 30` → `10 30 50` → `10 20 30 50` → `10 20 50`이다. `head->next->next`는 20이므로 그 뒤에 40이 들어가 `10 20 40 50`이 된다. "
      "ㄴ: `tail->prev`는 50, 그 prev는 40이다. ㄷ: 빈 리스트에서 `head->next`는 꼬리 더미 노드이다. "
      "`curr->next`가 NULL이므로 `curr->next->prev`에서 NULL 포인터에 접근한다.",
   killer=True, refs=["더미.initList", "더미.insertAfter", "더미.deleteNode", "더미.findNode"])

# M113 검색: 순차 검색 코드, 해시 선형 조사법, 이진 검색 개념
mc("10", """다음은 순차 검색 함수이다. 검색에 대한 설명으로 옳은 것만을 <보기>에서 있는 대로 고른 것은?

```c
int search(int arr[], int n, int key) {
    for (int i = 0; i < n; i++) {
        if (arr[i] == key)
            return i;
    }
    return -1;
}
```

ㄱ. 배열 `arr = {8, 3, 5, 3, 9}`에서 `search(arr, 5, 7)`은 `arr[i] == key`를 5번 비교한 뒤 -1을 반환한다.
ㄴ. 크기가 10인 해시 테이블에 해시 함수 `key % 10`과 선형 조사법(한 칸씩 이동)으로 12, 22, 13, 32를 차례로 저장하면 32는 인덱스 5에 저장된다.
ㄷ. 이진 검색은 데이터가 정렬되어 있지 않아도 사용할 수 있다.""",
   ["ㄱ", "ㄴ", "ㄱ, ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ"],
   3, "ㄱ: 없는 값은 끝까지 5번 비교한다. ㄴ: 12는 2, 22는 2가 차 있어 3, 13은 3이 차 있어 4, 32는 2, 3, 4가 차 있어 5에 저장된다. "
      "ㄷ: 이진 검색은 데이터가 반드시 정렬되어 있어야 한다. 정렬되지 않아도 쓸 수 있는 것은 순차 검색과 해시 검색이다.")

# M114 검색: 이진 검색 코드 오류, 이중 해싱
mc("10", """다음은 이진 검색 함수에서 한 줄(★)을 잘못 바꾼 것이다. 검색에 대한 설명으로 옳은 것만을 <보기>에서 있는 대로 고른 것은?

```c
int binarySearch(int arr[], int n, int key) {
    int low = 0, high = n - 1;
    while (low <= high) {
        int mid = (low + high) / 2;
        if (arr[mid] == key)
            return mid;
        else if (arr[mid] < key)
            low = mid;   // ★
        else
            high = mid - 1;
    }
    return -1;
}
```

ㄱ. 배열 `arr = {2, 4, 6, 8, 10, 12, 14, 16}`(`n = 8`)에서 `binarySearch(arr, 8, 8)`은 3을 반환한다.
ㄴ. 같은 배열에서 `binarySearch(arr, 8, 16)`은 반복이 끝나지 않는다.
ㄷ. 크기가 10인 해시 테이블에 첫 번째 해시 함수 `key % 10`, 두 번째 해시 함수 `7 - (key % 7)`인 이중 해싱으로 13, 23, 33을 차례로 저장하면 33은 인덱스 5에 저장된다.""",
   ["ㄱ", "ㄷ", "ㄱ, ㄴ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ"],
   5, "ㄱ: 첫 mid = 3이 바로 8이다. ㄴ: low가 3, 5, 6으로 바뀐 뒤 mid = (6 + 7) / 2 = 6이 계속 나와 low가 6에 머문다. "
      "ㄷ: 13은 3에 저장된다. 23은 3에서 충돌하고 이동 간격이 7 - 2 = 5이므로 8에, 33은 3에서 충돌하고 이동 간격이 7 - 5 = 2이므로 5에 저장된다.")
