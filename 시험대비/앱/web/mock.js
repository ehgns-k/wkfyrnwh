"use strict";
/* 모의고사: 제한 시간 안에 30문항을 풀고 한꺼번에 채점한다.
   응시 중인 답안은 저장하지 않는다(나가면 경고 후 버린다). 결과와 틀린 문항만 기록한다.
   틀린 문항은 record()로 복습 일정에 들어가 다음 날부터 연습에 나온다. */

const Mock = {
	X: null,   // 응시 또는 결과 상태
	timer: 0,

	start(si) {
		const set = D.mock.sets[si];
		this.X = { si, set, ids: set.ids, pos: 0, ans: {}, end: Date.now() + D.mock.minutes * 60e3, phase: "exam" };
		for (const id of set.ids) this.X.ans[id] = { sel: 0, ms: [], vals: [], self: {} };
		clearInterval(this.timer);
		this.timer = setInterval(() => this.tick(), 1000);
		this.show();
	},

	/* ---------- 응시 ---------- */
	left() { return Math.max(0, Math.round((this.X.end - Date.now()) / 1000)); },
	clock(sec) { return `${Math.floor(sec / 60)}:${pad2(sec % 60)}`; },
	tick() {
		const X = this.X;
		if (!X || X.phase !== "exam") { clearInterval(this.timer); return; }
		const t = $("#clock");
		if (t) { t.textContent = this.clock(this.left()); t.classList.toggle("low", this.left() <= 300); }
		if (this.left() === 0) { this.keep(); this.submit(); }
	},
	answered(id) {
		const a = this.X.ans[id], it = IMAP[id];
		if (it.kind === "mc") return a.sel > 0;
		if (it.kind === "ms") return a.ms.length > 0;
		return it.parts.every((p, k) => (a.vals[k] || "").trim());
	},
	// 화면의 입력 값을 답안에 옮긴다
	keep() {
		const X = this.X;
		if (!X || X.phase !== "exam") return;
		const a = X.ans[X.ids[X.pos]];
		$$("[data-k]").forEach(el => a.vals[+el.dataset.k] = el.value);
	},
	go(pos) {
		const X = this.X;
		if (pos < 0 || pos >= X.ids.length) return;
		this.keep();
		X.pos = pos;
		this.show();
	},

	show() {
		const X = this.X, id = X.ids[X.pos], it = IMAP[id], a = X.ans[id];
		view = { name: "exam", mock: true };
		const nav = X.ids.map((q, i) => `<button class="${i === X.pos ? "cur" : ""} ${this.answered(q) ? "on" : ""}" data-go="${i}" tabindex="-1">${i + 1}</button>`).join("");
		app().innerHTML = `
		<div class="top"><span>${esc(X.set.title)}</span><span>Chapter ${it.ch} ${esc(CHMAP[it.ch].title)}</span>
			<span class="grow"></span><span>${it.kind === "wr" ? "서답형" : "선택형"} ${D.mock.points[it.kind === "wr" ? "wr" : "mc"]}점</span>
			<span id="clock" class="clock">${this.clock(this.left())}</span>
			<button class="btn sm" id="quit">나가기<kbd>Esc</kbd></button></div>
		<div class="mnav">${nav}</div>
		<div class="qno">${X.pos + 1}.</div>
		${this.body(it, a, false)}
		<div class="bottom"><div class="in">
			<button class="btn" id="prev" ${X.pos ? "" : "disabled"}>이전<kbd>PgUp</kbd></button>
			<button class="btn" id="nextq" ${X.pos < X.ids.length - 1 ? "" : "disabled"}>다음<kbd>PgDn</kbd></button>
			<span class="grow"></span>
			<span class="sub">${X.ids.filter(q => this.answered(q)).length} / ${X.ids.length}</span>
			<button class="btn primary" id="submit">제출<kbd>Ctrl+Enter</kbd></button></div></div>`;
		$("#quit").onclick = () => this.quit();
		$("#prev").onclick = () => this.go(X.pos - 1);
		$("#nextq").onclick = () => this.go(X.pos + 1);
		$("#submit").onclick = () => this.askSubmit();
		$$("[data-go]").forEach(b => b.onclick = () => this.go(+b.dataset.go));
		$$("[data-o]").forEach(b => b.onclick = () => this.pick(+b.dataset.o));
		$$("input[data-k]").forEach(el => el.oninput = () => { if (el.closest(".codefill")) el.style.width = Math.max(6, el.value.length + 2) + "ch"; });
		$$("[data-k]").forEach(el => el.addEventListener("blur", () => { this.keep(); this.navMark(); }));
		const first = $$("[data-k]").find(el => !el.value) || $("[data-k]");
		(first || $(".opt.sel") || $("[data-o]") || $("#nextq")).focus();
	},
	navMark() {
		const X = this.X, b = $(`[data-go="${X.pos}"]`);
		if (b) b.classList.toggle("on", this.answered(X.ids[X.pos]));
	},
	pick(n) {
		const X = this.X, it = IMAP[X.ids[X.pos]], a = X.ans[it.id];
		if (it.kind === "mc") a.sel = a.sel === n ? 0 : n;
		else if (it.kind === "ms") a.ms = a.ms.includes(n) ? a.ms.filter(x => x !== n) : a.ms.concat(n).sort();
		else return;
		this.show();
		const b = $(`[data-o="${n}"]`); if (b) b.focus();
	},

	/* 문항 본문. review = 채점 결과 표시 */
	body(it, a, review, g) {
		const refs = it.refs ? `<div class="refs">${it.refs.map(r => `<div><span>${esc(r.name)}</span><pre>${esc(r.code)}</pre></div>`).join("")}</div>` : "";
		const field = (k, inline) => {
			const p = it.parts[k], val = a.vals[k] || "", r = review ? g.res[k] : undefined;
			const cls = r === true ? "right" : r === false ? "wrong" : r === "wait" ? "wait" : "";
			const w = inline ? `style="width:${Math.max(6, Math.max((p.accept[0] || "").length, val.length) + 2)}ch"` : "";
			return `<input data-k="${k}" class="${cls}" ${w} value="${esc(val)}" autocomplete="off" spellcheck="false" ${review ? "readonly tabindex=-1" : ""}>`;
		};
		const code = it.code ? `<div class="codefill">${it.ctx ? `<div class="ctx">${esc(it.ctx)}</div>` : ""}${esc(it.code).replace(/⟦(\d+)⟧/g, (_, k) => `<span class="bn">${it.parts[+k].label}</span>${field(+k, true)}`)}</div>` : "";
		const opts = it.options ? `<div class="opts">${it.options.map((o, i) => {
			const n = i + 1, on = it.kind === "ms" ? a.ms.includes(n) : a.sel === n;
			const good = it.kind === "ms" ? it.answer.includes(n) : it.answer === n;
			const cls = review ? (good ? "right" : on ? "wrong" : "") : on ? "sel" : "";
			return `<button class="opt ${cls}" data-o="${n}" ${review ? "tabindex=-1" : ""}><span class="n">${n}</span><span>${o}</span></button>`;
		}).join("")}</div>` : "";
		const others = (it.parts || []).map((p, k) => [p, k]).filter(([p]) => !p.inline);
		const parts = others.length ? `<div class="parts">${others.map(([p, k]) => {
			if (p.type === "self") {
				const box = `<textarea data-k="${k}" rows="4" spellcheck="false" ${review ? "readonly tabindex=-1" : ""}>${esc(a.vals[k] || "")}</textarea>`;
				if (!review) return `<div class="part"><span class="lab">${p.label}</span>${box}</div>`;
				const m = a.self[k];
				return `<div class="part"><span class="lab">${p.label}</span><div>${box}<div class="model">${p.model || ""}</div>
					${m === undefined ? `<div class="marks"><button class="btn sm ok" data-self="${k}" data-v="1">맞음<kbd>1</kbd></button><button class="btn sm bad" data-self="${k}" data-v="0">틀림<kbd>2</kbd></button></div>` : `<div class="marks sub">${m ? "맞음" : "틀림"}</div>`}</div></div>`;
			}
			return `<div class="part"><span class="lab">${p.label}</span>${field(k, false)}</div>`;
		}).join("")}</div>` : "";
		return `<div class="stem">${it.stem}</div>${code}${refs}${opts}${parts}`;
	},

	quit() {
		if (this.X.phase === "exam" && !confirm("모의고사를 그만둘까요? 답안은 저장되지 않습니다.")) return;
		clearInterval(this.timer);
		this.X = null;
		home();
	},
	askSubmit() {
		this.keep();
		const n = this.X.ids.filter(q => !this.answered(q)).length;
		if (n && !confirm(`안 푼 문항 ${n}개. 제출할까요?`)) return;
		this.submit();
	},

	/* ---------- 채점 ---------- */
	submit() {
		const X = this.X;
		clearInterval(this.timer);
		X.phase = "result";
		X.used = Math.min(D.mock.minutes * 60, Math.round((Date.now() - (X.end - D.mock.minutes * 60e3)) / 1000));
		X.g = {};
		X.recorded = {};
		for (const id of X.ids) {
			const it = IMAP[id], a = X.ans[id], g = X.g[id] = { res: [], jr: {} };
			if (it.kind !== "wr") continue;
			it.parts.forEach((p, k) => {
				if (p.type === "self") { g.res[k] = a.self[k]; return; }
				g.res[k] = gradePart(it, k, a.vals[k]);
				// 식만 보고 다르다고 한 코드 칸은 컴파일해 결과를 비교한다
				const v = (a.vals[k] || "").trim();
				if (g.res[k] || p.type !== "code" || !v || !it.judge || !Judge.ready || !it.jslot[k] || (p.reject && CCanon.equal(v, p.reject))) return;
				g.res[k] = "wait";
				Judge.check(it, k, v).then(r => {
					if (this.X !== X) return;
					g.jr[k] = r; g.res[k] = !!r.ok;
					this.settle(); this.refresh();
				});
			});
		}
		this.settle();
		this.results();
	},
	// 문항 점수. null = 아직 채점 중이거나 자가 채점 남음
	score(id) {
		const X = this.X, it = IMAP[id], a = X.ans[id], full = D.mock.points[it.kind === "wr" ? "wr" : "mc"];
		if (it.kind === "mc") return a.sel === it.answer ? full : 0;
		if (it.kind === "ms") return a.ms.join() === it.answer.slice().sort().join() ? full : 0;
		const res = X.g[id].res;
		if (res.some(r => r === undefined || r === "wait")) return null;
		return Math.round(10 * full * res.filter(r => r === true).length / res.length) / 10;
	},
	total() { return Math.round(10 * this.X.ids.reduce((s, id) => s + (this.score(id) || 0), 0)) / 10; },
	pending() { return this.X.ids.filter(id => this.score(id) === null).length; },
	// 점수가 정해진 문항 중 만점이 아닌 것은 복습 일정에 넣고, 회차 기록을 고친다
	settle() {
		const X = this.X;
		for (const id of X.ids) {
			const sc = this.score(id), full = D.mock.points[IMAP[id].kind === "wr" ? "wr" : "mc"];
			if (sc === null || X.recorded[id]) continue;
			X.recorded[id] = true;
			if (sc < full) record(id, false);
		}
		S.mock = S.mock || {};
		const t = this.total(), r = S.mock[X.si] || { best: 0 };
		r.last = t; r.best = Math.max(r.best || 0, t); r.at = Date.now();
		S.mock[X.si] = r;
		save();
	},
	refresh() {
		if (!view || !view.mock) return;
		if (view.name === "mres") this.results(); else if (view.name === "mrev") this.review(this.X.pos);
	},

	/* ---------- 결과 ---------- */
	results() {
		const X = this.X;
		view = { name: "mres", mock: true };
		const pend = this.pending();
		const rows = X.ids.map((id, i) => {
			const it = IMAP[id], sc = this.score(id), full = D.mock.points[it.kind === "wr" ? "wr" : "mc"];
			const st = sc === null ? (X.g[id].res.some(r => r === "wait") ? "채점 중" : "자가 채점") : sc === full ? "정답" : sc > 0 ? "부분" : "오답";
			return `<button class="mrow" data-rev="${i}"><span>${i + 1}</span><span>Chapter ${it.ch}</span><span>${it.kind === "wr" ? "서답형" : "선택형"}</span>
				<span class="st ${st === "정답" ? "ok" : st === "오답" || st === "부분" ? "bad" : ""}">${st}</span><span class="v">${sc === null ? "" : sc} / ${full}</span></button>`;
		}).join("");
		app().innerHTML = `
		<div class="done"><h2>${this.total()} / 100</h2>
			<div class="sub">${esc(X.set.title)} · ${this.clock(X.used)} / ${D.mock.minutes}:00${pend ? ` · 남은 채점 ${pend}` : ""}</div></div>
		<div class="mrows">${rows}</div>
		<div class="bottom"><div class="in"><span class="grow"></span><button class="btn" id="home">홈<kbd>Esc</kbd></button></div></div>`;
		$("#home").onclick = () => this.quit();
		$$("[data-rev]").forEach(b => b.onclick = () => this.review(+b.dataset.rev));
		const firstSelf = X.ids.findIndex(id => this.score(id) === null && !X.g[id].res.some(r => r === "wait"));
		($(`[data-rev="${firstSelf >= 0 ? firstSelf : 0}"]`) || $("#home")).focus();
	},
	review(pos) {
		const X = this.X;
		X.pos = pos;
		const id = X.ids[pos], it = IMAP[id], a = X.ans[id], g = X.g[id];
		view = { name: "mrev", mock: true };
		const sc = this.score(id), full = D.mock.points[it.kind === "wr" ? "wr" : "mc"];
		const fixes = (it.parts || []).map((p, k) => [p, k]).filter(([p, k]) => p.type !== "self" && g.res[k] === false).map(([p, k]) => {
			const user = (a.vals[k] || "").trim(), why = whyHtml(g.jr[k]);
			return `<div class="fix"><b>${p.label}</b><div class="grow"><code>${esc(p.accept[0])}</code>${user ? `<span class="mine">입력 <code>${esc(user)}</code></span>` : ""}${why ? `<div class="why">${why}</div>` : ""}</div></div>`;
		}).join("");
		app().innerHTML = `
		<div class="top"><span>${esc(X.set.title)} ${pos + 1}번</span><span>Chapter ${it.ch} ${esc(CHMAP[it.ch].title)}</span>
			<span class="grow"></span><span>${sc === null ? "" : sc} / ${full}</span>
			<button class="btn sm" id="back">목록<kbd>Esc</kbd></button></div>
		${this.body(it, a, true, g)}
		<div class="result">${fixes}
			${it.point ? `<div class="point"><b>포인트</b>${it.point}</div>` : ""}
			${it.explain ? `<details class="explain" open><summary>해설</summary>${it.explain}</details>` : ""}</div>
		<div class="bottom"><div class="in">
			<button class="btn" id="prev" ${pos ? "" : "disabled"}>이전<kbd>←</kbd></button>
			<button class="btn" id="nextq" ${pos < X.ids.length - 1 ? "" : "disabled"}>다음<kbd>→</kbd></button>
			<span class="grow"></span></div></div>`;
		$("#back").onclick = () => this.results();
		$("#prev").onclick = () => this.review(pos - 1);
		$("#nextq").onclick = () => this.review(pos + 1);
		$$("[data-self]").forEach(b => b.onclick = () => this.mark(+b.dataset.self, b.dataset.v === "1"));
		const s1 = $("[data-self]");
		(s1 || $("#nextq:not([disabled])") || $("#back")).focus();
	},
	mark(k, ok) {
		const X = this.X, id = X.ids[X.pos];
		X.ans[id].self[k] = ok;
		X.g[id].res[k] = ok;
		this.settle();
		this.review(X.pos);
	},
};

