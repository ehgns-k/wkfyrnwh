"use strict";
/* 몰입 화면: 단원 학습, 카드, 문제, 모의고사, 버튼 설정 */

const CIRCLED = ["①", "②", "③", "④", "⑤"];

function playerFrame({ label = "", progress = null, count = "", right = "", body = "", foot = "", footCls = "", wide = false }) {
	return `
	<div class="p-top">
		<button class="icon-btn" data-close tabindex="-1">${ic("x")}</button>
		${label ? `<span class="label">${label}</span>` : ""}
		${progress !== null ? `<div class="bar"><i style="width:${Math.round(progress * 100)}%"></i></div>` : `<div style="flex:1"></div>`}
		${count ? `<span class="count">${count}</span>` : ""}
		${right}
	</div>
	<div class="p-body"><div class="p-inner ${wide ? "wide" : ""}">${body}</div><div class="more-mark" hidden>${ic("chev", "sm")}</div></div>
	<div class="p-foot ${footCls}"><div class="in ${wide ? "wide" : ""}">${foot}</div></div>`;
}
function mountPlayer(p, html, keepScroll) {
	const el = $(".player");
	const body0 = $(".p-body", el), top = keepScroll && body0 ? body0.scrollTop : 0;
	el.innerHTML = html;
	$("[data-close]", el).onclick = () => p.exit();
	Input.paintGlyphs(el);
	const af = $("[data-autofocus]", el) || App.focusables($(".p-foot", el))[0] || App.focusables(el)[0];
	if (af) af.focus({ preventScroll: true });
	const body = $(".p-body", el);
	body.style.scrollBehavior = "auto"; body.scrollTop = top; body.style.scrollBehavior = "";
	body.onscroll = () => App.moreMark();
	requestAnimationFrame(() => App.moreMark());
	return el;
}

/* ---------- 코드 빈칸 그리기 ---------- */
// code 안의 표시(⟦k⟧ 또는 [ n ])를 입력 칸으로 바꾼다. ctx는 위에 흐리게 보여 주는 전역 선언.
function codeFillHtml(code, ctx, re, slot) {
	const body = esc(code).replace(re, (_, k) => slot(k));
	return `<div class="codefill">${ctx ? `<div class="ctx">${esc(ctx)}</div>` : ""}${body}</div>`;
}
function slotInput(attr, val, accept, res, label) {
	const w = Math.max(7, Math.min(56, Math.max(accept.length, (val || "").length) + 3));
	const cls = res === true ? "right" : res === false ? "wrong" : res === "wait" ? "wait" : "";
	return `${label ? `<span class="bn">${label}</span>` : ""}<input ${attr} class="${cls}" style="width:${w}ch" value="${esc(val || "")}" autocomplete="off" spellcheck="false" ${res !== undefined ? "readonly tabindex=-1" : ""}>`;
}
// 틀린 칸 하나의 설명: 정답, 수업 메모, 실행 결과
function fixHtml(label, user, acceptList, note, why, acceptKey) {
	return `<div class="fix"><b>${label}</b><div class="grow">
		<div><code>${esc(acceptList[0])}</code>${user ? `<span class="mine">입력 <code>${esc(user)}</code></span>` : ""}</div>
		${why ? `<div class="why">${why}</div>` : ""}
		${note ? `<div class="note">${esc(note)}</div>` : ""}
	</div>${user && acceptKey && !why ? `<button class="btn sm ghost" data-accept="${esc(acceptKey)}">내 답도 맞음</button>` : ""}</div>`;
}
// 실행 결과를 짧은 이유로
function whyHtml(r) {
	if (!r || r.ok) return "";
	if (r.stage === "compile") return `<span class="tag">컴파일 오류</span> <code>${esc(r.line)}</code>`;
	if (r.stage === "timeout") return `<span class="tag">실행 시간 초과</span> 끝나지 않는 반복`;
	if (r.stage === "crash") return `<span class="tag">실행 오류</span> 잘못된 메모리 접근`;
	if (r.stage === "diff") return `<span class="tag">실행 결과 다름</span><div class="diff"><span>기대</span><code>${esc(r.exp)}</code><span>실제</span><code>${esc(r.got)}</code></div>`;
	return "";
}
function acceptUser(key, val) {
	const a = S.accept[key] = S.accept[key] || [];
	if (!a.includes(val)) a.push(val);
	save();
}

