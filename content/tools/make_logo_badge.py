"""정현상회 '생선 배지' 로고: 휘어진 부제 · 열린 생선 선 · 이름 · 물결 · 전화번호 캡슐.

사장님이 보내준 구도를 벡터로 다시 그린 것. 글씨는 모두 윤곽선(패스)이다.
결과: content/brand/badge/ 에 SVG, PDF, AI, PNG, 흰 배경 JPG
  badge_full   : 전체(간판 · 스티커 · 포장)
  badge_simple : 생선 + 이름만(프로필 사진 · 작은 인쇄)

사용법:
    python3 content/tools/make_logo_badge.py
"""

import math
import shutil
import subprocess
import tempfile
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

TOOLS = Path(__file__).parent
OUT = TOOLS.parent / "brand" / "badge"
OUT.mkdir(parents=True, exist_ok=True)
FONT = TTFont(TOOLS / "fonts" / "Jua-Regular.ttf")
GLYPHS, CMAP = FONT.getGlyphSet(), FONT.getBestCmap()
UPM = FONT["head"].unitsPerEm

GREEN, RED, WHITE = "#1D6B47", "#C8372D", "#FFFFFF"


def adv(ch, size):
    return GLYPHS[CMAP[ord(ch)]].width * size / UPM


def text_w(text, size, sp):
    return sum(adv(c, size) for c in text) + sp * (len(text) - 1)


def line_text(text, x, baseline, size, sp, color, sy=1.0, colors=None):
    """baseline 기준 가로 글씨. colors로 글자별 색을 바꿀 수 있다."""
    s = size / UPM
    out, pens = [], {}
    for i, ch in enumerate(text):
        col = (colors or {}).get(i, color)
        pen = pens.setdefault(col, SVGPathPen(GLYPHS))
        GLYPHS[CMAP[ord(ch)]].draw(TransformPen(pen, (s, 0, 0, -s * sy, x, baseline)))
        x += adv(ch, size) + sp
    for col, pen in pens.items():
        out.append(f'<path fill="{col}" d="{pen.getCommands()}"/>')
    return "".join(out)


def arc_text(text, cx, cy, r, size, sp, color):
    """원호(cx, cy, 반지름 r) 위쪽에 가운데 맞춰 휘어진 글씨."""
    s = size / UPM
    total = text_w(text, size, sp)
    pen = SVGPathPen(GLYPHS)
    pos = -total / 2
    for ch in text:
        w = adv(ch, size)
        a = (pos + w / 2) / r  # 글자 가운데의 각도
        px, py = cx + r * math.sin(a), cy - r * math.cos(a)
        ca, sa = math.cos(a), math.sin(a)
        # 글자 로컬 좌표: 가로 가운데(-w/2), 기준선이 원호 위
        tx = px - (w / 2) * ca
        ty = py - (w / 2) * sa
        GLYPHS[CMAP[ord(ch)]].draw(TransformPen(pen, (s * ca, s * sa, s * sa, -s * ca, tx, ty)))
        pos += w + sp
    return f'<path fill="{color}" d="{pen.getCommands()}"/>'


def fish(line, accent):
    """위쪽이 열린 생선 선 + 꼬리 + 빨간 눈."""
    return f"""<g fill="none" stroke="{line}" stroke-width="15" stroke-linecap="round" stroke-linejoin="round">
  <path d="M824 316 C 640 230, 400 205, 220 270 C 150 296, 96 346, 70 398 C 64 412, 70 428, 88 432"/>
  <path d="M88 448 C 72 452, 70 466, 80 478 C 112 516, 170 540, 214 554"/>
  <path d="M818 392 C 850 350, 900 306, 942 284 C 910 350, 902 440, 942 588 C 900 560, 850 512, 818 468"/>
</g>
<circle cx="140" cy="398" r="15" fill="{accent}"/>"""


def name(color):
    size, sp = 168, -4
    w = text_w("정현상회", size, sp)
    return line_text("정현상회", 512 - w / 2, 498, size, sp, color, sy=1.12)


def wave(color):
    return (f'<path fill="none" stroke="{color}" stroke-width="12" stroke-linecap="round" '
            f'd="M356 560 q 33 -22 66 0 t 66 0 t 66 0 t 66 0 t 66 0 t 66 0 t 66 0"/>')


def full(line, accent, phone_text):
    sub = "연안부두 어시장 50년"
    phone = "010-7433-1146"
    size, sp = 52, 2
    pw = text_w(phone, size, sp)
    icon_w, gap = 54, 18
    x0 = 507 - (icon_w + gap + pw) / 2
    dash = {i: accent for i, ch in enumerate(phone) if ch == "-"}
    marks = (f'<g stroke="{accent}" stroke-width="9" stroke-linecap="round">'
             '<path d="M226 176 L 250 202 M210 200 L 238 216"/>'
             '<path d="M798 176 L 774 202 M814 200 L 786 216"/></g>')
    icon = f"""<g transform="translate({x0} 618)" fill="{accent}">
  <path d="M4 14 C 4 2, 50 2, 50 14 L 50 20 L 38 20 L 36 13 L 18 13 L 16 20 L 4 20 Z"/>
  <path d="M10 26 L 44 26 L 50 52 L 4 52 Z"/>
  <circle cx="27" cy="38" r="7" fill="{phone_text}"/></g>"""
    return f"""{arc_text(sub, 512, 760, 560, 46, 3, line)}
{marks}
{fish(line, accent)}
{name(line)}
{wave(line)}
<rect x="226" y="600" width="572" height="92" rx="46" fill="none" stroke="{line}" stroke-width="10"/>
{icon}
{line_text(phone, x0 + icon_w + gap, 666, size, sp, phone_text, colors=dash)}"""


def simple(line, accent):
    return f"""{fish(line, accent)}{name(line)}{wave(line)}"""


def doc(body, w, h, vb, bg=None):
    rect = f'<rect x="{vb[0]}" y="{vb[1]}" width="{vb[2]}" height="{vb[3]}" fill="{bg}"/>' if bg else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="{" ".join(map(str, vb))}">{rect}{body}</svg>\n')


def main():
    FULL_VB, SIMPLE_VB = (30, 150, 950, 580), (30, 230, 950, 380)
    files = {
        "badge_full": doc(full(GREEN, RED, GREEN), 950, 580, FULL_VB),
        "badge_full_white": doc(full(WHITE, RED, WHITE), 950, 580, FULL_VB),
        "badge_simple": doc(simple(GREEN, RED), 950, 420, SIMPLE_VB),
        "badge_simple_white": doc(simple(WHITE, RED), 950, 420, SIMPLE_VB),
    }
    with tempfile.TemporaryDirectory() as tmp:
        for n, t in files.items():
            (Path(tmp) / f"{n}.svg").write_text(t)
        subprocess.run(["node", str(TOOLS / "svg_to_pdf.js"), tmp], check=True, stdout=subprocess.DEVNULL)
        for f in Path(tmp).iterdir():
            shutil.copy(f, OUT / f.name)
    # 흰 배경 JPG(카톡 · 인쇄소 전달용)
    from PIL import Image
    for n in ("badge_full", "badge_simple"):
        im = Image.open(OUT / f"{n}.png").convert("RGBA")
        m = int(im.width * 0.05)
        bg = Image.new("RGB", (im.width + 2 * m, im.height + 2 * m), "white")
        bg.paste(im, (m, m), im)
        bg.save(OUT / f"{n}_white_bg.jpg", quality=95)


if __name__ == "__main__":
    main()
