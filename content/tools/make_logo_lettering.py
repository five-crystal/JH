"""'정현상회' 글자로 생선 모양을 만든 레터링 로고.

글자는 폰트가 아니라 직접 그린 한 줄 선(모노라인)이다.
생선 몸통 안에 네 글자가 들어가고, 머리에 눈, 끝에 꼬리가 붙는다.
결과: content/brand/lettering/ 에 SVG, PDF, AI, PNG (초록 · 흰 배경 / 네온 · 어두운 배경)

사용법:
    python3 content/tools/make_logo_lettering.py
"""

import shutil
import subprocess
import tempfile
from pathlib import Path

TOOLS = Path(__file__).parent
OUT = TOOLS.parent / "brand" / "lettering"
OUT.mkdir(parents=True, exist_ok=True)

GREEN, RED = "#1D6B47", "#C8372D"
W, H = 1000, 420

# 생선 몸통 윤곽(위 곡선 → 꼬리 → 아래 곡선)
BODY = ("M40 215 C 170 62, 640 34, 805 168 L 945 80 L 905 215 L 945 350 "
        "L 805 262 C 640 396, 170 368, 40 215 Z")
GILL = "M128 150 C 150 185, 150 245, 128 280"

# 직접 그린 글자 획
LETTERS = " ".join([
    # 정
    "M160 146 H222", "M191 146 Q186 182 158 208", "M191 170 Q199 192 226 208",
    "M280 128 V245", "M244 186 H280",
    # 현
    "M352 124 V134", "M322 146 H382",
    "M430 128 V240", "M398 164 H430", "M398 200 H430",
    "M328 228 V282 H440",
    # 상
    "M512 140 Q506 184 468 214", "M512 168 Q522 192 552 214",
    "M584 128 V245", "M584 186 H616",
    # 회
    "M668 128 V138", "M640 148 H696",
    "M668 204 V226", "M630 232 H706",
    "M726 134 V262",
])
CIRCLES = [(222, 264, 25), (352, 182, 20), (538, 264, 25), (668, 177, 19)]
EYE = (88, 196, 13)
TITLE_RED = "M630 232 H706"  # 회의 'ㅗ' 가로획은 빨간 포인트


def art(line, accent, stroke=10):
    circles = "".join(f'<circle cx="{x}" cy="{y}" r="{r}"/>' for x, y, r in CIRCLES)
    letters = LETTERS.replace(TITLE_RED, "")
    return f"""<g fill="none" stroke="{line}" stroke-width="{stroke}" stroke-linecap="round" stroke-linejoin="round">
  <path d="{BODY}"/><path d="{GILL}"/><path d="{letters}"/>{circles}</g>
<path d="{TITLE_RED}" fill="none" stroke="{accent}" stroke-width="{stroke}" stroke-linecap="round"/>
<circle cx="{EYE[0]}" cy="{EYE[1]}" r="{EYE[2]}" fill="{accent}"/>"""


def svg(body, bg=None):
    rect = f'<rect width="{W}" height="{H}" fill="{bg}"/>' if bg else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
            f'viewBox="0 0 {W} {H}">{rect}{body}</svg>\n')


def neon(color, glow):
    """네온사인 느낌: 번진 빛 + 밝은 심지."""
    return f"""<defs><filter id="g" x="-20%" y="-40%" width="140%" height="180%">
  <feGaussianBlur stdDeviation="9"/></filter></defs>
<g filter="url(#g)" opacity="0.9">{art(glow, glow, 16)}</g>
{art(color, color, 7)}"""


def main():
    files = {
        "lettering_green": svg(art(GREEN, RED)),
        "lettering_white": svg(art("#FFFFFF", RED)),
        "lettering_neon_pink": svg(neon("#FBE3F6", "#E04FD0"), "#0E1A10"),
        "lettering_neon_amber": svg(neon("#FFF0DC", "#F29A4A"), "#0E1A10"),
    }
    with tempfile.TemporaryDirectory() as tmp:
        for name, text in files.items():
            (Path(tmp) / f"{name}.svg").write_text(text)
        subprocess.run(["node", str(TOOLS / "svg_to_pdf.js"), tmp], check=True, stdout=subprocess.DEVNULL)
        for f in Path(tmp).iterdir():
            shutil.copy(f, OUT / f.name)


if __name__ == "__main__":
    main()