/* ---------- 문항 표시와 채점 ---------- */
class QView {
	constructor(q, ans) { this.q = q; this.ans = ans || { vals: [], self: [] }; this.phase = "answer"; this.g = null; this.showExplain = false; }
	meta() {
		const q = this.q;
		return `<div class="q-meta"><span class="chip">${chName(q.ch)}</span><span class="chip">${q.set === "mock" ? "모의고사" : "확인 문제"} ${q.no}</span>${q.kind === "wr" ? `<span class="chip">서답형</span>` : ""}${q.kind === "ms" ? `<span class="chip">모두 고르기</span>` : ""}${q.killer ? `<span class="chip killer">${ic("bolt", "sm")}킬러</span>` : ""}</div>`;
	}
	isWide() {
		// 코드나 긴 그림이 있는 문항은 넓은 화면에서 왼쪽 문제, 오른쪽 답으로 나눈다
		const q = this.q;
		const side = q.kind !== "wr" || q.parts.some(p => !p.inline);
		return side && (!!q.code || /<pre/.test(q.stem));
	}
	codeHtml() {
		const q = this.q, a = this.ans, g = this.g;
		return codeFillHtml(q.code, q.ctx, /⟦(\d+)⟧/g, k => {
			const i = +k, p = q.parts[i];
			const res = g ? g.parts[i] : (this.phase === "mark" ? undefined : undefined);
			const lock = g || this.phase === "mark" || this.phase === "wait";
			return slotInput(`data-p="${i}"`, a.vals[i], p.accept[0], g ? res : lock ? (this.phase === "wait" ? "wait" : null) : undefined, p.label.replace(/^\(\d\)\s*/, ""));
		});
	}
	optionsHtml() {
		const q = this.q, a = this.ans, g = this.g;
		const multi = q.kind === "ms", sel = multi ? (a.ms || []) : [a.sel];
		return `<div class="options ${multi ? "multi" : ""}">${q.options.map((o, i) => {
			const n = i + 1, on = sel.includes(n);
			let cls = on ? "sel" : "";
			if (g) {
				const right = multi ? q.answer.includes(n) : n === q.answer;
				cls = right ? (on || !multi ? "right" : "right missed") : on ? "wrong" : "";
			}
			return `<button class="opt ${cls}" data-o="${n}" ${g ? "tabindex=-1" : ""}><span class="n">${multi ? (on ? ic("check", "sm") : n) : n}</span><span>${o}</span></button>`;
		}).join("")}</div>`;
	}
	partsHtml(mode) {
		const q = this.q, a = this.ans, g = this.g;
		const list = q.parts.map((p, i) => [p, i]).filter(([p]) => !p.inline);
		if (!list.length) return "";
		return `<div class="parts">${list.map(([p, i]) => {
			const res = g ? g.parts[i] : undefined;
			const cls = res === true ? "right" : res === false ? "wrong" : "";
			const revealed = a.reveal || p.type === "self";
			const lock = g || this.phase === "mark";
			const field = p.type === "self"
				? `<textarea data-p="${i}" ${lock ? "readonly tabindex=-1" : ""}>${esc(a.vals[i] || "")}</textarea>`
				: `<input data-p="${i}" value="${esc(a.vals[i] || "")}" autocomplete="off" spellcheck="false" ${lock ? "readonly tabindex=-1" : ""}>`;
			let after = "";
			const showAns = (this.phase === "mark" && revealed) || (g && res !== true) || (mode === "review" && res !== true);
			if (showAns) {
				const model = p.model ? p.model : `<code>${esc(p.accept[0])}</code>`;
				after += `<div class="ans"><span class="tag">정답</span>${model.includes("<pre") || model.includes("<p>") ? model : model}</div>`;
			}
			if (this.phase === "mark" && revealed && a.self[i] === undefined)
				after += `<div class="self-mark"><button class="btn ok" data-mark="${i}:1">${ic("check", "sm")}맞음</button><button class="btn" data-mark="${i}:0">${ic("x", "sm")}틀림</button></div>`;
			return `<div class="part ${cls}"><div class="pl">${p.label}</div>${field}${after}</div>`;
		}).join("")}</div>`;
	}
	// 코드 칸 중 틀린 것의 설명
	codeFixesHtml() {
		const q = this.q, a = this.ans, g = this.g;
		if (!g || !q.code) return "";
		const jr = a.jr || {};
		const wrong = q.parts.map((p, i) => [p, i]).filter(([p, i]) => p.inline && g.parts[i] === false);
		if (!wrong.length) return "";
		return `<div class="fixes">${wrong.map(([p, i]) => fixHtml(p.label.replace(/^\(\d\)\s*/, ""), (a.vals[i] || "").trim(), p.accept, null, whyHtml(jr[i]), `${q.id}:${i}:${(a.vals[i] || "").trim()}`)).join("")}</div>`;
	}
	html(mode) {
		const q = this.q, g = this.g;
		const left = this.meta() + `<div class="prose">${q.stem}</div>` + (q.code ? this.codeHtml() : "");
		let right = "";
		if (q.kind === "mc" || q.kind === "ms") right += this.optionsHtml();
		else right += this.codeFixesHtml() + this.partsHtml(mode);
		if (q.refs) right += `<div class="row mt"><button class="btn ghost" data-refs>${ic("book", "sm")}코드 보기${glyph(q.set === "mock" && mode === "exam" ? "select" : "y")}</button></div>`;
		if (g || mode === "review" || mode === "mark") {
			const open = this.showExplain || mode === "review" || mode === "mark";
			right += open
				? `<div class="explain"><div class="h">${ic("book", "sm")}해설</div><div class="prose">${q.explain}</div></div>`
				: `<div class="row mt"><button class="btn ghost" data-explain>${ic("book", "sm")}해설${glyph("x")}</button></div>`;
		}
		if (this.isWide()) return `<div class="qgrid"><div class="qa">${left}</div><div class="qb">${right}</div></div>`;
		return left + right;
	}
	wire(root, onChange) {
		const q = this.q;
		$$("[data-o]", root).forEach(b => b.onclick = () => {
			if (this.g) return;
			const n = +b.dataset.o;
			if (q.kind === "ms") { const s = new Set(this.ans.ms || []); s.has(n) ? s.delete(n) : s.add(n); this.ans.ms = [...s].sort(); }
			else this.ans.sel = n;
			onChange("sel", false, n);
		});
		$$("[data-p]", root).forEach(el => el.oninput = () => {
			this.ans.vals[+el.dataset.p] = el.value;
			if (el.closest(".codefill")) el.style.width = Math.max(7, Math.min(30, Math.max(q.parts[+el.dataset.p].accept[0].length, el.value.length) + 3)) + "ch";
			onChange("input", true);
		});
		$$("[data-mark]", root).forEach(b => b.onclick = () => { const [i, v] = b.dataset.mark.split(":"); this.ans.self[+i] = v === "1"; onChange("mark"); });
		$$("[data-explain]", root).forEach(b => b.onclick = () => { this.showExplain = true; onChange("explain"); });
		$$("[data-refs]", root).forEach(b => b.onclick = () => openRefs(q));
		$$("[data-accept]", root).forEach(b => b.onclick = () => {
			const [id, i, ...v] = b.dataset.accept.split(":");
			acceptUser(`${id}:${i}`, v.join(":"));
			onChange("accept");
		});
	}
	toggleOpt(n) {
		const q = this.q;
		if (this.g || n > q.options.length) return false;
		if (q.kind === "ms") { const s = new Set(this.ans.ms || []); s.has(n) ? s.delete(n) : s.add(n); this.ans.ms = [...s].sort(); }
		else this.ans.sel = n;
		return true;
	}
	needsMark() {
		if (this.q.kind !== "wr") return false;
		return this.q.parts.some((p, i) => (p.type === "self" || (this.ans.reveal && !p.inline)) && this.ans.self[i] === undefined);
	}
	answered() {
		const q = this.q, a = this.ans;
		if (q.kind === "mc") return !!a.sel;
		if (q.kind === "ms") return !!(a.ms && a.ms.length);
		return a.reveal || q.parts.some((p, i) => (a.vals[i] || "").trim());
	}
}

/* 수업 코드 보기 */
function openRefs(q) {
	if (!q.refs) return;
	const ov = document.createElement("div");
	ov.className = "overlay";
	ov.innerHTML = `<div class="card refs" tabindex="-1"><div class="row between"><b>코드 보기</b><span class="muted">${q.refs.map(r => esc(r.name)).join(" · ")}</span></div>
		<div class="refs-body">${q.refs.map(r => `<pre class="code">${esc(r.code)}</pre>`).join("")}</div></div>`;
	document.body.appendChild(ov);
	const box = $(".refs-body", ov), prev = document.activeElement;
	const close = () => { ov.remove(); App.overlay = null; if (prev && prev.isConnected) prev.focus({ preventScroll: true }); };
	ov.onclick = e => { if (e.target === ov) close(); };
	$(".refs", ov).focus();
	App.overlay = {
		handle(a) {
			const h = box.clientHeight;
			if (a === "down") box.scrollBy({ top: h * 0.4, behavior: "smooth" });
			else if (a === "up") box.scrollBy({ top: -h * 0.4, behavior: "smooth" });
			else if (a === "r2") box.scrollBy({ top: h * 0.9, behavior: "smooth" });
			else if (a === "l2") box.scrollBy({ top: -h * 0.9, behavior: "smooth" });
			else if (["a", "b", "y", "select", "start"].includes(a)) close();
			return true;
		}
	};
}

/* 코드 칸 채점: 같은 뜻의 식 → 바로 정답, 아니면 컴파일러로 실행해 본다 */
async function judgeParts(q, ans) {
	const g = gradeQ(q, ans);
	if (!q.judge || !Judge.ready) return g;
	const jobs = q.parts.map((p, i) => [p, i]).filter(([p, i]) => p.type === "code" && g.parts[i] === false && (ans.vals[i] || "").trim());
	if (!jobs.length) return g;
	ans.jr = ans.jr || {};
	await Promise.all(jobs.map(async ([p, i]) => { ans.jr[i] = await Judge.check(q.judge, "p" + i, ans.vals[i]); }));
	return gradeQ(q, ans);
}

