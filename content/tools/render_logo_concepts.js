const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const GF = '/tmp/claude-0/s/028472017147/scratchpad/gf/';
const P = '/home/user/JH/content/tools/fonts/';
const ff = (name, file, mime='woff2') => `@font-face{font-family:'${name}';src:url(data:font/${mime};base64,${fs.readFileSync(file).toString('base64')})}`;
const fonts = [
  ff('Dokdo2', GF+'EastSeaDokdo.woff2'), ff('Brush', GF+'NanumBrushScript.woff2'),
  ff('SongM', GF+'SongMyung.woff2'), ff('BHS', GF+'BlackHanSans.woff2'), ff('Jua', GF+'Jua.woff2'),
  ff('DoH', GF+'DoHyeon.woff2'), ff('Gugi', GF+'Gugi.woff2'), ff('Yeon', GF+'YeonSung.woff2'),
  ff('Myeong', GF+'NanumMyeongjo.woff2'), ff('Hahm', GF+'Hahmlet.woff2'),
  ff('Pre', P+'Pretendard-SemiBold.otf', 'otf'),
].join('\n');

// 사실적인 방어 실루엣(선)
const fish = (stroke, accent, sw=4) => `<svg viewBox="0 0 300 120" fill="none" stroke-linecap="round" stroke-linejoin="round">
 <path stroke="${stroke}" stroke-width="${sw}" d="M10 62 C 30 40, 80 28, 150 30 C 200 32, 235 45, 252 56 L 290 18 L 276 60 L 290 102 L 252 66 C 235 77, 200 90, 150 92 C 80 94, 30 82, 10 62 Z"/>
 <path stroke="${stroke}" stroke-width="${sw}" d="M118 31 L 138 12 L 162 31"/>
 <path stroke="${stroke}" stroke-width="${sw}" d="M150 92 L 168 106 L 184 90"/>
 <path stroke="${stroke}" stroke-width="${sw*0.85}" d="M68 40 C 79 54, 79 70, 68 84"/>
 <path stroke="${accent}" stroke-width="${sw*1.1}" d="M82 60 C 140 55, 200 56, 246 61"/>
 <path stroke="${stroke}" stroke-width="${sw*0.8}" d="M10 62 L 24 64"/>
 <circle cx="38" cy="55" r="5" stroke="${stroke}" stroke-width="${sw*0.8}"/></svg>`;

