// 정현상회 로고 C 후보 5종: 굵은 라인 심볼 + 두껍고 각진 글씨
// 글씨는 칠칠공 발사체 느낌을 내기 위해 검은고딕(Black Han Sans, OFL)을 세로로 늘려 쓴다.
// 발사체 폰트 파일을 받으면 FONT_FILE만 바꾸면 된다.
// 사용법: node content/tools/render_logo_c.js → content/brand/c/
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const FONTS = path.join(__dirname, 'fonts');
const OUT = path.join(__dirname, '..', 'brand', 'c');
fs.mkdirSync(OUT, { recursive: true });
const FONT_FILE = process.env.LOGO_FONT || 'BlackHanSans-Regular.ttf';
const fontCss = `@font-face{font-family:'Head';src:url(data:font/ttf;base64,${fs.readFileSync(path.join(FONTS, FONT_FILE)).toString('base64')})}`;

const NAVY = '#1E3A6E', RED = '#C8372D';
const SW = 7; // 라인 두께(뷰박스 120 기준)

// 글씨: 좁고 높게(발사체처럼)
const word = (c, size, extra = '') => `<div style="font:${size}px/1 Head;color:${c};letter-spacing:-${size * 0.02}px;transform:scaleY(1.12);transform-origin:center;${extra}">정현상회</div>`;
const small = (c, size) => `<div style="font:${size}px/1 Head;color:${c};letter-spacing:${size * 0.25}px;margin-right:-${size * 0.25}px">연안부두 어시장 50년</div>`;

// 기본 생선(오른쪽을 봄) 라인
const fishLine = (c, accent = c) => `
  <path d="M14 60 C 30 36, 68 32, 90 52 L 108 38 L 103 60 L 108 82 L 90 68 C 68 88, 30 84, 14 60 Z"/>
  <path d="M44 45 C 51 53, 51 67, 44 75"/>
  <circle cx="30" cy="56" r="4.5" fill="${c}" stroke="none"/>
  <path stroke="${accent}" d="M58 60 L 84 60"/>`;

const svg = (inner, c, vb = '0 0 120 120') => `<svg viewBox="${vb}" fill="none" stroke="${c}" stroke-width="${SW}" stroke-linecap="round" stroke-linejoin="round">${inner}</svg>`;

const designs = {
  // 1. 원형 엠블럼: 꽉 찬 원 안에 뛰어오르는 생선 라인 + 물결 + 이름
  emblem: () => `<div class="logo" style="width:560px;height:560px;border-radius:50%;background:${NAVY};display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px">
     <div style="width:250px;margin-top:-10px">${svg(`<g transform="rotate(-14 60 60)">${fishLine('#fff', RED)}</g>
       <path d="M14 104 q 11 -8 22 0 t 22 0 t 22 0 t 22 0" stroke-width="6"/>`, '#fff')}</div>
     ${word('#fff', 120)}
     <div style="margin-top:14px">${small('#C9D6EE', 22)}</div></div>`,

  // 2. 생선 + 회칼: 생선 라인 아래에 길쭉한 회칼, 가로 배치
  knife: () => `<div class="logo" style="padding:30px;display:flex;align-items:center;gap:30px">
     <div style="width:330px">${svg(`<g transform="translate(0 -14)">${fishLine(NAVY)}</g>
       <path stroke-width="6" d="M10 104 L 78 104"/>
       <path fill="${NAVY}" stroke-width="5" d="M78 98 L 112 98 L 112 110 L 78 110 Z"/>
       <path stroke="${RED}" stroke-width="4" d="M84 104 L 106 104"/>`, NAVY)}</div>
     <div style="display:flex;flex-direction:column;gap:22px">${word(NAVY, 150)}${small(NAVY, 26)}</div></div>`,

  // 3. 뛰어오르는 방어: 활처럼 휜 몸통 라인 + 물보라, 세로 배치
  leap: () => `<div class="logo" style="padding:30px;display:flex;flex-direction:column;align-items:center;gap:18px">
     <div style="width:300px">${svg(`
       <path d="M22 86 C 30 50, 62 26, 98 30 C 90 52, 64 78, 22 86 Z"/>
       <path d="M22 86 L 6 76 L 10 100 Z"/>
       <path d="M70 38 C 74 46, 72 56, 64 62"/>
       <circle cx="86" cy="36" r="4" fill="${NAVY}" stroke="none"/>
       <path stroke="${RED}" d="M42 70 C 50 64, 56 58, 62 52"/>
       <path stroke-width="6" d="M44 104 q 10 -7 20 0 t 20 0 t 20 0"/>
       <path stroke-width="6" d="M100 58 L 112 52 M102 70 L 114 68"/>`, NAVY)}</div>
     ${word(NAVY, 160)}
     <div style="margin-top:12px">${small(NAVY, 28)}</div></div>`,

  // 4. 한 줄 그림: 생선 꼬리에서 이어진 물결이 이름 밑줄이 됨
  oneline: () => `<div class="logo" style="padding:30px 36px;display:flex;flex-direction:column;align-items:flex-start;gap:0">
     <div style="display:flex;align-items:flex-end;gap:24px">
       <div style="width:200px;margin-bottom:-6px">${svg(`<g transform="translate(120 0) scale(-1 1)">${fishLine(NAVY, RED)}</g>`, NAVY)}</div>
       ${word(NAVY, 150, 'transform-origin:bottom;margin-bottom:14px')}</div>
     <div style="width:900px;margin-top:-4px">${svg(`<path d="M40 8 q 15 -9 30 0 t 30 0 t 30 0 t 30 0 t 30 0 t 30 0 t 30 0 t 30 0 t 30 0 t 30 0 t 30 0 t 30 0 t 30 0 t 30 0 t 30 0"/>`, NAVY, '0 -4 500 20')}</div></div>`,

  // 5. 옛 간판형: 굵은 라운드 테두리 안에 생선 칸 | 이름 칸
  sign: () => `<div class="logo" style="padding:30px"><div style="border:12px solid ${NAVY};border-radius:36px;display:flex;align-items:stretch">
     <div style="width:220px;display:flex;align-items:center;justify-content:center;border-right:12px solid ${NAVY};padding:20px">
       <div style="width:170px">${svg(fishLine(NAVY, RED), NAVY)}</div></div>
     <div style="padding:34px 44px 30px;display:flex;flex-direction:column;align-items:center;gap:22px">
       ${word(NAVY, 140)}${small(NAVY, 26)}</div></div></div>`,
};

(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ deviceScaleFactor: 2 });
  const names = Object.keys(designs);
  for (const [i, name] of names.entries()) {
    await p.setContent(`<html><head><style>${fontCss}html,body{margin:0;background:transparent}
      .logo{width:fit-content}svg{display:block;width:100%;height:auto;overflow:visible}</style></head><body>${designs[name]()}</body></html>`);
    await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(200);
    const out = path.join(OUT, `cand_${i + 1}_${name}.png`);
    await p.locator('.logo').first().screenshot({ path: out, omitBackground: true });
    console.log(out);
  }
  await b.close();
})();