/* 즉시 채점 방식 문제 풀이 (단원 확인 문제, 킬러, 오답) */
class PracticeStep {
	constructor(q, done) { this.v = new QView(q); this.done = done; this.recorded = false; }
	isDone() { return this.v.phase === "result"; }
	render(frame) {
		const v = this.v, q = v.q;
		let foot = "", footCls = "";
		if (v.phase === "answer") {
			foot = `<div class="grow"></div>` +
				(q.kind === "wr" ? `<button class="btn" data-reveal>정답 보기${glyph("x")}</button>` : "") +
				`<button class="btn primary big" data-check ${v.answered() ? "" : "disabled"}>확인${glyph("a")}</button>`;
		} else if (v.phase === "wait") {
			foot = `<div class="grow verdict">${ic("clock")}채점 중</div>`;
		} else if (v.phase === "mark") {
			foot = `<div class="grow verdict">${ic("target")}자가 채점</div>`;
		} else {
			const g = v.g;
			footCls = g.ok ? "ok" : "bad";
			const word = g.ok ? "정답" : g.frac > 0 ? "부분 정답" : "오답";
			foot = `<div class="grow verdict">${ic(g.ok ? "check" : "x")}${word}</div><button class="btn ${g.ok ? "ok" : "bad"} big" data-next data-autofocus>계속${glyph("a")}</button>`;
		}
		const el = frame(v.html("practice"), foot, footCls, v.isWide());
		v.wire(el, (what, quiet) => {
			if (what === "sel") {
				this.rerender();
				if (q.kind === "mc") { const c = $("[data-check]"); if (c) c.focus(); }
				return;
			}
			if (what === "mark") { if (!v.needsMark()) this.finish(); else this.rerender(); return; }
			if (what === "accept") { this.finish(true); return; }
			if (what === "explain") { this.rerender(); const ex = $(".player .explain"); if (ex) ex.scrollIntoView({ block: "nearest", behavior: "smooth" }); return; }
			if (quiet) { const c = $("[data-check]"); if (c) c.disabled = !v.answered(); }
		});
		const p = $(".player");
		const ck = $("[data-check]", p); if (ck) ck.onclick = () => this.check();
		const rv = $("[data-reveal]", p); if (rv) rv.onclick = () => this.reveal();
		const nx = $("[data-next]", p); if (nx) nx.onclick = () => this.done(v.g.ok);
		if (v.phase === "answer" && !this.keepFocus) {
			const first = (q.kind === "mc" && v.ans.sel) ? ck : (q.kind === "ms" && this.lastOpt) ? $(`[data-o="${this.lastOpt}"]`, p) : ($("[data-p]:not([readonly])", p) || $("[data-o]", p));
			if (first) first.focus({ preventScroll: true });
		}
		if (v.phase === "mark") { const m = $("[data-mark]", p); if (m) { m.focus({ preventScroll: true }); m.scrollIntoView({ block: "nearest" }); } }
	}
	check() {
		if (!this.v.answered()) return;
		if (this.v.needsMark()) { this.v.phase = "mark"; this.rerender(); return; }
		this.finish();
	}
	reveal() { this.v.ans.reveal = true; this.v.phase = "mark"; this.rerender(); }
	async finish(again) {
		const v = this.v;
		v.phase = "wait"; this.rerender();
		v.g = again ? gradeQ(v.q, v.ans) : await judgeParts(v.q, v.ans);
		v.phase = "result";
		if (!this.recorded) { recordQ(v.q.id, v.g.ok); this.recorded = true; }
		else if (again && v.g.ok) { const r = S.q[v.q.id]; if (r) { r.last = true; if (r.mistake && r.tries === 1) delete r.mistake; save(); } }
		if (App.player && $(".player")) this.rerender();
	}
	handle(a) {
		const v = this.v, q = v.q;
		if (v.phase === "answer") {
			if (/^num[1-5]$/.test(a) && q.options) {
				const n = +a.slice(3);
				if (v.toggleOpt(n)) { this.lastOpt = n; this.keepFocus = true; this.rerender(); this.keepFocus = false; const c = $("[data-check]"); if (c) c.focus({ preventScroll: true }); }
				return true;
			}
			if (a === "x" && q.kind === "wr") { this.reveal(); return true; }
			if (a === "a") {
				const el = document.activeElement;
				if (el && el.dataset.o && q.kind === "ms") { const n = +el.dataset.o; v.toggleOpt(n); this.lastOpt = n; this.rerender(); return true; }
				if (el && el.dataset.p !== undefined) {
					const list = $$("[data-p]:not([readonly])", $(".player"));
					const i = list.indexOf(el);
					if (i < list.length - 1) list[i + 1].focus(); else this.check();
					return true;
				}
			}
		} else if (v.phase === "result") {
			if (a === "x" && !v.showExplain) { v.showExplain = true; this.rerender(); const ex = $(".player .explain"); if (ex) ex.scrollIntoView({ block: "nearest", behavior: "smooth" }); return true; }
		}
		if (a === "y" && q.refs) { openRefs(q); return true; }
		if (v.phase === "wait") return true;
		return false;
	}
}

/* ---------- 코드 빈칸 ---------- */
// 단원 진단과 '코드 빈칸 복습'에서 쓴다. 칸마다 같은 뜻의 식은 정답으로 본다.
class BlankStep {
	constructor(set, done) { this.set = set; this.done = done; this.vals = {}; this.res = null; this.jr = {}; this.wait = false; }
	key() { return "b" + this.set.items[0].n; }
	isDone() { return !!this.res; }
	accepts(it) { return it.accept.concat(S.accept["b:" + it.n] || []); }
	codeHtml() {
		return codeFillHtml(this.set.code, this.set.ctx, /\[ (\d+) \]/g, n => {
			const it = this.set.items.find(i => i.n === +n);
			return slotInput(`data-n="${n}"`, this.vals[n], it.accept[0], this.res ? this.res[n] : this.wait ? "wait" : undefined, n);
		});
	}
	render(frame, meta) {
		const r = this.res;
		const wrong = r ? this.set.items.filter(i => !r[i.n]) : [];
		const body = `<div class="kicker">${meta}</div><h1 class="step-title">${esc(this.set.title)}</h1>
			${this.codeHtml()}
			${r && wrong.length ? `<div class="fixes">${wrong.map(i => fixHtml(i.n, (this.vals[i.n] || "").trim(), i.accept, i.note, whyHtml(this.jr[i.n]), `b:${i.n}:${(this.vals[i.n] || "").trim()}`)).join("")}</div>` : ""}`;
		let foot, cls = "";
		if (this.wait) foot = `<div class="grow verdict">${ic("clock")}채점 중</div>`;
		else if (!r) foot = `<div class="grow"></div><button class="btn" data-reveal>정답 보기${glyph("x")}</button><button class="btn primary big" data-check>확인${glyph("a")}</button>`;
		else {
			const ok = this.set.items.length - wrong.length;
			cls = wrong.length ? "bad" : "ok";
			foot = `<div class="grow verdict">${ic(wrong.length ? "x" : "check")}${ok} / ${this.set.items.length}</div><button class="btn ${wrong.length ? "bad" : "ok"} big" data-next data-autofocus>계속${glyph("a")}</button>`;
		}
		frame(body, foot, cls);
		const p = $(".player");
		$$("[data-n]", p).forEach(el => el.oninput = () => {
			this.vals[el.dataset.n] = el.value;
			const it = this.set.items.find(i => i.n === +el.dataset.n);
			el.style.width = Math.max(7, Math.min(30, Math.max(it.accept[0].length, el.value.length) + 3)) + "ch";
		});
		const ck = $("[data-check]", p); if (ck) ck.onclick = () => this.check();
		const rv = $("[data-reveal]", p); if (rv) rv.onclick = () => this.check(true);
		const nx = $("[data-next]", p); if (nx) nx.onclick = () => this.done(wrong.length === 0);
		$$("[data-accept]", p).forEach(b => b.onclick = () => {
			const [, n, ...v] = b.dataset.accept.split(":");
			acceptUser("b:" + n, v.join(":"));
			this.grade(false);
			this.rerender();
		});
		if (!r && !this.wait) { const f = $("[data-n]", p); if (f) f.focus({ preventScroll: true }); }
	}
	grade(record) {
		this.res = {};
		let ok = 0;
		for (const it of this.set.items) {
			const v = (this.vals[it.n] || "").trim();
			const good = !!v && (CCanon.equal(v, this.accepts(it)) || !!(this.jr[it.n] && this.jr[it.n].ok));
			this.res[it.n] = good;
			if (record) { const b = S.blanks[it.n] || { tries: 0 }; b.tries++; b.ok = good; S.blanks[it.n] = b; }
			else if (good && S.blanks[it.n]) S.blanks[it.n].ok = true;
			if (good) ok++;
		}
		return ok;
	}
	async check(giveUp) {
		if (giveUp) for (const it of this.set.items) if (!(this.vals[it.n] || "").trim()) this.vals[it.n] = "";
		this.wait = true; this.rerender();
		const key = this.key();
		if (this.set.judge && Judge.ready) {
			const todo = this.set.items.filter(it => { const v = (this.vals[it.n] || "").trim(); return v && !CCanon.equal(v, this.accepts(it)); });
			await Promise.all(todo.map(async it => { this.jr[it.n] = await Judge.check(this.set.judge, String(it.n), this.vals[it.n]); }));
		}
		this.wait = false;
		const ok = this.grade(true);
		recordCode(key, ok === this.set.items.length);
		addXP(2 * ok + 3);
		save();
		if (App.player && $(".player")) this.rerender();
	}
	handle(a) {
		if (this.wait) return true;
		if (!this.res) {
			if (a === "x") { this.check(true); return true; }
			if (a === "a") {
				const el = document.activeElement;
				if (el && el.dataset.n) {
					const list = $$("[data-n]", $(".player")), i = list.indexOf(el);
					if (i < list.length - 1) list[i + 1].focus(); else this.check();
					return true;
				}
			}
		}
		return false;
	}
}