const cards = [
 { id:'A', title:'A. 50년 노포 · 붓글씨 + 낙관', html:`
  <div style="background:#F3EDE2;width:100%;height:100%;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px">
   <div style="display:flex;align-items:flex-end;gap:18px">
     <div style="font:150px/1 Dokdo2;color:#1d1d1d;letter-spacing:-4px">정현상회</div>
     <div style="width:86px;height:86px;background:#B3261E;border-radius:8px;display:grid;grid-template-columns:1fr;place-items:center;margin-bottom:22px;transform:rotate(-4deg)">
       <div style="font:38px/1.05 SongM;color:#F3EDE2;writing-mode:vertical-rl">정현</div></div>
   </div>
   <div style="width:240px">${fish('#1d1d1d','#B3261E',3.5)}</div>
   <div style="font:30px/1 SongM;color:#1d1d1d;letter-spacing:10px;margin-top:6px">연안부두 어시장 50년</div>
  </div>`},
 { id:'B', title:'B. 레트로 시장 간판', html:`
  <div style="background:#FFF7E0;width:100%;height:100%;display:flex;align-items:center;justify-content:center">
   <div style="background:#C8102E;border:8px solid #0C1B2E;border-radius:28px;padding:34px 46px 28px;box-shadow:12px 12px 0 #0C1B2E;display:flex;flex-direction:column;align-items:center;gap:14px">
     <div style="display:flex;align-items:center;gap:14px;font:30px/1 DoH;color:#FFCC00;letter-spacing:4px">
       <span>연안부두</span><span style="width:130px">${fish('#FFCC00','#FFFFFF',6)}</span><span>어시장</span></div>
     <div style="font:150px/0.95 BHS;color:#fff;letter-spacing:6px;text-shadow:6px 6px 0 #0C1B2E">정현상회</div>
     <div style="background:#FFCC00;color:#0C1B2E;font:34px/1 DoH;padding:10px 26px;border-radius:40px;letter-spacing:6px">50년 방어 횟집</div>
   </div></div>`},
 { id:'C', title:'C. 고급 일식 · 명조 + 금색 선', html:`
  <div style="background:#0E1A2B;width:100%;height:100%;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:22px">
   <div style="width:330px">${fish('#C9A45C','#C9A45C',2.6)}</div>
   <div style="font:118px/1 SongM;color:#F1E6CF;letter-spacing:22px;margin-right:-22px">정현상회</div>
   <div style="display:flex;align-items:center;gap:18px;width:460px">
     <span style="flex:1;height:1.5px;background:#C9A45C"></span>
     <span style="font:22px/1 Pre;color:#C9A45C;letter-spacing:8px">JUNG HYEON SANGHOE</span>
     <span style="flex:1;height:1.5px;background:#C9A45C"></span></div>
   <div style="font:26px/1 Myeong;color:#B9AE97;letter-spacing:12px">연안부두 어시장 50년</div>
  </div>`},
 { id:'D', title:'D. 원형 엠블럼 · 도장', html:`
  <div style="background:#EEF2F5;width:100%;height:100%;display:flex;align-items:center;justify-content:center">
   <svg viewBox="0 0 500 500" style="width:600px">
     <defs><path id="top" d="M80 250 A170 170 0 0 1 420 250"/><path id="bot" d="M64 250 A186 186 0 0 0 436 250"/></defs>
     <circle cx="250" cy="250" r="236" fill="#0C1B2E"/>
     <circle cx="250" cy="250" r="222" fill="none" stroke="#FFCC00" stroke-width="3"/>
     <circle cx="250" cy="250" r="132" fill="none" stroke="#FFCC00" stroke-width="3"/>
     <text font-family="DoH" font-size="40" fill="#fff" letter-spacing="12" text-anchor="middle"><textPath href="#top" startOffset="50%">연안부두 어시장</textPath></text>
     <text font-family="DoH" font-size="40" fill="#fff" letter-spacing="12" text-anchor="middle"><textPath href="#bot" startOffset="50%">50년 방어 횟집</textPath></text>
     <circle cx="70" cy="262" r="6" fill="#FFCC00"/><circle cx="430" cy="262" r="6" fill="#FFCC00"/>
     <foreignObject x="160" y="160" width="180" height="80"><div xmlns="http://www.w3.org/1999/xhtml">${fish('#FFFFFF','#FFCC00',5)}</div></foreignObject>
     <text x="250" y="310" text-anchor="middle" font-family="BHS" font-size="50" fill="#FFCC00" letter-spacing="3">정현상회</text>
   </svg></div>`},
 { id:'E', title:'E. 친근한 캐릭터 · 둥근 글씨', html:`
  <div style="background:#FFD43B;width:100%;height:100%;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px">
   <svg viewBox="0 0 320 200" style="width:400px">
     <path d="M250 100 L 305 55 Q 292 100 305 145 Z" fill="#2B5FA8" stroke="#0C1B2E" stroke-width="7" stroke-linejoin="round"/>
     <ellipse cx="150" cy="100" rx="125" ry="72" fill="#4A86D9" stroke="#0C1B2E" stroke-width="7"/>
     <path d="M30 112 Q 150 175 268 108 Q 150 150 30 112 Z" fill="#EAF2FF"/>
     <path d="M48 98 C 110 88, 190 88, 262 98" stroke="#FFD43B" stroke-width="10" stroke-linecap="round" fill="none"/>
     <circle cx="78" cy="72" r="15" fill="#fff" stroke="#0C1B2E" stroke-width="5"/><circle cx="82" cy="72" r="7" fill="#0C1B2E"/>
     <path d="M40 118 Q 55 132 72 120" stroke="#0C1B2E" stroke-width="6" stroke-linecap="round" fill="none"/>
     <ellipse cx="108" cy="112" rx="11" ry="6" fill="#FF8FA3" opacity=".8"/>
     <path d="M120 30 L 150 8 L 185 30" fill="#2B5FA8" stroke="#0C1B2E" stroke-width="6" stroke-linejoin="round"/>
   </svg>
   <div style="font:130px/1 Jua;color:#0C1B2E;letter-spacing:2px">정현상회</div>
   <div style="font:34px/1 Jua;color:#0C1B2E;opacity:.85;letter-spacing:4px">연안부두 어시장 50년</div>
  </div>`},
 { id:'F', title:'F. 세로 현판 · 바다 물결', html:`
  <div style="background:#F6F4EF;width:100%;height:100%;display:flex;align-items:center;justify-content:center;gap:40px">
   <div style="background:#123A6B;border-radius:6px;padding:30px 22px;display:flex;flex-direction:column;align-items:center;gap:14px;box-shadow:inset 0 0 0 6px #123A6B, inset 0 0 0 9px #E9D8A6">
     <div style="font:92px/1.02 Hahm;color:#F6F4EF;writing-mode:vertical-rl;letter-spacing:6px">정현상회</div>
     <svg viewBox="0 0 100 30" width="90"><path d="M2 12 q 12 -10 24 0 t 24 0 t 24 0 t 24 0 M2 24 q 12 -10 24 0 t 24 0 t 24 0 t 24 0" stroke="#E9D8A6" stroke-width="3" fill="none" stroke-linecap="round"/></svg>
   </div>
   <div style="display:flex;flex-direction:column;gap:18px;align-items:flex-start">
     <div style="width:230px">${fish('#123A6B','#D9A400',4)}</div>
     <div style="font:38px/1.4 Myeong;color:#123A6B;letter-spacing:4px">연안부두<br>어시장<br>50년</div>
   </div></div>`},
];

(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 2200, height: 1600 }, deviceScaleFactor: 1 });
  const out = '/home/user/JH/content/brand/concepts';
  fs.mkdirSync(out, { recursive: true });
  const css = `${fonts} body{margin:0;background:#ddd;font-family:Pre} svg{display:block;width:100%;height:auto}
   .grid{display:grid;grid-template-columns:repeat(3,700px);gap:30px;padding:30px}
   .card{width:700px} .art{width:700px;height:700px;overflow:hidden;border-radius:10px}
   .t{font:600 30px/1.2 Pre;padding:14px 4px;color:#222}`;
  await p.setContent(`<html><head><style>${css}</style></head><body><div class="grid">${cards.map(c=>`<div class="card"><div class="art" id="art${c.id}">${c.html}</div><div class="t">${c.title}</div></div>`).join('')}</div></body></html>`);
  await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(300);
  await p.locator('.grid').screenshot({ path: path.join(out, '00_logo_concepts_sheet.jpg'), type: 'jpeg', quality: 88 });
  for (const c of cards) await p.locator('#art'+c.id).screenshot({ path: path.join(out, `concept_${c.id}.png`) });
  await b.close();
})();
