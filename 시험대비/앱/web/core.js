"use strict";
/* 상태 저장, 간격 반복(FSRS), 채점, 학습 계획 */

const D = window.DATA;
// 과목 설정 (subject/config.py의 META)
const META = Object.assign({ title: "", sub: "", window: "시험대비", unit: "Chapter", storageKey: "study-v1" }, D.meta || {});
document.title = META.window;
const chName = id => `${META.unit} ${id}`;
const QMAP = Object.fromEntries(D.questions.map(q => [q.id, q]));
const CMAP = Object.fromEntries(D.cards.map(c => [c.id, c]));
const CHMAP = Object.fromEntries(D.chapters.map(c => [c.id, c]));
const MIN = 60 * 1000, DAY = 24 * 60 * MIN;

/* ---------- 날짜 ---------- */
const pad2 = n => String(n).padStart(2, "0");
const dayKey = (t = Date.now()) => { const d = new Date(t); return `${d.getFullYear()}-${pad2(d.getMonth() + 1)}-${pad2(d.getDate())}`; };
const dayStart = key => { const [y, m, d] = key.split("-").map(Number); return new Date(y, m - 1, d).getTime(); };
const daysBetween = (a, b) => Math.round((dayStart(b) - dayStart(a)) / DAY);
const addDays = (key, n) => dayKey(dayStart(key) + n * DAY + 12 * 3600 * 1000);

/* ---------- 상태 ---------- */
const KEY = META.storageKey;
const blank = () => ({
	v: 1, onboarded: false,
	settings: { examDate: addDays(dayKey(), 10), goal: 150, theme: "auto", retention: 0.9 },
	xp: {},            // 날짜 -> XP
	lessons: {},       // 단원 -> { pos, diag:{n:bool}, done, skipped, fast }
	learnStart: null,  // 단원 학습을 시작한 날
	blanks: {},        // 빈칸 번호 -> { ok, tries }
	code: {},          // 코드 빈칸 묶음 -> { due, ivl } 다시 써 볼 날
	accept: {},        // 사용자가 맞다고 표시한 다른 답
	q: {},             // 문항 -> { tries, ok, last, mistake:{due, streak} }
	cards: {},         // 카드 -> FSRS 상태
	checklist: {},
	mocks: [],         // 응시 기록
	mockSession: null,
	pad: null,         // 컨트롤러 버튼 배치
	log: []            // 최근 활동
});
/* 저장 위치
   1. WebView2 localStorage (앱 데이터 폴더)
   2. 실행 파일이 쓰는 백업 파일 %LOCALAPPDATA%\<dataFolder>\backup\state.json
   시작할 때 둘 중 더 최근에 저장된 쪽을 쓴다. 저장소 폴더에는 아무것도 쓰지 않으므로
   git pull로 갱신해도 기록이 유지된다. */
const host = window.chrome && chrome.webview ? chrome.webview : null;
function parseState(txt) {
	try { const s = typeof txt === "string" ? JSON.parse(txt) : txt; return s && typeof s === "object" && s.v ? s : null; } catch (e) { return null; }
}
function migrate(s) {
	const b = blank();
	const out = Object.assign(b, s);
	out.settings = Object.assign(blank().settings, s.settings || {});
	for (const k of ["xp", "lessons", "blanks", "code", "accept", "q", "cards", "checklist"]) if (!out[k] || typeof out[k] !== "object" || Array.isArray(out[k])) out[k] = {};
	if (!Array.isArray(out.mocks)) out.mocks = [];
	if (out.mockSession && !out.mockSession.answers) out.mockSession = null;
	out.v = 1;
	return out;
}
let S = load();
function load() {
	const local = parseState(localStorage.getItem(KEY));
	const backup = parseState(window.__BACKUP || null);
	let s = local;
	if (backup && (!local || (backup.savedAt || 0) > (local.savedAt || 0))) s = backup;
	return s ? migrate(s) : blank();
}
let saveTimer = null, backupTimer = null;
function write() {
	S.savedAt = Date.now();
	const txt = JSON.stringify(S);
	try { localStorage.setItem(KEY, txt); } catch (e) { }
	return txt;
}
function backup(txt, now) {
	if (!host) return;
	clearTimeout(backupTimer);
	const send = () => { try { host.postMessage("save:" + (txt || JSON.stringify(S))); } catch (e) { } };
	if (now) send(); else backupTimer = setTimeout(send, 3000);
}
function save() {
	clearTimeout(saveTimer);
	saveTimer = setTimeout(() => backup(write()), 150);
}
function saveNow() { clearTimeout(saveTimer); backup(write(), true); }
window.addEventListener("beforeunload", saveNow);
document.addEventListener("visibilitychange", () => { if (document.hidden) saveNow(); });