/* ---------- 단원 학습 ---------- */
function startChapter(chId, pos) {
	const L = S.lessons[chId] = S.lessons[chId] || { pos: 0 };
	if (pos !== undefined) L.pos = pos;
	else if (L.done) L.pos = 0;
	App.openPlayer(new LessonPlayer(chId));
}
// L/R로 앞뒤 단계를 오간다. 이미 푼 문제는 결과를 그대로 다시 보여 준다.
class LessonPlayer {
	constructor(chId) {
		if (!S.learnStart) { S.learnStart = dayKey(); save(); }
		this.ch = CHMAP[chId]; this.flow = flowOf(chId); this.L = S.lessons[chId]; this.step = null; this.steps = {};
	}
	get pos() { return this.L.pos || 0; }
	set pos(v) { this.L.pos = v; save(); }
	segName(it) { return { diag: "진단", lesson: "개념", practice: "확인 문제", done: "완료" }[it.seg]; }
	frame(body, foot, footCls, wide) {
		const cur = this.flow[this.pos];
		const nav = `<button class="btn ghost" data-prev ${this.pos ? "" : "disabled"} tabindex="-1">${ic("back", "sm")}${glyph("l")}</button>`;
		const nav2 = `<button class="btn ghost" data-fwd ${this.pos < this.flow.length - 1 ? "" : "disabled"} tabindex="-1">${glyph("r")}${ic("chev", "sm")}</button>`;
		const el = mountPlayer(this, playerFrame({
			label: `${chName(this.ch.id)} · ${this.segName(cur)}`, progress: this.pos / (this.flow.length - 1), count: `${this.pos + 1} / ${this.flow.length}`,
			right: `<button class="btn ghost" data-toc tabindex="-1">${ic("list", "sm")}목차${glyph("start")}</button>`,
			body, foot: nav + foot + nav2, footCls, wide
		}), this.keepScroll);
		this.keepScroll = false;
		$("[data-prev]", el).onclick = () => this.go(this.pos - 1);
		$("[data-fwd]", el).onclick = () => this.go(this.pos + 1);
		$("[data-toc]", el).onclick = () => this.toc();
		return el;
	}
	stepTitle(it) {
		const ch = this.ch;
		if (it.t === "blank") return `코드 빈칸 · ${ch.blanks[it.i].title}`;
		if (it.t === "gate") return "진단 결과";
		if (it.t === "step") return ch.lesson[it.i].title;
		if (it.t === "q") { const q = QMAP[it.id]; return `${q.no}번 ${stripTags(q.stem).replace(/\s+/g, " ").slice(0, 34)}`; }
		return "완료";
	}
	render() {
		const it = this.flow[this.pos], ch = this.ch;
		const seg = (s) => this.flow.filter(f => f.seg === s);
		const idxIn = (s) => seg(s).indexOf(it) + 1;
		const fr = (b, f, c, w) => this.frame(b, f, c, w);
		if (it.t === "blank") {
			this.step = this.steps[this.pos] = this.steps[this.pos] || new BlankStep(ch.blanks[it.i], () => this.next());
			this.step.rerender = () => { this.keepScroll = true; this.step.render(fr, `진단 · 코드 빈칸 ${idxIn("diag")} / ${ch.blanks.length}`); };
			this.step.render(fr, `진단 · 코드 빈칸 ${idxIn("diag")} / ${ch.blanks.length}`);
		} else if (it.t === "gate") {
			this.step = null;
			const ns = ch.blanks.flatMap(b => b.items.map(i => i.n));
			const ok = ns.filter(n => S.blanks[n] && S.blanks[n].ok).length;
			// 진단 결과로 학습 범위를 고른다: 전부 맞힘 → 확인 문제로, 70% 이상 → 핵심만, 그 밖 → 전체
			const rate = ns.length ? ok / ns.length : 0;
			const rec = rate === 1 ? "skip" : rate >= 0.7 ? "fast" : "full";
			const nFull = ch.lesson.length, nFast = ch.lesson.filter(s => !s.code).length;
			const opts = [["full", `전체 ${nFull}단계`], ...(nFast < nFull ? [["fast", `핵심만 ${nFast}단계`]] : []), ["skip", "확인 문제로"]];
			const keys = ["x", "y"].values();
			this.gateKeys = {};
			const foot = `<div class="grow"></div>` + opts.map(([k, label]) => {
				const g = k === rec ? "a" : keys.next().value;
				if (g !== "a") this.gateKeys[g] = k;
				return `<button class="btn ${k === rec ? "primary" : ""} big" data-gate="${k}" ${k === rec ? "data-autofocus" : ""}>${label}${glyph(g)}</button>`;
			}).join("");
			const body = `<div class="done-screen"><div class="kicker">진단 결과</div><div class="score-big">${ok}<small> / ${ns.length}</small></div>
				<div class="kpis"><div class="kpi"><b>${Math.round(100 * rate)}%</b><span>정답률</span></div><div class="kpi"><b>${nFull}</b><span>개념 단계</span></div><div class="kpi"><b>${ch.practice.length}</b><span>확인 문제</span></div></div></div>`;
			this.frame(body, foot);
			$$("[data-gate]").forEach(b => b.onclick = () => {
				const k = b.dataset.gate;
				this.L.fast = k === "fast"; this.L.skipped = k === "skip"; save();
				this.flow = flowOf(ch.id); this.steps = Object.fromEntries(Object.entries(this.steps).filter(([p]) => +p <= this.pos));
				this.go(k === "skip" ? segStart(ch.id, "practice") : this.pos + 1);
			});
		} else if (it.t === "step") {
			this.step = null;
			const s = ch.lesson[it.i];
			const body = `<div class="kicker">개념 ${idxIn("lesson")} / ${ch.lesson.length}</div><h1 class="step-title">${esc(s.title)}</h1><div class="prose">${s.html}</div>`;
			const foot = `<div class="grow"></div><button class="btn primary big" data-next data-autofocus>계속${glyph("a")}</button>`;
			const el = this.frame(body, foot);
			$$(".prose img", el).forEach(img => { img.tabIndex = 0; img.dataset.f = 1; img.onclick = () => openLightbox(img.src); });
			$("[data-next]").onclick = () => { if (!this.seen(it)) addXP(3); this.next(); };
		} else if (it.t === "q") {
			this.step = this.steps[this.pos] = this.steps[this.pos] || new PracticeStep(QMAP[it.id], () => this.next());
			const k = `<div class="kicker">확인 문제 ${idxIn("practice")} / ${ch.practice.length}</div>`;
			this.step.rerender = () => { this.keepScroll = true; this.step.render((b, f, c, w) => this.frame(k + b, f, c, w)); };
			this.step.render((b, f, c, w) => this.frame(k + b, f, c, w));
		} else {
			this.step = null;
			const first = !this.L.done;
			this.L.done = true; save();
			if (first) addXP(30);
			const qs = ch.practice.map(id => S.q[id]).filter(Boolean);
			const acc = qs.length ? Math.round(100 * qs.filter(r => r.last).length / qs.length) : 0;
			const body = `<div class="done-screen"><div class="done-badge">${ic("check")}</div><h1>${chName(ch.id)} 완료</h1><div class="sub">${esc(ch.title)}</div>
				<div class="kpis"><div class="kpi"><b>${acc}%</b><span>확인 문제</span></div><div class="kpi"><b>${ch.cards.length}</b><span>새 카드</span></div><div class="kpi"><b>${mastery(ch.id)}%</b><span>숙련도</span></div></div></div>`;
			// 단원을 마치면 바로 이 단원의 코드를 써 보고(키보드), 개념 카드는 오늘 복습에 들어간다
			const codeIds = ch.cards.filter(id => isCode(id));
			const foot = `<div class="grow"></div><button class="btn big" data-cards>개념 카드${glyph("y")}</button>${codeIds.length ? `<button class="btn big" data-code>코드 쓰기 ${codeIds.length}${glyph("x")}</button>` : ""}<button class="btn primary big" data-home data-autofocus>완료${glyph("a")}</button>`;
			this.frame(body, foot);
			$("[data-home]").onclick = () => { this.L.pos = 0; save(); App.closePlayer(() => App.go("home")); };
			$("[data-cards]").onclick = () => { this.L.pos = 0; save(); App.closePlayer(() => startCards(ch.id)); };
			const cd = $("[data-code]"); if (cd) cd.onclick = () => { this.L.pos = 0; save(); App.closePlayer(() => startCodeSession(codeIds.map(id => ({ t: "card", id })))); };
		}
	}
	seen(it) { this.L.seen = this.L.seen || {}; const k = it.t + (it.i ?? it.id); const s = !!this.L.seen[k]; this.L.seen[k] = 1; return s; }
	go(p) { if (p >= 0 && p < this.flow.length && p !== this.pos) { this.pos = p; this.render(); } }
	next() { this.go(this.pos + 1); }
	async toc() {
		const items = this.flow.map((it, k) => {
			const st = this.steps[k];
			const mark = k === this.pos ? "▶ " : st && st.isDone && st.isDone() ? "✓ " : "";
			return { label: `${mark}${this.segName(it)} · ${this.stepTitle(it)}`, value: k, primary: k === this.pos };
		});
		const v = await openSheet("목차", items, true);
		if (v !== null && v !== undefined) this.go(v);
	}
	handle(a) {
		const it = this.flow[this.pos];
		if (this.step && this.step.handle(a)) return true;
		if (a === "l") { this.go(this.pos - 1); return true; }
		if (a === "r") { this.go(this.pos + 1); return true; }
		if (a === "start") { this.toc(); return true; }
		if (it.t === "step" && a === "a" && document.activeElement && document.activeElement.tagName === "IMG") { openLightbox(document.activeElement.src); return true; }
		if (it.t === "gate" && this.gateKeys && this.gateKeys[a]) { $(`[data-gate="${this.gateKeys[a]}"]`).click(); return true; }
		if (it.t === "done" && a === "y") { $("[data-cards]").click(); return true; }
		if (it.t === "done" && a === "x" && $("[data-code]")) { $("[data-code]").click(); return true; }
		return false;
	}
	exit() { saveNow(); App.closePlayer(); }
}

