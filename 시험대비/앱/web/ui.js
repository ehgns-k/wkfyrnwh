"use strict";
/* 화면 틀, 공통 요소, 일반 화면 */

const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));
const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

const ICON = {
	home: '<path d="M3 10.5 12 3l9 7.5V20a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z"/>',
	path: '<path d="M6 3v6a3 3 0 0 0 3 3h6a3 3 0 0 1 3 3v6"/><circle cx="6" cy="3" r="1.5"/><circle cx="18" cy="21" r="1.5"/>',
	cards: '<rect x="3" y="6" width="14" height="15" rx="2"/><path d="M7 3h12a2 2 0 0 1 2 2v13"/>',
	bolt: '<path d="M13 2 4 14h7l-1 8 9-12h-7z"/>',
	exam: '<rect x="4" y="3" width="16" height="18" rx="2"/><path d="M8 8h8M8 12h8M8 16h5"/>',
	note: '<path d="M5 3h10l4 4v14H5z"/><path d="M15 3v4h4M9 12h6M9 16h6"/>',
	chart: '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',
	gear: '<circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.7 1.7 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.8-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.1a1.7 1.7 0 0 0-1.1-1.5 1.7 1.7 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0 .3-1.8 1.7 1.7 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.1a1.7 1.7 0 0 0 1.5-1.1 1.7 1.7 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.8.3H9a1.7 1.7 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0-.3 1.8V9a1.7 1.7 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1z"/>',
	flame: '<path d="M12 22c4 0 7-3 7-7 0-5-5-7-5-12-3 2-4 5-4 7-1-1-2-2-2-4-2 2-3 5-3 9 0 4 3 7 7 7z"/>',
	check: '<path d="M5 12.5 10 17 19 7"/>',
	x: '<path d="M6 6l12 12M18 6 6 18"/>',
	play: '<path d="M7 4v16l13-8z"/>',
	clock: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
	list: '<path d="M8 6h13M8 12h13M8 18h13M3 6h.01M3 12h.01M3 18h.01"/>',
	pad: '<rect x="2" y="7" width="20" height="10" rx="5"/><path d="M7 10v4M5 12h4M16 11h.01M18 13h.01"/>',
	lock: '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>',
	chev: '<path d="M9 6l6 6-6 6"/>',
	back: '<path d="M15 6l-6 6 6 6"/>',
	pause: '<path d="M8 5v14M16 5v14"/>',
	target: '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/>',
	code: '<path d="M8 7l-5 5 5 5M16 7l5 5-5 5M14 4l-4 16"/>',
	key: '<rect x="2" y="6" width="20" height="12" rx="2"/><path d="M6 10h.01M10 10h.01M14 10h.01M18 10h.01M7 14h10"/>',
	down: '<path d="M6 9l6 6 6-6"/>',
	book: '<path d="M4 4h6a3 3 0 0 1 3 3v13a2 2 0 0 0-2-2H4zM20 4h-6a3 3 0 0 0-3 3v13a2 2 0 0 1 2-2h7z"/>'
};
const ic = (n, cls = "") => `<svg class="icon ${cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">${ICON[n]}</svg>`;

const NAV = [
	["home", "홈", "home"], ["path", "학습 경로", "path"], ["review", "카드", "cards"],
	["killer", "킬러 노트", "bolt"], ["mock", "모의고사", "exam"], ["mistakes", "오답 노트", "note"],
	["stats", "기록", "chart"], ["settings", "설정", "gear"]
];

function toast(msg) {
	const t = document.createElement("div");
	t.className = "toast"; t.textContent = msg;
	document.body.appendChild(t);
	setTimeout(() => t.remove(), 1600);
}
function fmtDate(key) { const [y, m, d] = key.split("-"); return `${+m}월 ${+d}일`; }
function ddayText(n) { return n > 0 ? `D-${n}` : n === 0 ? "D-DAY" : `D+${-n}`; }
function chName(id) { return `Chapter ${id}`; }

