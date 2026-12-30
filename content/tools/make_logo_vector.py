"""정현상회 확정 로고(원형 엠블럼 · 가로형)를 벡터 파일로 만든다.

글씨는 모두 윤곽선(패스)으로 바꿔서 폰트가 없는 컴퓨터에서도 그대로 열린다.
결과: content/brand/final/ 에 SVG, PDF, AI(PDF 호환), PNG

사용법:
    pip install fonttools
    python3 content/tools/make_logo_vector.py
"""

import subprocess
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

TOOLS = Path(__file__).parent
OUT = TOOLS.parent / "brand" / "final"
OUT.mkdir(parents=True, exist_ok=True)
FONT = TTFont(TOOLS / "fonts" / "BlackHanSans-Regular.ttf")
GLYPHS = FONT.getGlyphSet()
CMAP = FONT.getBestCmap()
UPM = FONT["head"].unitsPerEm
ASC, DESC = FONT["hhea"].ascent, -FONT["hhea"].descent

MAIN, RED, WHITE, SUB_LIGHT = "#1D6B47", "#C8372D", "#FFFFFF", "#CFE6D8"  # 메인: 초록
PHONE = "010-7433-1146"
SUBTITLES = {"50y": "연안부두 어시장 50년", "exit5": "연안부두 어시장 5번 출구"}


def text_width(text, size, spacing):
    return sum(GLYPHS[CMAP[ord(c)]].width * size / UPM + spacing for c in text)


def text_path(text, x, box_top, size, spacing, color, scale_y=1.0):
    """글씨를 패스로. box_top은 CSS line-height:1 상자의 위쪽(브라우저 시안과 같은 위치)."""
    s = size / UPM
    baseline = box_top + (size - (ASC + DESC) * s) / 2 + ASC * s
    center = box_top + size / 2
    pen = SVGPathPen(GLYPHS)
    for ch in text:
        g = GLYPHS[CMAP[ord(ch)]]
        # y를 뒤집고, 상자 가운데를 기준으로 세로로 늘린다
        ty = center + (baseline - center) * scale_y
        g.draw(TransformPen(pen, (s, 0, 0, -s * scale_y, x, ty)))
        x += g.width * s + spacing
    return f'<path fill="{color}" d="{pen.getCommands()}"/>'


def fish(color, accent):
    return f"""<g fill="none" stroke="{color}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round">
  <path d="M14 60 C 30 36, 68 32, 90 52 L 108 38 L 103 60 L 108 82 L 90 68 C 68 88, 30 84, 14 60 Z"/>
  <path d="M44 45 C 51 53, 51 67, 44 75"/>
  <circle cx="30" cy="56" r="4.5" fill="{color}" stroke="none"/>
  <path stroke="{accent}" d="M58 60 L 84 60"/></g>"""


def wave(color):
    return (f'<path fill="none" stroke="{color}" stroke-width="6" stroke-linecap="round" '
            f'd="M14 104 q 11 -8 22 0 t 22 0 t 22 0 t 22 0"/>')


def emblem(sub):
    W = 560
    word_size, small_size = 120, 22
    # 브라우저 시안과 같은 세로 배치: 생선 250 · 이름 120 · 부제 22
    top = (W - (250 - 10 + 6 + 120 + 6 + 14 + 22)) / 2
    fish_y, word_y = top - 10, top - 10 + 250 + 6
    small_y = word_y + 120 + 6 + 14
    ww = text_width("정현상회", word_size, -word_size * 0.02)
    sw = text_width(sub, small_size, small_size * 0.25) - small_size * 0.25
    body = f"""<circle cx="280" cy="280" r="280" fill="{MAIN}"/>
<g transform="translate({(W - 250) / 2} {fish_y}) scale({250 / 120})">
  <g transform="rotate(-14 60 60)">{fish(WHITE, RED)}</g>{wave(WHITE)}</g>
{text_path("정현상회", (W - ww) / 2, word_y, word_size, -word_size * 0.02, WHITE, 1.12)}
{text_path(sub, (W - sw) / 2, small_y, small_size, small_size * 0.25, SUB_LIGHT)}"""
    return W, W, body


