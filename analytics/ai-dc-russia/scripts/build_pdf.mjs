import { chromium } from 'playwright';
import fs from 'fs';
const body = fs.readFileSync('build/index.html','utf8');
const page_html = `<!doctype html><html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>:root{color-scheme:light}body{margin:0}img{max-width:100%}[hidden]{display:none!important}</style>
</head><body>${body}</body></html>`;
fs.writeFileSync('build/print.html', page_html);
const b = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium-1194/chrome-linux/chrome', args:['--no-sandbox'] });
const ctx = await b.newContext({ colorScheme: 'light' });
const page = await ctx.newPage();
await page.emulateMedia({ media: 'print' });
await page.goto('file://' + process.cwd() + '/build/print.html', { waitUntil: 'networkidle' });
await page.waitForTimeout(500);
await page.pdf({
  path: 'build/AI-DC-investors.pdf',
  format: 'A4',
  printBackground: true,
  margin: { top: '16mm', bottom: '16mm', left: '14mm', right: '14mm' },
  displayHeaderFooter: true,
  headerTemplate: '<div></div>',
  footerTemplate: `<div style="font-size:8px;width:100%;text-align:center;color:#999;font-family:Arial;">
    <span class="pageNumber"></span> / <span class="totalPages"></span>
  </div>`,
});
await b.close();
console.log('PDF готов');
