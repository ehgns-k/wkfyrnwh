// C 식 비교(web/ccanon.js) 단위 테스트. 사용: node 시험대비/앱/tests/ccanon.test.js
const CCanon = require("../web/ccanon.js");

const same = [
	["a == b", "b == a"],
	["x++", "++x"], ["x++", "x += 1"], ["x++", "x = x + 1"],
	["(*count)--", "*count -= 1"], ["(*count)--", "--(*count)"],
	["!p", "p == NULL"], ["p != NULL", "p"],
	["a > b", "b < a"], ["j >= 0", "j > -1"], ["i <= n - 1", "i < n"],
	["n - 1 - i", "n - i - 1"],
	["(*p).x", "p->x"],
	["list[i + 1]", "list[1 + i]"], ["list[i]", "*(list + i)"],
	["*count == 0", "0 == *count"],
	["index >= *count", "*count <= index"],
	["rear == front", "front == rear"],
	["arr[j] > arr[j + 1]", "arr[j + 1] < arr[j]"],
	["newNode->next = *head;", "newNode->next = *head"],
];
const diff = [
	["*count++", "(*count)++"],
	["i < n", "i <= n"],
	["a - b", "b - a"],
	["p->next", "p->prev"],
	["list[i + 1]", "list[i] + 1"],
	["x = y", "x == y"],
];

let bad = 0;
for (const [a, b] of same) if (!CCanon.equal(b, [a])) { bad++; console.log("같아야 함:", a, "|", b); }
for (const [a, b] of diff) if (CCanon.equal(b, [a])) { bad++; console.log("달라야 함:", a, "|", b); }
console.log(`ccanon ${same.length + diff.length}개 중 실패 ${bad}`);
process.exit(bad ? 1 : 0);
