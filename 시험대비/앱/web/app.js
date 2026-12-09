"use strict";
/* 핵심 문항 연습: 기록, 복습 일정, 채점, 화면 */

const D = window.DATA, META = D.meta;
const IMAP = Object.fromEntries(D.items.map(i => [i.id, i]));
const CHMAP = Object.fromEntries(D.chapters.map(c => [c.id, c]));
const DRILL = D.drill;   // 핵심 문항. 모의고사에서 틀린 문항은 기록이 생기면 복습에 들어온다
const host = window.chrome && chrome.webview ? chrome.webview : null;
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
document.title = META.window;

/* ---------- 날짜 ---------- */
const DAY = 864e5;
const pad2 = n => String(n).padStart(2, "0");
const dayKey = (t = Date.now()) => { const d = new Date(t); return `${d.getFullYear()}-${pad2(d.getMonth() + 1)}-${pad2(d.getDate())}`; };
const dayStart = key => { const [y, m, d] = key.split("-").map(Number); return new Date(y, m - 1, d).getTime(); };
const addDays = (key, n) => dayKey(dayStart(key) + n * DAY + 12 * 36e5);
const daysLeft = () => Math.round((dayStart(S.examDate) - dayStart(dayKey())) / DAY);

/* ---------- 기록 ----------
   localStorage와 실행 파일의 백업 파일(%LOCALAPPDATA%\<dataFolder>\backup) 중 더 최근 것을 쓴다. */
const KEY = META.storageKey;
const fresh = () => ({ v: 2, examDate: addDays(dayKey(), 10), items: {}, accept: {}, ses: null, mock: {}, saved: 0 });
function parse(txt) {
	try {
		const s = JSON.parse(txt);
		if (!s || typeof s !== "object") return null;
		if (s.v !== 2) return Object.assign(fresh(), { examDate: (s.settings && s.settings.examDate) || fresh().examDate });
		return Object.assign(fresh(), s);
	} catch (e) { return null; }
}
let S = (() => {
	const a = parse(localStorage.getItem(KEY)), b = window.__BACKUP ? parse(window.__BACKUP) : null;
	return (a && b ? (b.saved > a.saved ? b : a) : a || b) || fresh();
})();
let saveTimer = 0;
function save() {
	S.saved = Date.now();
	const txt = JSON.stringify(S);
	try { localStorage.setItem(KEY, txt); } catch (e) { }
	clearTimeout(saveTimer);
	saveTimer = setTimeout(() => { if (host) host.postMessage("save:" + txt); }, 800);
}

/* ---------- 복습 일정 ----------
   처음 푼 결과만 기록한다. 맞히면 1 → 3 → 7일 뒤, 틀리면 다음 날. 간격은 시험 전날을 넘지 않는다.
   box 2 이상(서로 다른 날 두 번 연속 맞힘)이면 익힌 것으로 본다. */
const IVL = [1, 3, 7];
const BW = 18;   // 코드 빈칸 너비(ch). 답 길이와 상관없이 같게 둔다
const SES = 12;   // 한 번에 푸는 문항 수
function record(id, ok) {
	const r = S.items[id] || { box: 0, n: 0, miss: 0 };
	r.n++; r.at = Date.now(); r.last = ok;
	let d;
	if (ok) { r.box = Math.min(3, r.box + 1); d = IVL[r.box - 1]; }
	else { r.box = 0; r.miss++; d = 1; }
	const left = daysLeft();
	if (left >= 2) d = Math.min(d, left - 1);
	r.due = dayStart(addDays(dayKey(), d));
	S.items[id] = r;
	save();
}
const isDue = id => S.items[id] && S.items[id].due <= Date.now();
const learned = id => S.items[id] && S.items[id].box >= 2;
function queue(chId) {
	const extra = Object.keys(S.items).filter(id => IMAP[id] && !DRILL.includes(id) && (!chId || IMAP[id].ch === chId));
	const ids = (chId ? CHMAP[chId].items : DRILL).concat(extra);
	const due = ids.filter(isDue).sort((a, b) => S.items[a].due - S.items[b].due);
	return [...due, ...ids.filter(id => !S.items[id])];
}
// 할 문항이 없을 때: 덜 익힌 문항부터
const weakest = () => DRILL.filter(id => S.items[id]).sort((a, b) => (S.items[a].box - S.items[b].box) || (S.items[a].due - S.items[b].due));

