"""찾아오시는 길 약도만 따로 카드 이미지로 그린다(사진형 캐러셀 위에 얹는 용도).

사용법:
    python3 content/tools/make_map_card.py content/2026-12-24_pinned/directions.json out.png
"""

import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).parent))
import make_hanji as hj  # noqa: E402


def main(spec, out):
    m = next(s["map"] for s in json.loads(Path(spec).read_text())["slides"] if s.get("layout") == "map")
    w, h, pad = 844, 900, 28
    card = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (*hj.PAPER, 255))
    hj.draw_map(card, ImageDraw.Draw(card), m, pad, pad, w, h)
    card.save(out)


if __name__ == "__main__":
    main(*sys.argv[1:3])