/* ---------- 코드 쓰기: 코드 카드와 코드 빈칸 복습 ---------- */
// 코드는 뒤집어 보는 대신 직접 써 본다. 칸마다 같은 뜻의 식이면 정답이고,
// 결과에 따라 간격 반복 일정이 자동으로 정해진다(전부 맞으면 알맞음, 하나라도 틀리면 다시).
const ivlText = due => {
	const ms = due - Date.now();
	if (ms < 60 * MIN) return `${Math.max(1, Math.round(ms / MIN))}분`;
	if (ms < DAY) return `${Math.round(ms / (60 * MIN))}시간`;
	return `${Math.round(ms / DAY)}일`;
};
class CodeCardStep {
	constructor(id, done) { this.id = id; this.c = CMAP[id]; this.done = done; this.vals = {}; this.res = null; this.isNew = cardState(id).state === "new"; }
	isDone() { return !!this.res; }
	accepts(k) { return [this.c.slots[k]].concat(S.accept[`${this.id}:${k}`] || []); }
	codeHtml() {
		return codeFillHtml(this.c.code, "", /⟦(\d+)⟧/g, k => slotInput(`data-n="${k}"`, this.vals[k], this.c.slots[+k], this.res ? this.res[k] : undefined, ""));
	}
	render(frame, meta) {
		const r = this.res, c = this.c;
		const wrong = r ? c.slots.map((_, k) => k).filter(k => !r[k]) : [];
		const body = `<div class="kicker">${meta}${this.isNew ? " · 새 카드" : ""}</div><div class="prose card-q">${c.front}</div>
			${this.codeHtml()}
			${r && wrong.length ? `<div class="fixes">${wrong.map(k => fixHtml(k + 1, (this.vals[k] || "").trim(), [c.slots[k]], null, "", `${this.id}:${k}:${(this.vals[k] || "").trim()}`)).join("")}</div>` : ""}
			${r && c.note ? `<div class="explain"><div class="prose">${c.note}</div></div>` : ""}`;
		let foot, cls = "";
		if (!r) foot = `<div class="grow"></div><button class="btn" data-reveal>정답 보기${glyph("x")}</button><button class="btn primary big" data-check>확인${glyph("a")}</button>`;
		else {
			cls = wrong.length ? "bad" : "ok";
			foot = `<div class="grow verdict">${ic(wrong.length ? "x" : "check")}${c.slots.length - wrong.length} / ${c.slots.length}<span class="muted ivl">다음 ${ivlText(S.cards[this.id].due)}</span></div><button class="btn ${wrong.length ? "bad" : "ok"} big" data-next data-autofocus>계속${glyph("a")}</button>`;
		}
		frame(body, foot, cls);
		const p = $(".player");
		$$("[data-n]", p).forEach(el => el.oninput = () => {
			this.vals[el.dataset.n] = el.value;
			el.style.width = Math.max(7, Math.min(56, Math.max(c.slots[+el.dataset.n].length, el.value.length) + 3)) + "ch";
		});
		const ck = $("[data-check]", p); if (ck) ck.onclick = () => this.check();
		const rv = $("[data-reveal]", p); if (rv) rv.onclick = () => this.check(true);
		const nx = $("[data-next]", p); if (nx) nx.onclick = () => this.done(wrong.length === 0);
		$$("[data-accept]", p).forEach(b => b.onclick = () => {
			const [id, k, ...v] = b.dataset.accept.split(":");
			acceptUser(`${id}:${k}`, v.join(":"));
			this.grade();
			// 내 답이 맞았던 것이면 일정도 맞힌 것으로 다시 정한다
			if (c.slots.every((_, j) => this.res[j])) { S.cards[this.id] = this.before; rateCard(this.id, 3); }
			this.rerender();
		});
		if (!r) { const f = $("[data-n]", p); if (f) f.focus({ preventScroll: true }); }
	}
	grade() {
		this.res = {};
		const sl = this.c.slots;
		sl.forEach((_, k) => { const v = (this.vals[k] || "").trim(); this.res[k] = !!v && CCanon.equal(v, this.accepts(k)); });
		// 서로 영향을 주지 않는 두 문장의 순서를 바꿔 쓴 경우도 맞음
		const lhs = t => { const m = /^(.*?[^=!<>])=(?!=)/.exec(t); return m ? m[1].replace(/\s+/g, "") : null; };
		const flat = t => t.replace(/\s+/g, "");
		const indep = (x, y) => { const lx = lhs(x), ly = lhs(y); return lx && ly && !flat(y).includes(lx) && !flat(x).includes(ly); };
		sl.forEach((_, k) => {
			if (this.res[k]) return;
			const v = (this.vals[k] || "").trim();
			if (!v) return;
			for (let j = 0; j < sl.length; j++) {
				if (j === k || this.res[j]) continue;
				const w = (this.vals[j] || "").trim();
				if (w && CCanon.equal(v, [sl[j]]) && CCanon.equal(w, [sl[k]]) && indep(sl[j], sl[k])) { this.res[k] = this.res[j] = true; break; }
			}
		});
		return sl.filter((_, k) => this.res[k]).length;
	}
	check(giveUp) {
		const ok = this.grade();
		const all = ok === this.c.slots.length && !giveUp;
		this.before = S.cards[this.id] ? Object.assign({}, S.cards[this.id]) : undefined;
		if (!this.before) delete S.cards[this.id];
		rateCard(this.id, all ? 3 : 1);
		addXP(ok);
		this.rerender();
	}
	handle(a) {
		if (!this.res) {
			if (a === "x") { this.check(true); return true; }
			if (a === "a") {
				const el = document.activeElement;
				if (el && el.dataset.n !== undefined) {
					const list = $$("[data-n]", $(".player")), i = list.indexOf(el);
					if (i < list.length - 1) list[i + 1].focus(); else this.check();
					return true;
				}
			}
		}
		return false;
	}
}
function startCodeSession(items) {
	const q = items || codeQueue();
	if (!q.length) { toast("쓸 코드 없음"); return; }
	App.openPlayer(new CodeSession(q));
}
class CodeSession {
	constructor(q) { this.q = q.slice(); this.done = 0; this.ok = 0; this.retry = new Set(); this.step = null; }
	render() {
		const it = this.q[0];
		if (!it) return this.finish();
		const next = ok => {
			this.q.shift(); this.done++; if (ok) this.ok++;
			// 틀린 코드 카드는 이번 세션 안에서 몇 장 뒤에 한 번 더 쓴다
			if (!ok && it.t === "card" && !this.retry.has(it.id)) { this.retry.add(it.id); this.q.splice(Math.min(this.q.length, 3), 0, it); }
			this.render();
		};
		const label = "코드 쓰기", total = this.done + this.q.length;
		const fr = (b, f, c) => mountPlayer(this, playerFrame({ label, progress: this.done / total, count: `${this.q.length}개 남음`, body: b, foot: f, footCls: c }), this.keep);
		if (it.t === "card") {
			this.step = new CodeCardStep(it.id, next);
			const meta = chName(CMAP[it.id].ch) + " · 코드 카드";
			this.step.rerender = () => { this.keep = true; this.step.render(fr, meta); this.keep = false; };
			this.step.render(fr, meta);
		} else {
			const set = blankSet(it.key);
			this.step = new BlankStep(set, next);
			const meta = chName(set.ch) + " · 코드 빈칸";
			this.step.rerender = () => { this.keep = true; this.step.render(fr, meta); this.keep = false; };
			this.step.render(fr, meta);
		}
	}
	handle(a) { return this.step ? this.step.handle(a) : false; }
	finish() {
		this.step = null;
		const body = `<div class="done-screen"><div class="done-badge">${ic("check")}</div><h1>코드 쓰기 완료</h1>
			<div class="kpis"><div class="kpi"><b>${this.ok} / ${this.done}</b><span>전부 정답</span></div><div class="kpi"><b>${codeQueue().length}</b><span>남은 코드</span></div></div></div>`;
		mountPlayer(this, playerFrame({ label: "코드 쓰기", progress: 1, body, foot: `<div class="grow"></div><button class="btn primary big" data-autofocus data-end>완료${glyph("a")}</button>` }));
		$("[data-end]").onclick = () => App.closePlayer();
	}
	exit() { saveNow(); App.closePlayer(); }
}

