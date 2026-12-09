// print_mock.py가 만든 html을 PDF로 바꾼다. 면마다 위에 제목과 쪽 번호를 넣는다.
// 시험지는 '< 다음 면 계속 >'이 있는 것(.a.pdf)과 없는 것(.b.pdf)을 만들고, 마지막 면만 .b에서 가져온다(print_mock.py).
const { chromium } = require("playwright");
(async () => {
	const jobs = JSON.parse(process.argv[2]);
	const browser = await chromium.launch();
	const page = await browser.newPage();
	const font = "font-family:'NanumGothic',sans-serif;font-size:8.5pt;width:100%;margin:0 13mm;";
	const head = t => `<div style="${font}display:flex;justify-content:space-between;border-bottom:0.6pt solid #000;padding-bottom:2px;"><span>${t}</span><span><span class="pageNumber"></span>/<span class="totalPages"></span></span></div>`;
	const foot = c => `<div style="${font}text-align:right;">${c ? "&lt; 다음 면 계속 &gt;" : ""}</div>`;
	for (const j of jobs) {
		await page.goto("file://" + j.html);
		await page.evaluate(() => document.fonts.ready);
		const opt = { format: "A4", printBackground: true, displayHeaderFooter: true, headerTemplate: head(j.head), preferCSSPageSize: true };
		await page.pdf({ ...opt, path: j.pdf + ".a.pdf", footerTemplate: foot(j.cont) });
		await page.pdf({ ...opt, path: j.pdf + ".b.pdf", footerTemplate: foot(false) });
	}
	await browser.close();
})();