function addXP(n) {
	const k = dayKey();
	S.xp[k] = (S.xp[k] || 0) + n;
	save();
}
function streak() {
	let n = 0, k = dayKey();
	if (!S.xp[k]) k = addDays(k, -1);
	while (S.xp[k]) { n++; k = addDays(k, -1); }
	return n;
}
const todayXP = () => S.xp[dayKey()] || 0;
const daysLeft = () => daysBetween(dayKey(), S.settings.examDate);

/* ---------- FSRS-4.5 ---------- */
const W = [0.4872, 1.4003, 3.7145, 13.8206, 5.1618, 1.2298, 0.8975, 0.031, 1.6474, 0.1367,
	1.0461, 2.1072, 0.0793, 0.3246, 1.587, 0.2272, 2.8755];
const DECAY = -0.5, FACTOR = 19 / 81;
const clampD = d => Math.min(10, Math.max(1, d));
const retr = (t, s) => Math.pow(1 + FACTOR * t / s, DECAY);
const ivl = (s, r) => s / FACTOR * (Math.pow(r, 1 / DECAY) - 1);
const d0 = g => clampD(W[4] - (g - 3) * W[5]);

function cardState(id) { return S.cards[id] || { state: "new" }; }
function cardR(c, now = Date.now()) {
	if (!c || c.state === "new" || !c.last) return 0;
	return retr(Math.max(0, (now - c.last) / DAY), c.S);
}

/* 평가(1 다시, 2 어려움, 3 알맞음, 4 쉬움)에 따른 다음 상태 */
function schedule(c, g, now = Date.now()) {
	const n = Object.assign({}, c);
	const r = S.settings.retention;
	let days = 0, mins = 0;
	if (c.state === "new") {
		n.S = W[g - 1]; n.D = d0(g); n.reps = 1; n.lapses = 0;
		if (g === 1) { n.state = "learning"; mins = 1; }
		else if (g === 2) { n.state = "learning"; mins = 6; }
		else { n.state = "review"; days = ivl(n.S, r) * (g === 4 ? 1.3 : 1); }
	} else {
		const t = Math.max(0, (now - (c.last || now)) / DAY);
		const R = retr(t, c.S);
		n.reps = (c.reps || 0) + 1;
		n.D = clampD(W[7] * d0(3) + (1 - W[7]) * (c.D - W[6] * (g - 3)));
		if (c.state === "learning" || c.state === "relearning") {
			if (g === 1) { mins = c.state === "relearning" ? 10 : 1; }
			else if (g === 2) { mins = 6; }
			else {
				n.state = "review";
				if (g === 4) n.S = c.S * 1.5;
				days = ivl(n.S, r);
			}
		} else if (g === 1) {
			n.lapses = (c.lapses || 0) + 1;
			n.S = Math.max(0.1, W[11] * Math.pow(c.D, -W[12]) * (Math.pow(c.S + 1, W[13]) - 1) * Math.exp(W[14] * (1 - R)));
			n.state = "relearning"; mins = 10;
		} else {
			const hard = g === 2 ? W[15] : 1, easy = g === 4 ? W[16] : 1;
			n.S = c.S * (Math.exp(W[8]) * (11 - c.D) * Math.pow(c.S, -W[9]) * (Math.exp(W[10] * (1 - R)) - 1) * hard * easy + 1);
			days = ivl(n.S, r);
		}
	}
	if (mins) n.due = now + mins * MIN;
	else {
		let d = Math.max(1, Math.round(days));
		// 시험 전에 한 번 더 보도록 간격을 시험 전날까지로 제한한다
		const left = daysLeft();
		if (left >= 2) d = Math.min(d, left - 1);
		n.due = dayStart(addDays(dayKey(now), d)) + 4 * 3600 * 1000;
		n.ivl = d;
	}
	n.last = now;
	return n;
}
function previewIvl(c, g) {
	const n = schedule(c, g);
	const ms = n.due - Date.now();
	if (ms < 60 * MIN) return `${Math.max(1, Math.round(ms / MIN))}분`;
	if (ms < DAY) return `${Math.round(ms / (60 * MIN))}시간`;
	return `${n.ivl}일`;
}

