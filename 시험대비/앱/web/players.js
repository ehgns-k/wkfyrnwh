"use strict";
/* 몰입 화면: 단원 학습, 카드, 문제, 모의고사, 버튼 설정 */

const CIRCLED = ["①", "②", "③", "④", "⑤"];

function playerFrame({ label = "", progress = null, count = "", right = "", body = "", foot = "", footCls = "" }) {
	return `
	<div class="p-top">
		<button class="icon-btn" data-close title="">${ic("x")}</button>
		${label ? `<span class="label">${label}</span>` : ""}
		${progress !== null ? `<div class="bar"><i style="width:${Math.round(progress * 100)}%"></i></div>` : `<div style="flex:1"></div>`}
		${count ? `<span class="count">${count}</span>` : ""}
		${right}
	</div>
	<div class="p-body"><div class="p-inner pop">${body}</div></div>
	<div class="p-foot ${footCls}"><div class="in">${foot}</div></div>`;
}
function mountPlayer(p, html) {
	const el = $(".player");
	el.innerHTML = html;
	$("[data-close]", el).onclick = () => p.exit();
	Input.paintGlyphs(el);
	const af = $("[data-autofocus]", el) || App.focusables($(".p-foot", el))[0] || App.focusables(el)[1];
	if (af) af.focus({ preventScroll: true });
	$(".p-body", el).scrollTop = 0;
	return el;
}

/* ---------- 문항 표시와 채점 ---------- */
class QView {
	constructor(q, ans) { this.q = q; this.ans = ans || { vals: [], self: [] }; this.phase = "answer"; this.g = null; }
	meta() {
		const q = this.q;
		return `<div class="q-meta"><span class="chip">${chName(q.ch)}</span><span class="chip">${q.set === "mock" ? "모의고사" : "확인 문제"} ${q.no}</span>${q.kind === "wr" ? `<span class="chip">서답형</span>` : ""}${q.killer ? `<span class="chip killer">${ic("bolt", "sm")}킬러</span>` : ""}</div>`;
	}
	html(mode) {
		const q = this.q, a = this.ans, g = this.g;
		let out = this.meta() + `<div class="prose">${q.stem}</div>`;
		if (q.kind === "mc") {
			out += `<div class="options">${q.options.map((o, i) => {
				let cls = a.sel === i + 1 ? "sel" : "";
				if (g) cls = i + 1 === q.answer ? "right" : a.sel === i + 1 ? "wrong" : "";
				return `<button class="opt ${cls}" data-o="${i + 1}" ${g ? "tabindex=-1" : ""}><span class="n">${i + 1}</span><span>${o}</span></button>`;
			}).join("")}</div>`;
		} else {
			out += `<div class="parts">${q.parts.map((p, i) => {
				const res = g ? g.parts[i] : undefined;
				const cls = res === true ? "right" : res === false ? "wrong" : "";
				const revealed = a.reveal || p.type === "self";
				let field;
				if (p.type === "self") field = `<textarea data-p="${i}" ${g || this.phase === "mark" ? "readonly" : ""}>${esc(a.vals[i] || "")}</textarea>`;
				else field = `<input data-p="${i}" value="${esc(a.vals[i] || "")}" autocomplete="off" spellcheck="false" ${g || this.phase === "mark" ? "readonly tabindex=-1" : ""}>`;
				let after = "";
				const showAns = (this.phase === "mark" && (revealed && res !== true)) || (g && res !== true);
				if (showAns || (mode === "review" && res !== true)) {
					const model = p.model ? p.model : p.accept.length ? `<code>${esc(p.accept[0])}</code>` : "해설 참고";
					after += `<div class="ans">정답 ${model.includes("\n") ? `<pre>${model}</pre>` : model}</div>`;
				}
				if (this.phase === "mark" && revealed && a.self[i] === undefined) {
					after += `<div class="self-mark"><button class="btn ok" data-mark="${i}:1">${ic("check", "sm")}맞음</button><button class="btn" data-mark="${i}:0">${ic("x", "sm")}틀림</button></div>`;
				}
				return `<div class="part ${cls}"><div class="pl">${p.label}</div>${field}${after}</div>`;
			}).join("")}</div>`;
		}
		if (g || mode === "review") out += `<div class="explain"><div class="h">${ic("book", "sm")}해설</div><div class="prose">${q.explain}</div></div>`;
		return out;
	}
	wire(root, onChange) {
		$$("[data-o]", root).forEach(b => b.onclick = () => { if (this.g) return; this.ans.sel = +b.dataset.o; onChange("sel"); });
		$$("[data-p]", root).forEach(el => el.oninput = () => { this.ans.vals[+el.dataset.p] = el.value; onChange("input", true); });
		$$("[data-mark]", root).forEach(b => b.onclick = () => { const [i, v] = b.dataset.mark.split(":"); this.ans.self[+i] = v === "1"; onChange("mark"); });
	}
	needsMark() {
		if (this.q.kind === "mc") return false;
		return this.q.parts.some((p, i) => (p.type === "self" || this.ans.reveal) && this.ans.self[i] === undefined);
	}
	answered() {
		if (this.q.kind === "mc") return !!this.ans.sel;
		return this.ans.reveal || this.q.parts.some((p, i) => (this.ans.vals[i] || "").trim());
	}
}

