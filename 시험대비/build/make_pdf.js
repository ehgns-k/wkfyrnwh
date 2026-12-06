// 사용: node build/make_pdf.js  →  자료구조 2회고사 완성본.pdf
const { chromium } = require('playwright');
const { execFileSync } = require('child_process');
const fs = require('fs'), path = require('path'), url = require('url');
const D = path.resolve(__dirname, '..');
const name = '자료구조 2회고사 완성본';
const html = execFileSync('pandoc', [path.join(D, name + '.md'), '-f', 'gfm', '-t', 'html', '--no-highlight'], { encoding: 'utf8', maxBuffer: 1 << 28 });
const css = `
body{font-family:'NanumGothic',sans-serif;font-size:10.5pt;line-height:1.55;color:#000}
h1{font-size:19pt;border-bottom:2px solid #000;padding-bottom:4px}
h2{font-size:14pt;border-bottom:1px solid #888;padding-bottom:2px;margin-top:22px;page-break-after:avoid}
h3{font-size:12pt;margin-top:18px;page-break-after:avoid}
h4{font-size:10.5pt;margin:14px 0 6px;color:#333;page-break-after:avoid}
table{border-collapse:collapse;width:100%;margin:8px 0}
tr{page-break-inside:avoid}
th,td{border:1px solid #666;padding:3px 6px;vertical-align:top}
th{background:#e8e8e8}
th,td{word-break:keep-all}
h5{font-size:10pt;margin:12px 0 6px;color:#333;page-break-after:avoid}
code{font-family:'NanumGothicCoding',monospace;font-size:9.5pt;background:#f2f2f2;padding:0 2px}
pre{background:#f4f4f4;border:1px solid #bbb;padding:6px 8px;tab-size:4;white-space:pre-wrap}
pre code{background:none;padding:0}
hr{border:0;border-top:1px solid #999}
img{display:block;max-width:100%;max-height:125mm;margin:6px auto;border:1px solid #ccc;page-break-inside:avoid}
a{color:#000}
.pb{page-break-before:always}
.cover{text-align:center;padding-top:90mm}
.cover h1{border:0;font-size:28pt}
.cover p{font-size:13pt}`;
const doc = `<html><head><meta charset="utf-8"><base href="${url.pathToFileURL(D).href}/"><style>${css}</style></head><body>${html}</body></html>`;
const tmp = path.join(require('os').tmpdir(), 'book.html');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage();
  fs.writeFileSync(path.join(D, '.book.html'), doc);
  await p.goto(url.pathToFileURL(path.join(D, '.book.html')).href, { waitUntil: 'load' });
  await p.pdf({ path: path.join(D, name + '.pdf'), format: 'A4', displayHeaderFooter: true,
    headerTemplate: '<span></span>',
    footerTemplate: '<div style="width:100%;text-align:center;font-size:8pt;font-family:NanumGothic"><span class="pageNumber"></span> / <span class="totalPages"></span></div>',
    margin: { top: '15mm', bottom: '17mm', left: '14mm', right: '14mm' } });
  await b.close(); fs.unlinkSync(path.join(D, '.book.html'));
})();
