// 정현상회 로고 시안: 대방어를 든 해병대(팔각모 · 빨간 명찰) 캐릭터, 굵은 라인 스타일
// 공식 해병대 마크는 쓰지 않는다. 사용법: node content/tools/render_logo_marine.js → content/brand/marine/
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const FONTS = path.join(__dirname, 'fonts');
const OUT = path.join(__dirname, '..', 'brand', 'marine');
fs.mkdirSync(OUT, { recursive: true });
const fontCss = `@font-face{font-family:'Head';src:url(data:font/ttf;base64,${fs.readFileSync(path.join(FONTS, 'BlackHanSans-Regular.ttf')).toString('base64')})}`;
const NAVY = '#1E3A6E', RED = '#C8372D', YELLOW = '#F2C230';

// line: 선 색, bg: 바탕색(손·얼굴 안쪽을 채워 뒤 선을 가린다)
const marine = (line, bg) => `<svg viewBox="0 0 160 160" fill="none" stroke="${line}" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round">
  <!-- 몸통 · 옷깃 -->
  <path fill="${bg}" d="M28 158 C 30 118, 52 102, 80 102 C 108 102, 130 118, 132 158"/>
  <path d="M68 102 L 80 115 L 92 102"/>
  <!-- 빨간 명찰 -->
  <rect x="92" y="112" width="24" height="9" rx="1.5" fill="${RED}" stroke="none"/>
  <path stroke="${YELLOW}" stroke-width="2.4" d="M96 116.5 L 112 116.5"/>
  <!-- 얼굴 -->
  <path fill="${bg}" d="M53 54 C 51 80, 63 94, 80 94 C 97 94, 109 80, 107 54"/>
  <circle cx="69" cy="69" r="4.2" fill="${line}" stroke="none"/>
  <circle cx="91" cy="69" r="4.2" fill="${line}" stroke="none"/>
  <path stroke-width="4.2" d="M62 60 L 74 61.5 M98 60 L 86 61.5"/>
  <path d="M70 80 Q 80 88 90 80"/>
  <!-- 팔각모: 위로 갈수록 넓고 위 모서리가 각진 모자 + 챙 -->
  <path fill="${line}" d="M51 50 L 45 24 L 55 13 L 105 13 L 115 24 L 109 50 Z"/>
  <path stroke="${bg}" stroke-width="2.4" d="M50 42 L 110 42"/>
  <path fill="${line}" d="M47 50 L 113 50 C 110 60, 50 60, 47 50 Z"/>
  <!-- 두 손으로 든 대방어 -->
  <g transform="translate(2 114) scale(1.3 0.84)">
    <path fill="${bg}" stroke-width="5" d="M8 40 C 22 22, 62 18, 86 34 L 112 20 L 105 40 L 112 60 L 86 46 C 62 62, 22 58, 8 40 Z"/>
    <path stroke-width="4" d="M34 28 C 40 35, 40 45, 34 52"/>
    <circle cx="21" cy="37" r="3.6" fill="${line}" stroke="none"/>
    <path stroke="${RED}" stroke-width="5" d="M48 40 L 76 40"/>
  </g>
  <circle cx="46" cy="148" r="9" fill="${bg}"/>
  <circle cx="118" cy="148" r="9" fill="${bg}"/>
</svg>`;

const word = (c, size) => `<div style="font:${size}px/1 Head;color:${c};letter-spacing:-${size * 0.02}px;transform:scaleY(1.12)">정현상회</div>`;
const small = (c, size) => `<div style="font:${size}px/1 Head;color:${c};letter-spacing:${size * 0.25}px;margin-right:-${size * 0.25}px">연안부두 어시장 50년</div>`;

const designs = {
  marine_emblem: `<div class="logo" style="width:560px;height:560px;border-radius:50%;background:${NAVY};display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px">
     <div style="width:250px;margin-top:10px;margin-bottom:22px">${marine('#fff', NAVY)}</div>
     ${word('#fff', 108)}
     <div style="margin-top:14px">${small('#C9D6EE', 21)}</div></div>`,
  marine_horizontal: `<div class="logo" style="padding:30px;display:flex;align-items:center;gap:36px">
     <div style="width:300px">${marine(NAVY, '#fff')}</div>
     <div style="display:flex;flex-direction:column;gap:22px">${word(NAVY, 150)}${small(NAVY, 26)}</div></div>`,
};

(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ deviceScaleFactor: 2 });
  for (const [name, html] of Object.entries(designs)) {
    await p.setContent(`<html><head><style>${fontCss}html,body{margin:0;background:transparent}
      .logo{width:fit-content}svg{display:block;width:100%;height:auto;overflow:visible}</style></head><body>${html}</body></html>`);
    await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(200);
    const out = path.join(OUT, `${name}.png`);
    await p.locator('.logo').first().screenshot({ path: out, omitBackground: true });
    console.log(out);
  }
  await b.close();
})();
