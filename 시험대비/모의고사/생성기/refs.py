# 문제에서 쓰는 수업 코드. 문제 아래에 수업 예제 파일의 함수를 그대로 보여 준다.
# 선생님이 정리한 코드(코드 정리/)가 있는 함수는 그 코드를 쓴다: 단순 연결 리스트 삭제, 원형 큐, 이진 탐색 트리 삭제, BFS.
# 원형 큐의 isEmpty는 코드 정리 파일에 닫는 중괄호가 빠져 있어 내용이 같은 수업 예제를 쓰고, enqueue와 print는 코드 정리에 없어 수업 예제를 쓴다.
BST = ("Chapter07", "06 이진탐색트리 삭제")
GRAPH = ("Chapter08", "02 인접리스트")

# 이름 -> (폴더 앞부분, 파일 앞부분, 함수 이름). 같은 이름의 함수가 여러 파일에 있어 앞에 구분 말을 붙였다.
_A = ("Chapter03", "02 배열 삽입과 삭제")
_S3, _S4 = ("Chapter04", "03 단순연결리스트 특정 데이터 뒤 삽입"), ("Chapter04", "04 단순연결리스트 삭제")
_C, _T, _TD = ("Chapter04", "05 원형연결리스트 삽입"), ("Chapter04", "06 원형연결리스트 tail 삽입"), ("Chapter04", "07 원형연결리스트 tail 삭제")
_T4 = ("코드 정리", "단순 연결 리스트 삭제")
_TQ = ("코드 정리", "원형 큐")
_D = ("Chapter04", "10 이중연결리스트 더미노드")
_Q1, _Q2 = ("Chapter06", "01 순차 큐"), ("Chapter06", "02 원형 큐")
CODE = {
    "insertArray": _A + ("insertArray",), "deleteArray": _A + ("deleteArray",),
    "단순.insertFront": _S4 + ("insertFront",), "단순.insertAfterValue": _S3 + ("insertAfterValue",),
    "단순.deleteNode": _T4 + ("deleteNode",), "단순.printList": _S4 + ("printList",),
    "원형.insertFront": _C + ("insertFront",), "원형.insertLast": _C + ("insertLast",), "원형.printList": _C + ("printList",),
    "tail.insertFront": _T + ("insertFront",), "tail.insertLast": _T + ("insertLast",), "tail.printList": _T + ("printList",),
    "tail.deleteNode": _TD + ("deleteNode",),
    "이중.insertFront": ("Chapter04", "08 이중연결리스트 삽입", "insertFront"),
    "더미.initList": _D + ("initList",), "더미.insertAfter": _D + ("insertAfter",),
    "더미.deleteNode": _D + ("deleteNode",), "더미.findNode": _D + ("findNode",),
    "push": ("Chapter05", "01 스택", "push"), "pop": ("Chapter05", "01 스택", "pop"), "peek": ("Chapter05", "01 스택", "peek"),
    "순차큐.enQueue": _Q1 + ("enQueue",), "순차큐.deQueue": _Q1 + ("deQueue",), "순차큐.print": _Q1 + ("print",),
    "원형큐.isEmpty": _Q2 + ("isEmpty",), "원형큐.isFull": _TQ + ("isFull",), "원형큐.enqueue": _Q2 + ("enqueue",),
    "원형큐.dequeue": _TQ + ("dequeue",), "원형큐.print": _Q2 + ("print",),
    "levelorder": ("Chapter07", "03 레벨 순회", "levelorder"),
    "searchNode": ("Chapter07", "05 이진탐색트리 탐색", "searchNode"),
    "BST.findMin": BST + ("findMin",), "BST.deleteNode": ("코드 정리", "이진 탐색 트리 삭제", "deleteNode"),
    "addEdge": GRAPH + ("addEdge",), "DFS": ("Chapter08", "03 깊이 우선 탐색 DFS", "DFS"), "BFS": ("코드 정리", "너비 우선 탐색", "BFS"),
    "selectionSort": ("Chapter09", "01 선택 정렬", "selectionSort"), "insertionSort": ("Chapter09", "04 삽입 정렬", "insertionSort"), "bubbleSort": ("Chapter09", "03 버블 정렬 개선", "bubbleSort"),
    "swap": ("Chapter09", "05 퀵 정렬", "swap"), "partition": ("Chapter09", "05 퀵 정렬", "partition"),
    "quickSort": ("Chapter09", "05 퀵 정렬", "quickSort"),
    "merge": ("Chapter09", "06 병합 정렬", "merge"), "mergeSort": ("Chapter09", "06 병합 정렬", "mergeSort"),
}
QUEUE = ["원형큐.isEmpty", "원형큐.isFull", "원형큐.enqueue", "원형큐.dequeue"]

def class_code(src, n):
    """수업 함수 이름 -> (함수 이름, 주석과 빈 줄을 뺀 코드)"""
    c = src.function(*CODE[n])
    return CODE[n][2], "\n".join(l.rstrip() for l in c.split("\n") if l.strip() and not l.strip().startswith("//"))