/* ---------- 채점 ---------- */
const norm = {
	seq: s => s.replace(/->|→|>|,|·|\||\s+/g, ""),
	num: s => s.replace(/\s+|\+/g, ""),
	kw: s => s.replace(/\s+/g, "").toLowerCase()
};
function gradePart(item, k, val) {
	const p = item.parts[k], v = (val || "").trim();
	if (!v) return false;
	if (p.type === "code") return !(p.reject && CCanon.equal(v, p.reject)) && CCanon.equal(v, p.accept.concat(S.accept[`${item.id}:${k}`] || []));
	if (p.type === "kw") return p.accept.some(a => norm.kw(v).includes(norm.kw(a)));
	return p.accept.some(a => norm[p.type](a) === norm[p.type](v));
}

/* ---------- 화면 ---------- */
const app = () => $("#app");
let view = null;   // 지금 화면: home | item | done

function home() {
	view = { name: "home" };
	const rs = savedSession();
	const q = queue(), dueN = q.filter(id => S.items[id]).length, newN = q.length - dueN;
	const total = DRILL.length, ln = DRILL.filter(learned).length;
	const left = daysLeft();
	app().innerHTML = `
	<div class="head"><h1>${esc(META.title)}</h1><span class="dday">${left > 0 ? `D-${left}` : left === 0 ? "D-DAY" : `D+${-left}`}</span>
		<span class="grow"></span><span class="muted">시험일</span><input type="date" id="exam" value="${S.examDate}"></div>
	<div class="start">
		<button class="btn primary" id="go">${rs ? "이어서" : q.length ? "시작" : "다시 풀기"}<kbd>Enter</kbd></button>
		<div class="grow">${rs ? `${rs.pos + 1} / ${rs.ids.length}` : q.length ? `복습 ${dueN} · 새 문항 ${newN}` : "오늘 할 문항 없음"}</div>
		<div style="width:220px"><div class="sub" style="font-size:14px">익힘 ${ln} / ${total}</div><div class="bar"><i style="width:${100 * ln / total}%"></i></div></div>
	</div>
	<div class="chs">${D.chapters.map(c => {
		const n = c.items.length, l = c.items.filter(learned).length, d = c.items.filter(isDue).length, nw = c.items.filter(id => !S.items[id]).length;
		return `<button class="ch" data-ch="${c.id}"><span>Chapter ${c.id} ${esc(c.title)}</span><div class="bar"><i style="width:${100 * l / n}%"></i></div>
			<span class="v">${l} / ${n}</span><span class="v muted">${d ? `복습 ${d}` : nw ? `새 ${nw}` : ""}</span></button>`;
	}).join("")}</div>
	<div class="sec">모의고사</div>
	<div class="chs">${D.mock.sets.map((m, i) => {
		const r = (S.mock || {})[i];
		return `<button class="ch mk" data-mock="${i}"><span>${esc(m.title)}</span><span class="v muted">${m.ids.length}문항 · ${D.mock.minutes}분</span>
			<span class="v">${r ? `최고 ${r.best}` : ""}</span><span class="v muted">${r ? `최근 ${r.last}` : ""}</span></button>`;
	}).join("")}</div>
	<div class="foot"><span class="grow"></span><button class="btn sm" id="reset">기록 초기화</button></div>`;
	$("#go").onclick = () => rs ? resume() : startSession(q.length ? q.slice(0, SES) : weakest().slice(0, SES));
	$$(".ch").forEach(b => b.onclick = () => { const cq = queue(b.dataset.ch); startSession(cq.length ? cq : CHMAP[b.dataset.ch].items.slice()); });
	$$("[data-mock]").forEach(b => b.onclick = () => Mock.start(+b.dataset.mock));
	$("#exam").onchange = e => { if (e.target.value) { S.examDate = e.target.value; save(); home(); } };
	$("#reset").onclick = () => { if (confirm("학습 기록을 모두 지울까요?")) { S = Object.assign(fresh(), { examDate: S.examDate }); save(); home(); } };
	$("#go").focus();
}

