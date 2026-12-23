// 정현상회 로고(A안: 붓글씨 + 낙관) PNG 생성기
// 사용법: node content/tools/render_logo.js  → content/brand/ 에 투명 배경 PNG 생성
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const FONTS = path.join(__dirname, 'fonts');
const OUT = path.join(__dirname, '..', 'brand');
const face = (name, file) => `@font-face{font-family:'${name}';src:url(data:font/ttf;base64,${fs.readFileSync(path.join(FONTS, file)).toString('base64')})}`;

const INK = '#1d1d1d', HANJI = '#F3EDE2', SEAL = '#B3261E';

const fish = (stroke, accent, sw = 3.5) => `<svg viewBox="0 0 300 120" fill="none" stroke-linecap="round" stroke-linejoin="round">
 <path stroke="${stroke}" stroke-width="${sw}" d="M10 62 C 30 40, 80 28, 150 30 C 200 32, 235 45, 252 56 L 290 18 L 276 60 L 290 102 L 252 66 C 235 77, 200 90, 150 92 C 80 94, 30 82, 10 62 Z"/>
 <path stroke="${stroke}" stroke-width="${sw}" d="M118 31 L 138 12 L 162 31"/>
 <path stroke="${stroke}" stroke-width="${sw}" d="M150 92 L 168 106 L 184 90"/>
 <path stroke="${stroke}" stroke-width="${sw * 0.85}" d="M68 40 C 79 54, 79 70, 68 84"/>
 <path stroke="${accent}" stroke-width="${sw * 1.1}" d="M82 60 C 140 55, 200 56, 246 61"/>
 <path stroke="${stroke}" stroke-width="${sw * 0.8}" d="M10 62 L 24 64"/>
 <circle cx="38" cy="55" r="5" stroke="${stroke}" stroke-width="${sw * 0.8}"/></svg>`;

// 낙관: 붉은 사각 도장 안에 위 정현, 아래 상회 두 줄
const seal = (size, text = HANJI) => `<div style="width:${size}px;height:${size}px;background:${SEAL};border-radius:${size * 0.09}px;
  display:flex;align-items:center;justify-content:center;transform:rotate(-4deg);box-shadow:inset 0 0 0 ${size * 0.045}px ${SEAL}, inset 0 0 0 ${size * 0.065}px ${text}">
  <div style="font:${size * 0.36}px/1.04 SongM;color:${text};text-align:center">정현<br>상회</div></div>`;

const sub = (color, size) => `<div style="font:${size}px/1 SongM;color:${color};letter-spacing:${size * 0.33}px;margin-right:-${size * 0.33}px">연안부두 어시장 50년</div>`;

const designs = {
  horizontal: (c) => `<div id="logo" style="width:fit-content;padding:20px 30px;display:flex;flex-direction:column;align-items:center;gap:4px">
     <div style="display:flex;align-items:flex-end;gap:16px">
       <div style="font:170px/1 Dokdo;color:${c};letter-spacing:-4px">정현상회</div>
       <div style="margin-bottom:26px">${seal(96)}</div></div>
     ${sub(c, 34)}</div>`,
  stacked: (c) => `<div id="logo" style="width:fit-content;padding:30px;display:flex;flex-direction:column;align-items:center;gap:8px">
     <div style="display:flex;align-items:flex-end;gap:16px">
       <div style="font:180px/1 Dokdo;color:${c};letter-spacing:-4px">정현상회</div>
       <div style="margin-bottom:28px">${seal(100)}</div></div>
     <div style="width:300px">${fish(c, SEAL)}</div>
     <div style="margin-top:8px">${sub(c, 36)}</div></div>`,
  seal: () => `<div id="logo" style="width:fit-content;padding:30px">${seal(440)}</div>`,
  icon: () => `<div id="logo" style="width:600px;height:600px;border-radius:50%;background:${HANJI};display:flex;align-items:center;justify-content:center">${seal(330)}</div>`,
};

(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ deviceScaleFactor: 2 });
  const jobs = [
    ['logo_horizontal_ink', designs.horizontal(INK)], ['logo_horizontal_white', designs.horizontal('#FFFFFF')],
    ['logo_stacked_ink', designs.stacked(INK)], ['logo_stacked_white', designs.stacked('#FFFFFF')],
    ['logo_seal', designs.seal()], ['logo_icon', designs.icon()],
  ];
  for (const [name, html] of jobs) {
    await p.setContent(`<html><head><style>${face('Dokdo', 'EastSeaDokdo-Regular.ttf')}${face('SongM', 'SongMyung-Regular.ttf')}
      html,body{margin:0;background:transparent} svg{display:block;width:100%;height:auto}</style></head><body>${html}</body></html>`);
    await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(200);
    const out = path.join(OUT, name + '.png');
    await p.locator('#logo').screenshot({ path: out, omitBackground: true });
    console.log(out);
  }
  await b.close();
})();