/* ---------- 앱 ---------- */
const App = {
	page: "home", params: {}, zone: "main", player: null, overlay: null,
	init() {
		applyTheme();
		matchMedia("(prefers-color-scheme: dark)").addEventListener("change", applyTheme);
		Input.init((a, src) => this.onAction(a, src));
		document.addEventListener("focusin", () => this.updateHints());
		document.addEventListener("click", e => {
			const img = e.target.closest(".prose img");
			if (img) openLightbox(img.src);
		});
		if (!S.onboarded) Onboarding.open();
		else this.go("home");
		setInterval(() => { if (this.page === "home" && !this.player && !this.overlay) this.renderPage(true); }, 60 * 1000);
	},
	go(page, params = {}, zone = "main") {
		this.page = page; this.params = params;
		this.zone = zone;
		this.renderShell();
		this.renderPage();
	},
	renderShell() {
		const app = $("#app");
		if (!$(".side", app)) {
			app.innerHTML = `<aside class="side"><div class="brand"><div class="brand-mark">${ic("book")}</div><div><div class="brand-name">자료구조</div><div class="brand-sub">2회고사</div></div></div><nav class="nav"></nav><div class="side-foot"></div></aside><main class="main"></main>`;
		}
		const mc = mistakes().length;
		if (!$(".nav button")) {
			$(".nav").innerHTML = NAV.map(([id, label, icon]) => `<button data-nav="${id}">${ic(icon)}<span>${label}</span><span class="badge" hidden></span></button>`).join("");
			$$(".nav button").forEach(b => b.onclick = () => this.go(b.dataset.nav));
		}
		$$(".nav button").forEach(b => {
			const id = b.dataset.nav;
			b.classList.toggle("on", this.page === id || (this.page === "mock-result" && id === "mock"));
			const bd = $(".badge", b);
			if (id === "mistakes" && mc) { bd.hidden = false; bd.textContent = mc; } else bd.hidden = true;
		});
		if (!$(".hintbar")) { const h = document.createElement("div"); h.className = "hintbar"; document.body.appendChild(h); }
		$(".side-foot").innerHTML = `<div class="row"><span>연속 학습</span><b>${streak()}일</b></div><div class="row"><span>오늘</span><b>${todayXP()} XP</b></div><div class="row"><span>시험</span><b>${ddayText(daysLeft())}</b></div>`;
	},
	updateHints() {
		const h = $(".hintbar");
		if (!h) return;
		const el = document.activeElement;
		const hide = this.player || this.overlay || Onboarding.active || (el && (el.tagName === "INPUT" || el.tagName === "TEXTAREA"));
		h.hidden = !!hide;
		if (hide) return;
		const g = (acts, label) => `<span class="hi">${acts.map(glyph).join("")}<span>${label}</span></span>`;
		let items;
		if (this.zone === "nav") items = [g(["up", "down"], "메뉴"), ...(this.focusables($(".main")).length ? [g(["a"], "열기")] : []), g(["select"], "이어서 하기")];
		else if (el && el._adjust) items = [g(["left", "right"], "변경"), g(["up", "down"], "이동"), g(["b"], "메뉴")];
		else items = [g(["up", "down"], "이동"), g(["a"], "선택"), g(["b"], "메뉴"), g(["select"], "이어서 하기")];
		h.innerHTML = items.join("");
		Input.paintGlyphs(h);
	},
	renderPage(keepFocus) {
		const main = $(".main");
		const prev = keepFocus && document.activeElement && document.activeElement.dataset.key;
		const fn = PAGES[this.page] || PAGES.home;
		main.innerHTML = `<div class="page">${fn(this.params)}</div>`;
		(PAGE_WIRE[this.page] || (() => { }))(main, this.params);
		Input.paintGlyphs(main);
		this.renderShell();
		if (keepFocus && prev) { const el = $(`[data-key="${prev}"]`, main); if (el) { el.focus({ preventScroll: true }); return; } }
		if (this.zone === "main" && !this.focusables(main).length) this.zone = "nav";
		if (this.zone === "main") this.focusFirst(main);
		else { const on = $(".nav .on") || $(".nav button"); on.focus({ preventScroll: true }); main.scrollTop = 0; }
	},
	focusables(root) {
		return $$('button:not([disabled]):not([tabindex="-1"]), input:not([disabled]):not([tabindex="-1"]), textarea, select, [data-f], [data-adjust]', root)
			.filter(el => el.offsetParent !== null && !el.closest("[hidden]"));
	},
	focusFirst(root) {
		const list = this.focusables(root);
		const af = $("[data-autofocus]", root);
		const pref = af && list.includes(af) ? af : list[0];
		if (pref) { pref.focus({ preventScroll: false }); if (root.classList && root.classList.contains("main")) this.lastMain = pref; }
	},
	// 화면에 보이는 위치를 기준으로 dir 방향의 가장 가까운 항목을 찾는다
	spatial(root, dir) {
		const cur = document.activeElement;
		const list = this.focusables(root).filter(el => el !== cur);
		if (!cur || cur === document.body || !root.contains(cur)) return null;
		const a = cur.getBoundingClientRect();
		const ac = { x: a.left + a.width / 2, y: a.top + a.height / 2 };
		let best = null, bs = Infinity;
		for (const el of list) {
			const r = el.getBoundingClientRect();
			if (!r.width && !r.height) continue;
			let gap, perp;
			if (dir === "down") { if (r.top < a.bottom - 4) continue; gap = r.top - a.bottom; perp = r.right < a.left ? a.left - r.right : r.left > a.right ? r.left - a.right : 0; }
			else if (dir === "up") { if (r.bottom > a.top + 4) continue; gap = a.top - r.bottom; perp = r.right < a.left ? a.left - r.right : r.left > a.right ? r.left - a.right : 0; }
			else if (dir === "right") { if (r.left < a.right - 4) continue; gap = r.left - a.right; perp = r.bottom < a.top ? a.top - r.bottom : r.top > a.bottom ? r.top - a.bottom : 0; }
			else { if (r.right > a.left + 4) continue; gap = a.left - r.right; perp = r.bottom < a.top ? a.top - r.bottom : r.top > a.bottom ? r.top - a.bottom : 0; }
			// 좌우 이동은 같은 줄에 있는 것만
			if ((dir === "left" || dir === "right") && perp > 0) continue;
			const c = { x: r.left + r.width / 2, y: r.top + r.height / 2 };
			const align = dir === "up" || dir === "down" ? Math.abs(c.x - ac.x) : Math.abs(c.y - ac.y);
			const score = Math.max(0, gap) + perp * 3 + align * 0.05;
			if (score < bs) { bs = score; best = el; }
		}
		return best;
	},
	focusEl(el) {
		el.focus({ preventScroll: true });
		el.scrollIntoView({ block: "nearest", behavior: "smooth" });
		if (this.zone === "main" && el.closest(".main")) this.lastMain = el;
	},
	// 위아래: 위치 기준으로 찾고 없으면 순서상 다음 항목
	step(root, dir) {
		const cur = document.activeElement;
		if (!this.focusables(root).length) return false;
		if (!cur || cur === document.body || !root.contains(cur)) { this.focusFirst(root); return true; }
		const n = this.spatial(root, dir);
		if (n) { this.focusEl(n); return true; }
		if (dir === "up" || dir === "down") { this.move(root, dir === "up" ? -1 : 1); return true; }
		return false;
	},
	move(root, d) {
		const list = this.focusables(root);
		if (!list.length) return;
		let i = list.indexOf(document.activeElement);
		i = i < 0 ? 0 : Math.min(list.length - 1, Math.max(0, i + d));
		this.focusEl(list[i]);
	},
	scroll(root, d) {
		const box = root.classList.contains("main") || root.classList.contains("p-body") ? root : $(".p-body", root) || root;
		box.scrollBy({ top: d * box.clientHeight * 0.75, behavior: "smooth" });
	},
	onAction(a, src) {
		if (this.overlay) return this.overlay.handle(a);
		if (this.player) {
			if (this.player.handle && this.player.handle(a)) return true;
			return this.playerDefault(a);
		}
		if (Onboarding.active) return Onboarding.handle(a);
		const adj = document.activeElement && document.activeElement._adjust ? document.activeElement : null;
		if (adj && this.zone === "main") {
			if (a === "left" || a === "right") { adj._adjust(a === "left" ? -1 : 1, false); return true; }
			if (a === "l" || a === "r") { adj._adjust(a === "l" ? -1 : 1, true); return true; }
			if (a === "a") { adj._adjust(1, false, true); return true; }
		}
		const zoneRoot = this.zone === "nav" ? $(".nav") : $(".main");
		if (this.zone === "nav" && (a === "up" || a === "down")) {
			const list = $$(".nav button"), i = list.indexOf($(".nav .on"));
			const n = list[Math.min(list.length - 1, Math.max(0, i + (a === "up" ? -1 : 1)))];
			if (n && n.dataset.nav !== this.page) this.go(n.dataset.nav, {}, "nav");
			return true;
		}
		const toNav = () => { this.zone = "nav"; ($(".nav .on") || $(".nav button")).focus({ preventScroll: true }); this.updateHints(); };
		const toMain = () => {
			if (!this.focusables($(".main")).length) return;
			this.zone = "main";
			if (this.lastMain && this.lastMain.isConnected && this.lastMain.offsetParent) this.focusEl(this.lastMain);
			else this.focusFirst($(".main"));
			this.updateHints();
		};
		switch (a) {
			case "up": this.step(zoneRoot, "up"); return true;
			case "down": this.step(zoneRoot, "down"); return true;
			case "left":
				if (this.zone === "main" && !this.step(zoneRoot, "left")) toNav();
				return true;
			case "right":
				if (this.zone === "nav") toMain();
				else this.step(zoneRoot, "right");
				return true;
			case "a": {
				const el = document.activeElement;
				if (el && el.closest(".nav")) { if (el.dataset.nav !== this.page) this.go(el.dataset.nav); else toMain(); return true; }
				if (el && el !== document.body) el.click();
				return true;
			}
			case "b":
				if (this.zone === "main") {
					if (this.page === "mock-result") { this.go("mock"); return true; }
					toNav();
				}
				return true;
			case "l2": this.scroll($(".main"), -1); return true;
			case "r2": this.scroll($(".main"), 1); return true;
			case "start": Menu.open(); return true;
			case "select": continueToday(); return true;
		}
		const fn = PAGE_KEYS[this.page];
		return fn ? fn(a) : false;
	},
	// 몰입 화면 위아래: 다음 항목이 화면 밖 멀리 있거나 아래에 읽을 내용이 남았으면 먼저 스크롤한다
	vstep(root, dir) {
		const box = $(".p-body", root);
		const cur = document.activeElement;
		const inRoot = cur && cur !== document.body && root.contains(cur);
		const n = inRoot ? this.spatial(root, dir) : null;
		const b = box.getBoundingClientRect(), sgn = dir === "down" ? 1 : -1;
		const more = dir === "down" ? box.scrollTop + box.clientHeight < box.scrollHeight - 4 : box.scrollTop > 4;
		const scrollBy = () => box.scrollBy({ top: sgn * box.clientHeight * 0.5, behavior: "smooth" });
		if (n) {
			const r = n.getBoundingClientRect();
			const inBody = box.contains(n);
			if (more && (!inBody ? dir === "down" : (dir === "down" ? r.bottom - b.bottom : b.top - r.top) > box.clientHeight * 0.5)) { scrollBy(); return; }
			this.focusEl(n);
			return;
		}
		if (more) { scrollBy(); return; }
		if (!inRoot) this.focusFirst(root); else this.move(root, sgn);
	},
	moreMark() {
		const box = $(".player .p-body"); if (!box) return;
		const m = $(".more-mark", box); if (!m) return;
		m.hidden = !(box.scrollTop + box.clientHeight < box.scrollHeight - 8);
	},
	playerDefault(a) {
		const root = $(".player");
		switch (a) {
			case "up": case "down": this.vstep(root, a); return true;
			case "left": case "right": if (!this.step(root, a)) this.move(root, a === "left" ? -1 : 1); return true;
			case "a": {
				const el = document.activeElement;
				if (el && el !== document.body && root.contains(el)) { el.click(); return true; }
				// 아무것도 고르지 않았으면 기본 버튼
				const d = $("[data-autofocus]", root) || $(".p-foot .btn.primary:not([disabled])", root) || $(".p-foot .btn:not([disabled])", root);
				if (d) d.click();
				return true;
			}
			case "b": this.player.exit(); return true;
			case "l2": this.scroll($(".p-body", root), -1); return true;
			case "r2": this.scroll($(".p-body", root), 1); return true;
			case "start": Menu.open(true); return true;
		}
		return false;
	},
	openPlayer(p) {
		this.player = p;
		let el = $(".player");
		if (!el) { el = document.createElement("div"); el.className = "player"; document.body.appendChild(el); }
		p.render();
	},
	closePlayer(next) {
		this.player = null;
		const el = $(".player"); if (el) el.remove();
		saveNow();
		if (next) next(); else this.go(this.page, this.params);
	},
	refreshPadStatus() { if (this.page === "settings" && !this.player) this.renderPage(true); }
};