/* 세션: 처음 틀린 문항은 세 문항 뒤에 한 번 더 나온다(기록은 처음 결과만) */
/* 세션은 S.ses에 저장한다. 중간에 나가도 홈에서 같은 자리부터 이어서 푼다. */
let Ses = null;
function startSession(ids) {
	Ses = S.ses = { ids: ids.slice(), pos: 0, first: {}, vals: null, hist: [] };
	save();
	showItem();
}
// 저장된 세션: 데이터가 바뀌어 없어진 문항은 뺀다
function savedSession() {
	const s = S.ses;
	if (!s || !Array.isArray(s.ids)) return null;
	s.pos = s.ids.slice(0, s.pos).filter(id => IMAP[id]).length;
	s.ids = s.ids.filter(id => IMAP[id]);
	return s.pos < s.ids.length ? s : null;
}
function resume() { Ses = S.ses; Ses.hist = Ses.hist || []; showItem(Ses.vals); Ses.vals = null; }
function showItem(vals) {
	const id = Ses.ids[Ses.pos];
	const item = IMAP[id];
	view = { name: "item", item, vals: vals || [], sel: 0, ms: new Set(), phase: "answer", res: null, self: {}, jr: {}, retry: id in Ses.first };
	renderItem();
}

/* 지난 문항 다시 보기: Alt+← 이전, Alt+→ 다음. 풀던 문항(Ses.live)은 그대로 두었다가 돌아온다 */
function snapshot(v) {
	return { id: v.item.id, pos: Ses.pos, vals: v.vals.slice(), sel: v.sel, ms: [...v.ms], res: v.res, self: { ...v.self }, jr: { ...v.jr }, retry: v.retry };
}
function browse(d) {
	const h = Ses.hist || [];
	let i;
	if (view.review) i = view.hi + d;
	else {
		if (d > 0 || !h.length) return;
		if (view.phase === "answer") $$("input[data-k]").forEach(el => view.vals[+el.dataset.k] = el.value);
		Ses.live = view; i = h.length - 1;
	}
	if (i < 0) return;
	if (i >= h.length) {
		if (!Ses.live) { finish(); return; }   // 세션을 다 푼 뒤 보던 경우
		view = Ses.live; Ses.live = null; renderItem(); return;
	}
	const x = h[i];
	view = { name: "item", item: IMAP[x.id], vals: x.vals, sel: x.sel, ms: new Set(x.ms), phase: "result", res: x.res, self: x.self, jr: x.jr, retry: x.retry, review: true, hi: i, at: x.pos };
	renderItem();
}

