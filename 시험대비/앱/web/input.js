"use strict";
/* 입력: 키보드와 8BitDo Micro(D 모드 게임패드, K 모드 키보드)
   버튼이 적은 기기를 위해 화면마다 하나의 순서 목록으로 이동한다.
   ↑↓(←→) 이동, A 선택, B 뒤로, L/R 이전·다음, L2/R2 스크롤, + 메뉴, − 이어서 하기 */

const ACTIONS = ["up", "down", "left", "right", "a", "b", "x", "y", "l", "r", "l2", "r2", "start", "select"];
const PAD_LABEL = { up: "↑", down: "↓", left: "←", right: "→", a: "A", b: "B", x: "X", y: "Y", l: "L", r: "R", l2: "L2", r2: "R2", start: "+", select: "−" };
const KEY_LABEL = { up: "↑", down: "↓", left: "←", right: "→", a: "Enter", b: "Esc", x: "X", y: "Y", l: "[", r: "]", l2: "PgUp", r2: "PgDn", start: "M", select: "H" };
const ACTION_NAME = { up: "위", down: "아래", left: "왼쪽", right: "오른쪽", a: "선택", b: "뒤로", x: "보조 1", y: "보조 2", l: "이전", r: "다음", l2: "위로 스크롤", r2: "아래로 스크롤", start: "메뉴", select: "이어서 하기" };
const KEYMAP = {
	ArrowUp: "up", ArrowDown: "down", ArrowLeft: "left", ArrowRight: "right",
	Enter: "a", " ": "a", Escape: "b", Backspace: "b", x: "x", X: "x", y: "y", Y: "y",
	"[": "l", "]": "r", PageUp: "l2", PageDown: "r2", m: "start", M: "start", h: "select", H: "select"
};
// 표준 매핑(브라우저가 인식한 패드): 닌텐도 배치(A 오른쪽, B 아래)
const DEFAULT_PAD = {
	a: { b: 1 }, b: { b: 0 }, x: { b: 3 }, y: { b: 2 }, l: { b: 4 }, r: { b: 5 }, l2: { b: 6 }, r2: { b: 7 },
	select: { b: 8 }, start: { b: 9 }, up: { b: 12 }, down: { b: 13 }, left: { b: 14 }, right: { b: 15 }
};
// 8BitDo Micro(D 모드): 방향 키는 축 0, 1로 들어온다
const MICRO_PAD = {
	a: { b: 0 }, b: { b: 1 }, x: { b: 3 }, y: { b: 4 }, l: { b: 6 }, r: { b: 7 }, l2: { b: 8 }, r2: { b: 9 },
	select: { b: 10 }, start: { b: 11 }
};
// 그 밖의 비표준 매핑(DirectInput)
const DINPUT_PAD = {
	a: { b: 0 }, b: { b: 1 }, x: { b: 3 }, y: { b: 4 }, l: { b: 6 }, r: { b: 7 }, l2: { b: 8 }, r2: { b: 9 },
	select: { b: 10 }, start: { b: 11 }
};
const CALIB_ORDER = ["a", "b", "up", "down", "left", "right", "l", "r", "x", "y", "start", "select", "l2", "r2"];
const HAT = [[-1, ["up"]], [-0.714, ["up", "right"]], [-0.428, ["right"]], [-0.143, ["down", "right"]],
	[0.143, ["down"]], [0.428, ["down", "left"]], [0.714, ["left"]], [1, ["up", "left"]]];

