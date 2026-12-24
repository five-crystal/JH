"""정현상회 안내문 스타일 캐러셀 생성기 (한지 바탕 · 먹 글씨 · 낙관 번호).

사용법:
    python3 content/tools/make_notice.py content/2026-12-24_pinned/directions.json

홍보용 make_carousel.py(사진을 꽉 채운 디자인)와 구분되도록,
고정 안내 게시물은 밝은 한지 바탕에 사진을 액자처럼 놓는다.
문구 안의 {중괄호}는 낙관 빨강으로 칠해진다.

슬라이드 layout:
  split : 왼쪽 글(붓글씨 제목), 오른쪽 세로 사진 액자 → 표지용
  stack : 위에 번호·제목·설명, 아래 사진 액자 (기본값)
  phone : 번호·제목 아래 먹색 전화번호 판, 그 아래 사진
  text  : 사진 없이 목록(list)이나 문자 말풍선(bubble)
"""

import json
import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1350
M = 80  # 좌우 여백
TOOLS = Path(__file__).parent
FONT_DIR = TOOLS / "fonts"
BRAND = TOOLS.parent / "brand"

HANJI = (243, 237, 226)
INK = (29, 29, 29)
INK_SOFT = (88, 80, 70)
SEAL = (179, 38, 30)
PAPER = (252, 250, 245)


def pret(weight, size):
    return ImageFont.truetype(str(FONT_DIR / f"Pretendard-{weight}.otf"), size)


def brush(size):
    return ImageFont.truetype(str(FONT_DIR / "EastSeaDokdo-Regular.ttf"), size)


def song(size):
    return ImageFont.truetype(str(FONT_DIR / "SongMyung-Regular.ttf"), size)


