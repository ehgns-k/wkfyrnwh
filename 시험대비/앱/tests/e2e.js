// 화면 흐름 회귀 테스트. 과목 데이터(web/data.js)에서 정답을 읽어 쓰므로 어느 과목에서도 그대로 돈다.
// 사용: node 시험대비/앱/tests/e2e.js [스크린숏 폴더]
// 필요: playwright (npm i playwright, npx playwright install chromium)
const path = require("path");
const { chromium } = require("playwright");

const URL = "file://" + path.resolve(__dirname, "../web/index.html");
const SHOTS = process.argv[2];
let fails = 0;
const ok = (cond, name, extra = "") => { console.log(`${cond ? "ok  " : "FAIL"} ${name}${extra ? "  " + extra : ""}`); if (!cond) fails++; };

(async () => {
	const b = await chromium.launch();
	const p = await (await b.newContext({ viewport: { width: 1600, height: 1000 }, colorScheme: "dark" })).newPage();
	const errs = [];
	p.on("pageerror", e => errs.push(e.message));
	p.on("console", m => { if (m.type() === "error") errs.push(m.text()); });
	const shot = async n => { if (SHOTS) await p.screenshot({ path: path.join(SHOTS, n + ".png") }); };
	const wait = (ms = 150) => p.waitForTimeout(ms);
	const fresh = async () => { await p.evaluate(() => localStorage.clear()); await p.goto(URL); await wait(300); await p.evaluate(() => Onboarding.finish()); await wait(); };
	const fillAll = async (sel, vals) => { const els = await p.$$(sel); for (let i = 0; i < els.length; i++) await els[i].fill(vals[i] ?? ""); };
	const keys = async (...ks) => { for (const k of ks) { await p.keyboard.press(k); await wait(120); } };
	const verdict = () => p.$eval(".verdict", e => e.textContent).catch(() => "");

	await p.goto(URL); await wait(300);
	const meta = await p.evaluate(() => META);
	ok(await p.title() === meta.window, "창 제목", meta.window);
	await p.evaluate(() => Onboarding.finish()); await wait();
	ok((await p.textContent(".brand-name")) === meta.title, "사이드바 과목 이름");
	await shot("home");

	// 학습 계획: 처음에는 첫 단원부터, 단원 학습은 앞의 며칠에 몰아서
	const plan = await p.evaluate(() => plan());
	ok(plan[0] && plan[0].kind === "chapter", "첫 할 일은 단원", plan.map(t => t.title).join(", "));

	// 단원: 진단 빈칸을 모두 맞히면 '확인 문제로'가 추천된다
	const ch = await p.evaluate(() => D.chapters.find(c => c.blanks.length).id);
	await p.evaluate(id => startChapter(id, 0), ch); await wait();
	const nSets = await p.evaluate(id => CHMAP[id].blanks.length, ch);
	for (let s = 0; s < nSets; s++) {
		const acc = await p.evaluate(([id, s]) => CHMAP[id].blanks[s].items.map(i => i.accept[0]), [ch, s]);
		await fillAll("[data-n]", acc);
		await p.click("[data-check]"); await wait(250);
		ok((await verdict()).startsWith(`${acc.length} / ${acc.length}`), `진단 빈칸 ${s + 1}`, await verdict());
		await p.click("[data-next]"); await wait();
	}
	await shot("gate");
	const rec = await p.evaluate(() => document.activeElement.dataset.gate);
	ok(rec === "skip", "진단 100% → 확인 문제로", rec);

	// 진단 일부만 맞히면 '핵심만'이 추천되고 코드 해설 단계가 빠진다
	const big = await p.evaluate(() => D.chapters.filter(c => c.lesson.some(s => s.code) && c.lesson.some(s => !s.code)).sort((a, b) => b.lesson.length - a.lesson.length)[0].id);
	await p.keyboard.press("Escape"); await wait();
	await p.evaluate(id => {
		const c = CHMAP[id], ns = c.blanks.flatMap(b => b.items.map(i => i.n));
		ns.forEach((n, k) => S.blanks[n] = { ok: k % 5 !== 0, tries: 1 });
		S.lessons[id] = { pos: segStart(id, "diag") + c.blanks.length }; save();
		App.openPlayer(new LessonPlayer(id));
	}, big); await wait();
	const before = await p.evaluate(() => App.player.flow.length);
	ok(await p.evaluate(() => document.activeElement.dataset.gate) === "fast", "진단 일부 → 핵심만");
	await p.keyboard.press("Enter"); await wait();
	const after = await p.evaluate(() => App.player.flow.length);
	const codeSteps = await p.evaluate(id => CHMAP[id].lesson.filter(s => s.code).length, big);
	ok(before - after === codeSteps, "핵심만: 코드 해설 단계 제외", `${before} → ${after}`);
	await p.keyboard.press("Escape"); await wait();

	// 서답형 코드 문항: 정답으로 채우면 정답
	await fresh();
	const wr = await p.evaluate(() => D.questions.find(q => q.set === "practice" && q.kind === "wr" && q.parts.every(x => x.type === "code")).id);
	await p.evaluate(id => startQuiz([id], "t"), wr); await wait();
	await fillAll("[data-p]", await p.evaluate(id => QMAP[id].parts.map(x => x.accept[0]), wr));
	await p.click("[data-check]"); await wait(300);
	ok(await p.evaluate(id => !!(S.q[id] && S.q[id].last), wr), "서답형 코드 문항 정답", wr);
	await shot("quiz");
	await p.keyboard.press("Escape"); await wait();

	// 코드 카드: 빈칸을 정답으로 채우면 전부 정답, 4일 뒤 복습
	await p.evaluate(() => { const c = D.chapters.find(c => c.cards.some(id => isCode(id))); S.lessons[c.id] = { done: true }; save(); });
	const item = await p.evaluate(() => codeQueue()[0]);
	ok(item && item.t === "card", "코드 쓰기 대기열", JSON.stringify(item));
	await p.evaluate(it => startCodeSession([it]), item); await wait();
	const slots = await p.evaluate(id => CMAP[id].slots, item.id);
	await fillAll("[data-n]", slots);
	await p.click("[data-check]").catch(async () => { await p.keyboard.press("Enter"); }); await wait(300);
	ok((await verdict()).startsWith(`${slots.length} / ${slots.length}`), "코드 카드 정답", await verdict());
	await shot("code-card");
	await p.keyboard.press("Escape"); await p.keyboard.press("Escape"); await wait();

	// 개념 카드에는 코드 카드가 섞이지 않는다
	await p.evaluate(() => startCards()); await wait();
	ok(!(await p.evaluate(() => App.player && App.player.queue.some(id => isCode(id)))), "개념 카드에 코드 카드 없음");
	await p.keyboard.press("Escape"); await wait();

	// 모의고사: 모두 정답이면 만점, 나가면 확인 후 답안 삭제
	await fresh();
	await p.evaluate(() => { S.mockSession = { start: Date.now(), answers: {}, cur: 0 }; startMock(); }); await wait();
	await keys("Escape");
	ok(!!(await p.$(".sheet")), "모의고사 나가기 확인 창");
	await keys("Escape");
	ok(!!(await p.$(".player")) && await p.evaluate(() => !!S.mockSession), "취소하면 계속 풀기");
	await keys("Escape", "ArrowDown", "Enter"); await wait(250);
	ok(!(await p.evaluate(() => !!S.mockSession)), "나가면 답안 삭제");
	await p.evaluate(() => {
		S.mockSession = { start: Date.now(), answers: {}, cur: 0 }; startMock();
		for (const id of D.mock.items) {
			const q = QMAP[id], a = S.mockSession.answers[id] = { vals: [], self: [] };
			if (q.kind === "mc") a.sel = q.answer; else if (q.kind === "ms") a.ms = q.answer.slice(); else q.parts.forEach((x, i) => a.vals[i] = x.accept[0] || "x");
		}
		App.player.submit(true);
	}); await wait(400);
	for (let i = 0; i < 30 && await p.$("[data-mark]"); i++) { await p.keyboard.press("Enter"); await wait(80); }
	const last = await p.evaluate(() => S.mocks[S.mocks.length - 1]);
	const max = await p.evaluate(() => mockScore({}).max);
	ok(last && last.pts === max, "모의고사 만점", last && `${last.pts} / ${max}`);
	await shot("mock-result");

	ok(errs.length === 0, "스크립트 오류 없음", errs.join(" | "));
	await b.close();
	console.log(fails ? `실패 ${fails}` : "모두 통과");
	process.exit(fails ? 1 : 0);
})();
