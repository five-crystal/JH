// 정현상회 로고 PNG 생성기: node content/tools/render_logo.js (content/brand/fish.svg 기반)
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const brand = path.join(__dirname, '..', 'brand');
const fontData = (f) => 'data:font/otf;base64,' + fs.readFileSync(path.join(__dirname, 'fonts', f)).toString('base64');
const fish = fs.readFileSync(path.join(brand, 'fish.svg'), 'utf8');
const variants = [
  { name: 'navy', line: '#0C1B2E', accent: '#F2B705', text: '#0C1B2E', sub: '#0C1B2E' },
  { name: 'white', line: '#FFFFFF', accent: '#FFCC00', text: '#FFFFFF', sub: '#FFFFFF' },
];
const layouts = {
  horizontal: (v) => `<div id="logo" style="width:fit-content;display:flex;align-items:center;gap:28px;padding:24px">
      <div style="width:230px">${fish}</div>
      <div style="display:flex;flex-direction:column;gap:6px">
        <div style="font:900 104px/1 P;letter-spacing:4px;color:${v.text}">정현상회</div>
        <div style="display:flex;align-items:center;gap:12px;font:600 30px/1 P;letter-spacing:6px;color:${v.sub}">
          <span style="flex:1;height:3px;background:${v.accent}"></span>연안부두 어시장 50년<span style="flex:1;height:3px;background:${v.accent}"></span></div>
      </div></div>`,
  stacked: (v) => `<div id="logo" style="width:fit-content;display:flex;flex-direction:column;align-items:center;gap:14px;padding:28px">
      <div style="width:300px">${fish}</div>
      <div style="font:900 120px/1 P;letter-spacing:6px;color:${v.text}">정현상회</div>
      <div style="display:flex;align-items:center;gap:14px;width:100%;font:600 32px/1 P;letter-spacing:6px;color:${v.sub}">
        <span style="flex:1;height:3px;background:${v.accent}"></span>연안부두 어시장 50년<span style="flex:1;height:3px;background:${v.accent}"></span></div></div>`,
  icon: (v) => `<div id="logo" style="width:600px;height:600px;border-radius:50%;background:${v.name==='navy'?'#0C1B2E':'#FFFFFF'};display:flex;flex-direction:column;align-items:center;justify-content:center;gap:18px">
      <div style="width:330px">${fish.replace(/class="line"/g,'class="iline"')}</div>
      <div style="font:900 92px/1 P;letter-spacing:6px;color:${v.name==='navy'?'#FFFFFF':'#0C1B2E'}">정현상회</div></div>`,
};
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ deviceScaleFactor: 2 });
  for (const v of variants) for (const [lname, fn] of Object.entries(layouts)) {
    if (lname === 'icon' && v.name === 'white') continue;
    const iconLine = v.name === 'navy' ? '#FFFFFF' : '#0C1B2E';
    await p.setContent(`<html><head><style>
      @font-face{font-family:P;src:url(${fontData('Pretendard-Bold.otf')});font-weight:900}
      @font-face{font-family:P;src:url(${fontData('Pretendard-SemiBold.otf')});font-weight:600}
      html,body{margin:0;background:transparent}
      svg{display:block;width:100%;height:auto}
      .line{stroke:${v.line}} .accent{stroke:${v.accent}} .iline{stroke:${iconLine}}
      </style></head><body>${fn(v)}</body></html>`);
    await p.evaluate(() => document.fonts.ready);
    await p.waitForTimeout(200);
    const out = path.join(brand, `logo_${lname}${lname==='icon'?'':'_'+v.name}.png`);
    await p.locator('#logo').screenshot({ path: out, omitBackground: true });
    console.log(out);
  }
  await b.close();
})();
