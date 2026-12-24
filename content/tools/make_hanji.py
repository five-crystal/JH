"""정현상회 고정 안내 캐러셀 (빛바랜 종이 카드 · 이중 테두리 · 세로쓰기 제목).

사용법:
    python3 content/tools/make_hanji.py content/2026-12-24_pinned/directions.json

슬라이드 layout:
  cover : 왼쪽 세로 부제 · 가운데 큰 세로 제목 · 오른쪽 사진(테이프 라벨) → 표지
  stack : 번호·제목·설명 아래 사진 (기본값)
  phone : 번호·제목 아래 전화번호 판, 그 아래 사진
  text  : 사진 없이 목록(list)·문자 말풍선(bubble)·전화번호
문구 안의 {중괄호}는 낙관 빨강으로 칠해진다.
"""

import json
import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

from make_notice import BRAND, cover, parse_marked, plain, pret, song

W, H = 1080, 1350
OUTER = (66, 48, 36)       # 바깥 바탕(짙은 고동색)
PAPER = (240, 231, 212)    # 빛바랜 종이
LINE = (112, 78, 52)       # 테두리 선
INK = (58, 40, 28)         # 본문 글씨(먹 고동)
SOFT = (116, 96, 78)
SEAL = (179, 38, 30)
LIGHT = (250, 246, 236)

CARD = (36, 36, W - 36, H - 36)
FRAME = (78, 78, W - 78, H - 78)
L, R = FRAME[0] + 40, FRAME[2] - 40  # 본문 좌우 경계