// 카드는 두 종류: 개념 카드(뒤집어 보고 스스로 평가, 컨트롤러)와 코드 카드(직접 써서 자동 채점, 키보드)
const isCode = id => !!(CMAP[id] && CMAP[id].kind === "code");
const ofKind = kind => id => kind === "code" ? isCode(id) : !isCode(id);
function unlockedCards(kind = "concept") {
	return D.chapters.filter(ch => { const l = S.lessons[ch.id] || {}; return l.done || l.cardsOpen; }).flatMap(ch => ch.cards).filter(ofKind(kind));
}
function dueCards(now = Date.now(), kind = "concept") {
	return Object.entries(S.cards).filter(([id, c]) => CMAP[id] && ofKind(kind)(id) && c.state !== "new" && c.due <= now).map(([id]) => id);
}
function newCardQuota(kind = "concept") {
	const unseen = unlockedCards(kind).filter(id => !S.cards[id]);
	if (!unseen.length) return [];
	// 단원을 마친 날 바로 꺼낸다. 하루 상한만 둔다
	const seenToday = Object.entries(S.cards).filter(([id, c]) => ofKind(kind)(id) && c.firstDay === dayKey()).length;
	const per = kind === "code" ? 14 : 60;
	return unseen.slice(0, Math.max(0, per - seenToday));
}
// 오늘 쓸 코드: 복습할 코드 카드 → 다시 쓸 코드 빈칸 → 새 코드 카드
function codeQueue() {
	const due = dueCards(Date.now(), "code").sort((a, b) => S.cards[a].due - S.cards[b].due);
	return [...due.map(id => ({ t: "card", id })), ...dueCode().map(key => ({ t: "blank", key })), ...newCardQuota("code").map(id => ({ t: "card", id }))];
}
function rateCard(id, g) {
	const c = cardState(id);
	const n = schedule(c, g);
	if (c.state === "new") n.firstDay = dayKey();
	S.cards[id] = n;
	addXP(2);
	save();
}

/* ---------- 채점 ---------- */
const stripTags = h => { const d = document.createElement("div"); d.innerHTML = h; return d.textContent; };
const norm = {
	code: s => s.replace(/\s+/g, "").replace(/;+$/, ""),
	seq: s => s.replace(/->|→|>|,|·|\||\s+/g, ""),
	num: s => s.replace(/\s+|\+/g, ""),
	kw: s => s.replace(/\s+/g, "").toLowerCase()
};
function gradePart(p, val, key) {
	if (p.type === "self") return null;
	const v = (val || "").trim();
	if (!v) return false;
	if (p.type === "code") return CCanon.equal(v, p.accept.concat(S.accept[key] || []));
	if (p.type === "kw") return p.accept.some(a => norm.kw(v).includes(norm.kw(a)));
	const f = norm[p.type];
	return p.accept.some(a => f(a) === f(v));
}
/* 문항 채점 결과: { frac, parts:[true/false/null], pending } */
function gradeQ(q, ans) {
	if (q.kind === "mc") {
		const ok = !!ans && ans.sel === q.answer;
		return { frac: ok ? 1 : 0, ok, pending: false };
	}
	if (q.kind === "ms") {
		const ok = !!ans && JSON.stringify((ans.ms || []).slice().sort()) === JSON.stringify(q.answer);
		return { frac: ok ? 1 : 0, ok, pending: false };
	}
	const vals = (ans && ans.vals) || [], self = (ans && ans.self) || [], jr = (ans && ans.jr) || {};
	const parts = q.parts.map((p, i) => {
		if (p.type === "self" || (ans && ans.reveal && !p.inline)) return self[i] === undefined ? null : self[i];
		return gradePart(p, vals[i], `${q.id}:${i}`) || !!(jr[i] && jr[i].ok && (vals[i] || "").trim() === jr[i].v);
	});
	const pending = parts.some(x => x === null);
	const frac = parts.filter(x => x === true).length / parts.length;
	return { frac, parts, pending, ok: !pending && parts.every(x => x === true) };
}
function recordQ(id, ok) {
	const r = S.q[id] || { tries: 0, ok: 0 };
	r.tries++; if (ok) r.ok++;
	r.last = ok; r.at = Date.now();
	if (!ok) r.mistake = { due: dayStart(addDays(dayKey(), 1)), streak: 0, added: Date.now() };
	else if (r.mistake) {
		r.mistake.streak++;
		if (r.mistake.streak >= 2) delete r.mistake;
		else r.mistake.due = dayStart(addDays(dayKey(), Math.min(3, Math.max(1, daysLeft() - 1))));
	}
	S.q[id] = r;
	addXP(ok ? 10 : 3);
	save();
}
const mistakes = () => Object.entries(S.q).filter(([id, r]) => QMAP[id] && r.mistake).map(([id]) => id);
const dueMistakes = () => Object.entries(S.q).filter(([id, r]) => QMAP[id] && r.mistake && r.mistake.due <= Date.now()).map(([id]) => id);