def justify(text, size, width):
    """글자 사이 간격을 조절해 text 폭을 width에 맞춘다(마지막 글자 뒤 간격 제외)."""
    return (width - text_width(text, size, 0)) / (len(text) - 1)


def horizontal(sub, color=MAIN, sub_color=MAIN, phone=None):
    pad, fish_w, gap = 30, 330, 40
    k = fish_w / 120
    fish_h = 86 * k
    word_size = 150
    ww = text_width("정현상회", word_size, -word_size * 0.02) + word_size * 0.02
    if phone:
        # 전화번호 판: 부제와 번호를 이름 폭에 맞춰 양끝 정렬, 크기는 이름 > 번호 > 부제
        small_size, phone_size, g1, g2 = 34, 52, 28, 14
        col_h = word_size + g1 + small_size + g2 + phone_size
    else:
        small_size = 26
        col_h = word_size + 22 + small_size
    content_h = max(fish_h, col_h)
    fish_top = pad + (content_h - fish_h) / 2
    col_top = pad + (content_h - col_h) / 2
    if phone:
        # 심볼(생선+물결) 실제 잉크 높이를 글씨 세 줄 높이에 맞춘다
        ink_x0, ink_y0, ink_w, ink_h = 10.5, 28.5, 101, 78.5  # 생선+물결 외곽(선 두께 포함)
        k = col_h / ink_h
        fish_w = ink_w * k
        fish_top = col_top - (ink_y0 - 26) * k
        fish_x = pad - ink_x0 * k
        content_h = col_h
        tx = pad + fish_w + 58
    else:
        fish_x = pad
        tx = pad + fish_w + gap
    body = f"""<g transform="translate({fish_x} {fish_top}) scale({k}) translate(0 -26)">
  {fish(color, RED)}{wave(color)}</g>
{text_path("정현상회", tx, col_top, word_size, -word_size * 0.02, color, 1.12)}"""
    if phone:
        y = col_top + word_size + g1
        body += "\n" + text_path(sub, tx, y, small_size, justify(sub, small_size, ww), sub_color)
        body += "\n" + text_path(phone, tx, y + small_size + g2, phone_size,
                                  justify(phone, phone_size, ww), color)
        W = tx + ww + pad
        return W, content_h + 2 * pad, body
    else:
        sw = text_width(sub, small_size, small_size * 0.25)
        body += "\n" + text_path(sub, tx, col_top + word_size + 22, small_size, small_size * 0.25, sub_color)
        W = tx + max(ww, sw) + pad
    return W, content_h + 2 * pad, body


def svg_doc(w, h, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:.1f}" height="{h:.1f}" '
            f'viewBox="0 0 {w:.1f} {h:.1f}">\n{body}\n</svg>\n')


def main():
    jobs = []
    for key, sub in SUBTITLES.items():
        jobs.append((f"jhs_emblem_{key}", *emblem(sub)))
        jobs.append((f"jhs_horizontal_{key}", *horizontal(sub)))
        jobs.append((f"jhs_horizontal_{key}_white", *horizontal(sub, WHITE, SUB_LIGHT)))
    # 전화번호를 넣은 가로형(확정안)
    jobs.append(("jhs_horizontal_50y_tel", *horizontal(SUBTITLES["50y"], phone=PHONE)))
    jobs.append(("jhs_horizontal_50y_tel_white", *horizontal(SUBTITLES["50y"], WHITE, SUB_LIGHT, phone=PHONE)))
    for name, w, h, body in jobs:
        (OUT / f"{name}.svg").write_text(svg_doc(w, h, body))
        print(OUT / f"{name}.svg")
    # PDF · AI · PNG 변환(Playwright/Chromium)
    subprocess.run(["node", str(TOOLS / "svg_to_pdf.js"), str(OUT)], check=True)


if __name__ == "__main__":
    main()
