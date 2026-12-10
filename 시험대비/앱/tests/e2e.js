// 화면 흐름 회귀 테스트. 과목 데이터(web/data.js)에서 정답을 읽어 쓰므로 어느 과목에서도 그대로 돈다.
// 사용: node 시험대비/앱/tests/e2e.js [스크린숏 폴더]
// 필요: playwright (npm i playwright, npx playwright install chromium)
const path = require("path");
const { chromium } = require("playwright");

const URL = "file://" + path.resolve(__dirname, "../web/index.html");
const SHOTS = process.argv[2];
let fails = 0;
const ok = (cond, name, extra = "") => { console.log(`${cond ? "ok  " : "FAIL"} ${name}${extra ? "  " + extra : ""}`); if (!cond) fails++; };

// 실행 파일 대신: 저장 메시지를 모으고, 컴파일러 채점은 항상 다른 출력을 돌려준다
const fakeHost = () => {
	const ls = [];
	window.__sent = [];
	window.chrome = { webview: {
		addEventListener: (t, f) => ls.push(f),
		postMessage: m => {
			window.__sent.push(m.split("\n")[0].slice(0, 12));
			const reply = d => setTimeout(() => ls.forEach(f => f({ data: d })), 30);
			if (m === "judge-hello") reply({ type: "judge-ready", ok: true, name: "clang" });
			else if (m.startsWith("judge:")) reply({ type: "judge", id: +m.slice(6, m.indexOf("\n")), stage: "ok", out: "다른 출력" });
		}
	} };
};

