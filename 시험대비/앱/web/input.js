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
// 닌텐도 배치(A 오른쪽, B 아래) 기준 표준 매핑
const DEFAULT_PAD = {
	a: { b: 1 }, b: { b: 0 }, x: { b: 3 }, y: { b: 2 }, l: { b: 4 }, r: { b: 5 }, l2: { b: 6 }, r2: { b: 7 },
	select: { b: 8 }, start: { b: 9 }, up: { b: 12 }, down: { b: 13 }, left: { b: 14 }, right: { b: 15 }
};

const Input = {
	mode: "mouse",
	handler: null,
	capture: null,
	connected: false,
	held: {},
	init(handler) {
		this.handler = handler;
		window.addEventListener("keydown", e => this.onKey(e), true);
		window.addEventListener("mousemove", () => this.setMode("mouse"));
		window.addEventListener("mousedown", () => this.setMode("mouse"));
		window.addEventListener("gamepadconnected", () => { this.connected = true; App.refreshPadStatus && App.refreshPadStatus(); });
		window.addEventListener("gamepaddisconnected", () => { this.connected = this.pads().length > 0; App.refreshPadStatus && App.refreshPadStatus(); });
		const loop = () => { this.poll(); requestAnimationFrame(loop); };
		requestAnimationFrame(loop);
	},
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
	onKey(e) {
		const t = e.target, typing = t && (t.tagName === "INPUT" || t.tagName === "TEXTAREA");
		if (typing) {
			if (!["Enter", "Escape", "ArrowUp", "ArrowDown", "PageUp", "PageDown"].includes(e.key)) return;
			if (t.tagName === "TEXTAREA" && e.key === "Enter" && !e.ctrlKey) return;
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
	pads() { return Array.from(navigator.getGamepads ? navigator.getGamepads() : []).filter(Boolean); },
	map() { return (S.pad && S.pad.map) || DEFAULT_PAD; },
	raw(gp) {
		// 눌린 원시 입력: 버튼 번호와 축 방향
		const out = [];
		gp.buttons.forEach((b, i) => { if (b.pressed || b.value > 0.6) out.push(`b${i}`); });
		gp.axes.forEach((v, i) => {
			if (i === 9) {
				// D 입력 방식의 방향 키(hat)
				const hat = [[-1, "up"], [-0.714, "up"], [-0.428, "right"], [-0.143, "down"], [0.143, "down"], [0.428, "down"], [0.714, "left"], [1, "up"]];
				if (v <= 1.01) {
					const near = hat.reduce((a, h) => Math.abs(h[0] - v) < Math.abs(a[0] - v) ? h : a);
					if (Math.abs(near[0] - v) < 0.1) out.push(`h${near[1]}`);
				}
				return;
			}
			if (v < -0.6) out.push(`a${i}-`);
			if (v > 0.6) out.push(`a${i}+`);
		});
		return out;
	},
	active(gp) {
		const raw = new Set(this.raw(gp)), m = this.map(), on = new Set();
		for (const act of ACTIONS) {
			const k = m[act];
			if (k && (("b" in k && raw.has(`b${k.b}`)) || (k.raw && raw.has(k.raw)))) on.add(act);
		}
		// 방향은 스틱, 축, hat도 함께 받는다
		const dir = { up: ["a1-", "hup"], down: ["a1+", "hdown"], left: ["a0-", "hleft"], right: ["a0+", "hright"] };
		const custom = S.pad && S.pad.map;
		for (const d in dir) if (!custom || !custom[d] || !custom[d].raw || custom[d].raw.startsWith("b")) dir[d].forEach(r => raw.has(r) && on.add(d));
		return { on, raw };
	},
	poll() {
		const pads = this.pads();
		if (!pads.length) return;
		if (!this.connected) { this.connected = true; App.refreshPadStatus && App.refreshPadStatus(); }
		const now = performance.now();
		const { on, raw } = this.active(pads[0]);
		if (this.capture) {
			const fresh = [...raw].filter(r => !this.held["raw:" + r]);
			this.held = {};
			raw.forEach(r => this.held["raw:" + r] = 1);
			if (fresh.length) { const cb = this.capture; this.capture = null; cb(fresh[0]); }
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
		raw.forEach(r => next["raw:" + r] = 1);
		this.held = next;
	},
	fire(act) {
		this.setMode("pad");
		if (act === "a") {
			const el = document.activeElement;
			if (el && el.tagName === "INPUT" && el.type !== "checkbox") { this.handler("a", "pad"); return; }
		}
		this.handler(act, "pad");
	},
	waitRaw(cb) { this.held = {}; this.capture = cb; }
};

function glyph(act) { return `<span class="glyph" data-act="${act}"></span>`; }

// 창 전체 화면 전환(앱 실행 파일 안에서만)
window.addEventListener("keydown", e => {
	if (e.key === "F11" && window.chrome && chrome.webview) { e.preventDefault(); chrome.webview.postMessage("fullscreen"); }
}, true);