function renderItem() {
	const v = view, it = v.item, done = v.phase === "result";
	const refs = it.refs ? `<div class="refs">${it.refs.map(r => `<div><span>${esc(r.name)}</span><pre>${esc(r.code)}</pre></div>`).join("")}</div>` : "";
	const code = it.code ? `<div class="codefill">${it.ctx ? `<div class="ctx">${esc(it.ctx)}</div>` : ""}${esc(it.code).replace(/⟦(\d+)⟧/g, (_, k) => slot(+k))}</div>` : "";
	const opts = it.options ? `<div class="opts">${it.options.map((o, i) => {
		const n = i + 1, on = it.kind === "ms" ? v.ms.has(n) : v.sel === n;
		const good = it.kind === "ms" ? it.answer.includes(n) : it.answer === n;
		const cls = done ? (good ? "right" : on ? "wrong" : "") : on ? "sel" : "";
		return `<button class="opt ${cls}" data-o="${n}" ${done ? "tabindex=-1" : ""}><span class="n">${n}</span><span>${o}</span></button>`;
	}).join("")}</div>` : "";
	const others = (it.parts || []).map((p, k) => [p, k]).filter(([p]) => !p.inline);
	const parts = others.length ? `<div class="parts">${others.map(([p, k]) => {
		if (p.type === "self") {
			if (!done) return `<div class="part"><span class="lab">${p.label}</span><div class="selfbox">생각한 뒤 확인</div></div>`;
			const m = v.self[k];
			return `<div class="part"><span class="lab">${p.label}</span><div><div class="model">${p.model || ""}</div>
				${m === undefined && !v.review ? `<div class="marks"><button class="btn sm ok" data-self="${k}" data-v="1">맞음<kbd>1</kbd></button><button class="btn sm bad" data-self="${k}" data-v="0">틀림<kbd>2</kbd></button></div>` : `<div class="marks sub">${m ? "맞음" : "틀림"}</div>`}</div></div>`;
		}
		return `<div class="part"><span class="lab">${p.label}</span>${input(k, p.accept[0] || "", false)}</div>`;
	}).join("")}</div>` : "";

	let result = "", foot;
	if (done) {
		const st = status();
		const fixes = (it.parts || []).map((p, k) => [p, k]).filter(([p, k]) => p.type !== "self" && v.res[k] === false).map(([p, k]) => {
			const user = (v.vals[k] || "").trim(), why = whyHtml(v.jr[k]);
			return `<div class="fix"><b>${p.label}</b><div class="grow"><code>${esc(p.accept[0])}</code>${user ? `<span class="mine">입력 <code>${esc(user)}</code></span>` : ""}${why ? `<div class="why">${why}</div>` : ""}</div>
				${!v.review && user && p.type === "code" && !why && !(p.reject && CCanon.equal(user, p.reject)) ? `<button class="btn sm" data-accept="${k}">내 답도 맞음</button>` : ""}</div>`;
		}).join("");
		result = `<div class="result">
			<div class="verdict ${st === "ok" ? "ok" : st === "bad" ? "bad" : ""}">${st === "ok" ? "정답" : st === "bad" ? "오답" : st === "wait" ? "채점 중" : "모범 답안과 비교"}</div>
			${fixes}
			${it.point ? `<div class="point"><b>포인트</b>${it.point}</div>` : ""}
			${it.explain ? `<details class="explain" ${st === "bad" ? "open" : ""}><summary>해설</summary>${it.explain}</details>` : ""}
		</div>`;
		foot = v.review
			? `<button class="btn" id="prev" ${v.hi ? "" : "disabled"}>이전<kbd>Alt+←</kbd></button><span class="grow"></span><button class="btn primary" id="fwd">다음<kbd>Alt+→</kbd></button>`
			: `<span class="grow"></span><button class="btn primary" id="next" ${st === "ok" || st === "bad" ? "" : "disabled"}>다음<kbd>Enter</kbd></button>`;
	} else {
		foot = `<span class="grow"></span><button class="btn primary" id="check">확인<kbd>Enter</kbd></button>`;
	}
	const ch = CHMAP[it.ch];
	app().innerHTML = `
	<div class="top"><span>Chapter ${it.ch} ${esc(ch.title)}</span>${it.page ? `<span class="page">프린트 ${esc(it.page)}</span>` : `<span class="page">모의고사</span>`}
		<div class="bar"><i style="width:${100 * Ses.pos / Ses.ids.length}%"></i></div><span>${v.review ? `다시 보기 ${v.at + 1}` : `${Ses.pos + 1} / ${Ses.ids.length}`}</span>
		<button class="btn sm" id="quit">그만<kbd>Esc</kbd></button></div>
	<div class="stem">${it.stem}</div>${code}${refs}${opts}${parts}${result}
	<div class="bottom"><div class="in">${foot}</div></div>`;

	$("#quit").onclick = quit;
	$$("[data-o]").forEach(b => b.onclick = () => pick(+b.dataset.o));
	$$("input[data-k]").forEach(el => {
		el.oninput = () => { v.vals[+el.dataset.k] = el.value; if (el.closest(".codefill")) el.style.width = Math.max(BW, el.value.length + 2) + "ch"; };
	});
	$$("[data-self]").forEach(b => b.onclick = () => { v.self[+b.dataset.self] = b.dataset.v === "1"; renderItem(); });
	$$("[data-accept]").forEach(b => b.onclick = () => {
		const k = +b.dataset.accept, key = `${it.id}:${k}`, val = (v.vals[k] || "").trim();
		(S.accept[key] = S.accept[key] || []).push(val); save();
		v.res[k] = true; renderItem();
	});
	if (v.review) { $("#prev").onclick = () => browse(-1); $("#fwd").onclick = () => browse(1); $("#fwd").focus(); }
	else if (done) { const n = $("#next"); n.onclick = next; if (!n.disabled) n.focus(); }
	else {
		$("#check").onclick = check;
		const first = $$("input[data-k]").find(el => !el.value) || $("input[data-k]");
		(first || $("[data-o]") || $("#check")).focus();
	}
}
function input(k, accept, inline) {
	const v = view, val = v.vals[k] || "", r = v.res ? v.res[k] : undefined;
	const cls = r === true ? "right" : r === false ? "wrong" : r === "wait" ? "wait" : "";
	const w = inline ? `style="width:${Math.max(BW, val.length + 2)}ch"` : "";
	return `<input data-k="${k}" class="${cls}" ${w} value="${esc(val)}" autocomplete="off" spellcheck="false" ${v.phase === "result" ? "readonly tabindex=-1" : ""}>`;
}
function slot(k) {
	const p = view.item.parts[k];
	return `<span class="bn">${p.label}</span>${input(k, p.accept[0] || "", true)}`;
}
function whyHtml(r) {
	if (!r || r.ok) return "";
	if (r.stage === "compile") return `<span class="tag">컴파일 오류</span><code>${esc(r.line)}</code>`;
	if (r.stage === "timeout") return `<span class="tag">실행 시간 초과</span>`;
	if (r.stage === "crash") return `<span class="tag">실행 오류</span>`;
	if (r.stage === "diff") {
		const rows = l => l.map(x => `<div>${esc(x)}</div>`).join("");
		return `<span class="tag">실행 결과 다름</span>${r.label ? `<span class="case">${esc(r.label)}</span>` : ""}
			<div class="cmp"><span>정답 코드</span><div>${rows(r.exp)}</div><span>내 코드</span><div>${rows(r.got)}</div></div>`;
	}
	return "";
}

