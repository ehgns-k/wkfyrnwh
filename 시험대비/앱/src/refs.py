# 문제에서 쓰는 수업 코드. 앱의 '코드 보기'에 수업 예제 파일의 함수를 그대로 보여 준다.
# (폴더 앞부분, 파일 앞부분, 함수 이름들)
F03 = ("Chapter03", "02 배열 삽입과 삭제")
F04 = {"insertFront": ("Chapter04", "02 단순연결리스트 맨 앞 삽입"),
       "insertAfterValue": ("Chapter04", "03 단순연결리스트 특정 데이터 뒤 삽입"),
       "deleteNode": ("Chapter04", "04 단순연결리스트 삭제"),
       "printList": ("Chapter04", "04 단순연결리스트 삭제")}
BST = ("Chapter07", "06 이진탐색트리 삭제")
GRAPH = ("Chapter08", "02 인접리스트")

REFS = {
    "P2": [F04["insertFront"] + ("insertFront",), F04["insertAfterValue"] + ("insertAfterValue",),
           F04["deleteNode"] + ("deleteNode",), F04["printList"] + ("printList",)],
    "P3": [F03 + ("insertArray",)],
    "P4": [F03 + ("deleteArray",)],
    "P31": [BST + ("deleteNode",), BST + ("findMin",)],
    "P36": [GRAPH + ("addEdge",)],
    "M1": [F03 + ("insertArray",)],
    "M4": [F04["deleteNode"] + ("deleteNode",)],
    "M14": [BST + ("deleteNode",), BST + ("findMin",)],
    "M23": [F04["insertFront"] + ("insertFront",), F04["insertAfterValue"] + ("insertAfterValue",),
            F04["deleteNode"] + ("deleteNode",)],
    "M27": [BST + ("insertNode",), BST + ("deleteNode",), BST + ("findMin",)],
}

# '수업 코드' 같은 말 대신 함수 이름을 쓴다. 코드는 '코드 보기'로 확인한다.
REWORD = {
    "P2": [("수업 코드의 `insertFront`", "`insertFront`")],
    "P3": [("수업에서 작성한 배열 삽입 함수를 기준으로", "`insertArray` 함수로"),
           ("삽입이 가능한 `index` 값을 모두 고른 것은?", "삽입할 수 있는 `index` 값을 모두 고르시오.")],
    "P4": [("수업 코드로 삭제하였다", "`deleteArray` 함수로 삭제하였다")],
    "P31": [("수업 코드(자식이 2개이면 오른쪽 서브트리의 최솟값으로 대체)로", "`deleteNode` 함수(자식이 2개이면 오른쪽 서브트리의 최솟값으로 대체)로")],
    "P36": [("수업 코드의 `addEdge`는", "`addEdge`는")],
    "M4": [("수업 코드의 `deleteNode(&head, 10)`", "`deleteNode(&head, 10)`")],
    "M14": [("수업 코드(자식이 2개이면 오른쪽 서브트리의 최솟값으로 대체)로", "`deleteNode` 함수(자식이 2개이면 오른쪽 서브트리의 최솟값으로 대체)로")],
    "M23": [("수업 코드의 단순 연결 리스트 함수로", "단순 연결 리스트 함수로")],
    "M27": [("수업 코드로 20을 삭제한 뒤의 전위 순회", "`deleteNode`로 20을 삭제한 뒤의 전위 순회")],
}

# 코드 빈칸 위에 함께 보여 줄 전역 변수와 매크로가 있는 수업 예제 파일
CTX = {
    "P22": ("Chapter03", "02 배열 삽입과 삭제"), "P24": ("Chapter04", "04 단순연결리스트 삭제"),
    "P28": ("Chapter05", "01 스택"), "P32": BST, "P37": ("Chapter08", "04 너비 우선 탐색 BFS"),
    "M22": ("Chapter04", "06 원형연결리스트 tail 삽입"),
    "b1": ("Chapter03", "02 배열 삽입과 삭제"), "b6": ("Chapter04", "02 단순연결리스트 맨 앞 삽입"),
    "b12": ("Chapter04", "06 원형연결리스트 tail 삽입"), "b18": ("Chapter04", "08 이중연결리스트 삽입"),
    "b23": ("Chapter05", "01 스택"), "b27": ("Chapter06", "02 원형 큐"), "b32": ("Chapter07", "02 이진트리 순회"),
    "b37": BST, "b44": GRAPH, "b48": ("Chapter08", "03 깊이 우선 탐색 DFS"),
}