/* ---------- 코드 빈칸 복습 일정 ---------- */
const BLANKSETS = Object.fromEntries(D.chapters.flatMap(ch => ch.blanks.map(b => ["b" + b.items[0].n, Object.assign(b, { ch: ch.id })])));
const blankSet = key => BLANKSETS[key];
// 틀리면 다음 날, 전부 맞히면 1 → 3 → 8일 (2.5배, 최대 14일, 시험 전날까지)
function recordCode(key, allOk) {
	const c = S.code[key] || { ivl: 0 };
	c.ivl = allOk ? (c.ivl ? Math.min(14, Math.round(c.ivl * 2.5)) : 1) : 0;
	const lim = Math.max(1, daysLeft() - 1);
	c.due = dayStart(addDays(dayKey(), Math.min(Math.max(1, c.ivl), lim)));
	c.last = allOk; c.at = Date.now();
	S.code[key] = c;
	save();
}
const dueCode = () => Object.keys(S.code).filter(k => BLANKSETS[k] && S.code[k].due <= Date.now())
	.sort((a, b) => (S.code[a].last === S.code[b].last ? S.code[a].due - S.code[b].due : S.code[a].last ? 1 : -1));

/* ---------- 숙련도 ---------- */
function mastery(chId) {
	const ch = CHMAP[chId], L = S.lessons[chId] || {};
	const lesson = L.done ? 1 : Math.min(1, (L.pos || 0) / flowOf(chId).length);
	const qs = ch.practice.map(id => S.q[id]).filter(Boolean);
	const qacc = ch.practice.length ? ch.practice.reduce((a, id) => a + (S.q[id] && S.q[id].last ? 1 : 0), 0) / ch.practice.length : 0;
	const bn = ch.blanks.flatMap(b => b.items.map(i => i.n));
	const bacc = bn.length ? bn.filter(n => S.blanks[n] && S.blanks[n].ok).length / bn.length : 0;
	const cr = ch.cards.length ? ch.cards.reduce((a, id) => a + cardR(S.cards[id]), 0) / ch.cards.length : 0;
	return Math.round(100 * (0.2 * lesson + 0.3 * qacc + 0.2 * bacc + 0.3 * cr));
}

/* ---------- 단원 학습 흐름: 진단 → 개념 → 확인 문제 ---------- */
function flowOf(chId) {
	const ch = CHMAP[chId], f = [];
	ch.blanks.forEach((b, i) => f.push({ t: "blank", i, seg: "diag" }));
	if (ch.blanks.length) f.push({ t: "gate", seg: "diag" });
	// 진단을 대부분 맞힌 단원은 '핵심만': 코드 해설 단계를 건너뛴다(그 코드는 코드 쓰기에서 직접 쓴다)
	const fast = (S.lessons[chId] || {}).fast;
	ch.lesson.forEach((s, i) => { if (!(fast && s.code)) f.push({ t: "step", i, seg: "lesson" }); });
	ch.practice.forEach(id => f.push({ t: "q", id, seg: "practice" }));
	f.push({ t: "done", seg: "done" });
	return f;
}
function segStart(chId, seg) { return Math.max(0, flowOf(chId).findIndex(s => s.seg === seg)); }
function chapterStatus(chId) {
	const L = S.lessons[chId] || {};
	const f = flowOf(chId), pos = L.pos || 0;
	const last = seg => { let k = -1; f.forEach((s, i) => { if (s.seg === seg) k = i; }); return k; };
	const segDone = seg => !!L.done || (last(seg) >= 0 && pos > last(seg));
	return { done: !!L.done, started: pos > 0 || !!L.done, pos, total: f.length, diag: segDone("diag"), lesson: segDone("lesson"), practice: segDone("practice") };
}