/* ---------- 키 ---------- */
document.addEventListener("keydown", e => {
	if (!view || !view.mock || !Mock.X) return;
	const t = e.target, typing = t.tagName === "INPUT" || t.tagName === "TEXTAREA", X = Mock.X;
	if (e.key === "Escape") { e.preventDefault(); if (view.name === "mrev") Mock.results(); else Mock.quit(); return; }
	if (view.name === "exam") {
		if (e.key === "Enter" && e.ctrlKey) { e.preventDefault(); Mock.askSubmit(); return; }
		if (e.key === "PageDown" || (e.altKey && e.key === "ArrowRight") || (!typing && e.key === "ArrowRight")) { e.preventDefault(); Mock.go(X.pos + 1); return; }
		if (e.key === "PageUp" || (e.altKey && e.key === "ArrowLeft") || (!typing && e.key === "ArrowLeft")) { e.preventDefault(); Mock.go(X.pos - 1); return; }
		if (e.key === "Enter" && t.tagName !== "TEXTAREA" && (t.tagName !== "BUTTON" || t.classList.contains("opt"))) {
			e.preventDefault();
			const ins = $$("[data-k]");
			const after = typing ? ins.slice(ins.indexOf(t) + 1).find(el => !el.value) : null;
			if (after) after.focus(); else Mock.go(X.pos + 1);
			return;
		}
		if (!typing && /^[1-5]$/.test(e.key) && IMAP[X.ids[X.pos]].options) { e.preventDefault(); Mock.pick(+e.key); }
		return;
	}
	if (view.name === "mrev") {
		if (/^[12]$/.test(e.key)) {
			const it = IMAP[X.ids[X.pos]], a = X.ans[it.id];
			const k = (it.parts || []).findIndex((p, i) => p.type === "self" && a.self[i] === undefined);
			if (k >= 0) { e.preventDefault(); Mock.mark(k, e.key === "1"); }
			return;
		}
		if (e.key === "ArrowRight" && X.pos < X.ids.length - 1) { e.preventDefault(); Mock.review(X.pos + 1); }
		if (e.key === "ArrowLeft" && X.pos > 0) { e.preventDefault(); Mock.review(X.pos - 1); }
	}
});
