// 폴더 안의 SVG를 벡터 PDF, AI(PDF 호환, 일러스트레이터에서 열림), PNG(2배)로 바꾼다.
// 사용법: node content/tools/svg_to_pdf.js content/brand/final
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const dir = process.argv[2];

(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ deviceScaleFactor: 2 });
  for (const f of fs.readdirSync(dir).filter((f) => f.endsWith('.svg'))) {
    const svg = fs.readFileSync(path.join(dir, f), 'utf8');
    const w = parseFloat(svg.match(/width="([\d.]+)"/)[1]);
    const h = parseFloat(svg.match(/height="([\d.]+)"/)[1]);
    await p.setViewportSize({ width: Math.ceil(w), height: Math.ceil(h) });
    await p.setContent(`<html><head><style>@page{size:${w}px ${h}px;margin:0}
      html,body{margin:0;background:transparent}svg{display:block}</style></head><body>${svg}</body></html>`);
    const base = path.join(dir, f.replace(/\.svg$/, ''));
    await p.pdf({ path: base + '.pdf', width: `${w}px`, height: `${h}px`, printBackground: true, pageRanges: '1' });
    fs.copyFileSync(base + '.pdf', base + '.ai');
    await p.locator('svg').screenshot({ path: base + '.png', omitBackground: true });
    console.log(base + '.{pdf,ai,png}');
  }
  await b.close();
})();
