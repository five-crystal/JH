// 정현상회 로고 B안(모던 심볼 + 고딕 워드마크) PNG와 브랜드 시트 생성기
// 사용법: node content/tools/render_logo_b.js  → content/brand/b/ 에 PNG 생성
// 심볼: 회를 뜬 생선(몸통을 비스듬히 자른 조각) + 회 한 점(코랄) + 연안부두 물결
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const FONTS = path.join(__dirname, 'fonts');
const OUT = path.join(__dirname, '..', 'brand', 'b');
fs.mkdirSync(OUT, { recursive: true });
const face = (name, file) => `@font-face{font-family:'${name}';src:url(data:font/otf;base64,${fs.readFileSync(path.join(FONTS, file)).toString('base64')})}`;

const NAVY = '#12405E', AQUA = '#3FA7C2', CORAL = '#EF7A5F', MIST = '#F3F7F8';

// body: 몸통 색, slice: 회 한 점 색, wave: 물결 색. 잘린 틈과 눈은 투명하게 뚫려 배경이 보인다.
const BODY = 'M6 38 C 22 10, 62 4, 88 24 L 113 7 L 105 38 L 113 69 L 88 52 C 62 72, 22 66, 6 38 Z';
const symbol = ({ body = NAVY, slice = CORAL, wave = AQUA } = {}, id = 's') => `
<svg viewBox="0 0 120 86" fill="none">
  <defs>
    <clipPath id="${id}b"><path d="${BODY}"/></clipPath>
    <mask id="${id}m" maskUnits="userSpaceOnUse" x="0" y="0" width="120" height="86">
      <rect width="120" height="86" fill="#fff"/>
      <g stroke="#000" stroke-width="4.2" stroke-linecap="round">
        <path d="M42 4 L 35 74"/><path d="M57 2 L 49 76"/><path d="M71 6 L 64 72"/></g>
      <circle cx="21" cy="34" r="3.6" fill="#000"/></mask></defs>
  <g mask="url(#${id}m)">
    <path fill="${body}" d="${BODY}"/>
    <g clip-path="url(#${id}b)"><path fill="${slice}" d="M57.65 -4 L 72.06 -4 L 62.7 84 L 48.1 84 Z"/></g></g>
  <path stroke="${wave}" stroke-width="4.2" stroke-linecap="round" d="M8 80 q 9 -7 18 0 t 18 0 t 18 0 t 18 0 t 18 0"/>
</svg>`;

const word = (c, sub, size = 120) => `
  <div style="display:flex;flex-direction:column;gap:${size * 0.1}px">
    <div style="font:900 ${size}px/1 Pret;color:${c};letter-spacing:-${size * 0.03}px">정현상회</div>
    <div style="font:700 ${size * 0.205}px/1 Pret;color:${sub};letter-spacing:${size * 0.06}px;padding-left:4px">JEONGHYEON SANGHOE</div>
  </div>`;

const designs = {
  horizontal: (c, sub, sym) => `<div id="logo" style="width:fit-content;flex-shrink:0;white-space:nowrap;padding:24px 32px;display:flex;align-items:center;gap:30px">
     <div style="width:230px">${symbol(sym, 'h')}</div>${word(c, sub)}</div>`,
  stacked: (c, sub, sym) => `<div id="logo" style="width:fit-content;padding:30px;display:flex;flex-direction:column;align-items:center;gap:26px">
     <div style="width:300px">${symbol(sym, 'v')}</div>
     <div style="display:flex;flex-direction:column;align-items:center;gap:12px">
       <div style="font:900 128px/1 Pret;color:${c};letter-spacing:-4px">정현상회</div>
       <div style="font:700 26px/1 Pret;color:${sub};letter-spacing:8px;margin-right:-8px">JEONGHYEON SANGHOE</div>
       <div style="font:500 24px/1 Pret;color:${sub};letter-spacing:6px;margin-right:-6px;opacity:.85">연안부두 어시장 50년</div></div></div>`,
  symbol: (sym) => `<div id="logo" style="width:fit-content;padding:20px"><div style="width:560px">${symbol(sym, 'y')}</div></div>`,
  icon: () => `<div id="logo" style="width:600px;height:600px;border-radius:50%;background:${NAVY};display:flex;align-items:center;justify-content:center">
     <div style="width:400px;margin-top:20px">${symbol({ body: '#fff', slice: CORAL, wave: AQUA }, 'i')}</div></div>`,
};

const swatch = (hex, name, desc, dark) => `<div style="flex:1;display:flex;flex-direction:column;gap:12px">
   <div style="height:150px;border-radius:18px;background:${hex};${dark ? '' : 'box-shadow:inset 0 0 0 2px #dfe6ea'}"></div>
   <div style="font:800 30px/1 Pret;color:${NAVY}">${hex}</div>
   <div style="font:600 24px/1.3 Pret;color:#5a6b78">${name}<br><span style="font-weight:500;color:#8a98a3">${desc}</span></div></div>`;

