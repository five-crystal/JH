"""찾아오시는 길 약도만 따로 이미지로 그린다(사진형 캐러셀 위에 얹는 용도).

style=paper : 빛바랜 종이 카드(고정 게시물과 같은 그림)
style=line  : 배경 없이 흰 선 + 노랑·빨강 아이콘(투명 PNG, 어두운 사진 위용)

사용법:
    python3 content/tools/make_map_card.py content/2026-12-24_pinned/directions.json out.png [line]
"""

import json
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).parent))
import make_hanji as hj  # noqa: E402
from make_notice import parse_marked, pret  # noqa: E402

WHITE = (255, 255, 255, 255)
SOFT = (255, 255, 255, 170)
YELLOW = (255, 214, 120, 255)
RED = (200, 55, 45, 255)


def dashed(d, pts, color, width, dash=28, gap=16):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        length = math.hypot(x1 - x0, y1 - y0)
        t = 0
        while t < length:
            e = min(t + dash, length)
            d.line((x0 + (x1 - x0) * t / length, y0 + (y1 - y0) * t / length,
                    x0 + (x1 - x0) * e / length, y0 + (y1 - y0) * e / length), fill=color, width=width)
            t += dash + gap


def line_map(m, w, h, pad=30):
    img = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    X = lambda v: pad + v * w
    Y = lambda v: pad + v * h
    # 길: 양쪽 가장자리만 흰 선으로. 세로길과 만나는 곳은 끊어 교차로처럼 보이게 한다.
    roads = m["roads"]
    horiz = [r for r in roads if (r[2] - r[0]) > (r[3] - r[1])]
    vert = [r for r in roads if r not in horiz]
    bottom = max((r[3] for r in horiz), default=1)
    for x0, y0, x1, y1 in horiz:
        joins = [v for v in vert if v[0] - 0.02 <= x1 <= v[2] + 0.02]
        end = joins[0][0] if joins else x1
        d.line((X(x0), Y(y0), X(end), Y(y0)), fill=SOFT, width=3)
        last = y1 == bottom and joins
        d.line((X(x0), Y(y1), X(joins[0][2] if last else end), Y(y1)), fill=SOFT, width=3)
    for x0, y0, x1, y1 in vert:
        y1 = min(y1, bottom)
        gaps = sorted((r[1], r[3]) for r in horiz if x0 - 0.02 <= r[2] <= x1 + 0.02)
        y = y0
        for g0, g1 in gaps:
            d.line((X(x0), Y(y), X(x0), Y(g0)), fill=SOFT, width=3)
            y = g1
        if y < y1 and not (gaps and gaps[-1][1] >= y1):
            d.line((X(x0), Y(y), X(x0), Y(y1)), fill=SOFT, width=3)
        d.line((X(x1), Y(y0), X(x1), Y(y1)), fill=SOFT, width=3)
    # 건물: 흰 테두리, 어시장은 굵게
    for b in m["blocks"]:
        x0, y0, x1, y1 = b["box"]
        main = b.get("main")
        d.rounded_rectangle((X(x0), Y(y0), X(x1), Y(y1)), radius=14,
                            outline=WHITE if main or b.get("dark") else SOFT, width=6 if main else 3)
        f = pret("Bold" if main else "Medium", b.get("size", 34))
        lines = [l for l in b["label"].split("\n") if l]
        cy = Y(b["label_y"]) if b.get("label_y") else (Y(y0) + Y(y1)) / 2
        ty = cy - len(lines) * f.size * 0.62
        for line in lines:
            d.text(((X(x0) + X(x1)) / 2 - f.getlength(line) / 2, ty), line, font=f,
                   fill=WHITE if main or b.get("dark") else SOFT)
            ty += f.size * 1.25
    # 걷는 길: 노란 점선 + 화살표
    pts = [(X(a), Y(b)) for a, b in m["route"]]
    dashed(d, pts, YELLOW, 10)
    (ax, ay), (bx, by) = pts[-2], pts[-1]
    ang = math.atan2(by - ay, bx - ax)
    tip = (bx + 16 * math.cos(ang), by + 16 * math.sin(ang))
    l = (bx - 28 * math.cos(ang - 0.5), by - 28 * math.sin(ang - 0.5))
    r = (bx - 28 * math.cos(ang + 0.5), by - 28 * math.sin(ang + 0.5))
    d.polygon([tip, l, r], fill=YELLOW)
    # 주차장 P: 노란 원
    px, py = X(m["parking"][0]), Y(m["parking"][1])
    d.ellipse((px - 42, py - 42, px + 42, py + 42), fill=YELLOW)
    fp = pret("Black", 54)
    d.text((px - fp.getlength("P") / 2, py - 34), "P", font=fp, fill=(30, 30, 30, 255))
    # 5번 출구: 빨간 도장
    ex, ey = X(m["exit"][0]), Y(m["exit"][1])
    fs = pret("Black", 30)
    bw, bh = 104, 92
    d.rounded_rectangle((ex - bw / 2, ey - bh / 2, ex + bw / 2, ey + bh / 2), radius=12, fill=RED)
    for i, t in enumerate(("5번", "출구")):
        d.text((ex - fs.getlength(t) / 2, ey - 38 + i * 38), t, font=fs, fill=WHITE)
    # 정현상회 위치: 노란 핀 + 이름표
    if m.get("shop"):
        sx, sy = X(m["shop"]["at"][0]), Y(m["shop"]["at"][1])
        r = 26
        d.ellipse((sx - r, sy - r - 30, sx + r, sy + r - 30), fill=YELLOW)
        d.polygon([(sx - 20, sy - 14), (sx + 20, sy - 14), (sx, sy + 18)], fill=YELLOW)
        d.ellipse((sx - 10, sy - 40, sx + 10, sy - 20), fill=(30, 30, 30, 255))
        fl = pret("Black", 34)
        lab = m["shop"]["label"]
        lw = fl.getlength(lab)
        d.rounded_rectangle((sx + 36, sy - 52, sx + 36 + lw + 28, sy), radius=10, fill=YELLOW)
        d.text((sx + 50, sy - 48), lab, font=fl, fill=(30, 30, 30, 255))
    # 안내 문구: {강조}는 노랑
    for note in m.get("notes", []):
        nx, ny = X(note["at"][0]), Y(note["at"][1])
        f = pret(note.get("weight", "Bold"), note.get("size", 32))
        for line in note["text"].split("\n"):
            x = nx
            for text, hot in parse_marked(line):
                d.text((x, ny), text, font=f, fill=YELLOW if hot else WHITE)
                x += f.getlength(text)
            ny += f.size * 1.35
    return img


def main(spec, out, style="paper"):
    m = next(s["map"] for s in json.loads(Path(spec).read_text())["slides"] if s.get("layout") == "map")
    w, h, pad = 844, 900, 28
    if style == "line":
        line_map(m, w, h, pad).save(out)
        return
    card = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (*hj.PAPER, 255))
    hj.draw_map(card, ImageDraw.Draw(card), m, pad, pad, w, h)
    card.save(out)


if __name__ == "__main__":
    main(*sys.argv[1:4])