function applyTheme() {
	const t = S.settings.theme;
	const dark = t === "dark" || (t === "auto" && matchMedia("(prefers-color-scheme: dark)").matches);
	document.documentElement.classList.toggle("dark", dark);
}

/* ---------- 겹침 창: 메뉴, 확인, 그림 확대 ---------- */
function openSheet(title, items) {
	return new Promise(resolve => {
		const ov = document.createElement("div");
		ov.className = "overlay";
		ov.innerHTML = `<div class="card sheet pop"><div class="t">${esc(title)}</div>${items.map((it, i) =>
			`<button class="btn ${it.primary ? "primary" : ""} big" data-i="${i}">${esc(it.label)}</button>`).join("")}</div>`;
		document.body.appendChild(ov);
		const close = v => { ov.remove(); App.overlay = null; resolve(v); };
		$$("button", ov).forEach(b => b.onclick = () => close(items[+b.dataset.i].value));
		ov.onclick = e => { if (e.target === ov) close(null); };
		App.overlay = {
			handle(a) {
				if (a === "up" || a === "left") App.move(ov, -1);
				else if (a === "down" || a === "right") App.move(ov, 1);
				else if (a === "a") document.activeElement.click();
				else if (a === "b" || a === "start") close(null);
				return true;
			}
		};
		const first = $$("button", ov)[Math.max(0, items.findIndex(i => i.primary))];
		first.focus();
	});
}
const confirmSheet = (title, ok, cancel = "취소") => openSheet(title, [{ label: ok, value: true, primary: true }, { label: cancel, value: false }]);

function openLightbox(src) {
	const ov = document.createElement("div");
	ov.className = "lightbox";
	ov.innerHTML = `<img src="${src}">`;
	document.body.appendChild(ov);
	const prevFocus = document.activeElement;
	const close = () => { ov.remove(); App.overlay = null; if (prevFocus) prevFocus.focus(); };
	ov.onclick = close;
	App.overlay = { handle(a) { if (["a", "b", "start"].includes(a)) close(); return true; } };
}

