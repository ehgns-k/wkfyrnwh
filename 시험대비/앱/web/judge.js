"use strict";
/* 컴파일러 채점: 같은 뜻인지 식만 보고 알 수 없을 때, 앱 실행 파일이 찾은 clang/gcc로
   답 하나만 바꾼 테스트 프로그램을 실제로 컴파일해 실행하고 출력이 정답과 같은지 본다. */
const Judge = {
	ready: false, seq: 0, wait: {}, cache: {},
	init() {
		if (!(window.chrome && chrome.webview)) return;
		chrome.webview.addEventListener("message", e => {
			const m = e.data;
			if (!m || typeof m !== "object") return;
			if (m.type === "judge-ready") this.ready = !!m.ok, this.compiler = m.name || "";
			if (m.type === "judge") { const cb = this.wait[m.id]; if (cb) { delete this.wait[m.id]; cb(m); } }
		});
		chrome.webview.postMessage("judge-hello");
	},
	run(src) {
		return new Promise(res => {
			const id = ++this.seq;
			this.wait[id] = res;
			chrome.webview.postMessage("judge:" + id + "\n" + src);
			setTimeout(() => { if (this.wait[id]) { delete this.wait[id]; res({ stage: "host" }); } }, 20000);
		});
	},
	// 문항 item의 k번째 칸만 value로 바꾼 테스트 프로그램을 실행한다
	async check(item, k, value) {
		const key = item.judge, slot = item.jslot[k], J = D.judge[key], v = String(value || "").trim().replace(/;+$/, "");
		const out = { v: String(value || "").trim(), ok: false };
		if (!J || !this.ready || !v) return out;
		const ck = key + "|" + slot + "|" + v;
		if (this.cache[ck]) return Object.assign({}, this.cache[ck], { v: out.v });
		const ref = this.refs(item);
		let src = J.src;
		for (const s of J.slots) src = src.split("@" + s + "@").join(s === slot ? v : ref[s]);
		const r = await this.run(src);
		let res;
		if (r.stage === "ok") {
			if (r.out === J.expect) res = { ok: true };
			else {
				// 테스트 프로그램은 경우마다 "이름: 결과" 줄로 끝난다. 처음으로 결과가 다른 경우를 찾는다
				const a = this.cases(J.expect), b = this.cases(r.out);
				let k = 0; while (k < a.length && b[k] && a[k].label === b[k].label && a[k].lines.join("\n") === b[k].lines.join("\n")) k++;
				const c = a[k] || { label: "", lines: [] }, d = b[k] || { label: "", lines: [] };
				res = { ok: false, stage: "diff", label: c.label || d.label, exp: c.lines, got: d.lines.length ? d.lines : ["출력 없음"] };
			}
		} else if (r.stage === "compile") {
			const line = (r.out || "").split("\n").find(l => /error|오류/i.test(l)) || (r.out || "").split("\n")[0] || "";
			res = { ok: false, stage: "compile", line: line.replace(/^.*?(error|오류)\s*:?\s*/i, "").slice(0, 120) };
		} else if (r.stage === "timeout") res = { ok: false, stage: "timeout" };
		else if (r.stage === "crash") res = { ok: false, stage: "crash" };
		else return out;
		this.cache[ck] = res;
		return Object.assign({ v: out.v }, res);
	},
	cases(out) {
		const res = [], buf = [];
		for (const line of out.replace(/\n$/, "").split("\n")) {
			const m = line.match(/^([^:]{1,80}):\s*(.*)$/);
			if (m && !/[가-힣]\.$/.test(line)) { res.push({ label: m[1].trim(), lines: buf.splice(0).concat(m[2] ? [m[2]] : []) }); }
			else buf.push(line);
		}
		if (buf.length) res.push({ label: "", lines: buf.splice(0) });
		return res;
	},
	refs(item) {
		const r = {};
		for (const k in item.jslot) r[item.jslot[k]] = item.parts[k].accept[0];
		return r;
	}
};
Judge.init();