function pick(n) {
	const v = view;
	if (v.phase !== "answer") return;
	if (v.item.kind === "mc") { v.sel = n; check(); }
	else if (v.item.kind === "ms") { v.ms.has(n) ? v.ms.delete(n) : v.ms.add(n); renderItem(); $(`[data-o="${n}"]`).focus(); }
}
// ok: 모두 맞음, bad: 하나라도 틀림, wait: 컴파일러 채점 중, self: 자가 채점 남음
function status() {
	const v = view, it = v.item;
	if (it.kind === "mc") return v.sel === it.answer ? "ok" : "bad";
	if (it.kind === "ms") return [...v.ms].sort().join() === it.answer.slice().sort().join() ? "ok" : "bad";
	const rs = it.parts.map((p, k) => p.type === "self" ? v.self[k] : v.res[k]);
	if (rs.some(r => r === false)) return rs.some(r => r === "wait") ? "wait" : "bad";
	if (rs.some(r => r === "wait")) return "wait";
	if (rs.some(r => r === undefined)) return "self";
	return "ok";
}
function check() {
	const v = view, it = v.item;
	if (v.phase !== "answer") return;
	if (it.kind === "mc" && !v.sel) return;
	$$("input[data-k]").forEach(el => v.vals[+el.dataset.k] = el.value);
	v.phase = "result";
	if (it.kind === "wr") {
		v.res = it.parts.map((p, k) => p.type === "self" ? undefined : gradePart(it, k, v.vals[k]));
		// 식만 보고 다르다고 한 코드 칸은 실제로 컴파일해 결과를 비교한다
		if (it.judge && Judge.ready) it.parts.forEach((p, k) => {
			if (p.type !== "code" || v.res[k] || !(v.vals[k] || "").trim() || !it.jslot[k] || (p.reject && CCanon.equal(v.vals[k].trim(), p.reject))) return;
			v.res[k] = "wait";
			Judge.check(it, k, v.vals[k]).then(r => {
				v.jr[k] = r; v.res[k] = !!r.ok;
				if (view === v) renderItem();
			});
		});
	}
	renderItem();
}
function next() {
	const v = view, st = status();
	if (st !== "ok" && st !== "bad") return;
	(Ses.hist = Ses.hist || []).push(snapshot(v));
	advance(v.item.id, st === "ok");
	if (Ses.pos < Ses.ids.length) showItem(); else finish();
}
function advance(id, ok) {
	if (!(id in Ses.first)) {
		Ses.first[id] = ok;
		if (!ok) Ses.ids.splice(Math.min(Ses.ids.length, Ses.pos + 4), 0, id);
		record(id, ok);   // record가 save()로 세션도 함께 저장한다
	}
	Ses.pos++;
	save();
}
// 그만: 채점이 끝난 문항은 기록하고 넘기며, 답을 쓰던 문항은 입력한 값을 남긴다
function quit() {
	const rev = view.review;
	if (rev && !Ses.live) { Ses = null; home(); return; }
	if (rev) { view = Ses.live; Ses.live = null; }
	const v = view, st = v.phase === "result" ? status() : "";
	if (v.phase === "result" && (st === "ok" || st === "bad")) advance(v.item.id, st === "ok");
	else if (v.phase === "answer") { if (!rev) $$("input[data-k]").forEach(el => v.vals[+el.dataset.k] = el.value); Ses.vals = v.vals.slice(); }
	if (Ses.pos >= Ses.ids.length) S.ses = null;
	save();
	Ses = null;
	home();
}