const Menu = {
	async open(inPlayer) {
		const items = [];
		if (inPlayer) items.push({ label: "계속", value: "resume", primary: true }, { label: "나가기", value: "exit" });
		else {
			items.push({ label: "이어서 하기", value: "continue", primary: true });
			NAV.forEach(([id, label]) => items.push({ label, value: "go:" + id }));
		}
		const v = await openSheet("메뉴", items);
		if (!v || v === "resume") return;
		if (v === "exit") App.player.exit();
		else if (v === "continue") continueToday();
		else App.go(v.slice(3));
	}
};

/* ---------- 오늘의 학습 실행 ---------- */
function runTask(t) {
	if (!t) return;
	if (t.kind === "review") startCards();
	else if (t.kind === "mistakes") startQuiz(dueMistakes().length ? dueMistakes() : mistakes(), "오답 다시 풀기");
	else if (t.kind === "chapter") startChapter(t.ch);
	else if (t.kind === "code") startCodeSession();
	else if (t.kind === "killer") startQuiz(killerPool().slice(0, 6), "킬러 문항");
	else if (t.kind === "mock") App.go("mock");
	else if (t.kind === "checklist") App.go("killer");
}
function continueToday() { runTask(plan()[0]); }

/* ---------- 화면 ---------- */
/* ---------- 좌우로 값을 바꾸는 컨트롤 ---------- */
const WEEK = ["일", "월", "화", "수", "목", "금", "토"];
function dateStepHtml(key, val) {
	const d = new Date(dayStart(val));
	return `<div class="dstep" tabindex="0" data-adjust="date" data-key="${key}" data-val="${val}">
		<button class="prev" tabindex="-1" data-dd="-1">${ic("chev")}</button>
		<div class="dv"><b>${d.getMonth() + 1}월 ${d.getDate()}일 (${WEEK[d.getDay()]})</b><small>${ddayText(daysBetween(dayKey(), val))}</small></div>
		<button tabindex="-1" data-dd="1">${ic("chev")}</button></div>`;
}
// 날짜는 ←→ 하루, L·R 일주일 단위로 바뀐다
function wireDateStep(el, set) {
	const min = addDays(dayKey(), 1), max = addDays(dayKey(), 180);
	el._adjust = (d, big, confirm) => {
		if (confirm) { if (el._confirm) el._confirm(); return; }
		let v = addDays(el.dataset.val, d * (big ? 7 : 1));
		if (v < min) v = min;
		if (v > max) v = max;
		if (v !== el.dataset.val) set(v);
	};
	$$("[data-dd]", el).forEach(b => b.onclick = e => { e.stopPropagation(); el._adjust(+b.dataset.dd, false); });
}
// 선택지 묶음: ←→로 바꾸고 A는 다음 값으로 넘긴다
function wireChoice(el, values, cur, set) {
	const i = Math.max(0, values.findIndex(v => String(v) === String(cur)));
	el._adjust = (d, big, confirm) => {
		if (confirm) { if (el._confirm) return el._confirm(); set(values[(i + 1) % values.length]); return; }
		const j = Math.min(values.length - 1, Math.max(0, i + d));
		if (j !== i) set(values[j]);
	};
}

const TASK_ICON = { review: "cards", mistakes: "note", code: "code", chapter: "book", killer: "bolt", mock: "exam", checklist: "target" };
// 학습마다 필요한 입력 장치
const TASK_DEV = { review: ["pad"], checklist: ["pad"], killer: ["pad", "key"], mistakes: ["pad", "key"], chapter: ["pad", "key"], code: ["key"], mock: ["key"] };
const devChips = kind => `<span class="devs">${(TASK_DEV[kind] || []).map(d => `<span class="dev" title="">${ic(d === "pad" ? "pad" : "key", "sm")}${d === "pad" ? "컨트롤러" : "키보드"}</span>`).join("")}</span>`;
const PAGES = {}, PAGE_WIRE = {}, PAGE_KEYS = {};

PAGES.home = () => {
	const left = daysLeft(), tasks = plan(), goal = S.settings.goal, xp = todayXP();
	const pct = Math.min(1, xp / goal), C = 2 * Math.PI * 40;
	const next = tasks[0];
	return `
	<div class="hero">
		<div class="card hero-main">
			<div class="row between">
				<div class="dday"><b>${ddayText(left)}</b><span class="phase">${fmtDate(S.settings.examDate)}</span></div>
				<span class="chip primary">${phase()}</span>
			</div>
			${next ? `<div class="next-task">
				<div class="task-ic">${ic(TASK_ICON[next.kind])}</div>
				<div class="grow"><div class="muted" style="font-size:13px;font-weight:650">다음 학습</div><div class="t">${esc(next.title)}</div></div>
				<button class="btn primary big" data-run="0" data-autofocus data-key="run0">${ic("play", "sm")}이어서 하기${glyph("select")}</button>
			</div>` : `<div class="next-task"><div class="t">오늘 계획 완료</div><button class="btn big right-align" data-go="review" data-key="gor">카드</button></div>`}
		</div>
		<div class="card ring-wrap">
			<svg class="ring" viewBox="0 0 100 100"><circle class="bg" cx="50" cy="50" r="40"/><circle class="fg" cx="50" cy="50" r="40" stroke-dasharray="${C}" stroke-dashoffset="${C * (1 - pct)}" transform="rotate(-90 50 50)"/></svg>
			<div class="ring-text">오늘 목표<b>${xp} / ${goal} XP</b><div class="streak">${ic("flame", "sm")}${streak()}일 연속</div></div>
		</div>
	</div>
	<h2>오늘의 학습</h2>
	<div class="tasks">${tasks.length ? tasks.map((t, i) => `
		<button class="task ${t.kind === "killer" ? "killer" : t.kind === "review" || t.kind === "mistakes" ? "review" : ""}" data-run="${i}" data-key="t${i}">
			<div class="ic">${ic(TASK_ICON[t.kind])}</div>
			<div><div class="tt">${esc(t.title)}</div><div class="ts">${esc(t.sub)}${devChips(t.kind)}</div></div>
			<div class="right">${t.minutes}분${ic("chev", "sm")}</div>
		</button>`).join("") : `<div class="card empty">${ic("check")}<div>오늘 계획 완료</div></div>`}
	</div>
	<h2>단원 숙련도</h2>
	<div class="card pad">${D.chapters.map(ch => { const m = mastery(ch.id); return `
		<div class="mrow"><span>${chName(ch.id)} ${esc(ch.title)}</span><div class="bar"><i style="width:${m}%"></i></div><span class="v">${m}%</span></div>`; }).join("")}
	</div>`;
};
PAGE_WIRE.home = main => {
	const tasks = plan();
	$$("[data-run]", main).forEach(b => b.onclick = () => runTask(tasks[+b.dataset.run]));
	$$("[data-go]", main).forEach(b => b.onclick = () => App.go(b.dataset.go));
};