const Input = {
	mode: "mouse",
	handler: null,
	capture: null,
	connected: false,
	held: {},
	prevRaw: new Set(),
	hatAxes: new Set([9]),
	padId: "",
	init(handler) {
		this.handler = handler;
		window.addEventListener("keydown", e => this.onKey(e), true);
		window.addEventListener("mousemove", e => { if (Math.abs(e.movementX) + Math.abs(e.movementY) > 2) { this.setMode("mouse"); this.wake(); } });
		window.addEventListener("keydown", () => this.hideCursor(), true);
		window.addEventListener("mousedown", () => this.setMode("mouse"));
		window.addEventListener("gamepadconnected", () => { this.connected = true; App.refreshPadStatus && App.refreshPadStatus(); });
		window.addEventListener("gamepaddisconnected", () => { this.connected = this.pads().length > 0; App.refreshPadStatus && App.refreshPadStatus(); });
		const loop = () => { try { this.poll(); } catch (e) { console.error(e); } requestAnimationFrame(loop); };
		requestAnimationFrame(loop);
	},
	// 마우스를 2.5초 움직이지 않거나 키, 컨트롤러를 쓰면 커서를 숨긴다
	wake() {
		document.body.classList.remove("hide-cursor");
		clearTimeout(this.curT);
		this.curT = setTimeout(() => this.hideCursor(), 2500);
	},
	hideCursor() { clearTimeout(this.curT); document.body.classList.add("hide-cursor"); },
	setMode(m) {
		if (this.mode === m) return;
		this.mode = m;
		document.body.classList.toggle("show-glyphs", m !== "mouse");
		document.body.classList.toggle("using-pad", m !== "mouse");
		this.paintGlyphs();
	},
	paintGlyphs(root = document) {
		const L = this.mode === "key" ? KEY_LABEL : PAD_LABEL;
		root.querySelectorAll(".glyph[data-act]").forEach(g => {
			g.textContent = L[g.dataset.act];
			g.classList.toggle("key", this.mode === "key");
		});
	},
	custom() { return S.pad && S.pad.v === 2 && S.pad.map ? S.pad.map : null; },
	onKey(e) {
		// 버튼 설정 중: K 모드(키보드 입력) 버튼도 그대로 기록한다
		if (this.capture) {
			if (["Shift", "Control", "Alt", "Meta"].includes(e.key)) return;
			e.preventDefault(); e.stopPropagation();
			if (e.repeat) return;
			const cb = this.capture; this.capture = null; cb("k:" + e.code);
			return;
		}
		const t = e.target, typing = t && (t.tagName === "INPUT" || t.tagName === "TEXTAREA");
		// K 모드에서 버튼 설정으로 지정한 키
		const cm = this.custom();
		if (cm && !typing) {
			const act = Object.keys(cm).find(a => cm[a].raw === "k:" + e.code);
			if (act) { e.preventDefault(); this.setMode("pad"); this.handler(act, "pad"); return; }
		}
		// Alt+←/→: 입력 칸 안에서도 앞뒤 단계로
		if (e.altKey && (e.key === "ArrowLeft" || e.key === "ArrowRight")) { e.preventDefault(); this.setMode("key"); this.handler(e.key === "ArrowLeft" ? "l" : "r", "key"); return; }
		// 입력 칸에서 Esc: 화면을 닫지 않고 칸에서만 빠져나온다
		if (typing && e.key === "Escape" && document.querySelector(".player")) {
			e.preventDefault(); this.setMode("key");
			const f = document.querySelector(".player .p-foot .btn.primary:not([disabled])") || document.querySelector(".player .p-foot .btn:not([disabled])");
			t.blur(); if (f) f.focus();
			return;
		}
		if (typing) {
			if (!["Enter", "Escape", "ArrowUp", "ArrowDown", "PageUp", "PageDown"].includes(e.key)) return;
			// 서술형 칸: Enter는 다음으로, Shift+Enter는 줄바꿈
			if (t.tagName === "TEXTAREA" && e.key === "Enter" && e.shiftKey) return;
			if (t.tagName === "TEXTAREA" && ["ArrowUp", "ArrowDown"].includes(e.key)) {
				const atTop = t.selectionStart === 0, atEnd = t.selectionEnd === t.value.length;
				if ((e.key === "ArrowUp" && !atTop) || (e.key === "ArrowDown" && !atEnd)) return;
			}
		}
		if (e.ctrlKey || e.altKey || e.metaKey) return;
		// 화면별 숫자 키(카드 평가, 보기 선택)
		if (/^[1-5]$/.test(e.key) && !typing) {
			if (this.handler("num" + e.key, "key")) { e.preventDefault(); this.setMode("key"); }
			return;
		}
		const act = KEYMAP[e.key];
		if (!act) return;
		if (e.key === " " && typing) return;
		e.preventDefault();
		this.setMode("key");
		this.handler(act, "key");
	},
	pads() { return Array.from(navigator.getGamepads ? navigator.getGamepads() : []).filter(p => p && p.connected !== false); },
	vp(gp) { const v = /Vendor: (\w{4})/i.exec(gp.id), p = /Product: (\w{4})/i.exec(gp.id); return v && p ? (v[1] + p[1]).toLowerCase() : gp.id; },
	name(gp) { return gp.id.replace(/\(.*\)/g, "").replace(/STANDARD GAMEPAD/i, "").trim().toLowerCase(); },
	pick(pads) {
		// 같은 장치가 표준/비표준 두 개로 잡히면(8BitDo Micro) 비표준 쪽만 쓴다
		const same = (p, q) => this.vp(p) === this.vp(q) || this.name(p) === this.name(q);
		const list = pads.filter(p => !(p.mapping === "standard" && pads.some(q => q !== p && q.mapping !== "standard" && same(p, q))));
		// 한 번 고른 장치를 계속 쓴다. 다른 장치는 버튼을 누를 때만 바꾼다
		const cur = list.find(p => p.index + p.id === this.padKey);
		if (cur && !list.some(p => p !== cur && p.buttons.some(b => b.pressed) && !cur.buttons.some(b => b.pressed))) return cur;
		const next = list.find(p => p.buttons.some(b => b.pressed)) || cur || list[0];
		if (next) this.padKey = next.index + next.id;
		return next;
	},
	isMicro(gp) { return /2dc8.?9020|micro/i.test(gp.id) || this.vp(gp) === "2dc89020"; },
	base(gp) {
		if (!gp || gp.mapping === "standard") return DEFAULT_PAD;
		return this.isMicro(gp) ? MICRO_PAD : DINPUT_PAD;
	},
	map(gp) {
		// 버튼 설정에서 건너뛴 동작은 기본 배치를 쓰되, 이미 다른 동작에 쓴 버튼은 빼고 쓴다
		const c = this.custom(), b = this.base(gp);
		if (!c) return b;
		const used = new Set(Object.values(c).map(m => m.raw));
		const out = {};
		for (const a of ACTIONS) {
			if (c[a]) out[a] = c[a];
			else if (b[a] && !used.has(`b${b[a].b}`)) out[a] = b[a];
		}
		return out;
	},
	raw(gp) {
		// 눌린 원시 입력: 버튼 번호, 축 방향, 방향 키(hat)
		// 축은 연결 직후 값을 쉬는 위치로 보고, 그 위치에서 크게 벗어날 때만 입력으로 본다
		const out = [];
		gp.buttons.forEach((b, i) => { if (b.pressed || b.value > 0.6) out.push(`b${i}`); });
		gp.axes.forEach((v, i) => {
			if (v > 1.05) this.hatAxes.add(i);          // 쉬는 위치가 1보다 큰 축은 hat
			if (this.hatAxes.has(i)) {
				if (v > 1.05) return;
				const near = HAT.reduce((a, h) => Math.abs(h[0] - v) < Math.abs(a[0] - v) ? h : a);
				if (Math.abs(near[0] - v) < 0.1) near[1].forEach(d => out.push(`h${i}${d}`));
				return;
			}
			if (v < -0.5) out.push(`a${i}-`);
			if (v > 0.5) out.push(`a${i}+`);
		});
		return out;
	},
	active(gp) {
		const raw = new Set(this.raw(gp)), m = this.map(gp), on = new Set();
		for (const act of ACTIONS) {
			const k = m[act];
			if (k && (("b" in k && raw.has(`b${k.b}`)) || (k.raw && raw.has(k.raw)))) on.add(act);
		}
		// 방향은 따로 지정하지 않았으면 스틱, 축, hat도 함께 받는다
		const cm = this.custom();
		for (const r of raw) {
			let d = null;
			const h = /^h\d+(up|down|left|right)$/.exec(r);
			if (h) d = h[1];
			else if (r === "a1-") d = "up"; else if (r === "a1+") d = "down";
			else if (r === "a0-") d = "left"; else if (r === "a0+") d = "right";
			if (d && !(cm && cm[d])) on.add(d);
			// 표준 패드의 오른쪽 스틱 위아래는 스크롤
			if (gp.mapping === "standard" && r === "a3-" && !(cm && cm.l2)) on.add("l2");
			if (gp.mapping === "standard" && r === "a3+" && !(cm && cm.r2)) on.add("r2");
		}
		return { on, raw };
	},
	poll() {
		const pads = this.pads();
		if (!pads.length) return;
		if (!this.connected) { this.connected = true; App.refreshPadStatus && App.refreshPadStatus(); }
		const now = performance.now();
		const gp = this.pick(pads);
		if (!gp) return;
		if (gp.index + gp.id !== this.padId) { this.padId = gp.index + gp.id; this.prevRaw = new Set(this.raw(gp)); this.held = {}; return; }
		this.lastRaw = this.raw(gp);
		const rv = document.getElementById("rawview");
		if (rv) { const t = this.lastRaw.join(" ") || "-"; if (rv.textContent !== t) rv.textContent = t; }
		const { on, raw } = this.active(gp);
		const fresh = [...raw].filter(r => !this.prevRaw.has(r));
		this.prevRaw = raw;
		if (this.capture) {
			this.held = {};
			if (fresh.length) { this.setMode("pad"); const cb = this.capture; this.capture = null; cb(fresh[0]); }
			return;
		}
		// 처음 쓰는 컨트롤러면 버튼 설정부터 한다
		if (fresh.length && !this.custom() && !(S.pad && S.pad.asked) && gp.mapping !== "standard" && !this.isMicro(gp) && typeof startCalibration === "function" && !(App.player && App.player.calib)) {
			S.pad = { asked: true }; save();
			this.setMode("pad");
			startCalibration(null, true);
			return;
		}
		const next = {};
		for (const act of on) {
			const h = this.held[act];
			if (!h) { next[act] = { t: now, rep: now + 380 }; this.fire(act); }
			else {
				next[act] = h;
				if (["up", "down", "left", "right", "l2", "r2"].includes(act) && now >= h.rep) { h.rep = now + 110; this.fire(act); }
			}
		}
		this.held = next;
	},
	fire(act) {
		this.setMode("pad");
		this.hideCursor(); this.handler(act, "pad");
	},
	waitRaw(cb) { this.capture = cb; }
};

function glyph(act) { return `<span class="glyph" data-act="${act}"></span>`; }

// 창 전체 화면 전환(앱 실행 파일 안에서만)
window.addEventListener("keydown", e => {
	const t = e.target, typing = t && (t.tagName === "INPUT" || t.tagName === "TEXTAREA");
	const isF = e.code === "KeyF" && !typing && !e.ctrlKey && !e.altKey && !e.metaKey && !Input.capture;
	if ((e.key === "F11" || isF) && window.chrome && chrome.webview) { e.preventDefault(); e.stopImmediatePropagation(); chrome.webview.postMessage("fullscreen"); }
}, true);