/* ---------- 카드 ---------- */
function startCards(chId) {
	const now = Date.now();
	let due = dueCards(now), fresh = newCardQuota();
	if (chId) {
		const cs = CHMAP[chId].cards.filter(id => !isCode(id)), set = new Set(cs);
		due = due.filter(id => set.has(id));
		fresh = cs.filter(id => !S.cards[id]).slice(0, 40);
		if (!due.length && !fresh.length) due = cs.slice();
	}
	due.sort((a, b) => (S.cards[a] ? S.cards[a].due : 0) - (S.cards[b] ? S.cards[b].due : 0));
	const q = [...due, ...fresh];
	if (!q.length) { toast("복습할 카드 없음"); return; }
	App.openPlayer(new CardPlayer(q));
}
class CardPlayer {
	constructor(queue) { this.queue = queue; this.total = queue.length; this.flipped = false; this.done = 0; this.good = 0; this.seen = 0; }
	render() {
		const id = this.queue[0];
		if (!id) return this.finish();
		const c = CMAP[id], st = cardState(id);
		const stateChip = st.state === "new" ? `<span class="chip primary">새 카드</span>` : st.state === "review" ? `<span class="chip">복습</span>` : `<span class="chip">학습 중</span>`;
		const body = `<div class="fc">
			<div class="row between"><span class="face-label">${chName(c.ch)}</span>${stateChip}</div>
			<div class="front prose">${c.front}</div>
			${this.flipped ? `<div class="divider"></div><div class="back prose">${c.back}</div>` : ""}
		</div>`;
		let foot;
		if (!this.flipped) foot = `<div class="grow"></div><button class="btn primary big" data-flip data-autofocus style="min-width:220px">정답 보기${glyph("a")}</button><div class="grow"></div>`;
		else {
			const R = [[1, "again", "다시", "b"], [2, "hard", "어려움", "y"], [3, "good", "알맞음", "a"], [4, "easy", "쉬움", "x"]];
			foot = `<div class="rates">${R.map(([g, cls, label, act]) => `<button class="rate ${cls}" data-rate="${g}" ${g === 3 ? "data-autofocus" : ""}>${label}<small>${previewIvl(st, g)}${glyph(act)}</small></button>`).join("")}</div>`;
		}
		mountPlayer(this, playerFrame({ label: "개념 카드", progress: this.done / (this.done + this.queue.length), count: `${this.queue.length}장 남음`, body, foot }));
		const f = $("[data-flip]"); if (f) f.onclick = () => this.flip();
		$$("[data-rate]").forEach(b => b.onclick = () => this.rate(+b.dataset.rate));
	}
	flip() { this.flipped = true; this.render(); }
	rate(g) {
		const id = this.queue.shift();
		rateCard(id, g);
		this.done++; if (g >= 3) this.good++;
		const n = S.cards[id];
		// 짧은 간격으로 다시 볼 카드는 이번 학습 안에서 다시 보여 준다
		if (n.due - Date.now() < 20 * MIN) this.queue.splice(Math.min(this.queue.length, 4), 0, id);
		this.flipped = false;
		this.render();
	}
	handle(a) {
		if (!this.queue.length) return false;
		if (!this.flipped) { if (a === "a" || a === "x" || a === "y") { this.flip(); return true; } return false; }
		const map = { b: 1, y: 2, a: 3, x: 4, num1: 1, num2: 2, num3: 3, num4: 4 };
		if (a in map) { this.rate(map[a]); return true; }
		if (a === "left" || a === "up") { App.move($(".p-foot"), -1); return true; }
		if (a === "right" || a === "down") { App.move($(".p-foot"), 1); return true; }
		return false;
	}
	finish() {
		this.queue = [];
		const body = `<div class="done-screen"><div class="done-badge">${ic("check")}</div><h1>복습 완료</h1>
			<div class="kpis"><div class="kpi"><b>${this.done}</b><span>평가</span></div><div class="kpi"><b>${this.done ? Math.round(100 * this.good / this.done) : 0}%</b><span>기억</span></div><div class="kpi"><b>+${this.done * 2}</b><span>XP</span></div></div></div>`;
		mountPlayer(this, playerFrame({ label: "개념 카드", progress: 1, body, foot: `<div class="grow"></div><button class="btn primary big" data-autofocus data-end>완료${glyph("a")}</button>` }));
		$("[data-end]").onclick = () => App.closePlayer();
	}
	exit() { App.closePlayer(); }
}