function finish() {
	view = { name: "done" };
	S.ses = null; save();
	const ids = Object.keys(Ses.first), ok = ids.filter(id => Ses.first[id]).length, miss = ids.filter(id => !Ses.first[id]);
	const more = queue().length;
	app().innerHTML = `<div class="done">
		<h2>${ok} / ${ids.length}</h2>
		${miss.length ? `<div class="sub">틀린 문항 (내일 다시)</div><div class="missed">${miss.map(id => { const it = IMAP[id]; return `<div>Chapter ${it.ch} · ${it.page ? "프린트 " + esc(it.page) : "모의고사"} · ${esc(it.stem.replace(/<[^>]+>/g, "").slice(0, 60))}</div>`; }).join("")}</div>` : ""}
	</div>
	<div class="bottom"><div class="in"><span class="grow"></span><button class="btn" id="home">홈<kbd>Esc</kbd></button>
		${more ? `<button class="btn primary" id="more">계속 ${Math.min(SES, more)}문항<kbd>Enter</kbd></button>` : ""}</div></div>`;
	$("#home").onclick = home;
	const m = $("#more");
	if (m) { m.onclick = () => startSession(queue().slice(0, SES)); m.focus(); } else $("#home").focus();
}

/* ---------- 키 ---------- */
// 전체 화면: F11, 입력 칸 밖에서는 F (실행 파일 안에서만)
const fullscreen = () => { if (host) host.postMessage("fullscreen"); };
window.addEventListener("keydown", e => {
	const t = e.target, typing = t && t.tagName === "INPUT";
	const isF = e.code === "KeyF" && !typing && !e.ctrlKey && !e.altKey && !e.metaKey;
	if (e.key === "F11" || isF) { e.preventDefault(); e.stopImmediatePropagation(); fullscreen(); }
}, true);
document.addEventListener("keydown", e => {
	if (!view) return;
	const t = e.target, inInput = t.tagName === "INPUT" && t.type !== "date";
	if (view.name === "home") {
		if (e.key === "Enter" && t.id === "exam") { t.blur(); e.preventDefault(); }
		return;
	}
	if (view.mock) return;   // 모의고사 화면은 mock.js가 처리한다
	if (view.name === "done") {
		if (e.key === "Escape") { e.preventDefault(); home(); }
		if (e.altKey && e.key === "ArrowLeft" && Ses && Ses.hist && Ses.hist.length) { e.preventDefault(); Ses.live = null; view = { review: true, hi: Ses.hist.length }; browse(-1); }
		return;
	}
	const v = view;
	if (e.altKey && (e.key === "ArrowLeft" || e.key === "ArrowRight")) { e.preventDefault(); browse(e.key === "ArrowLeft" ? -1 : 1); return; }
	if (e.key === "Escape") { e.preventDefault(); quit(); return; }
	if (v.review) {
		if (e.key === "Enter" && t.tagName !== "BUTTON") { e.preventDefault(); browse(1); }
		return;
	}
	if (v.phase === "answer") {
		if (e.key === "Enter") {
			e.preventDefault();
			const ins = $$("input[data-k]");
			if (inInput) {
				const after = ins.slice(ins.indexOf(t) + 1).find(el => !el.value) || ins.find(el => !el.value && el !== t);
				if (after && t.value) { after.focus(); return; }
			}
			check();
			return;
		}
		if (!inInput && /^[1-5]$/.test(e.key) && v.item.options) { e.preventDefault(); pick(+e.key); }
		return;
	}
	// 결과
	if (/^[12]$/.test(e.key)) {
		const k = (v.item.parts || []).findIndex((p, i) => p.type === "self" && v.self[i] === undefined);
		if (k >= 0) { e.preventDefault(); v.self[k] = e.key === "1"; renderItem(); }
		return;
	}
	if (e.key === "Enter" && t.tagName !== "BUTTON") { e.preventDefault(); next(); }
});

home();