PAGES.path = () => `
	<div class="page-head"><h1>학습 경로</h1><span class="chip">${D.chapters.filter(c => (S.lessons[c.id] || {}).done).length} / ${D.chapters.length} 완료</span></div>
	<div class="path">${D.chapters.map((ch, idx) => {
		const st = chapterStatus(ch.id), m = mastery(ch.id);
		const firstOpen = D.chapters.find(c => !(S.lessons[c.id] || {}).done);
		const cls = st.done ? "complete" : firstOpen && firstOpen.id === ch.id ? "current" : "";
		const cardsOpen = st.done || (S.lessons[ch.id] || {}).cardsOpen;
		const nCards = ch.cards.filter(id => S.cards[id]).length;
		const step = (seg, label, val, done) => `<button class="step ${done ? "done" : ""}" data-seg="${seg}" data-ch="${ch.id}" data-key="${ch.id}${seg}"><span class="sn">${label}</span><span class="sv">${done ? ic("check", "sm") : ""}${val}</span></button>`;
		return `<div class="card unit ${cls}">
			<div class="unit-no">${ch.id}</div>
			<div>
				<div class="row between"><div><div class="unit-title">${esc(ch.title)}</div>
				<div class="unit-meta"><span class="chip">${(S.lessons[ch.id] || {}).fast ? ch.fast : ch.minutes}분</span><span class="chip">숙련도 ${m}%</span></div></div>
				<button class="btn ${cls === "current" ? "primary" : ""}" data-start="${ch.id}" data-key="s${ch.id}">${st.done ? "다시 학습" : st.started ? "이어서" : "시작"}</button></div>
				<div class="steps">
					${step("diag", "진단", `빈칸 ${ch.blanks.reduce((a, b) => a + b.items.length, 0)}`, st.diag)}
					${step("lesson", "개념", `${ch.lesson.length}단계`, st.lesson)}
					${step("practice", "확인 문제", `${ch.practice.length}문항`, st.practice)}
					${step("cards", "카드", cardsOpen ? `${nCards} / ${ch.cards.length}` : `${ch.cards.length}장`, cardsOpen && nCards === ch.cards.length)}
				</div>
			</div></div>`;
	}).join("")}</div>`;
PAGE_WIRE.path = main => {
	$$("[data-start]", main).forEach(b => b.onclick = () => startChapter(b.dataset.start));
	$$("[data-seg]", main).forEach(b => b.onclick = () => {
		const ch = b.dataset.ch, seg = b.dataset.seg;
		if (seg === "cards") {
			const L = S.lessons[ch] = S.lessons[ch] || {};
			L.cardsOpen = true; save();
			startCards(ch);
		} else startChapter(ch, segStart(ch, seg));
	});
};

PAGES.review = () => {
	const due = dueCards(), fresh = newCardQuota();
	const st = { new: 0, learning: 0, review: 0 };

	const unlocked = unlockedCards().length;
	const retained = Object.entries(S.cards).filter(([id, c]) => !isCode(id) && c.state === "review").map(([, c]) => c);
	const avgR = retained.length ? Math.round(100 * retained.reduce((a, c) => a + cardR(c), 0) / retained.length) : 0;
	return `
	<div class="page-head"><h1>개념 카드</h1><span class="chip">유지율 목표 ${Math.round(S.settings.retention * 100)}%</span></div>
	<div class="grid g4">
		<div class="card pad"><div class="stat-num">${due.length}</div><div class="stat-label">복습 예정</div></div>
		<div class="card pad"><div class="stat-num">${fresh.length}</div><div class="stat-label">오늘 새 카드</div></div>
		<div class="card pad"><div class="stat-num">${D.cards.filter(c => !isCode(c.id) && S.cards[c.id]).length} / ${D.cards.filter(c => !isCode(c.id)).length}</div><div class="stat-label">학습한 카드</div></div>
		<div class="card pad"><div class="stat-num">${avgR}%</div><div class="stat-label">현재 기억률</div></div>
	</div>
	<div class="mt2 row"><button class="btn primary big" data-cards="all" data-autofocus data-key="call" ${due.length + fresh.length ? "" : "disabled"}>${ic("play", "sm")}개념 카드 복습${glyph("a")}</button>
		<button class="btn big" data-code data-key="ccode" ${codeQueue().length ? "" : "disabled"}>${ic("code", "sm")}코드 쓰기 ${codeQueue().length}</button></div>
	<h2>단원별 카드</h2>
	<div class="card list">${D.chapters.map(ch => {
		const open = (S.lessons[ch.id] || {}).done || (S.lessons[ch.id] || {}).cardsOpen;
		const cs = ch.cards.filter(id => !isCode(id));
		const seen = cs.filter(id => S.cards[id]).length;
		const d = cs.filter(id => S.cards[id] && S.cards[id].due <= Date.now()).length;
		return `<button class="li" data-cards="${ch.id}" data-key="c${ch.id}"><div class="grow"><b>${chName(ch.id)}</b> <span class="muted">${esc(ch.title)}</span></div>
			${open ? `<span class="chip">${seen} / ${cs.length}</span>${d ? `<span class="chip primary">복습 ${d}</span>` : ""}` : `<span class="chip">${ic("lock", "sm")}${cs.length}장</span>`}${ic("chev", "sm")}</button>`;
	}).join("")}</div>`;
};
PAGE_WIRE.review = main => { const c = $("[data-code]", main); if (c) c.onclick = () => startCodeSession(); PAGE_WIRE.reviewCards(main); };
PAGE_WIRE.reviewCards = main => $$("[data-cards]", main).forEach(b => b.onclick = async () => {
	const ch = b.dataset.cards;
	if (ch === "all") return startCards();
	const L = S.lessons[ch] = S.lessons[ch] || {};
	if (!L.done && !L.cardsOpen) {
		if (!await confirmSheet(`${chName(ch)} 카드 열기`, "열기")) return;
		L.cardsOpen = true; save();
	}
	startCards(ch);
});