(async () => {
	const b = await chromium.launch();
	const ctx = await b.newContext({ viewport: { width: 1400, height: 950 }, colorScheme: "dark" });
	const p = await ctx.newPage();
	const errs = [];
	p.on("pageerror", e => errs.push(e.message));
	p.on("console", m => { if (m.type() === "error") errs.push(m.text()); });
	const shot = async n => { if (SHOTS) await p.screenshot({ path: path.join(SHOTS, n + ".png") }); };
	const wait = (ms = 80) => p.waitForTimeout(ms);
	const key = async (...ks) => { for (const k of ks) { await p.keyboard.press(k); await wait(); } };
	const verdict = () => p.$eval(".verdict", e => e.textContent).catch(() => "");
	const cur = () => p.evaluate(() => view && view.item ? view.item.id : null);

	// 정답을 키보드로 입력한다
	async function solve(id) {
		const it = await p.evaluate(id => IMAP[id], id);
		if (it.kind === "mc") { await key(String(it.answer)); return; }
		if (it.kind === "ms") { for (const n of it.answer) await key(String(n)); await key("Enter"); return; }
		const ins = await p.$$("input[data-k]");
		for (const el of ins) { const k = +(await el.getAttribute("data-k")); await el.fill(it.parts[k].accept[0]); }
		await key("Enter");
		while (await p.$("[data-self]")) await key("1");
	}

	await p.goto(URL); await wait(200);
	const meta = await p.evaluate(() => META);
	ok(await p.title() === meta.window, "창 제목", meta.window);
	const total = await p.evaluate(() => D.drill.length);
	ok((await p.textContent(".start")).includes(`새 문항 ${total}`), "처음에는 모두 새 문항");
	await shot("home");

	// 전체 문항을 정답으로 푼다: Enter로 시작, 10문항씩 계속
	await key("Enter");
	let solved = 0, bad = [];
	for (let guard = 0; guard < total + 10; guard++) {
		const id = await cur();
		if (!id) break;
		if (solved === 0) await shot("item");
		await solve(id);
		const v = await verdict();
		if (v !== "정답") bad.push(id + ":" + v);
		if (id === "b1") await shot("result");
		solved++;
		await key("Enter");
		if (await p.$("#more")) await key("Enter");
	}
	ok(solved === total && !bad.length, "전체 문항 정답 채점", `${solved}/${total} ${bad.join(" ")}`);
	ok(await p.$(".done"), "마침 화면");
	// 마친 뒤 Alt+←로 지난 문항의 해설을 다시 본다
	await key("Alt+ArrowLeft");
	ok(await p.evaluate(() => view.review && view.phase === "result") && await p.$(".result"), "마친 뒤 지난 문항 다시 보기");
	await key("Alt+ArrowRight");
	ok(await p.$(".done"), "다시 보기에서 마침 화면으로");
	const st = await p.evaluate(() => Object.values(S.items));
	ok(st.length === total && st.every(r => r.box === 1 && r.due > Date.now()), "맞히면 box 1, 다음 복습은 이후");
	await key("Escape");
	ok((await p.textContent(".start")).includes("오늘 할 문항 없음"), "다 풀면 오늘 할 문항 없음");

	// 다음 날: 복습으로 다시 나온다
	await p.evaluate(() => { for (const r of Object.values(S.items)) r.due -= 864e5 * 2; save(); });
	await p.reload(); await wait(200);
	ok((await p.textContent(".start")).includes(`복습 ${total}`), "기한이 지나면 복습", await p.textContent(".start"));

	// 틀린 문항은 세 문항 뒤에 다시 나오고, 기록은 처음 결과만
	await p.click('[data-ch="03"]'); await wait();
	const first = await cur();
	const fi = await p.evaluate(id => IMAP[id], first);
	if (fi.kind === "mc") await key(String(fi.answer % fi.options.length + 1));
	else { const el = await p.$("input[data-k]"); await el.fill("zzz"); await p.click("#check"); await wait(); while (await p.$("[data-self]")) await key("2"); }
	ok(await verdict() === "오답", "오답 표시", first);
	ok(await p.$(".point"), "포인트 표시");
	ok(await p.$eval(".bottom .page, .top .page", e => e.textContent.includes("p.")), "프린트 쪽 표시");
	await key("Enter");
	const order = await p.evaluate(() => Ses.ids.slice());
	ok(order.indexOf(first, 1) === Math.min(4, order.length - 1), "오답 재출제 위치", order.join(","));
	const rec = await p.evaluate(id => S.items[id], first);
	ok(rec.box === 0 && rec.miss === 1, "오답은 box 0");
	for (let i = 1; i < order.length; i++) { const id = await cur(); await solve(id); await key("Enter"); }
	const rec2 = await p.evaluate(id => S.items[id], first);
	ok(rec2.box === 0 && rec2.n === rec.n, "다시 푼 결과는 기록하지 않음");
	ok((await p.textContent(".done")).includes("틀린 문항"), "마침 화면 틀린 문항");
	await key("Escape");

	// 입력 칸에서 Enter는 다음 빈칸으로, 다 채우면 확인
	await p.evaluate(() => startSession(["b1"])); await wait();
	const n1 = await p.$$eval("input[data-k]", a => a.length);
	await p.keyboard.type("x"); await key("Enter");
	ok(await p.evaluate(() => document.activeElement.dataset.k) === "1", "Enter: 다음 빈칸");
	ok(!(await p.$(".result")), "빈칸 남으면 확인하지 않음");
	for (let i = 1; i < n1; i++) { await p.keyboard.type("x"); await key("Enter"); }
	ok(await p.$(".result"), "마지막 칸에서 Enter: 확인");
	await key("Escape");

	// 같은 뜻의 다른 표기: 식 정리로 맞게 본다
	await p.evaluate(() => startSession(["b1"])); await wait();
	const acc = await p.evaluate(() => IMAP.b1.parts.map(x => x.accept[0]));
	const ins = await p.$$("input[data-k]");
	for (let i = 0; i < ins.length; i++) await ins[i].fill(acc[i]);
	const alt = "i + 1 < *count";
	await ins[2].fill(alt);
	await key("Enter");
	ok(await verdict() === "정답", "다른 표기 인정", alt);
	await key("Escape");

	// '내 답도 맞음'
	await p.evaluate(() => startSession(["b1"])); await wait();
	for (const [i, el] of (await p.$$("input[data-k]")).entries()) await el.fill(i === 0 ? "index >= *count || 0" : acc[i]);
	await key("Enter");
	ok(await verdict() === "오답", "다른 답은 오답");
	await p.click("[data-accept]"); await wait();
	ok(await verdict() === "정답", "'내 답도 맞음' 뒤 정답");
	await key("Escape");

	// 시험일: 복습 간격이 시험 전날을 넘지 않는다
	const mcId = await p.evaluate(() => D.drill.find(id => IMAP[id].kind === "mc"));
	await p.evaluate(id => { S.examDate = addDays(dayKey(), 3); S.items = {}; startSession([id]); }, mcId); await wait();
	await solve(mcId);
	await p.evaluate(id => { S.items[id] = { box: 2, n: 1, miss: 0 }; }, mcId); await key("Enter");
	const due = await p.evaluate(id => Math.round((S.items[id].due - dayStart(dayKey())) / 864e5), mcId);
	ok(due === 2, "시험 전날까지만", `${due}일 뒤`);

	// 중간에 나가도 세션을 이어서 푼다
	await p.evaluate(() => { S.items = {}; startSession(["M9", "b1", "P22"]); }); await wait();
	await solve("M9"); await key("Enter");
	await p.fill("input[data-k='0']", "*count == 0"); await key("Escape");
	await p.reload(); await wait(200);
	ok((await p.textContent(".start")).includes("이어서") && (await p.textContent(".start")).includes("2 / 3"), "홈: 이어서 2 / 3");
	ok(await p.evaluate(() => S.items.M9 && S.items.M9.box === 1), "나가기 전 결과 기록");
	await key("Enter");
	ok(await cur() === "b1" && await p.inputValue("input[data-k='0']") === "*count == 0", "같은 문항, 입력 값 유지");
	await p.fill("input[data-k='1']", "index >= *count");
	await key("Alt+ArrowLeft");
	ok(await p.evaluate(() => view.review && view.item.id === "M9") && await p.$(".result") && !(await p.$("#check")), "Alt+←: 지난 문항 결과, 해설");
	await key("Alt+ArrowRight");
	ok(await cur() === "b1" && await p.inputValue("input[data-k='1']") === "index >= *count" && await p.evaluate(() => !view.review), "Alt+→: 풀던 문항, 입력 값 유지");
	await p.evaluate(() => startSession(["M9"])); await wait();
	ok((await p.$$eval(".refs span", e => e.map(x => x.textContent))).join() === "push,pop,peek", "참고 코드 표시");
	await shot("refs");
	await solve("M9"); await key("Escape");
	ok(!(await p.textContent(".start")).includes("이어서"), "채점한 문항에서 나가면 다음으로 넘김, 끝이면 세션 없음");

	// 모의고사: 나가면 경고, 기록 없음
	await p.evaluate(() => { S.items = {}; S.mock = {}; S.ses = null; home(); }); await wait();
	const sets = await p.evaluate(() => D.mock.sets.map(s => s.ids.length));
	ok(sets.length === 3 && sets.every(n => n === 20), "모의고사 회차마다 20문항", sets.join(","));
	ok(await p.evaluate(() => D.mock.sets.every(s => Math.round(10 * s.ids.reduce((a, id) => a + s.pts[id], 0)) === 1000)), "회차마다 배점 합 100");
	let dialogs = [];
	p.on("dialog", d => { dialogs.push(d.message()); d.accept(); });
	await p.click("[data-mock='0']"); await wait();
	ok(await p.evaluate(() => view.name === "exam") && /^\d+:\d\d$/.test(await p.textContent("#clock")), "응시 화면, 시간");
	await key("Escape");
	ok(dialogs.length === 1 && await p.evaluate(() => view.name === "home" && !Object.keys(S.mock).length), "나가기 경고, 기록 없음", dialogs.join());

	// 모두 정답으로 풀고 제출: 자가 채점 문항을 채점하면 100점, 틀린 문항 없음
	await p.click("[data-mock='0']"); await wait();
	const mids = await p.evaluate(() => Mock.X.ids);
	for (let i = 0; i < mids.length; i++) {
		const it = await p.evaluate(id => IMAP[id], mids[i]);
		if (it.kind === "mc") await key(String(it.answer));
		else if (it.kind === "ms") { for (const n of it.answer) await key(String(n)); }
		else for (const el of await p.$$("[data-k]")) { const k = +(await el.getAttribute("data-k")); await el.fill(it.parts[k].accept[0] || "답"); }
		if (i < mids.length - 1) await key("PageDown");
	}
	await key("Control+Enter");
	ok(await p.evaluate(() => view.name === "mres"), "제출 뒤 결과 화면");
	const selfN = await p.evaluate(() => Mock.pending());
	for (let n = 0; n < selfN; n++) { await key("Enter"); await key("1"); await key("Escape"); }
	ok((await p.textContent(".done h2")).trim() === "100 / 100", "모두 맞히면 100점", await p.textContent(".done h2"));
	ok(await p.evaluate(() => S.mock[0].best === 100 && !Object.keys(S.items).length), "회차 기록, 틀린 문항 없음");
	await shot("mock-result");
	await key("Escape");

	// 틀린 문항은 복습 일정에 들어간다
	await p.click("[data-mock='1']"); await wait();
	await shot("mock-exam");
	const firstMc = await p.evaluate(() => IMAP[Mock.X.ids[0]]);
	await key(String(Array.isArray(firstMc.answer) ? [1, 2, 3, 4, 5].find(n => !firstMc.answer.includes(n)) : firstMc.answer % 5 + 1));
	await p.evaluate(() => Mock.submit()); await wait();
	ok((await p.textContent(".done h2")).trim().startsWith("0 /"), "빈 답안은 0점");
	ok(await p.evaluate(id => S.items[id] && S.items[id].box === 0, firstMc.id), "틀린 모의고사 문항 기록");
	await p.click("[data-rev='0']"); await wait();
	ok(await p.$(".opt.wrong") && await p.$(".opt.right") && await p.$("details.explain[open]"), "문항 다시 보기: 정답, 해설");
	await key("Escape"); await key("Escape");
	await p.evaluate(id => { S.items[id].due = Date.now() - 1; home(); }, firstMc.id); await wait();
	ok(await p.evaluate(id => queue().includes(id), firstMc.id), "틀린 모의고사 문항이 연습에 나옴");
	p.removeAllListeners("dialog");

	// 예전 기록 형식: 시험일만 가져온다
	await p.evaluate(m => localStorage.setItem(m.storageKey, JSON.stringify({ settings: { examDate: "2030-01-02" }, chapters: {} })), meta);
	await p.reload(); await wait(200);
	ok(await p.evaluate(() => S.v === 2 && S.examDate === "2030-01-02" && !Object.keys(S.items).length), "예전 기록 변환");

	// 실행 파일 안: 저장 메시지, 컴파일러 채점
	const p2 = await ctx.newPage();
	p2.on("pageerror", e => errs.push(e.message));
	await p2.addInitScript(fakeHost);
	await p2.goto(URL); await p2.waitForTimeout(200);
	await p2.keyboard.press("f"); await p2.keyboard.press("F11"); await p2.waitForTimeout(100);
	ok(await p2.evaluate(() => __sent.filter(m => m === "fullscreen").length === 2), "전체 화면: F, F11");
	await p2.evaluate(() => startSession(["b1"])); await p2.waitForTimeout(80);
	const acc2 = await p2.evaluate(() => IMAP.b1.parts.map(x => x.accept[0]));
	for (const [i, el] of (await p2.$$("input[data-k]")).entries()) await el.fill(i === 0 ? "index >= *count || 0" : acc2[i]);
	await p2.keyboard.press("Enter"); await p2.waitForTimeout(300);
	ok((await p2.textContent(".fix")).includes("실행 결과 다름"), "컴파일러 채점 결과 표시");
	ok(!(await p2.$("[data-accept]")), "실행 결과가 다르면 '내 답도 맞음' 없음");
	await p2.keyboard.press("Enter"); await p2.waitForTimeout(1000);
	ok(await p2.evaluate(() => __sent.includes("save:{\"v\":2,")), "백업 저장 메시지", await p2.evaluate(() => __sent.join(" ")));

	ok(!errs.length, "스크립트 오류 없음", errs.join(" | "));
	await b.close();
	console.log(fails ? `${fails}개 실패` : "모두 통과");
	process.exit(fails ? 1 : 0);
})();
