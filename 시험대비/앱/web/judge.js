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
	// key의 테스트 프로그램에서 slot 칸만 value로 바꿔 실행한다
	async check(key, slot, value) {
		const J = D.judge[key], v = String(value || "").trim().replace(/;+$/, "");
		const out = { v: String(value || "").trim(), ok: false };
		if (!J || !this.ready || !v) return out;
		const ck = key + "|" + slot + "|" + v;
		if (this.cache[ck]) return Object.assign({}, this.cache[ck], { v: out.v });
		const ref = this.refs(key);
		let src = J.src;
		for (const s of J.slots) src = src.split("@" + s + "@").join(s === slot ? v : ref[s]);
		const r = await this.run(src);
		let res;
		if (r.stage === "ok") {
			if (r.out === J.expect) res = { ok: true };
			else {
				const a = J.expect.split("\n"), b = r.out.split("\n");
				let k = 0; while (k < a.length && a[k] === b[k]) k++;
				res = { ok: false, stage: "diff", exp: a[k] || "(끝)", got: b[k] === undefined ? "(출력 없음)" : b[k] || "(빈 줄)" };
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
	refs(key) {
		const r = {};
		if (key[0] === "b") {
			const set = BLANKSETS[key];
			for (const it of set.items) r[String(it.n)] = it.accept[0];
		} else {
			QMAP[key].parts.forEach((p, i) => { r["p" + i] = p.accept[0]; });
		}
		return r;
	}
};
Judge.init();