def textured(size, color, amount, seed, blobs=True):
    rnd = random.Random(seed)
    img = Image.new("RGB", size, color)
    n = Image.effect_noise((size[0] // 3, size[1] // 3), 22).resize(size, Image.BICUBIC)
    darker = tuple(max(0, c - 22) for c in color)
    img = Image.composite(Image.new("RGB", size, darker), img, n.point(lambda v: max(0, v - 120) * amount // 10))
    if blobs:  # 오래된 종이 얼룩
        stain = Image.new("L", size, 0)
        d = ImageDraw.Draw(stain)
        for _ in range(7):
            x, y, r = rnd.randrange(size[0]), rnd.randrange(size[1]), rnd.randint(80, 240)
            d.ellipse((x - r, y - r, x + r, y + r), fill=rnd.randint(14, 30))
        stain = stain.filter(ImageFilter.GaussianBlur(70))
        img = Image.composite(Image.new("RGB", size, (214, 196, 166)), img, stain)
    return img


def torn_mask(w, h, amp, seed, step=7):
    """가장자리가 찢어진 종이 모양 마스크."""
    rnd = random.Random(seed)
    j = lambda: rnd.uniform(0, amp)
    pts = [(x, j()) for x in range(0, w, step)]
    pts += [(w - j(), y) for y in range(0, h, step)]
    pts += [(x, h - j()) for x in range(w, 0, -step)]
    pts += [(j(), y) for y in range(h, 0, -step)]
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).polygon(pts, fill=255)
    return m.filter(ImageFilter.GaussianBlur(0.7))


def paste_with_shadow(canvas, img, xy, blur=12, alpha=90, off=(6, 10)):
    shadow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    shadow.paste((30, 20, 12, alpha), mask=img.split()[3])
    shadow = shadow.filter(ImageFilter.GaussianBlur(blur))
    canvas.alpha_composite(shadow, (xy[0] + off[0], xy[1] + off[1]))
    canvas.alpha_composite(img, xy)


def frame(d):
    """이중 테두리와 모서리의 회(回)자 문양."""
    x0, y0, x1, y1 = FRAME
    d.rectangle((x0, y0, x1, y1), outline=LINE, width=4)
    d.rectangle((x0 + 12, y0 + 12, x1 - 12, y1 - 12), outline=LINE, width=2)
    s = 54
    for cx, cy, sx, sy in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        bx0, by0 = cx, cy
        bx1, by1 = cx + sx * s, cy + sy * s
        box = (min(bx0, bx1), min(by0, by1), max(bx0, bx1), max(by0, by1))
        d.rectangle(box, fill=PAPER, outline=LINE, width=4)
        ix0, iy0, ix1, iy1 = box[0] + 12, box[1] + 12, box[2] - 12, box[3] - 12
        d.rectangle((ix0, iy0, ix1, iy1), outline=LINE, width=3)
        d.rectangle((ix0 + 9, iy0 + 9, ix1 - 9, iy1 - 9), fill=LINE)


def vertical(d, cx, y, text, f, color=INK, gap=1.06):
    """세로쓰기. 공백은 반 칸, {강조}는 빨강."""
    for part, hot in parse_marked(text):
        for ch in part:
            if ch == " ":
                y += int(f.size * 0.45)
                continue
            d.text((cx - f.getlength(ch) / 2, y), ch, font=f, fill=SEAL if hot else color)
            y += int(f.size * gap)
    return y


def rich(d, x, y, text, f, color=INK, gap=1.25, center_w=None):
    for line in text.split("\n"):
        lx = x if center_w is None else x + (center_w - f.getlength(plain(line))) / 2
        for part, hot in parse_marked(line):
            d.text((lx, y), part, font=f, fill=SEAL if hot else color)
            lx += f.getlength(part)
        y += int(f.size * gap)
    return y


def tape(canvas, cx, cy, text, angle):
    f = pret("Bold", 34)
    w, h = int(f.getlength(text)) + 60, 66
    t = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    m = torn_mask(w, h, 5, seed=len(text), step=5)
    body = Image.new("RGBA", (w, h), (*LIGHT, 235))
    t.paste(body, mask=m)
    ImageDraw.Draw(t).text((30, 12), text, font=f, fill=INK)
    t = t.rotate(angle, resample=Image.BICUBIC, expand=True)
    paste_with_shadow(canvas, t, (int(cx - t.width / 2), int(cy - t.height / 2)), blur=6, alpha=60, off=(3, 5))


def photo(canvas, path, box, fx, fy, tilt, seed, label=None):
    """흰 테두리가 찢어진 옛 사진 + 테이프 라벨."""
    x, y, w, h = box
    mat = 16
    ph = cover(Image.open(path).convert("RGB"), w - 2 * mat, h - 2 * mat, fx, fy)
    card = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    card.paste(Image.new("RGBA", (w, h), (*LIGHT, 255)), mask=torn_mask(w, h, 6, seed))
    card.paste(ph, (mat, mat))
    card = card.rotate(tilt, resample=Image.BICUBIC, expand=True)
    paste_with_shadow(canvas, card, (x - (card.width - w) // 2, y - (card.height - h) // 2))
    if label:
        tape(canvas, x + w - 90 - len(label) * 12, y + 4, label, angle=4 if tilt <= 0 else -4)


def seal(canvas, x, y, n, size=84):
    st = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(st)
    d.rounded_rectangle((0, 0, size - 1, size - 1), radius=10, fill=SEAL)
    d.rounded_rectangle((6, 6, size - 7, size - 7), radius=7, outline=PAPER, width=2)
    f = song(int(size * 0.62))
    d.text(((size - f.getlength(str(n))) / 2, size * 0.12), str(n), font=f, fill=PAPER)
    canvas.alpha_composite(st.rotate(-4, resample=Image.BICUBIC, expand=True), (x, y))


def logo(canvas, cx, y, width):
    lg = Image.open(BRAND / "logo_horizontal_ink.png").convert("RGBA")
    lg = lg.resize((width, round(lg.height * width / lg.width)), Image.LANCZOS)
    canvas.alpha_composite(lg, (int(cx - width / 2), y))
    return y + lg.height


def base(seed):
    canvas = textured((W, H), OUTER, 8, seed, blobs=False).convert("RGBA")
    pw, ph = CARD[2] - CARD[0], CARD[3] - CARD[1]
    paper = textured((pw, ph), PAPER, 6, seed).convert("RGBA")
    card = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    card.paste(paper, mask=torn_mask(pw, ph, 9, seed + 7, step=6))
    paste_with_shadow(canvas, card, CARD[:2], blur=16, alpha=150, off=(0, 8))
    d = ImageDraw.Draw(canvas)
    frame(d)
    return canvas, d


def bottom_line(d, text, page, total):
    f = pret("Medium", 27)  # 송명체에는 가운뎃점(·)이 없어 본문 글꼴 사용
    y = FRAME[3] - 78
    d.text(((W - f.getlength(text)) / 2, y), text, font=f, fill=SOFT)
    pf = pret("SemiBold", 26)
    t = f"{page} / {total}"
    d.text((FRAME[2] - 76 - pf.getlength(t), FRAME[1] + 22), t, font=pf, fill=SOFT)
    if page < total:
        nf = pret("Bold", 26)
        d.text((R - nf.getlength("넘겨보기 →"), y + 2), "넘겨보기 →", font=nf, fill=SEAL)


def stamp(canvas, cx, cy, text, size=130):
    """낙관처럼 찍은 빨간 도장 글씨."""
    st = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(st)
    d.rectangle((0, 0, size - 1, size - 1), fill=SEAL)
    d.rectangle((7, 7, size - 8, size - 8), outline=PAPER, width=3)
    lines = text.split("\n")
    f = song(int(size * 0.3))
    y = (size - len(lines) * f.size * 1.1) / 2
    for line in lines:
        d.text(((size - f.getlength(line)) / 2, y), line, font=f, fill=PAPER)
        y += f.size * 1.1
    st = st.rotate(-5, resample=Image.BICUBIC, expand=True)
    canvas.alpha_composite(st, (int(cx - st.width / 2), int(cy - st.height / 2)))


def dashed(d, pts, color, width, dash=26, gap=16):
    """꺾인 선을 점선으로 그린다."""
    import math
    on, left = True, dash
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        seg = math.hypot(x1 - x0, y1 - y0)
        pos = 0
        while pos < seg:
            step = min(left, seg - pos)
            if on:
                t0, t1 = pos / seg, (pos + step) / seg
                d.line((x0 + (x1 - x0) * t0, y0 + (y1 - y0) * t0,
                        x0 + (x1 - x0) * t1, y0 + (y1 - y0) * t1), fill=color, width=width)
            pos += step
            left -= step
            if left <= 0:
                on = not on
                left = dash if on else gap


def draw_map(canvas, d, m, ox, oy, w, h):
    """손으로 그린 듯한 약도. JSON 좌표는 지도 상자 안의 0~1 비율."""
    X = lambda v: ox + v * w
    Y = lambda v: oy + v * h
    road = (228, 216, 194)
    d.rectangle((X(0), Y(0), X(1), Y(1)), fill=(236, 226, 205))
    for r in m["roads"]:
        x0, y0, x1, y1 = r
        d.rectangle((X(x0), Y(y0), X(x1), Y(y1)), fill=road)
        horiz = (x1 - x0) > (y1 - y0)
        if horiz:
            d.line((X(x0), Y(y0), X(x1), Y(y0)), fill=(190, 168, 136), width=2)
            d.line((X(x0), Y(y1), X(x1), Y(y1)), fill=(190, 168, 136), width=2)
        else:
            d.line((X(x0), Y(y0), X(x0), Y(y1)), fill=(190, 168, 136), width=2)
            d.line((X(x1), Y(y0), X(x1), Y(y1)), fill=(190, 168, 136), width=2)
    for b in m["blocks"]:
        x0, y0, x1, y1 = b["box"]
        main = b.get("main")
        d.rectangle((X(x0), Y(y0), X(x1), Y(y1)), fill=(222, 204, 172) if main else (232, 221, 199),
                    outline=LINE, width=4 if main else 2)
        f = song(b.get("size", 34))
        lines = b["label"].split("\n")
        ty = (Y(y0) + Y(y1)) / 2 - len(lines) * f.size * 0.62
        for line in lines:
            d.text(((X(x0) + X(x1)) / 2 - f.getlength(line) / 2, ty), line, font=f,
                   fill=INK if main or b.get("dark") else SOFT)
            ty += f.size * 1.25
    pts = [(X(a), Y(b)) for a, b in m["route"]]
    dashed(d, pts, SEAL, 9)
    (ax, ay), (bx, by) = pts[-2], pts[-1]
    import math
    ang = math.atan2(by - ay, bx - ax)
    tip = (bx + 14 * math.cos(ang), by + 14 * math.sin(ang))
    l = (bx - 26 * math.cos(ang - 0.5), by - 26 * math.sin(ang - 0.5))
    r = (bx - 26 * math.cos(ang + 0.5), by - 26 * math.sin(ang + 0.5))
    d.polygon([tip, l, r], fill=SEAL)
    px, py = X(m["parking"][0]), Y(m["parking"][1])
    d.ellipse((px - 40, py - 40, px + 40, py + 40), fill=INK)
    fp = pret("Black", 52)
    d.text((px - fp.getlength("P") / 2, py - 32), "P", font=fp, fill=LIGHT)
    ex, ey = X(m["exit"][0]), Y(m["exit"][1])
    stamp(canvas, ex, ey, "5번\n출구", size=96)
    for note in m.get("notes", []):
        nx, ny = X(note["at"][0]), Y(note["at"][1])
        rich(d, nx, ny, note["text"], pret(note.get("weight", "Bold"), note.get("size", 32)),
             color=INK, gap=1.35)


def render(s, page, total, foot):
    if s.get("raw"):  # 꾸밈 없는 원본 사진(4:5로 자르기만)
        return cover(Image.open(s["raw"]).convert("RGB"), W, H, s.get("focus_x", .5),
                     s.get("focus_y", .5)).convert("RGBA")
    canvas, d = base(page * 13)

    if s.get("layout") == "cover_text":
        top, bot = FRAME[1] + 70, FRAME[3] - 70
        c1, c2 = FRAME[0] + 290, FRAME[2] - 290
        for x in (c1, c2):
            d.line((x, top, x, bot), fill=LINE, width=2)
            d.line((x + 8, top, x + 8, bot), fill=LINE, width=1)
        n = len(plain(s["title"]).replace(" ", ""))
        size = min(230, int((bot - top - 60) / (n * 1.04)))
        h = n * int(size * 1.04)
        vertical(d, (c1 + c2) / 2 + 4, top + (bot - top - h) / 2, s["title"], song(size), gap=1.04)
        lx, rx = (FRAME[0] + c1) / 2 + 4, (c2 + FRAME[2]) / 2 + 4
        vertical(d, lx, top + 60, s["side"], song(58))
        logo(canvas, lx, bot - 120, 190)
        vertical(d, rx, top + 60, s["side2"], song(58))
        stamp(canvas, rx, bot - 110, s["stamp"])
        pf = pret("SemiBold", 26)
        t = f"{page} / {total}"
        d.text((FRAME[2] - 76 - pf.getlength(t), FRAME[1] + 22), t, font=pf, fill=SOFT)
        return canvas
    tilt = s.get("tilt", -1.5 if page % 2 else 1.2)

    if s.get("layout") == "cover":
        top, bot = FRAME[1] + 60, FRAME[3] - 60
        c1, c2 = FRAME[0] + 190, FRAME[0] + 430  # 세로 구분선
        for x in (c1, c2):
            d.line((x, top, x, bot), fill=LINE, width=2)
            d.line((x + 8, top, x + 8, bot), fill=LINE, width=1)
        vertical(d, (FRAME[0] + c1) / 2 + 4, top + 50, s["side"], song(60))
        logo(canvas, (FRAME[0] + c1) / 2 + 4, bot - 150, 150)
        n = len(plain(s["title"]).replace(" ", ""))
        size = min(200, int((bot - top - 80) / (n * 1.04)))
        vertical(d, (c1 + c2) / 2 + 4, top + 40, s["title"], song(size), gap=1.04)
        px, pw = c2 + 44, R - c2 - 44
        photo(canvas, s["photo"], (px, top + 70, pw, 640), s.get("focus_x", .5), s.get("focus_y", .5),
              tilt, page, s.get("label"))
        y = top + 770
        y = rich(d, px, y, s["headline"], pret("ExtraBold", 46), gap=1.3) + 14
        if s.get("sub"):
            rich(d, px, y, s["sub"], pret("Medium", 32), color=SOFT, gap=1.45)
        bottom_line(d, "", page, total)
        return canvas

    layout = s.get("layout", "stack")
    top, bot = FRAME[1] + 70, FRAME[3] - 110
    target, layer = canvas, None
    if layout == "text":
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        target, d = layer, ImageDraw.Draw(layer)
    y = top
    if s.get("step"):
        seal(target, L - 4, y - 6, s["step"])
        d.text((L + 108, y + 18), s["kicker"], font=pret("Bold", 36), fill=SEAL)
        y += 120
    elif s.get("kicker"):
        d.text((L, y), s["kicker"], font=pret("Bold", 36), fill=SEAL)
        y += 64
    y = rich(d, L, y, s["headline"], song(s.get("headline_size", 74)), gap=1.22) + 10
    if s.get("sub"):
        y = rich(d, L, y, s["sub"], pret("Medium", 35), color=SOFT, gap=1.45) + 6

    if layout == "phone":
        y += 24
        d.rectangle((L, y, R, y + 160), fill=INK)
        d.rectangle((L + 8, y + 8, R - 8, y + 152), outline=(196, 168, 128), width=2)
        d.text((L + 40, y + 26), "전화 · 문자 예약", font=pret("SemiBold", 28), fill=(214, 192, 158))
        d.text((L + 36, y + 58), s["phone"], font=pret("Black", 84), fill=LIGHT)
        y += 200

    if layout == "text":
        y += 30
        if s.get("phone_box"):
            d.rectangle((L, y, R, y + 170), fill=INK)
            d.rectangle((L + 8, y + 8, R - 8, y + 162), outline=(196, 168, 128), width=2)
            d.text((L + 40, y + 28), "전화 · 문자 예약", font=pret("SemiBold", 30), fill=(214, 192, 158))
            d.text((L + 36, y + 62), s["phone_box"], font=pret("Black", 88), fill=LIGHT)
            y += 220
            if s.get("note"):
                y = rich(d, L, y, s["note"], pret("SemiBold", 40), gap=1.5)
        if s.get("search"):  # 앱 검색창 모양
            d.rounded_rectangle((L, y, R, y + 110), radius=55, fill=LIGHT, outline=LINE, width=3)
            d.ellipse((L + 44, y + 30, L + 84, y + 70), outline=INK, width=6)
            d.line((L + 78, y + 64, L + 96, y + 82), fill=INK, width=7)
            d.text((L + 124, y + 24), s["search"], font=pret("Bold", 52), fill=INK)
            y += 140
        if s.get("chips"):
            fc, cx = pret("Bold", 38), L
            for chip in s["chips"]:
                tw = fc.getlength(chip)
                d.rectangle((cx, y, cx + tw + 44, y + 68), outline=LINE, width=3)
                d.text((cx + 22, y + 12), chip, font=fc, fill=INK)
                cx += tw + 64
            y += 116
        if s.get("bubble"):
            fb = pret("Medium", 48)
            lines = s["bubble"].split("\n")
            bw = max(fb.getlength(l) for l in lines) + 96
            bh = len(lines) * int(fb.size * 1.5) + 66
            bx = R - bw
            d.text((bx, y), s.get("bubble_label", "문자 예시"), font=pret("SemiBold", 28), fill=SOFT)
            y += 48
            d.rounded_rectangle((bx, y, bx + bw, y + bh), radius=36, fill=LIGHT, outline=LINE, width=3)
            tail = [(bx + bw - 90, y + bh - 3), (bx + bw - 10, y + bh + 40), (bx + bw - 44, y + bh - 3)]
            d.polygon(tail, fill=LIGHT)
            d.line(tail, fill=LINE, width=3, joint="curve")
            rich(d, bx + 48, y + 34, s["bubble"], fb, gap=1.5)
            y += bh + 70
        if s.get("list"):
            fl = pret("SemiBold", s.get("list_size", 48))
            for i, item in enumerate(s["list"], 1):
                seal(target, L - 4, y - 4, i, size=70)
                rich(d, L + 104, y + 4, item, fl)
                y += s.get("list_gap", 104)
                for x in range(L, R, 18):  # 점선 구분
                    d.line((x, y - 14, x + 8, y - 14), fill=(190, 168, 140), width=2)
                y += 22
        if s.get("tip"):  # 목록 아래 작은 덧붙임 한 줄
            ft = pret("Bold", 34)
            d.text((L, y + 4), "TIP", font=ft, fill=SEAL)
            rich(d, L + ft.getlength("TIP") + 18, y + 4, s["tip"], pret("Medium", 34), color=SOFT)
            y += 70
        if s.get("phone"):
            y += 16
            d.text((L, y), s.get("phone_label", "궁금하면 편하게 전화 주세요"), font=pret("Medium", 34), fill=SOFT)
            d.text((L, y + 50), s["phone"], font=pret("Black", 94), fill=INK)
            y += 50 + 110
        canvas.alpha_composite(layer, (0, max(0, (bot - top - (y - top)) // 2)))
        d = ImageDraw.Draw(canvas)
    elif layout == "map":
        draw_map(canvas, d, s["map"], L, y + 20, R - L, bot - y - 30)
    elif s.get("photo"):
        y += 20
        photo(canvas, s["photo"], (L + 10, y, R - L - 20, bot - y - 10), s.get("focus_x", .5),
              s.get("focus_y", .5), tilt, page, s.get("label"))

    bottom_line(d, foot, page, total)
    return canvas


def main(spec_path):
    spec_path = Path(spec_path)
    spec = json.loads(spec_path.read_text())
    base_dir = spec_path.parent
    out = base_dir / spec["output_dir"]
    out.mkdir(parents=True, exist_ok=True)
    slides = spec["slides"]
    for i, s in enumerate(slides, 1):
        if s.get("photo"):
            s["photo"] = str(base_dir / s["photo"])
        render(s, i, len(slides), spec["footer"]).convert("RGB").save(out / f"{i:02d}.png")
        print(out / f"{i:02d}.png")


if __name__ == "__main__":
    main(sys.argv[1])