/* ---------- 문제 풀이 (킬러, 오답) ---------- */
function startQuiz(ids, title) {
	if (!ids.length) { toast("풀 문항 없음"); return; }
	App.openPlayer(new QuizPlayer(ids, title));
}
class QuizPlayer {
	constructor(ids, title) { this.ids = ids; this.title = title; this.i = 0; this.ok = 0; this.step = null; }
	frame(b, f, c, w) { const el = mountPlayer(this, playerFrame({ label: this.title, progress: this.i / this.ids.length, count: `${this.i + 1} / ${this.ids.length}`, body: b, foot: f, footCls: c, wide: w }), this.keep); this.keep = false; return el; }
	render() {
		if (this.i >= this.ids.length) return this.finish();
		this.step = new PracticeStep(QMAP[this.ids[this.i]], ok => { if (ok) this.ok++; this.i++; this.render(); });
		this.step.rerender = () => { this.keep = true; this.step.render((b, f, c, w) => this.frame(b, f, c, w)); };
		this.step.render((b, f, c, w) => this.frame(b, f, c, w));
	}
	handle(a) { return this.step ? this.step.handle(a) : false; }
	finish() {
		this.step = null;
		const body = `<div class="done-screen"><div class="done-badge">${ic("check")}</div><h1>${esc(this.title)} 완료</h1>
			<div class="kpis"><div class="kpi"><b>${this.ok} / ${this.ids.length}</b><span>정답</span></div><div class="kpi"><b>${mistakes().length}</b><span>남은 오답</span></div></div></div>`;
		mountPlayer(this, playerFrame({ label: this.title, progress: 1, body, foot: `<div class="grow"></div><button class="btn primary big" data-autofocus data-end>완료${glyph("a")}</button>` }));
		$("[data-end]").onclick = () => App.closePlayer();
	}
	exit() { App.closePlayer(); }
}

/* ---------- 모의고사 ---------- */
function startMock() { App.openPlayer(new MockPlayer()); }
class MockPlayer {
	constructor() {
		this.ses = S.mockSession; this.ids = D.mock.items;
		this.timer = setInterval(() => this.tick(), 1000);
	}
	get i() { return this.ses.cur || 0; }
	set i(v) { this.ses.cur = v; save(); }
	remain() { return Math.max(0, D.mock.minutes * 60 - Math.floor((Date.now() - this.ses.start) / 1000)); }
	tick() {
		const r = this.remain(), t = $(".player .timer");
		if (t) { t.lastChild.textContent = `${pad2(Math.floor(r / 60))}:${pad2(r % 60)}`; t.classList.toggle("low", r < 300); }
		if (r <= 0) { clearInterval(this.timer); this.submit(true); }
	}
	render(keep) {
		const id = this.ids[this.i], q = QMAP[id];
		const ans = this.ses.answers[id] = this.ses.answers[id] || { vals: [], self: [] };
		this.v = new QView(q, ans);
		const r = this.remain();
		const body = this.v.html("exam") + (q.kind === "wr" ? `<div class="row mt"><button class="btn ${ans.reveal ? "primary" : ""}" data-selfmode>${ic("target", "sm")}자가 채점으로 표시${glyph("x")}</button></div>` : "");
		const last = this.i === this.ids.length - 1;
		const foot = `<button class="btn ghost" data-prev ${this.i ? "" : "disabled"}>${ic("back", "sm")}이전${glyph("l")}</button>
			<button class="btn ghost" data-grid>${ic("list", "sm")}문항${glyph("y")}</button><div class="grow"></div>
			${last ? `<button class="btn primary big" data-submit>제출${glyph("start")}</button>` : `<button class="btn primary big" data-next>다음${glyph("r")}</button>`}`;
		const el = mountPlayer(this, playerFrame({ label: "실전 모의고사", progress: Object.keys(this.ses.answers).filter(k => new QView(QMAP[k], this.ses.answers[k]).answered()).length / this.ids.length, count: `${this.i + 1} / ${this.ids.length}`, right: `<span class="timer">${ic("clock", "sm")}<span>${pad2(Math.floor(r / 60))}:${pad2(r % 60)}</span></span>`, body, foot, wide: this.v.isWide() }), keep);
		this.v.wire(el, (what, quiet, n) => { save(); if (what === "sel") { this.render(true); if (q.kind === "mc") { const b = $("[data-next]") || $("[data-submit]"); b.focus(); } else $(`[data-o="${n}"]`).focus({ preventScroll: true }); } });
		if (!keep) {
			const f = $(".opt.sel", el) || $("[data-o]", el) || $("[data-p]", el);
			if (f) f.focus({ preventScroll: true });
		}
		$("[data-prev]").onclick = () => this.go(this.i - 1);
		const nx = $("[data-next]"); if (nx) nx.onclick = () => this.go(this.i + 1);
		const sb = $("[data-submit]"); if (sb) sb.onclick = () => this.submit();
		$("[data-grid]").onclick = () => this.grid();
		const sm = $("[data-selfmode]"); if (sm) sm.onclick = () => { ans.reveal = !ans.reveal; save(); this.render(); };
	}
	go(i) { if (i >= 0 && i < this.ids.length) { this.i = i; this.render(); } }
	grid() {
		const ov = document.createElement("div");
		ov.className = "overlay";
		ov.innerHTML = `<div class="card pad pop" style="width:min(560px,92vw)"><div class="row between" style="margin-bottom:14px"><b>문항</b><span class="timer">${ic("clock", "sm")}<span>${pad2(Math.floor(this.remain() / 60))}:${pad2(this.remain() % 60)}</span></span></div>
			<div class="navgrid">${this.ids.map((id, k) => `<button class="${new QView(QMAP[id], this.ses.answers[id]).answered() ? "ans" : ""} ${k === this.i ? "cur" : ""}" data-k="${k}">${k + 1}</button>`).join("")}</div>
			<div class="row mt2"><div class="grow"></div><button class="btn primary" data-sub>제출</button></div></div>`;
		document.body.appendChild(ov);
		const close = () => { ov.remove(); App.overlay = null; };
		$$("[data-k]", ov).forEach(b => b.onclick = () => { close(); this.go(+b.dataset.k); });
		$("[data-sub]", ov).onclick = () => { close(); this.submit(); };
		ov.onclick = e => { if (e.target === ov) close(); };
		const btns = $$("[data-k]", ov);
		App.overlay = {
			handle(a) {
				const i = btns.indexOf(document.activeElement);
				const mv = d => { const n = btns[Math.min(btns.length - 1, Math.max(0, (i < 0 ? 0 : i) + d))]; n.focus(); };
				if (a === "left") mv(-1); else if (a === "right") mv(1);
				else if (a === "up") mv(-10); else if (a === "down") { if (i >= 20) $("[data-sub]", ov).focus(); else mv(10); }
				else if (a === "a") document.activeElement.click();
				else if (a === "b" || a === "y") close();
				return true;
			}
		};
		btns[this.i].focus();
	}
	async submit(force) {
		if (!force) {
			const un = this.ids.filter(id => !new QView(QMAP[id], this.ses.answers[id]).answered()).length;
			if (!await confirmSheet(un ? `미응답 ${un}문항` : "답안 제출", "제출")) return;
		}
		clearInterval(this.timer);
		this.ses.used = Math.min(D.mock.minutes * 60, Math.floor((Date.now() - this.ses.start) / 1000));
		if (Judge.ready) {
			toast("채점 중");
			for (const id of this.ids) if (QMAP[id].judge && this.ses.answers[id]) await judgeParts(QMAP[id], this.ses.answers[id]);
		}
		this.ses.submitted = true; save();
		App.player = new MockMarkPlayer(this.ses);
		App.player.render();
	}
	handle(a) {
		if (/^num[1-5]$/.test(a) && this.v.q.options) { if (this.v.toggleOpt(+a.slice(3))) { save(); this.render(true); } return true; }
		if (a === "select" && this.v.q.refs) { openRefs(this.v.q); return true; }
		if (a === "l") { this.go(this.i - 1); return true; }
		if (a === "r") { this.go(this.i + 1); return true; }
		if (a === "y") { this.grid(); return true; }
		if (a === "x" && this.v.q.kind === "wr") { $("[data-selfmode]").click(); return true; }
		if (a === "start") { this.pause(); return true; }
		if (a === "a") {
			const el = document.activeElement;
			if (el && el.dataset.o) { el.click(); return true; }
			if (el && (el.tagName === "INPUT" || el.tagName === "TEXTAREA")) { const l = $$("[data-p]", $(".player")), k = l.indexOf(el); if (k < l.length - 1) l[k + 1].focus(); else ($("[data-next]") || $("[data-submit]")).focus(); return true; }
		}
		return false;
	}
	async pause() {
		const v = await openSheet("일시 정지", [{ label: "계속", value: "go", primary: true }, { label: "문항 목록", value: "grid" }, { label: "제출", value: "sub" }, { label: "그만두기", value: "exit" }]);
		if (v === "grid") this.grid(); else if (v === "sub") this.submit(); else if (v === "exit") this.exit();
	}
	// 도중에 나가면 응시를 취소한다. 답안과 시간은 지운다.
	async exit() {
		if (!await openSheet("모의고사 그만두기", [{ label: "계속 풀기", value: false, primary: true }, { label: "그만두고 답안 삭제", value: true }])) return;
		clearInterval(this.timer);
		S.mockSession = null; saveNow();
		App.closePlayer(() => App.go("mock"));
	}
}