/* ---------- 학습 계획 ---------- */
function plan() {
	const left = daysLeft();
	const tasks = [];
	const due = dueCards().length + Math.min(newCardQuota().length, 60);
	const dm = dueMistakes().length;
	// 시험의 절반 이상이 코드 문항이므로 코드 쓰기를 개념 카드보다 먼저 한다
	const cq = codeQueue().length;
	if (dm) tasks.push({ kind: "mistakes", title: "오답 다시 풀기", sub: `${dm}문항`, minutes: dm * 2 });
	if (cq) tasks.push({ kind: "code", title: "코드 쓰기", sub: `${cq}개`, minutes: Math.ceil(cq * 1.5) });
	if (due) tasks.push({ kind: "review", title: "개념 카드", sub: `${due}장`, minutes: Math.ceil(due * 0.25) });

	const remain = D.chapters.filter(ch => !(S.lessons[ch.id] || {}).done);
	if (remain.length) {
		// 개념은 앞의 며칠(최대 3일)에 끝내고, 남은 날은 인출 연습(코드 쓰기, 카드, 킬러, 모의고사)에 쓴다
		const learnDays = left >= 8 ? 3 : left >= 5 ? 2 : 1;
		const used = Math.max(0, S.learnStart ? daysBetween(S.learnStart, dayKey()) : 0);
		const daysFor = Math.max(1, learnDays - used);
		const quota = remain.reduce((a, ch) => a + ch.minutes, 0) / daysFor;
		let acc = 0;
		for (const ch of remain) {
			const st = chapterStatus(ch.id);
			const m = (S.lessons[ch.id] || {}).fast ? ch.fast : ch.minutes;
			tasks.push({ kind: "chapter", ch: ch.id, title: `${chName(ch.id)} ${ch.title}`, sub: st.started ? `${Math.round(100 * st.pos / st.total)}%` : `${m}분`, minutes: m });
			acc += m;
			if (acc >= quota - 5) break;
		}
	}
	const doneCount = D.chapters.length - remain.length;
	if (doneCount >= 2) {
		const k = killerPool().length;
		if (k) tasks.push({ kind: "killer", title: "킬러 문항", sub: `${Math.min(6, k)}문항`, minutes: 12 });
	}
	const taken = S.mocks.length > 0;
	if (!taken && (remain.length === 0 || left <= 2)) tasks.push({ kind: "mock", title: "실전 모의고사", sub: `${D.mock.items.length}문항 · ${D.mock.minutes}분`, minutes: D.mock.minutes + 10 });
	if (left <= 1 && taken) tasks.push({ kind: "checklist", title: "킬러 노트 점검", sub: "체크리스트", minutes: 20 });
	return tasks;
}
function phase() {
	const left = daysLeft();
	const remain = D.chapters.filter(ch => !(S.lessons[ch.id] || {}).done).length;
	if (left < 0) return "시험 종료";
	if (left === 0) return "시험 당일";
	if (left === 1) return "최종 점검";
	if (remain) return "개념 학습";
	if (!S.mocks.length) return "실전 연습";
	return "약점 보완";
}
function killerPool() {
	const done = new Set(D.chapters.filter(ch => { const l = S.lessons[ch.id] || {}; return l.done || l.cardsOpen; }).map(ch => ch.id));
	const mockDone = S.mocks.length > 0;
	return D.questions.filter(q => q.killer && done.has(q.ch) && (q.set === "practice" || mockDone))
		.filter(q => !(S.q[q.id] && S.q[q.id].ok >= 2 && S.q[q.id].last))
		.map(q => q.id);
}

/* ---------- 모의고사 점수 ---------- */
function mockScore(answers) {
	let pts = 0, max = 0;
	const items = D.mock.items.map(id => {
		const q = QMAP[id], w = q.kind === "wr" ? 4 : 3;
		const g = gradeQ(q, answers[id]);
		max += w; pts += w * g.frac;
		return { id, g, w };
	});
	return { pts: Math.round(pts * 10) / 10, max, items, pending: items.filter(i => i.g.pending).length };
}
