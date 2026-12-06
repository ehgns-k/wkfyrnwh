"use strict";
/* C 식 비교: 같은 뜻의 다른 표기를 같은 답으로 본다.
   식을 구문 트리로 읽은 뒤 표준형으로 바꿔 비교한다.
   예) a == b / b == a,  x++ / ++x / x += 1 / x = x + 1,  !p / p == NULL,
       a > b / b < a,  j >= 0 / j > -1,  n - 1 - i / n - i - 1,  (*p).x / p->x */
const CCanon = (() => {
	const TOK = /\s*(->|\+\+|--|<<=|>>=|<=|>=|==|!=|&&|\|\||\+=|-=|\*=|\/=|%=|&=|\|=|\^=|<<|>>|[A-Za-z_]\w*|\d+|'(?:\\.|[^'])'|"(?:\\.|[^"\\])*"|[-+*/%<>=!&|^~?:;,.(){}\[\]])/y;
	const TYPES = new Set(["int", "char", "long", "short", "unsigned", "signed", "float", "double", "void", "struct", "Node", "size_t", "const"]);

	function tokenize(s) {
		const out = [];
		TOK.lastIndex = 0;
		s = s.trim();
		while (TOK.lastIndex < s.length) {
			const m = TOK.exec(s);
			if (!m) return null;
			out.push(m[1]);
			if (/^\s*$/.test(s.slice(TOK.lastIndex))) break;
		}
		return out;
	}

	const BIN = {
		",": [1, "L"], "=": [2, "R"], "+=": [2, "R"], "-=": [2, "R"], "*=": [2, "R"], "/=": [2, "R"], "%=": [2, "R"],
		"&=": [2, "R"], "|=": [2, "R"], "^=": [2, "R"], "<<=": [2, "R"], ">>=": [2, "R"],
		"?": [3, "R"], "||": [4, "L"], "&&": [5, "L"], "|": [6, "L"], "^": [7, "L"], "&": [8, "L"],
		"==": [9, "L"], "!=": [9, "L"], "<": [10, "L"], ">": [10, "L"], "<=": [10, "L"], ">=": [10, "L"],
		"<<": [11, "L"], ">>": [11, "L"], "+": [12, "L"], "-": [12, "L"], "*": [13, "L"], "/": [13, "L"], "%": [13, "L"]
	};

	function parse(tokens) {
		let i = 0;
		const peek = () => tokens[i], next = () => tokens[i++];
		const expect = t => { if (tokens[i] !== t) throw 0; i++; };
		function isTypeStart(k) {
			let j = k;
			if (!TYPES.has(tokens[j])) return false;
			while (TYPES.has(tokens[j]) || /^[A-Za-z_]\w*$/.test(tokens[j]) && tokens[j - 1] === "struct") j++;
			while (tokens[j] === "*") j++;
			return tokens[j] === ")";
		}
		function typeName() {
			const t = [];
			while (tokens[i] !== ")") t.push(next());
			return t.join(" ").replace(/\bstruct Node\b/, "Node");
		}
		function primary() {
			const t = next();
			if (t === undefined) throw 0;
			if (t === "(") {
				if (isTypeStart(i)) { const ty = typeName(); expect(")"); return { t: "cast", ty, a: unary() }; }
				const e = expr(0); expect(")"); return e;
			}
			if (t === "{") {
				const items = [];
				while (peek() !== "}") { items.push(expr(2)); if (peek() === ",") next(); }
				expect("}");
				return { t: "init", items };
			}
			if (/^\d/.test(t)) return { t: "num", v: parseInt(t, 10) };
			if (t === "NULL") return { t: "num", v: 0 };
			if (/^[A-Za-z_]/.test(t)) return { t: "id", v: t };
			if (/^['"]/.test(t)) return { t: "str", v: t };
			throw 0;
		}
		function postfix(e) {
			for (;;) {
				const t = peek();
				if (t === "[") { next(); const ix = expr(0); expect("]"); e = { t: "idx", a: e, i: ix }; }
				else if (t === "(") {
					next(); const args = [];
					while (peek() !== ")") { args.push(expr(2)); if (peek() === ",") next(); else break; }
					expect(")"); e = { t: "call", f: e, args };
				}
				else if (t === "->" || t === ".") { next(); const n = next(); if (!/^[A-Za-z_]/.test(n || "")) throw 0; e = { t: "mem", op: t, a: e, n }; }
				else if (t === "++" || t === "--") { next(); e = { t: "post", op: t, a: e }; }
				else return e;
			}
		}
		function unary() {
			const t = peek();
			if (t === "sizeof") {
				next();
				if (peek() === "(" && isTypeStart(i + 1)) { next(); const ty = typeName(); expect(")"); return { t: "sizeof", v: ty }; }
				return { t: "sizeof", v: str(canon(unary())) };
			}
			if (["!", "-", "+", "*", "&", "~", "++", "--"].includes(t)) { next(); return { t: "un", op: t, a: unary() }; }
			return postfix(primary());
		}
		function expr(min) {
			let left = unary();
			for (;;) {
				const t = peek(), b = BIN[t];
				if (!b || b[0] < min) return left;
				next();
				if (t === "?") {
					const a = expr(0); expect(":"); const c = expr(3);
					left = { t: "cond", c: left, a, b: c };
					continue;
				}
				const right = expr(b[1] === "L" ? b[0] + 1 : b[0]);
				left = { t: "bin", op: t, a: left, b: right };
			}
		}
		// 문장 여러 개(; 로 구분)도 받는다
		const list = [];
		while (i < tokens.length) {
			if (peek() === ";") { next(); continue; }
			list.push(expr(0));
			if (i < tokens.length && peek() !== ";") throw 0;
		}
		if (!list.length) throw 0;
		return list.length === 1 ? list[0] : { t: "seq", list };
	}

	function str(n) {
		switch (n.t) {
			case "num": return String(n.v);
			case "id": case "str": return n.v;
			case "bin": return `(${str(n.a)} ${n.op} ${str(n.b)})`;
			case "un": return `(${n.op}${str(n.a)})`;
			case "post": return `(${str(n.a)}${n.op}p)`;
			case "idx": return `${str(n.a)}[${str(n.i)}]`;
			case "call": return `${str(n.f)}(${n.args.map(str).join(", ")})`;
			case "mem": return `${str(n.a)}->${n.n}`;
			case "cond": return `(${str(n.c)} ? ${str(n.a)} : ${str(n.b)})`;
			case "cast": return `((${n.ty})${str(n.a)})`;
			case "sizeof": return `sizeof(${n.v})`;
			case "init": return `{${n.items.map(str).join(", ")}}`;
			case "seq": return n.list.map(str).join("; ");
		}
		return "?";
	}
	const num = v => ({ t: "num", v });
	const bin = (op, a, b) => ({ t: "bin", op, a, b });

	// + - 묶음을 (부호, 항) 목록으로 펼친다
	function terms(n, sign, out) {
		if (n.t === "bin" && (n.op === "+" || n.op === "-")) { terms(n.a, sign, out); terms(n.b, n.op === "-" ? -sign : sign, out); }
		else if (n.t === "un" && n.op === "-") terms(n.a, -sign, out);
		else out.push([sign, n]);
		return out;
	}
	function additive(n) {
		const ts = terms(n, 1, []);
		let k = 0;
		const rest = [];
		for (const [s, t] of ts) { if (t.t === "num") k += s * t.v; else rest.push([s, t]); }
		rest.sort((x, y) => (y[0] - x[0]) || (str(x[1]) < str(y[1]) ? -1 : str(x[1]) > str(y[1]) ? 1 : 0));
		let e = null;
		for (const [s, t] of rest) e = e === null ? (s > 0 ? t : { t: "un", op: "-", a: t }) : bin(s > 0 ? "+" : "-", e, t);
		if (e === null) return num(k);
		if (k > 0) e = bin("+", e, num(k)); else if (k < 0) e = bin("-", e, num(-k));
		return e;
	}

	function canon(n) {
		switch (n.t) {
			case "num": case "id": case "str": case "sizeof": return n;
			case "init": return { t: "init", items: n.items.map(canon) };
			case "seq": return { t: "seq", list: n.list.map(stmt) };
			// a[i] 와 *(a + i) 는 같은 식
			case "idx": return { t: "un", op: "*", a: additive(bin("+", canon(n.a), canon(n.i))) };
			case "call": return { t: "call", f: canon(n.f), args: n.args.map(canon) };
			case "cast": return { t: "cast", ty: n.ty, a: canon(n.a) };
			case "cond": return { t: "cond", c: canon(n.c), a: canon(n.a), b: canon(n.b) };
			case "post": return { t: "post", op: n.op, a: canon(n.a) };
			case "mem": {
				// (*p).x → p->x
				if (n.op === "." && n.a.t === "un" && n.a.op === "*") return { t: "mem", op: "->", a: canon(n.a.a), n: n.n };
				return { t: "mem", op: "->", a: canon(n.a), n: n.n, dot: n.op === "." };
			}
			case "un": {
				const a = canon(n.a);
				if (n.op === "!") return canon(bin("==", a, num(0)));
				if (n.op === "-" && a.t === "num") return num(-a.v);
				if (n.op === "+") return a;
				return { t: "un", op: n.op, a };
			}
			case "bin": {
				let a = canon(n.a), b = canon(n.b), op = n.op;
				if (op === "+" || op === "-") return additive(bin(op, a, b));
				if (op === "*") { if (str(a) > str(b)) [a, b] = [b, a]; return bin(op, a, b); }
				if (op === ">") { [a, b] = [b, a]; op = "<"; }
				if (op === ">=") { [a, b] = [b, a]; op = "<="; }
				if (["<", "<=", "==", "!="].includes(op)) return rel(op, a, b);
				return bin(op, a, b);
			}
		}
		return n;
	}
	// 비교식: 모든 항을 왼쪽으로 옮겨 "식 관계 상수" 꼴로 맞춘다
	// i + 1 < *count → i - *count <= -2,  j > -1 → j >= 0
	function rel(op, a, b) {
		const d = additive(bin("-", a, b));
		const ts = terms(d, 1, []);
		let k = 0; const rest = [];
		for (const [s, t] of ts) { if (t.t === "num") k += s * t.v; else rest.push([s, t]); }
		if (!rest.length) return bin(op, num(k), num(0));
		let c = -k;
		if (op === "<") { op = "<="; c -= 1; }
		const build = rs => additive(rs.reduce((e, [s, t]) => e === null ? (s > 0 ? t : { t: "un", op: "-", a: t }) : bin(s > 0 ? "+" : "-", e, t), null));
		const pos = build(rest), neg = build(rest.map(([s, t]) => [-s, t]));
		if (str(neg) < str(pos)) return bin(op === "<=" ? ">=" : op, neg, num(-c));
		return bin(op, pos, num(c));
	}
	// 문장 하나: x++ / ++x / x += 1 / x = x + 1 은 같은 문장
	function stmt(n) {
		n = canon(n);
		const inc = (x, d) => bin(d > 0 ? "+=" : "-=", x, num(Math.abs(d)));
		if (n.t === "post" || (n.t === "un" && (n.op === "++" || n.op === "--"))) return inc(n.a, n.op === "++" ? 1 : -1);
		if (n.t === "bin" && n.op === "=") {
			const lhs = str(n.a);
			// x = x + k → x += k
			const ts = terms(n.b, 1, []);
			const self = ts.findIndex(([s, t]) => s > 0 && str(t) === lhs);
			if (self >= 0 && n.b.t === "bin") {
				const rest = ts.filter((_, k) => k !== self);
				if (rest.length === 1 && rest[0][1].t === "num") return inc(n.a, rest[0][0] * rest[0][1].v);
				if (rest.length) {
					let e = null;
					for (const [s, t] of rest) e = e === null ? (s > 0 ? t : { t: "un", op: "-", a: t }) : bin(s > 0 ? "+" : "-", e, t);
					return bin("+=", n.a, canon(e));
				}
			}
		}
		if (n.t === "bin" && (n.op === "+=" || n.op === "-=") && n.b.t === "num") return inc(n.a, n.op === "+=" ? n.b.v : -n.b.v);
		return n;
	}
	const isBool = n => (n.t === "bin" && ["==", "!=", "<", "<=", ">=", "&&", "||"].includes(n.op));
	function cond(n) { return isBool(n) ? n : canon(bin("!=", n, num(0))); }

	function forms(s) {
		const raw = String(s || "").trim().replace(/;+\s*$/, "");
		const tk = tokenize(raw);
		const flat = tk ? tk.join(" ") : raw.replace(/\s+/g, "");
		let tree = null;
		try { if (tk && tk.length) tree = stmt(parse(tk)); } catch (e) { tree = null; }
		return { flat, tree, s: tree ? str(tree) : null, c: tree ? str(cond(tree)) : null, bool: tree ? isBool(tree) : false };
	}
	// user가 accept 중 하나와 같은 뜻인지
	function equal(user, accept) {
		const u = forms(user);
		if (!u.flat) return false;
		for (const a of accept) {
			const f = forms(a);
			if (u.flat === f.flat) return true;
			if (u.s && f.s) {
				if (u.s === f.s) return true;
				if ((u.bool || f.bool) && u.c === f.c) return true;
			}
		}
		return false;
	}
	return { equal, forms, tokenize };
})();
if (typeof module !== "undefined") module.exports = CCanon;