PAGES.killer = () => {
	const pool = killerPool();
	const total = D.killer.reduce((a, g) => a + g.items.length, 0);
	const on = Object.values(S.checklist).filter(Boolean).length;
	return `
	<div class="page-head"><h1>킬러 노트</h1><span class="chip primary">${on} / ${total}</span></div>
	<div class="card pad row between">
		<div><div class="stat-num">${pool.length}</div><div class="stat-label">남은 킬러 문항</div></div>
		<button class="btn primary big" data-killer data-autofocus data-key="kq" ${pool.length ? "" : "disabled"}>${ic("bolt", "sm")}킬러 문항 풀기</button>
	</div>
	${D.killer.map((g, gi) => `<h2>${esc(g.title)}</h2><div class="card">${g.items.map((it, i) => {
		const k = `${gi}-${i}`, v = S.checklist[k];
		return `<button class="check ${v ? "on" : ""}" data-chk="${k}" data-key="k${k}"><span class="box">${v ? ic("check", "sm") : ""}</span><span class="tx">${it}</span></button>`;
	}).join("")}</div>`).join("")}`;
};
PAGE_WIRE.killer = main => {
	const b = $("[data-killer]", main); if (b) b.onclick = () => startQuiz(killerPool().slice(0, 6), "킬러 문항");
	$$("[data-chk]", main).forEach(c => c.onclick = () => { S.checklist[c.dataset.chk] = !S.checklist[c.dataset.chk]; save(); App.renderPage(true); });
};

PAGES.mock = () => {
	const ses = S.mockSession, best = S.mocks.length ? Math.max(...S.mocks.map(m => m.pts)) : null;
	const allDone = D.chapters.every(c => (S.lessons[c.id] || {}).done);
	return `
	<div class="page-head"><h1>실전 모의고사</h1>${best !== null ? `<span class="chip primary">최고 ${best}점</span>` : ""}</div>
	<div class="grid g3">
		<div class="card pad"><div class="stat-num">${D.mock.items.length}</div><div class="stat-label">문항 · 선택형 20 서답형 10</div></div>
		<div class="card pad"><div class="stat-num">${D.mock.minutes}분</div><div class="stat-label">제한 시간</div></div>
		<div class="card pad"><div class="stat-num">${allDone ? "준비 완료" : `${D.chapters.filter(c => (S.lessons[c.id] || {}).done).length} / 7`}</div><div class="stat-label">${allDone ? "모든 단원 학습" : "단원 학습"}</div></div>
	</div>
	<div class="mt2 row">
		${ses ? `<button class="btn primary big" data-mock="resume" data-autofocus data-key="mr">${ic("play", "sm")}이어서 풀기${glyph("a")}</button>`
			: `<button class="btn primary big" data-mock="start" data-autofocus data-key="ms">${ic("clock", "sm")}${S.mocks.length ? "다시 응시" : "응시 시작"}${glyph("a")}</button>`}
	</div>
	${S.mocks.length ? `<h2>응시 기록</h2><div class="card list">${S.mocks.slice().reverse().map((m, i) => `
		<button class="li" data-res="${S.mocks.length - 1 - i}" data-key="mh${i}"><div class="grow"><b>${m.pts}점</b> <span class="muted">${esc(m.date)} · ${Math.round(m.used / 60)}분</span></div>${ic("chev", "sm")}</button>`).join("")}</div>` : ""}`;
};
PAGE_WIRE.mock = main => {
	$$("[data-mock]", main).forEach(b => b.onclick = async () => {
		if (b.dataset.mock === "start") {
			if (!await confirmSheet(`${D.mock.minutes}분 · ${D.mock.items.length}문항`, "시작")) return;
			S.mockSession = { start: Date.now(), answers: {}, cur: 0 }; save();
		}
		startMock();
	});
	$$("[data-res]", main).forEach(b => b.onclick = () => App.go("mock-result", { i: +b.dataset.res }));
};

PAGES["mock-result"] = ({ i }) => {
	const m = S.mocks[i];
	const r = mockScore(m.answers);
	const byCh = {};
	r.items.forEach(it => { const c = QMAP[it.id].ch; byCh[c] = byCh[c] || [0, 0]; byCh[c][0] += it.w * it.g.frac; byCh[c][1] += it.w; });
	const mcOk = r.items.filter(it => QMAP[it.id].kind === "mc" && it.g.ok).length;
	return `
	<div class="page-head"><h1>모의고사 결과</h1><span class="chip">${esc(m.date)}</span></div>
	<div class="grid g2">
		<div class="card pad"><div class="score-big">${r.pts}<small> / ${r.max}</small></div>
			<div class="row mt"><span class="chip primary">선택형 ${mcOk} / 20</span><span class="chip">서답형 ${Math.round(r.items.filter(it => QMAP[it.id].kind === "wr").reduce((a, it) => a + it.w * it.g.frac, 0) * 10) / 10} / 40</span><span class="chip">${Math.round(m.used / 60)}분</span></div></div>
		<div class="card pad">${Object.keys(byCh).sort().map(c => { const p = Math.round(100 * byCh[c][0] / byCh[c][1]); return `<div class="mrow"><span>${chName(c)}</span><div class="bar"><i style="width:${p}%"></i></div><span class="v">${p}%</span></div>`; }).join("")}</div>
	</div>
	<h2>문항별 결과</h2>
	<div class="card pad"><div class="navgrid">${r.items.map((it, k) => `<button class="${it.g.ok ? "ok" : it.g.frac > 0 ? "pend" : "no"}" data-rv="${k}" data-key="rv${k}">${k + 1}</button>`).join("")}</div></div>
	<div class="mt2 row"><button class="btn primary" data-wrong data-autofocus data-key="rw">${ic("note", "sm")}틀린 문항 다시 풀기</button></div>`;
};
PAGE_WIRE["mock-result"] = (main, { i }) => {
	const m = S.mocks[i];
	$$("[data-rv]", main).forEach(b => b.onclick = () => startReview(D.mock.items, +b.dataset.rv, m.answers));
	$("[data-wrong]", main).onclick = () => {
		const ids = mockScore(m.answers).items.filter(it => !it.g.ok).map(it => it.id);
		if (ids.length) startQuiz(ids, "모의고사 오답"); else toast("틀린 문항 없음");
	};
};

