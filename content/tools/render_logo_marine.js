// 정현상회 로고 시안: 대방어를 든 해병대(팔각모 · 빨간 명찰) 캐릭터, 굵은 라인 스타일
// 공식 해병대 마크는 쓰지 않는다. 사용법: node content/tools/render_logo_marine.js → content/brand/marine/
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const FONTS = path.join(__dirname, 'fonts');
const OUT = path.join(__dirname, '..', 'brand', 'marine');
fs.mkdirSync(OUT, { recursive: true });
const fontCss = `@font-face{font-family:'Head';src:url(data:font/ttf;base64,${fs.readFileSync(path.join(FONTS, 'BlackHanSans-Regular.ttf')).toString('base64')})}`;
const NAVY = '#1E3A6E', RED = '#C8372D';

// 2도 인쇄용: 남색 · 빨강 잉크만, 흰색은 종이(바탕). 경례하며 대방어를 든 2등신 해병대.
const W = '#FFFFFF';
const FISH = 'M8 40 C 22 22, 62 18, 86 34 L 112 20 L 105 40 L 112 60 L 86 46 C 62 62, 22 58, 8 40 Z';
const marine = () => `<svg viewBox="0 0 200 224" fill="none" stroke="${NAVY}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round">
  <defs><clipPath id="bodyClip"><path d="M62 140 C 56 160, 56 190, 60 206 L 140 206 C 144 190, 144 160, 138 140 Z"/></clipPath></defs>
  <!-- 군화 -->
  <rect x="72" y="202" width="24" height="14" rx="6" fill="${NAVY}"/>
  <rect x="104" y="202" width="24" height="14" rx="6" fill="${NAVY}"/>
  <!-- 몸통(얼룩무늬) -->
  <path fill="${W}" d="M62 140 C 56 160, 56 190, 60 206 L 140 206 C 144 190, 144 160, 138 140 Z"/>
  <g clip-path="url(#bodyClip)" fill="${NAVY}" stroke="none">
    <path d="M54 146 L 70 142 L 80 150 L 74 160 L 62 158 L 56 166 Z"/>
    <path d="M112 142 L 130 140 L 142 148 L 134 156 L 122 152 L 114 158 Z"/>
    <path d="M80 166 L 96 162 L 106 170 L 98 180 L 86 176 Z"/>
    <path d="M54 182 L 68 178 L 76 188 L 70 200 L 58 196 Z"/>
    <path d="M100 190 L 116 186 L 124 196 L 112 204 Z"/>
    <path d="M128 166 L 144 164 L 146 180 L 134 178 Z"/></g>
  <path d="M62 140 C 56 160, 56 190, 60 206 L 140 206 C 144 190, 144 160, 138 140 Z"/>
  <path fill="${W}" d="M86 138 L 100 152 L 114 138"/>
  <!-- 빨간 명찰 -->
  <rect x="106" y="156" width="26" height="9" rx="1.5" fill="${RED}" stroke="none"/>
  <path stroke="${W}" stroke-width="2.2" d="M110 160.5 L 128 160.5"/>
  <!-- 얼굴 -->
  <ellipse cx="100" cy="102" rx="50" ry="42" fill="${W}"/>
  <path stroke-width="4.5" d="M74 106 q 8 -9 16 0 M110 106 q 8 -9 16 0"/>
  <ellipse cx="72" cy="119" rx="8" ry="4.5" fill="${RED}" stroke="none"/>
  <ellipse cx="128" cy="119" rx="8" ry="4.5" fill="${RED}" stroke="none"/>
  <path stroke-width="4" d="M94 120 q 6 6 12 0"/>
  <!-- 빨간 팔각모 + 남색 챙, 앞에는 생선 마크 -->
  <path fill="${RED}" d="M52 80 L 44 54 L 56 42 L 144 42 L 156 54 L 148 80 Z"/>
  <path stroke-width="3" d="M56 43 L 62 78 M144 43 L 138 78"/>
  <path fill="${NAVY}" d="M46 80 L 154 80 C 150 93, 50 93, 46 80 Z"/>
  <g transform="translate(83 52) scale(0.29)"><path fill="${W}" stroke="none" d="${FISH}"/>
    <circle cx="22" cy="37" r="5" fill="${RED}" stroke="none"/></g>
  <!-- 경례하는 팔 -->
  <path stroke-width="18" d="M68 150 C 46 140, 38 112, 52 90"/>
  <path stroke="${W}" stroke-width="8" d="M68 150 C 46 140, 38 112, 52 90"/>
  <circle cx="54" cy="86" r="10" fill="${W}"/>
  <!-- 옆구리에 낀 대방어 -->
  <g transform="translate(70 158) scale(1.05 0.95)">
    <path fill="${W}" stroke-width="4.8" d="${FISH}"/>
    <path stroke-width="4" d="M34 28 C 40 35, 40 45, 34 52"/>
    <circle cx="21" cy="37" r="3.8" fill="${NAVY}" stroke="none"/>
    <path stroke="${RED}" stroke-width="5" d="M48 40 L 76 40"/></g>
  <path stroke-width="16" d="M134 146 C 146 158, 146 180, 132 194"/>
  <path stroke="${W}" stroke-width="7" d="M134 146 C 146 158, 146 180, 132 194"/>
  <circle cx="130" cy="196" r="9.5" fill="${W}"/>
</svg>`;

const word = (c, size) => `<div style="font:${size}px/1 Head;color:${c};letter-spacing:-${size * 0.02}px;transform:scaleY(1.12)">정현상회</div>`;
const small = (c, size) => `<div style="font:${size}px/1 Head;color:${c};letter-spacing:${size * 0.25}px;margin-right:-${size * 0.25}px">연안부두 어시장 50년</div>`;

const designs = {
  marine_emblem: `<div class="logo" style="width:560px;height:560px;border-radius:50%;background:${NAVY};display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px">
     <div style="width:250px;margin-top:6px;margin-bottom:16px">${marine()}</div>
     ${word('#fff', 104)}
     <div style="margin-top:14px">${small('#fff', 21)}</div></div>`,
  marine_horizontal: `<div class="logo" style="padding:30px;display:flex;align-items:center;gap:36px">
     <div style="width:300px">${marine()}</div>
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