def hanji_background(seed):
    """한지 느낌: 아주 옅은 얼룩과 섬유 결."""
    rnd = random.Random(seed)
    bg = Image.new("RGB", (W, H), HANJI)
    noise = Image.effect_noise((W // 4, H // 4), 18).resize((W, H), Image.BICUBIC)
    bg = Image.composite(Image.new("RGB", (W, H), (232, 224, 210)), bg,
                         noise.point(lambda v: max(0, v - 128) // 3))
    d = ImageDraw.Draw(bg)
    for _ in range(260):
        x, y = rnd.randrange(W), rnd.randrange(H)
        dx, dy = rnd.randint(-40, 40), rnd.randint(-14, 14)
        d.line((x, y, x + dx, y + dy), fill=(226, 217, 201), width=1)
    return bg


def parse_marked(line):
    parts, buf, hot = [], "", False
    for ch in line:
        if ch in "{}":
            if buf:
                parts.append((buf, hot))
            buf, hot = "", ch == "{"
        else:
            buf += ch
    if buf:
        parts.append((buf, hot))
    return parts


def plain(text):
    return text.replace("{", "").replace("}", "")


def fit(make_font, size, lines, max_w):
    """가장 긴 줄이 max_w 안에 들어올 때까지 글씨 크기를 줄인다."""
    while size > 20:
        f = make_font(size)
        if max(f.getlength(plain(l)) for l in lines) <= max_w:
            return f
        size -= 4
    return make_font(size)


def rich(draw, x, y, text, f, color=INK, hot=SEAL, gap=1.18, align="left", max_w=None):
    """여러 줄 글씨를 쓰고 마지막 y를 돌려준다."""
    lines = text.split("\n")
    lh = int(f.size * gap)
    for line in lines:
        lx = x
        if align == "center":
            lx = x + (max_w - f.getlength(plain(line))) / 2
        for part, is_hot in parse_marked(line):
            draw.text((lx, y), part, font=f, fill=hot if is_hot else color)
            lx += f.getlength(part)
        y += lh
    return y


def cover(img, w, h, fx=0.5, fy=0.5):
    s = max(w / img.width, h / img.height)
    img = img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS)
    left = min(max(round(img.width * fx - w / 2), 0), img.width - w)
    top = min(max(round(img.height * fy - h / 2), 0), img.height - h)
    return img.crop((left, top, left + w, top + h))


def framed_photo(canvas, path, box, fx, fy, tilt):
    """흰 여백 액자 + 그림자 + 살짝 기울인 사진."""
    x, y, w, h = box
    mat = 16
    photo = cover(Image.open(path).convert("RGB"), w - 2 * mat, h - 2 * mat, fx, fy)
    card = Image.new("RGBA", (w, h), (*PAPER, 255))
    card.paste(photo, (mat, mat))
    ImageDraw.Draw(card).rectangle((0, 0, w - 1, h - 1), outline=(214, 205, 190), width=2)
    card = card.rotate(tilt, resample=Image.BICUBIC, expand=True)
    shadow = Image.new("RGBA", card.size, (0, 0, 0, 0))
    shadow.paste((40, 30, 20, 70), mask=card.split()[3])
    shadow = shadow.filter(ImageFilter.GaussianBlur(14))
    ox = x - (card.width - w) // 2
    oy = y - (card.height - h) // 2
    canvas.alpha_composite(shadow, (ox + 6, oy + 12))
    canvas.alpha_composite(card, (ox, oy))


def seal_number(canvas, x, y, n, size=92):
    """낙관 도장 모양 번호."""
    stamp = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(stamp)
    d.rounded_rectangle((0, 0, size - 1, size - 1), radius=12, fill=SEAL)
    d.rounded_rectangle((6, 6, size - 7, size - 7), radius=8, outline=HANJI, width=2)
    f = song(int(size * 0.62))
    t = str(n)
    d.text(((size - f.getlength(t)) / 2, size * 0.13), t, font=f, fill=HANJI)
    stamp = stamp.rotate(-4, resample=Image.BICUBIC, expand=True)
    canvas.alpha_composite(stamp, (x, y))


def header(canvas, page, total):
    logo = Image.open(BRAND / "logo_horizontal_ink.png").convert("RGBA")
    lw = 250
    logo = logo.resize((lw, round(logo.height * lw / logo.width)), Image.LANCZOS)
    canvas.alpha_composite(logo, (M - 6, 58))
    d = ImageDraw.Draw(canvas)
    f = pret("SemiBold", 30)
    t = f"{page} / {total}"
    d.text((W - M - f.getlength(t), 84), t, font=f, fill=INK_SOFT)


def footer(canvas, text, more):
    d = ImageDraw.Draw(canvas)
    y = H - 92
    d.line((M, y - 22, W - M, y - 22), fill=(200, 190, 174), width=2)
    f = pret("Medium", 27)
    d.text((M, y), text, font=f, fill=INK_SOFT)
    if more:
        f2 = pret("Bold", 28)
        t = "넘겨보기 →"
        d.text((W - M - f2.getlength(t), y - 1), t, font=f2, fill=SEAL)


def label(draw, x, y, text):
    f = pret("Bold", 36)
    draw.text((x, y), text, font=f, fill=SEAL)


def render(slide, page, total, footer_text, seed):
    canvas = hanji_background(seed).convert("RGBA")
    d = ImageDraw.Draw(canvas)
    header(canvas, page, total)
    layout = slide.get("layout", "stack")
    tilt = slide.get("tilt", -1.2 if page % 2 else 1.0)
    bottom = H - 150

    if layout == "split":
        col = 450
        y = 300
        if slide.get("kicker"):
            label(d, M, y, slide["kicker"])
            y += 64
        title = slide["title"].split("\n")
        f = fit(brush, 190, title, col)
        y = rich(d, M, y, slide["title"], f, gap=0.9) + 40
        d.line((M, y, M + 90, y), fill=SEAL, width=6)
        y += 44
        y = rich(d, M, y, slide["headline"], fit(lambda s: pret("ExtraBold", s), 56,
                 slide["headline"].split("\n"), col)) + 26
        if slide.get("sub"):
            rich(d, M, y, slide["sub"], pret("Medium", 33), color=INK_SOFT, gap=1.45)
        framed_photo(canvas, slide["photo"], (W - M - 430, 250, 430, bottom - 270),
                     slide.get("focus_x", 0.5), slide.get("focus_y", 0.5), tilt)
        return canvas

    top = 230
    if layout == "text":
        # 글만 있는 장은 따로 그린 뒤 세로 가운데로 옮긴다
        page_canvas, canvas = canvas, Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(canvas)
    y = top
    if slide.get("step"):
        seal_number(canvas, M - 4, y - 4, slide["step"])
        if slide.get("kicker"):
            label(d, M + 120, y + 26, slide["kicker"])
        y += 124
    elif slide.get("kicker"):
        label(d, M, y, slide["kicker"])
        y += 62
    hl = slide["headline"].split("\n")
    y = rich(d, M, y, slide["headline"], fit(lambda s: pret("ExtraBold", s),
             slide.get("headline_size", 72), hl, W - 2 * M), gap=1.2) + 14
    if slide.get("sub"):
        y = rich(d, M, y, slide["sub"], pret("Medium", 36), color=INK_SOFT, gap=1.45) + 10

    if layout == "phone":
        y += 16
        box_h = 170
        d.rounded_rectangle((M, y, W - M, y + box_h), radius=22, fill=INK)
        fsmall = pret("SemiBold", 30)
        d.text((M + 44, y + 24), "전화 · 문자 예약", font=fsmall, fill=(214, 200, 176))
        fnum = pret("Black", 92)
        num = slide["phone"]
        d.text((M + 40, y + 60), num, font=fnum, fill=HANJI)
        y += box_h + 40

    if layout == "text":
        y += 20
        if slide.get("chips"):
            fc = pret("Bold", 38)
            cx = M
            for chip in slide["chips"]:
                tw = fc.getlength(chip)
                if cx + tw + 48 > W - M:
                    cx, y = M, y + 82
                d.rounded_rectangle((cx, y, cx + tw + 48, y + 70), radius=35,
                                    outline=INK, width=3)
                d.text((cx + 24, y + 13), chip, font=fc, fill=INK)
                cx += tw + 64
            y += 110
        if slide.get("bubble"):
            fb = pret("Medium", 50)
            lines = slide["bubble"].split("\n")
            bw = max(fb.getlength(l) for l in lines) + 96
            bh = len(lines) * int(fb.size * 1.5) + 70
            bx = W - M - bw
            d.text((bx, y), slide.get("bubble_label", "문자 예시"), font=pret("SemiBold", 28),
                   fill=INK_SOFT)
            y += 48
            d.rounded_rectangle((bx, y, bx + bw, y + bh), radius=36, fill=PAPER,
                                outline=INK, width=3)
            tail = [(bx + bw - 90, y + bh - 3), (bx + bw - 10, y + bh + 40), (bx + bw - 44, y + bh - 3)]
            d.polygon(tail, fill=PAPER)
            d.line([tail[0], tail[1], tail[2]], fill=INK, width=3, joint="curve")
            rich(d, bx + 48, y + 36, slide["bubble"], fb, gap=1.5)
            y += bh + 60
        if slide.get("list"):
            fl = pret("SemiBold", 50)
            for i, item in enumerate(slide["list"], 1):
                seal_number(canvas, M - 4, y - 6, i, size=72)
                rich(d, M + 108, y, item, fl)
                y += 124
        if slide.get("phone"):
            y += 20
            d.line((M, y, W - M, y), fill=(200, 190, 174), width=2)
            y += 36
            d.text((M, y), "궁금하면 편하게 전화 주세요", font=pret("Medium", 34), fill=INK_SOFT)
            d.text((M, y + 52), slide["phone"], font=pret("Black", 96), fill=INK)
            y += 52 + 110
        shift = max(0, (bottom - top - (y - top)) // 2)
        page_canvas.alpha_composite(canvas, (0, shift))
        return page_canvas

    if slide.get("photo"):
        y += 14
        framed_photo(canvas, slide["photo"], (M + 10, y, W - 2 * M - 20, bottom - y),
                     slide.get("focus_x", 0.5), slide.get("focus_y", 0.5), tilt)
    return canvas


def main(spec_path):
    spec_path = Path(spec_path)
    spec = json.loads(spec_path.read_text())
    base = spec_path.parent
    out = base / spec["output_dir"]
    out.mkdir(parents=True, exist_ok=True)
    slides = spec["slides"]
    for i, slide in enumerate(slides, 1):
        if slide.get("photo"):
            slide["photo"] = str(base / slide["photo"])
        img = render(slide, i, len(slides), spec["footer"], seed=i)
        footer(img, spec["footer"], more=i < len(slides))
        img.convert("RGB").save(out / f"{i:02d}.png")
        print(out / f"{i:02d}.png")


if __name__ == "__main__":
    main(sys.argv[1])