PAGES.mistakes = () => {
	const ids = mistakes(), due = dueMistakes();
	const byCh = {};
	ids.forEach(id => { const c = QMAP[id].ch; (byCh[c] = byCh[c] || []).push(id); });
	return `
	<div class="page-head"><h1>오답 노트</h1><span class="chip ${ids.length ? "bad" : ""}">${ids.length}문항</span></div>
	<div class="card pad row between">
		<div><div class="stat-num">${due.length}</div><div class="stat-label">오늘 다시 풀 문항</div></div>
		<div class="row"><button class="btn" data-all data-key="ma" ${ids.length ? "" : "disabled"}>전체 풀기</button>
		<button class="btn primary big" data-due data-autofocus data-key="md" ${due.length ? "" : "disabled"}>${ic("play", "sm")}다시 풀기</button></div>
	</div>
	${ids.length ? Object.keys(byCh).sort().map(c => `<h2>${chName(c)} ${esc(CHMAP[c].title)}</h2><div class="card list">${byCh[c].map(id => {
		const q = QMAP[id], r = S.q[id];
		return `<button class="li" data-q="${id}" data-key="q${id}"><span class="chip">${q.set === "mock" ? "모의" : "확인"} ${q.no}</span><div class="grow one">${esc(stripTags(q.stem).slice(0, 80))}</div>${r.mistake.streak ? `<span class="chip primary">${r.mistake.streak} / 2</span>` : ""}${ic("chev", "sm")}</button>`;
	}).join("")}</div>`).join("") : `<div class="card empty mt2">${ic("check")}<div>오답 없음</div></div>`}`;
};
PAGE_WIRE.mistakes = main => {
	const a = $("[data-all]", main); if (a) a.onclick = () => startQuiz(mistakes(), "오답 노트");
	const d = $("[data-due]", main); if (d) d.onclick = () => startQuiz(dueMistakes(), "오답 다시 풀기");
	$$("[data-q]", main).forEach(b => b.onclick = () => startQuiz([b.dataset.q], "오답 노트"));
};

PAGES.stats = () => {
	const days = [...Array(7)].map((_, i) => addDays(dayKey(), i - 6));
	const max = Math.max(S.settings.goal, ...days.map(d => S.xp[d] || 0));
	const qs = Object.values(S.q), tries = qs.reduce((a, r) => a + r.tries, 0), oks = qs.reduce((a, r) => a + r.ok, 0);
	const st = { new: D.cards.length - Object.keys(S.cards).length, learning: 0, review: 0 };
	Object.values(S.cards).forEach(c => { if (c.state === "review") st.review++; else st.learning++; });
	const total = Object.values(S.xp).reduce((a, b) => a + b, 0);
	return `
	<div class="page-head"><h1>학습 기록</h1></div>
	<div class="grid g4">
		<div class="card pad"><div class="stat-num">${streak()}일</div><div class="stat-label">연속 학습</div></div>
		<div class="card pad"><div class="stat-num">${total}</div><div class="stat-label">누적 XP</div></div>
		<div class="card pad"><div class="stat-num">${tries ? Math.round(100 * oks / tries) : 0}%</div><div class="stat-label">문항 정답률</div></div>
		<div class="card pad"><div class="stat-num">${st.review}</div><div class="stat-label">장기 기억 카드</div></div>
	</div>
	<h2>최근 7일</h2>
	<div class="card pad"><div class="week">${days.map(d => `<div class="col ${d === dayKey() ? "today" : ""}"><i style="height:${Math.max(2, 100 * (S.xp[d] || 0) / max)}%"></i><span>${+d.slice(8)}일</span></div>`).join("")}</div></div>
	<h2>단원 숙련도</h2>
	<div class="card pad">${D.chapters.map(ch => { const m = mastery(ch.id); return `<div class="mrow"><span>${chName(ch.id)}</span><div class="bar"><i style="width:${m}%"></i></div><span class="v">${m}%</span></div>`; }).join("")}</div>
	<h2>카드 상태</h2>
	<div class="grid g3"><div class="card pad"><div class="stat-num">${st.new}</div><div class="stat-label">새 카드</div></div><div class="card pad"><div class="stat-num">${st.learning}</div><div class="stat-label">학습 중</div></div><div class="card pad"><div class="stat-num">${st.review}</div><div class="stat-label">복습 단계</div></div></div>`;
};