/* 즉시 채점 방식 문제 풀이 (단원 확인 문제, 킬러, 오답) */
class PracticeStep {
	constructor(q, done) { this.v = new QView(q); this.done = done; this.recorded = false; }
	render(frame) {
		const v = this.v, q = v.q;
		let foot = "", footCls = "";
		if (v.phase === "answer") {
			foot = `<div class="grow"></div>` +
				(q.kind === "wr" ? `<button class="btn" data-reveal>정답 보기${glyph("x")}</button>` : "") +
				`<button class="btn primary big" data-check ${v.answered() ? "" : "disabled"}>확인${glyph("a")}</button>`;
		} else if (v.phase === "mark") {
			foot = `<div class="grow verdict">${ic("target")}자가 채점</div>`;
		} else {
			const g = v.g;
			footCls = g.ok ? "ok" : "bad";
			const word = g.ok ? "정답" : g.frac > 0 ? "부분 정답" : "오답";
			foot = `<div class="grow verdict">${ic(g.ok ? "check" : "x")}${word}</div><button class="btn ${g.ok ? "ok" : "bad"} big" data-next data-autofocus>계속${glyph("a")}</button>`;
		}
		const el = frame(this.v.html("practice"), foot, footCls);
		v.wire(el, (what, quiet) => {
			if (what === "sel") { this.rerender(); const c = $("[data-check]", el.isConnected ? $(".player") : el); if (c) c.focus(); return; }
			if (what === "mark") { if (!v.needsMark()) this.finish(); else this.rerender(); return; }
			if (quiet) { const c = $("[data-check]", $(".player")); if (c) c.disabled = !v.answered(); }
		});
		const p = $(".player");
		const ck = $("[data-check]", p); if (ck) ck.onclick = () => this.check();
		const rv = $("[data-reveal]", p); if (rv) rv.onclick = () => this.reveal();
		const nx = $("[data-next]", p); if (nx) nx.onclick = () => this.done(v.g.ok);
		if (v.phase === "answer") {
			const sel = $(".opt.sel", p) ? $("[data-check]", p) : null;
			const first = sel || $("[data-p]", p) || $("[data-o]", p);
			if (first) first.focus({ preventScroll: true });
		}
		if (v.phase === "mark") { const m = $("[data-mark]", p); if (m) { m.focus(); m.scrollIntoView({ block: "center" }); } }
	}
	check() {
		if (!this.v.answered()) return;
		if (this.v.needsMark()) { this.v.phase = "mark"; this.rerender(); return; }
		this.finish();
	}
	reveal() { this.v.ans.reveal = true; this.v.phase = "mark"; this.rerender(); }
	finish() {
		this.v.g = gradeQ(this.v.q, this.v.ans);
		this.v.phase = "result";
		if (!this.recorded) { recordQ(this.v.q.id, this.v.g.ok); this.recorded = true; }
		this.rerender();
		const ex = $(".player .explain"); if (ex && !this.v.g.ok) ex.scrollIntoView({ block: "nearest" });
	}
	handle(a) {
		const v = this.v;
		if (v.phase === "answer") {
			if (/^num[1-5]$/.test(a) && v.q.kind === "mc") { v.ans.sel = +a.slice(3); this.rerender(); $("[data-check]", $(".player")).focus(); return true; }
			if (a === "x" && v.q.kind === "wr") { this.reveal(); return true; }
			if (a === "a") {
				const el = document.activeElement;
				if (el && el.dataset.p !== undefined && el.tagName === "INPUT") {
					const list = $$("[data-p]", $(".player"));
					const i = list.indexOf(el);
					if (i < list.length - 1) list[i + 1].focus(); else this.check();
					return true;
				}
			}
		}
		return false;
	}
}

