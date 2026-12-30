"""정현상회 원형 인장 로고(남색 바탕 · 금색 테두리 · 명조체)를 벡터로 만든다.

인스타 프로필에 쓰던 로고를 다시 그리고, '연안부두 50년'과 전화번호를 넣었다.
글씨는 윤곽선(패스)으로 바꿔서 폰트 없이도 열린다.
결과: content/brand/final/jhs_seal.{svg,pdf,ai,png}

사용법:
    python3 content/tools/make_logo_seal.py
"""

import math
import subprocess
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

TOOLS = Path(__file__).parent
OUT = TOOLS.parent / "brand" / "final"
FONT = TTFont(TOOLS / "fonts" / "SongMyung-Regular.ttf")
GLYPHS, CMAP = FONT.getGlyphSet(), FONT.getBestCmap()
UPM = FONT["head"].unitsPerEm
ASC, DESC = FONT["hhea"].ascent, -FONT["hhea"].descent

NAVY, GOLD = "#22305A", "#D6AB6E"
S = 600  # 캔버스 한 변
C = S / 2


def width(text, size, spacing):
    return sum(GLYPHS[CMAP[ord(ch)]].width * size / UPM for ch in text) + spacing * (len(text) - 1)


def centered(text, cy, size, spacing, color):
    """cy를 글자 몸통 가운데로 두고 가로 가운데 정렬한 글씨 패스."""
    s = size / UPM
    x = C - width(text, size, spacing) / 2
    baseline = cy + (ASC - DESC) * s / 2 - (ASC + DESC) * s * 0.06
    pen = SVGPathPen(GLYPHS)
    for ch in text:
        g = GLYPHS[CMAP[ord(ch)]]
        g.draw(TransformPen(pen, (s, 0, 0, -s, x, baseline)))
        x += g.width * s + spacing
    return f'<path fill="{color}" d="{pen.getCommands()}"/>'


def ticks(r_in, r_out, n):
    lines = []
    for i in range(n):
        a = 2 * math.pi * i / n
        c, s = math.cos(a), math.sin(a)
        lines.append(f"M{C + r_in * c:.2f} {C + r_in * s:.2f} L{C + r_out * c:.2f} {C + r_out * s:.2f}")
    return f'<path stroke="{GOLD}" stroke-width="3.2" stroke-linecap="round" d="{" ".join(lines)}"/>'


def seal():
    body = f"""<circle cx="{C}" cy="{C}" r="{C}" fill="{NAVY}"/>
<circle cx="{C}" cy="{C}" r="252" fill="none" stroke="{GOLD}" stroke-width="7"/>
{ticks(212, 236, 120)}
<circle cx="{C}" cy="{C}" r="198" fill="none" stroke="{GOLD}" stroke-width="7"/>
{centered("연안부두 50년", C - 78, 27, 7, GOLD)}
<path stroke="{GOLD}" stroke-width="2.5" stroke-linecap="round" d="M{C - 120} {C - 50} L{C + 120} {C - 50} M{C - 120} {C + 52} L{C + 120} {C + 52}"/>
{centered("정현상회", C + 2, 82, 4, GOLD)}
{centered("010-7433-1146", C + 82, 30, 2.5, GOLD)}"""
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{S}" height="{S}" viewBox="0 0 {S} {S}">\n{body}\n</svg>\n'


def main():
    import shutil, tempfile
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / "jhs_seal.svg").write_text(seal())
        subprocess.run(["node", str(TOOLS / "svg_to_pdf.js"), tmp], check=True, stdout=subprocess.DEVNULL)
        for f in Path(tmp).iterdir():
            shutil.copy(f, OUT / f.name)


if __name__ == "__main__":
    main()