PAGES.settings = () => {
	const seg = (name, cur, opts) => `<div class="seg" tabindex="0" data-adjust="seg" data-seg-name="${name}" data-key="seg-${name}">${opts.map(([v, l]) => `<button tabindex="-1" class="${String(cur) === String(v) ? "on" : ""}" data-v="${v}">${l}</button>`).join("")}</div>`;
	const pads = Input.pads();
	return `
	<div class="page-head"><h1>설정</h1></div>
	<div class="card">
		<div class="field"><div><div class="fl">시험 날짜</div></div>${dateStepHtml("exam", S.settings.examDate)}</div>
		<div class="field"><div class="fl">하루 목표</div>${seg("goal", S.settings.goal, [[100, "100 XP"], [150, "150 XP"], [250, "250 XP"]])}</div>
		<div class="field"><div class="fl">화면</div>${seg("theme", S.settings.theme, [["auto", "자동"], ["light", "밝게"], ["dark", "어둡게"]])}</div>
		<div class="field"><div class="fl">카드 기억률 목표</div>${seg("retention", S.settings.retention, [[0.85, "85%"], [0.9, "90%"], [0.95, "95%"]])}</div>
	</div>
	<h2>컨트롤러</h2>
	<div class="card">
		<div class="field"><div class="row"><span class="pad-dot ${pads.length ? "on" : ""}"></span><div><div class="fl">${pads.length ? esc(pads[0].id.replace(/\(.*?\)/g, "").trim() || "게임패드") : "연결 안 됨"}</div><div class="fs">${pads.length ? (S.pad && S.pad.v === 2 ? "사용자 배치" : "기본 배치") : "8BitDo Micro · D 모드"}</div></div></div>
		<div class="row"><button class="btn" data-calib data-key="calib">버튼 설정</button><button class="btn ghost" data-padreset data-key="padreset" ${S.pad ? "" : "disabled"}>기본값</button></div></div>
	</div>
	${pads.length ? `<div class="card mt"><div class="field"><div class="fl">입력 확인</div><code id="rawview">-</code></div></div>` : ""}
	<div class="card mt">
		<div class="map-row" style="font-weight:700;color:var(--sub)"><span>동작</span><span>컨트롤러</span><span>키보드</span></div>
		${ACTIONS.map(a => `<div class="map-row"><span>${ACTION_NAME[a]}</span><span><span class="glyph" style="display:inline-grid">${PAD_LABEL[a]}</span></span><span><span class="glyph key" style="display:inline-grid">${KEY_LABEL[a]}</span></span></div>`).join("")}
		<div class="map-row"><span>카드 평가</span><span><span class="glyph" style="display:inline-grid">B Y A X</span></span><span><span class="glyph key" style="display:inline-grid">1 2 3 4</span></span></div>
	</div>
	<h2>데이터</h2>
	<div class="card">${window.chrome && chrome.webview ? `<div class="field"><div><div class="fl">자동 백업</div><div class="fs">${S.savedAt ? fmtDate(dayKey(S.savedAt)) + " " + pad2(new Date(S.savedAt).getHours()) + ":" + pad2(new Date(S.savedAt).getMinutes()) : "-"}</div></div><button class="btn" data-backup data-key="backup">백업 폴더</button></div>` : ""}<div class="field"><div class="fl">학습 기록 초기화</div><button class="btn bad" data-reset data-key="reset">초기화</button></div></div>`;
};
PAGE_WIRE.settings = main => {
	wireDateStep($(".dstep", main), v => { S.settings.examDate = v; save(); App.renderPage(true); });
	$$("[data-seg-name]", main).forEach(sg => {
		const n = sg.dataset.segName;
		const set = v => { S.settings[n] = n === "theme" ? v : Number(v); save(); applyTheme(); App.renderPage(true); };
		wireChoice(sg, $$("button", sg).map(b => b.dataset.v), String(S.settings[n]), set);
		$$("button", sg).forEach(b => b.onclick = () => set(b.dataset.v));
	});
	$("[data-calib]", main).onclick = () => startCalibration();
	const bk = $("[data-backup]", main); if (bk) bk.onclick = () => { saveNow(); chrome.webview.postMessage("openBackup"); };
	const pr = $("[data-padreset]", main); if (pr) pr.onclick = () => { S.pad = null; save(); App.renderPage(true); };
	$("[data-reset]", main).onclick = async () => {
		if (!await confirmSheet("모든 학습 기록 삭제", "삭제")) return;
		const keep = { settings: S.settings, pad: S.pad };
		S = Object.assign(blank(), keep, { onboarded: true }); saveNow(); App.go("home");
	};
};

/* ---------- 첫 실행 ---------- */
const Onboarding = {
	active: false, step: 0,
	open() { this.active = true; this.step = 0; this.render(); },
	render() {
		let el = $(".center-screen");
		if (!el) { el = document.createElement("div"); el.className = "center-screen"; document.body.appendChild(el); }
		const goals = [[100, "가볍게", "30분"], [150, "보통", "45분"], [250, "집중", "75분"]];
		const pads = Input.pads();
		const steps = [
			() => `<div class="brand-mark" style="width:56px;height:56px;border-radius:16px">${ic("book")}</div><h1>시험 날짜</h1>
				${dateStepHtml("onb-date", S.settings.examDate)}
				<button class="btn primary big" data-next>다음${glyph("a")}</button>`,
			() => `<h1>하루 목표</h1><div class="choice" tabindex="0" data-adjust="goal">${goals.map(([v, t, m]) => `<div class="${S.settings.goal === v ? "on" : ""}" data-goal="${v}"><b>${t}</b><span>${v} XP · ${m}</span></div>`).join("")}</div>
				<button class="btn primary big" data-next>다음${glyph("a")}</button>`,
			() => `<h1>컨트롤러</h1><div class="row"><span class="pad-dot ${pads.length ? "on" : ""}"></span><span class="sub">${pads.length ? (S.pad && S.pad.v === 2 ? "설정됨" : "연결됨") : "8BitDo Micro · D 모드"}</span></div>
				<div class="row"><button class="btn big" data-calib>버튼 설정</button><button class="btn primary big" data-finish>시작하기${glyph("a")}</button></div>`
		];
		el.innerHTML = `<div class="card onb pop">${steps[this.step]()}</div>`;
		const next = () => { this.step++; save(); this.render(); };
		const n = $("[data-next]", el); if (n) n.onclick = next;
		const ds = $(".dstep", el);
		if (ds) { wireDateStep(ds, v => { S.settings.examDate = v; save(); this.render(); }); ds._confirm = next; }
		const ch = $(".choice", el);
		if (ch) {
			const set = v => { S.settings.goal = +v; save(); this.render(); };
			wireChoice(ch, goals.map(g => g[0]), S.settings.goal, set);
			ch._confirm = next;
			$$("[data-goal]", el).forEach(b => b.onclick = () => set(b.dataset.goal));
		}
		const c = $("[data-calib]", el); if (c) c.onclick = () => startCalibration(() => this.render());
		const f = $("[data-finish]", el); if (f) f.onclick = () => this.finish();
		Input.paintGlyphs(el);
		(ds || ch || f).focus({ preventScroll: true });
	},
	finish() { this.active = false; S.onboarded = true; saveNow(); const c = $(".center-screen"); if (c) c.parentNode.removeChild(c); App.go("home"); },
	handle(a) {
		const el = $(".center-screen"), cur = document.activeElement;
		const adj = cur && cur._adjust ? cur : null;
		if (adj && (a === "left" || a === "right")) adj._adjust(a === "left" ? -1 : 1, false);
		else if (adj && (a === "l" || a === "r")) adj._adjust(a === "l" ? -1 : 1, true);
		else if (adj && a === "a") adj._adjust(1, false, true);
		else if (a === "up" || a === "down") App.step(el, a);
		else if (a === "left" || a === "right") { if (!App.step(el, a)) App.move(el, a === "left" ? -1 : 1); }
		else if (a === "a") { if (cur && cur !== document.body) cur.click(); }
		else if (a === "b" && this.step > 0) { this.step--; this.render(); }
		return true;
	}
};