/* ---------- 코드 빈칸 ---------- */
class BlankStep {
	constructor(set, done) { this.set = set; this.done = done; this.vals = {}; this.res = null; }
	codeHtml() {
		let code = esc(this.set.code);
		return code.replace(/\[ (\d+) \]/g, (_, n) => {
			const acc = this.set.items.find(i => i.n === +n).accept[0];
			const w = Math.max(6, Math.min(30, acc.length + 2));
			const cls = this.res ? (this.res[n] ? "right" : "wrong") : "";
			return `<span class="bn">${n}</span><input data-n="${n}" class="${cls}" style="width:${w}ch" value="${esc(this.vals[n] || "")}" autocomplete="off" spellcheck="false" ${this.res ? "readonly tabindex=-1" : ""}>`;
		});
	}
	render(frame, meta) {
		const r = this.res;
		const wrong = r ? this.set.items.filter(i => !r[i.n]) : [];
		const body = `<div class="kicker">${meta}</div><h1 class="step-title">${esc(this.set.title)}</h1>
			<div class="codefill">${this.codeHtml()}</div>
			${r && wrong.length ? `<div class="fixes">${wrong.map(i => `<div class="fix"><b>${i.n}</b><div><code>${esc(i.accept[0])}</code>${i.note ? `<div class="note">${esc(i.note)}</div>` : ""}</div></div>`).join("")}</div>` : ""}`;
		let foot, cls = "";
		if (!r) foot = `<div class="grow"></div><button class="btn primary big" data-check>확인${glyph("a")}</button>`;
		else {
			const ok = this.set.items.length - wrong.length;
			cls = wrong.length ? "bad" : "ok";
			foot = `<div class="grow verdict">${ic(wrong.length ? "x" : "check")}${ok} / ${this.set.items.length}</div><button class="btn ${wrong.length ? "bad" : "ok"} big" data-next data-autofocus>계속${glyph("a")}</button>`;
		}
		frame(body, foot, cls);
		const p = $(".player");
		$$("[data-n]", p).forEach(el => el.oninput = () => this.vals[el.dataset.n] = el.value);
		const ck = $("[data-check]", p); if (ck) ck.onclick = () => this.check();
		const nx = $("[data-next]", p); if (nx) nx.onclick = () => this.done(wrong.length === 0);
		if (!r) { const f = $("[data-n]", p); if (f) f.focus({ preventScroll: true }); }
	}
	check() {
		this.res = {};
		let ok = 0;
		for (const it of this.set.items) {
			const v = (this.vals[it.n] || "").trim();
			const good = !!v && it.accept.some(a => norm.code(a) === norm.code(v));
			this.res[it.n] = good;
			const b = S.blanks[it.n] || { tries: 0 };
			b.tries++; b.ok = good; S.blanks[it.n] = b;
			if (good) ok++;
		}
		addXP(2 * ok + 3);
		save();
		this.rerender();
	}
	handle(a) {
		if (a === "a" && !this.res) {
			const el = document.activeElement;
			if (el && el.dataset.n) {
				const list = $$("[data-n]", $(".player")), i = list.indexOf(el);
				if (i < list.length - 1) list[i + 1].focus(); else this.check();
				return true;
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
class LessonPlayer {
	constructor(chId) { this.ch = CHMAP[chId]; this.flow = flowOf(chId); this.L = S.lessons[chId]; this.step = null; this.diag = { ok: 0, n: 0 }; }
	get pos() { return this.L.pos || 0; }
	set pos(v) { this.L.pos = v; save(); }
	frame(body, foot, footCls) {
		const segName = { diag: "진단", lesson: "개념", practice: "확인 문제", done: "완료" };
		const cur = this.flow[this.pos];
		return mountPlayer(this, playerFrame({ label: `${chName(this.ch.id)} · ${segName[cur.seg]}`, progress: this.pos / (this.flow.length - 1), count: `${this.pos + 1} / ${this.flow.length}`, body, foot, footCls }));
	}
	render() {
		const it = this.flow[this.pos], ch = this.ch;
		const seg = (s) => this.flow.filter(f => f.seg === s);
		const idxIn = (s) => seg(s).indexOf(it) + 1;
		const fr = (b, f, c) => this.frame(b, f, c);
		if (it.t === "blank") {
			this.step = new BlankStep(ch.blanks[it.i], ok => this.next());
			this.step.rerender = () => this.step.render(fr, `진단 · 코드 빈칸 ${idxIn("diag")} / ${ch.blanks.length}`);
			this.step.rerender();
		} else if (it.t === "gate") {
			this.step = null;
			const ns = ch.blanks.flatMap(b => b.items.map(i => i.n));
			const ok = ns.filter(n => S.blanks[n] && S.blanks[n].ok).length;
			const all = ok === ns.length;
			const body = `<div class="done-screen"><div class="kicker">진단 결과</div><div class="score-big">${ok}<small> / ${ns.length}</small></div>
				<div class="kpis"><div class="kpi"><b>${Math.round(100 * ok / ns.length)}%</b><span>정답률</span></div><div class="kpi"><b>${ch.lesson.length}</b><span>개념 단계</span></div><div class="kpi"><b>${ch.practice.length}</b><span>확인 문제</span></div></div></div>`;
			const foot = `<div class="grow"></div><button class="btn ${all ? "" : "primary"} big" data-lesson ${all ? "" : "data-autofocus"}>개념 학습${glyph(all ? "x" : "a")}</button><button class="btn ${all ? "primary" : ""} big" data-skip ${all ? "data-autofocus" : ""}>확인 문제로${all ? glyph("a") : ""}</button>`;
			this.frame(body, foot);
			$("[data-lesson]").onclick = () => this.next();
			$("[data-skip]").onclick = () => { this.L.skipped = true; this.pos = segStart(ch.id, "practice"); this.render(); };
			this.gateAll = all;
		} else if (it.t === "step") {
			this.step = null;
			const s = ch.lesson[it.i];
			const body = `<div class="kicker">개념 ${idxIn("lesson")} / ${ch.lesson.length}</div><h1 class="step-title">${esc(s.title)}</h1><div class="prose">${s.html}</div>`;
			const foot = `<button class="btn ghost" data-prev ${idxIn("lesson") === 1 ? "disabled" : ""}>${ic("back", "sm")}이전${glyph("l")}</button><div class="grow"></div><button class="btn primary big" data-next data-autofocus>계속${glyph("a")}</button>`;
			const el = this.frame(body, foot);
			$$(".prose img", el).forEach(img => { img.tabIndex = 0; img.dataset.f = 1; img.onkeydown = null; });
			$("[data-next]").onclick = () => { addXP(3); this.next(); };
			$("[data-prev]").onclick = () => this.prev();
		} else if (it.t === "q") {
			this.step = new PracticeStep(QMAP[it.id], ok => this.next());
			this.step.rerender = () => this.step.render((b, f, c) => this.frame(`<div class="kicker">확인 문제 ${idxIn("practice")} / ${ch.practice.length}</div>` + b, f, c));
			this.step.rerender();
		} else {
			this.step = null;
			const first = !this.L.done;
			this.L.done = true; save();
			if (first) addXP(30);
			const qs = ch.practice.map(id => S.q[id]).filter(Boolean);
			const acc = qs.length ? Math.round(100 * qs.filter(r => r.last).length / qs.length) : 0;
			const body = `<div class="done-screen"><div class="done-badge">${ic("check")}</div><h1>${chName(ch.id)} 완료</h1><div class="sub">${esc(ch.title)}</div>
				<div class="kpis"><div class="kpi"><b>${acc}%</b><span>확인 문제</span></div><div class="kpi"><b>${ch.cards.length}</b><span>새 카드</span></div><div class="kpi"><b>${mastery(ch.id)}%</b><span>숙련도</span></div></div></div>`;
			const foot = `<div class="grow"></div><button class="btn big" data-cards>카드 복습${glyph("x")}</button><button class="btn primary big" data-home data-autofocus>완료${glyph("a")}</button>`;
			this.frame(body, foot);
			$("[data-home]").onclick = () => { this.L.pos = 0; save(); App.closePlayer(() => App.go("home")); };
			$("[data-cards]").onclick = () => { this.L.pos = 0; save(); App.closePlayer(() => startCards(ch.id)); };
		}
	}
	next() { if (this.pos < this.flow.length - 1) { this.pos = this.pos + 1; this.render(); } }
	prev() {
		const it = this.flow[this.pos];
		if (it.t === "step" && this.pos > 0 && this.flow[this.pos - 1].t === "step") { this.pos = this.pos - 1; this.render(); }
	}
	handle(a) {
		const it = this.flow[this.pos];
		if (this.step && this.step.handle(a)) return true;
		if (it.t === "step") {
			if (a === "l") { this.prev(); return true; }
			if (a === "r") { addXP(3); this.next(); return true; }
			if (a === "a" && document.activeElement && document.activeElement.tagName === "IMG") { openLightbox(document.activeElement.src); return true; }
		}
		if (it.t === "gate" && a === "x") { $(this.gateAll ? "[data-lesson]" : "[data-skip]").click(); return true; }
		if (it.t === "done" && a === "x") { $("[data-cards]").click(); return true; }
		return false;
	}
	exit() { saveNow(); App.closePlayer(); }
}

/* ---------- 카드 ---------- */
function startCards(chId) {
	const now = Date.now();
	let due = dueCards(now), fresh = newCardQuota();
	if (chId) {
		const set = new Set(CHMAP[chId].cards);
		due = due.filter(id => set.has(id));
		fresh = CHMAP[chId].cards.filter(id => !S.cards[id]).slice(0, 40);
		if (!due.length && !fresh.length) due = CHMAP[chId].cards.slice();
	}
	due.sort((a, b) => S.cards[a].due - S.cards[b].due);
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
		mountPlayer(this, playerFrame({ label: "카드 복습", progress: this.done / (this.done + this.queue.length), count: `${this.queue.length}장 남음`, body, foot }));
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
		mountPlayer(this, playerFrame({ label: "카드 복습", progress: 1, body, foot: `<div class="grow"></div><button class="btn primary big" data-autofocus data-end>완료${glyph("a")}</button>` }));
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
	frame(b, f, c) { return mountPlayer(this, playerFrame({ label: this.title, progress: this.i / this.ids.length, count: `${this.i + 1} / ${this.ids.length}`, body: b, foot: f, footCls: c })); }
	render() {
		if (this.i >= this.ids.length) return this.finish();
		this.step = new PracticeStep(QMAP[this.ids[this.i]], ok => { if (ok) this.ok++; this.i++; this.render(); });
		this.step.rerender = () => this.step.render((b, f, c) => this.frame(b, f, c));
		this.step.rerender();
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
	render() {
		const id = this.ids[this.i], q = QMAP[id];
		const ans = this.ses.answers[id] = this.ses.answers[id] || { vals: [], self: [] };
		this.v = new QView(q, ans);
		const r = this.remain();
		const body = this.v.html("exam") + (q.kind === "wr" ? `<div class="row mt"><button class="btn ${ans.reveal ? "primary" : ""}" data-selfmode>${ic("target", "sm")}자가 채점으로 표시${glyph("x")}</button></div>` : "");
		const last = this.i === this.ids.length - 1;
		const foot = `<button class="btn ghost" data-prev ${this.i ? "" : "disabled"}>${ic("back", "sm")}이전${glyph("l")}</button>
			<button class="btn ghost" data-grid>${ic("list", "sm")}문항${glyph("y")}</button><div class="grow"></div>
			${last ? `<button class="btn primary big" data-submit>제출${glyph("start")}</button>` : `<button class="btn primary big" data-next>다음${glyph("r")}</button>`}`;
		const el = mountPlayer(this, playerFrame({ label: "실전 모의고사", progress: Object.keys(this.ses.answers).filter(k => new QView(QMAP[k], this.ses.answers[k]).answered()).length / this.ids.length, count: `${this.i + 1} / ${this.ids.length}`, right: `<span class="timer">${ic("clock", "sm")}<span>${pad2(Math.floor(r / 60))}:${pad2(r % 60)}</span></span>`, body, foot }));
		this.v.wire(el, (what) => { save(); if (what === "sel") { this.render(); const n = $("[data-next]") || $("[data-submit]"); n.focus(); } });
		const f = $("[data-o]", el) || $("[data-p]", el); if (f) f.focus({ preventScroll: true });
		const sel = $(".opt.sel", el); if (sel) sel.focus({ preventScroll: true });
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
		this.ses.submitted = true; save();
		App.player = new MockMarkPlayer(this.ses);
		App.player.render();
	}
	handle(a) {
		if (/^num[1-5]$/.test(a) && this.v.q.kind === "mc") { this.ses.answers[this.v.q.id].sel = +a.slice(3); save(); this.render(); return true; }
		if (a === "l") { this.go(this.i - 1); return true; }
		if (a === "r") { this.go(this.i + 1); return true; }
		if (a === "y") { this.grid(); return true; }
		if (a === "x" && this.v.q.kind === "wr") { $("[data-selfmode]").click(); return true; }
		if (a === "start") { this.pause(); return true; }
		if (a === "a") {
			const el = document.activeElement;
			if (el && el.dataset.o) { el.click(); return true; }
			if (el && el.tagName === "INPUT") { const l = $$("[data-p]", $(".player")), k = l.indexOf(el); if (k < l.length - 1) l[k + 1].focus(); else ($("[data-next]") || $("[data-submit]")).focus(); return true; }
		}
		return false;
	}
	async pause() {
		const v = await openSheet("일시 정지", [{ label: "계속", value: "go", primary: true }, { label: "문항 목록", value: "grid" }, { label: "제출", value: "sub" }, { label: "나가기", value: "exit" }]);
		if (v === "grid") this.grid(); else if (v === "sub") this.submit(); else if (v === "exit") this.exit();
	}
	exit() { clearInterval(this.timer); saveNow(); App.closePlayer(() => App.go("mock")); }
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
		const body = this.v.html("mark") + `<div class="explain"><div class="h">${ic("book", "sm")}해설</div><div class="prose">${q.explain}</div></div>`;
		const el = mountPlayer(this, playerFrame({ label: "서답형 자가 채점", progress: this.k / this.list.length, count: `${this.k + 1} / ${this.list.length}`, body, foot: `<div class="grow verdict">${ic("target")}자가 채점</div>` }));
		this.v.wire(el, what => { if (what === "mark") { save(); if (!this.v.needsMark()) { this.k++; } this.render(); } });
		const m = $("[data-mark]", el); if (m) { m.focus(); m.scrollIntoView({ block: "center" }); }
	}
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
		mountPlayer(this, playerFrame({ label: "결과 보기", progress: (this.k + 1) / this.ids.length, count: `${this.k + 1} / ${this.ids.length}`, body: v.html("review"), foot, footCls: g.ok ? "ok" : "bad" }));
		$("[data-prev]").onclick = () => { this.k--; this.render(); };
		$("[data-next]").onclick = () => { this.k++; this.render(); };
	}
	handle(a) {
		if (a === "l" && this.k > 0) { this.k--; this.render(); return true; }
		if (a === "r" && this.k < this.ids.length - 1) { this.k++; this.render(); return true; }
		return false;
	}
	exit() { App.closePlayer(); }
}

/* ---------- 버튼 설정 ---------- */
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