/* 서술형 자가 채점 후 결과 저장 */
class MockMarkPlayer {
	constructor(ses) {
		this.ses = ses;
		this.list = D.mock.items.filter(id => QMAP[id].kind === "wr" && new QView(QMAP[id], ses.answers[id] || { vals: [], self: [] }).needsMark());
		this.k = 0;
	}
	render() {
		if (this.k >= this.list.length) return this.finalize();
		const id = this.list[this.k], q = QMAP[id];
		const ans = this.ses.answers[id] = this.ses.answers[id] || { vals: [], self: [] };
		this.v = new QView(q, ans); this.v.phase = "mark";
		const body = this.v.html("mark");
		const el = mountPlayer(this, playerFrame({ label: "서답형 자가 채점", progress: this.k / this.list.length, count: `${this.k + 1} / ${this.list.length}`, body, foot: `<div class="grow verdict">${ic("target")}자가 채점</div>`, wide: this.v.isWide() }));
		this.v.wire(el, what => { if (what === "mark") { save(); if (!this.v.needsMark()) { this.k++; } this.render(); } });
		const m = $("[data-mark]", el); if (m) { m.focus({ preventScroll: true }); m.scrollIntoView({ block: "nearest" }); }
	}
	handle(a) { if (a === "y" && this.v.q.refs) { openRefs(this.v.q); return true; } return false; }
	finalize() {
		const ses = this.ses, r = mockScore(ses.answers);
		r.items.forEach(it => recordQ(it.id, it.g.ok));
		addXP(50);
		S.mocks.push({ date: `${dayKey()} ${pad2(new Date().getHours())}:${pad2(new Date().getMinutes())}`, used: ses.used, answers: ses.answers, pts: r.pts });
		S.mockSession = null; saveNow();
		const i = S.mocks.length - 1;
		App.closePlayer(() => App.go("mock-result", { i }));
	}
	exit() { this.finalize(); }
}

/* 결과 다시 보기 */
function startReview(ids, k, answers) { App.openPlayer(new ReviewPlayer(ids, k, answers)); }
class ReviewPlayer {
	constructor(ids, k, answers) { this.ids = ids; this.k = k; this.answers = answers; }
	render() {
		const id = this.ids[this.k], q = QMAP[id];
		const v = new QView(q, this.answers[id] || { vals: [], self: [] });
		v.g = gradeQ(q, v.ans);
		const g = v.g;
		const foot = `<button class="btn ghost" data-prev ${this.k ? "" : "disabled"}>${ic("back", "sm")}이전${glyph("l")}</button><div class="grow verdict" style="justify-content:center">${g.ok ? "정답" : g.frac > 0 ? "부분 정답" : "오답"}</div><button class="btn primary big" data-next data-autofocus ${this.k < this.ids.length - 1 ? "" : "disabled"}>다음${glyph("r")}</button>`;
		const el = mountPlayer(this, playerFrame({ label: "결과 보기", progress: (this.k + 1) / this.ids.length, count: `${this.k + 1} / ${this.ids.length}`, body: v.html("review"), foot, footCls: g.ok ? "ok" : "bad", wide: v.isWide() }));
		v.wire(el, () => this.render());
		this.q = q;
		$("[data-prev]").onclick = () => { this.k--; this.render(); };
		$("[data-next]").onclick = () => { this.k++; this.render(); };
	}
	handle(a) {
		if (a === "l" && this.k > 0) { this.k--; this.render(); return true; }
		if (a === "r" && this.k < this.ids.length - 1) { this.k++; this.render(); return true; }
		if (a === "y" && this.q.refs) { openRefs(this.q); return true; }
		return false;
	}
	exit() { App.closePlayer(); }
}

/* ---------- 버튼 설정 ---------- */
// 버튼을 차례로 눌러 지정한다. 처음 컨트롤러를 쓸 때 자동으로 열린다.
function startCalibration(after, auto) {
	const order = CALIB_ORDER;
	const map = {};
	let k = 0, dup = false;
	const wasOnb = Onboarding.active;
	Onboarding.active = false;
	const back = () => {
		Input.capture = null;
		App.closePlayer(() => {
			if (wasOnb) { Onboarding.active = true; Onboarding.render(); after && after(); }
			else if (auto) App.go(App.page || "home", App.params);
			else App.go("settings");
		});
	};
	const p = {
		calib: true,
		render() {
			if (k >= order.length) {
				S.pad = { v: 2, asked: true, map }; saveNow();
				toast("버튼 설정 완료");
				back();
				return;
			}
			const a = order[k];
			const body = `<div class="done-screen" style="padding-top:48px"><div class="kicker">버튼 설정 ${k + 1} / ${order.length}</div>
				<div class="calib-key">${PAD_LABEL[a]}</div><div class="sub" style="font-size:18px;font-weight:650">${ACTION_NAME[a]}</div>
				<div class="calib-dup">${dup ? "이미 지정한 버튼" : ""}</div></div>`;
			mountPlayer(p, playerFrame({ label: "컨트롤러", progress: k / order.length, body, foot: `${k ? `<button class="btn ghost" data-undo>${ic("back", "sm")}이전</button>` : ""}<div class="grow"></div><button class="btn" data-skipbtn>건너뛰기</button>` }));
			$("[data-skipbtn]").onclick = () => { k++; dup = false; p.render(); };
			const u = $("[data-undo]"); if (u) u.onclick = () => { k--; delete map[order[k]]; dup = false; p.render(); };
			document.activeElement && document.activeElement.blur && document.activeElement.blur();
			Input.waitRaw(raw => {
				if (Object.values(map).some(m => m.raw === raw)) { dup = true; p.render(); return; }
				map[a] = { raw }; k++; dup = false; p.render();
			});
		},
		handle() { return true; },
		exit() {
			// 도중에 나가면 이미 지정한 것만 쓰지 않고 이전 설정을 유지한다
			if (!S.pad || S.pad.v !== 2) { S.pad = { asked: true }; save(); }
			back();
		}
	};
	App.openPlayer(p);
}