const sheet = () => `<div id="logo" style="width:1600px;padding:70px;background:#fff;font-family:Pret;display:flex;flex-direction:column;gap:46px">
  <div style="display:flex;justify-content:space-between;align-items:baseline">
    <div style="font:800 40px/1 Pret;color:${NAVY}">정현상회 브랜드 가이드</div>
    <div style="font:600 24px/1 Pret;color:#8a98a3">LOGO B · 2026</div></div>
  <div style="background:${MIST};border-radius:28px;height:420px;display:flex;align-items:center;justify-content:center">
    <div style="transform:scale(1.25)">${designs.horizontal(NAVY, AQUA, {}).replace('id="logo"', '')}</div></div>
  <div style="display:flex;gap:30px">
    <div style="flex:1;min-width:0;display:flex;flex-direction:column;gap:14px">
      <div style="background:${NAVY};border-radius:24px;height:300px;overflow:hidden;display:flex;align-items:center;justify-content:center">
        <div style="transform:scale(.72);flex-shrink:0">${designs.horizontal('#fff', AQUA, { body: '#fff' }).replace('id="logo"', '')}</div></div>
      <div style="font:600 24px/1 Pret;color:#8a98a3">반전 (어두운 배경·사진 위)</div></div>
    <div style="flex:1;min-width:0;display:flex;flex-direction:column;gap:14px">
      <div style="background:#fff;border:2px solid #dfe6ea;border-radius:24px;height:300px;overflow:hidden;display:flex;align-items:center;justify-content:center">
        <div style="transform:scale(.72);flex-shrink:0">${designs.horizontal('#1d1d1d', '#1d1d1d', { body: '#1d1d1d', slice: '#1d1d1d', wave: '#1d1d1d' }).replace('id="logo"', '')}</div></div>
      <div style="font:600 24px/1 Pret;color:#8a98a3">흑백 (영수증·도장·스티커)</div></div>
    <div style="width:300px;display:flex;flex-direction:column;gap:14px">
      <div style="height:300px;display:flex;align-items:center;justify-content:center">
        <div style="transform:scale(.48)">${designs.icon().replace('id="logo"', '')}</div></div>
      <div style="font:600 24px/1 Pret;color:#8a98a3;text-align:center">프로필 아이콘</div></div></div>
  <div style="display:flex;gap:26px">
    ${swatch(NAVY, '딥 네이비', '깊은 바다 · 메인 글씨', true)}
    ${swatch(AQUA, '연안 아쿠아', '연안부두 물빛 · 보조', true)}
    ${swatch(CORAL, '회 코랄', '갓 뜬 회 한 점 · 포인트', true)}
    ${swatch(MIST, '미스트', '바탕색', false)}</div>
  <div style="display:grid;grid-template-columns:180px 1fr;row-gap:16px;font:500 26px/1.4 Pret;color:#3d4f5c;border-top:2px solid #e6ecef;padding-top:34px">
    <b style="color:${NAVY}">심볼 모티브</b><span>비스듬히 회를 뜬 생선 + 코랄색 회 한 점 + 연안부두 물결</span>
    <b style="color:${NAVY}">로고 타입</b><span>심볼 + 워드마크(정현상회 / JEONGHYEON SANGHOE)</span>
    <b style="color:${NAVY}">전용 서체</b><span>Pretendard (Black · Bold · Medium)</span></div></div>`;

(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ deviceScaleFactor: 2 });
  const white = { body: '#fff' };
  const jobs = [
    ['logo_b_horizontal', designs.horizontal(NAVY, AQUA, {})],
    ['logo_b_horizontal_white', designs.horizontal('#fff', '#BFE3EE', white)],
    ['logo_b_stacked', designs.stacked(NAVY, AQUA, {})],
    ['logo_b_stacked_white', designs.stacked('#fff', '#BFE3EE', white)],
    ['logo_b_symbol', designs.symbol({})],
    ['logo_b_icon', designs.icon()],
    ['logo_b_sheet', sheet()],
  ];
  for (const [name, html] of jobs) {
    await p.setContent(`<html><head><style>${face('Pret', 'Pretendard-Black.otf').replace("'Pret';", "'Pret';font-weight:900;")}
      ${face('Pret', 'Pretendard-ExtraBold.otf').replace("'Pret';", "'Pret';font-weight:800;")}
      ${face('Pret', 'Pretendard-Bold.otf').replace("'Pret';", "'Pret';font-weight:700;")}
      ${face('Pret', 'Pretendard-SemiBold.otf').replace("'Pret';", "'Pret';font-weight:600;")}
      ${face('Pret', 'Pretendard-Medium.otf').replace("'Pret';", "'Pret';font-weight:500;")}
      html,body{margin:0;background:transparent} svg{display:block;width:100%;height:auto}</style></head><body>${html}</body></html>`);
    await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(200);
    const out = path.join(OUT, name + '.png');
    await p.locator('#logo').first().screenshot({ path: out, omitBackground: true });
    console.log(out);
  }
  await b.close();
})();
