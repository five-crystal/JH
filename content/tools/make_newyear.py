"""2027 새해 인사 캐러셀(연하장 스타일).

먹색 바탕 · 금색 이중 테두리 · 아치형 사진 창 · 명조 제목.
색은 기존 사진형 캐러셀(먹색, 금빛 강조, 낙관 빨강)과 같아 피드 그리드에서 어울린다.

사용법:
    python3 content/tools/make_newyear.py
결과: content/2027-01-02_newyear/newyear/01~03.png
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageOps

from make_notice import pret, song

ROOT = Path(__file__).parent.parent / "2027-01-02_newyear"
OUT = ROOT / "newyear"
W, H = 1080, 1350
BG = (21, 18, 15)
GOLD = (255, 214, 120)
GOLD_LINE = (196, 160, 92)
CREAM = (243, 237, 226)
SOFT = (190, 180, 165)
RED = (179, 38, 30)


def base(page, total):
    img = Image.new("RGB", (W, H), BG)
    # 가운데가 살짝 밝은 비네팅
    glow = Image.new("L", (W, H), 0)
    ImageDraw.Draw(glow).ellipse((-200, 150, W + 200, H + 50), fill=60)
    glow = glow.filter(ImageFilter.GaussianBlur(160))
    img = Image.composite(Image.new("RGB", (W, H), (52, 42, 32)), img, glow)
    d = ImageDraw.Draw(img)
    d.rectangle((34, 34, W - 34, H - 34), outline=GOLD_LINE, width=3)
    d.rectangle((46, 46, W - 46, H - 46), outline=GOLD_LINE, width=1)
    for cx, cy in ((46, 46), (W - 46, 46), (46, H - 46), (W - 46, H - 46)):  # 모서리 장식
        d.rectangle((cx - 9, cy - 9, cx + 9, cy + 9), fill=BG, outline=GOLD_LINE, width=2)
    f = pret("Bold", 26)
    t = f"{page}/{total}"
    d.text((W - 80 - f.getlength(t), 74), t, font=f, fill=GOLD_LINE)
    return img


def center(d, y, text, f, fill, spacing=0):
    if spacing:
        w = sum(f.getlength(c) for c in text) + spacing * (len(text) - 1)
        x = (W - w) / 2
        for c in text:
            d.text((x, y), c, font=f, fill=fill)
            x += f.getlength(c) + spacing
    else:
        d.text(((W - f.getlength(text)) / 2, y), text, font=f, fill=fill)


def enhance(img, auto=0.5, bright=1.08, contrast=1.05, color=1.06, warm=0.0):
    img = ImageOps.autocontrast(img, cutoff=auto)
    img = ImageEnhance.Brightness(img).enhance(bright)
    img = ImageEnhance.Contrast(img).enhance(contrast)
    img = ImageEnhance.Color(img).enhance(color)
    img = ImageEnhance.Sharpness(img).enhance(1.2)
    if warm:
        r, g, b = img.split()
        r = r.point(lambda v: min(255, round(v * (1 + warm))))
        b = b.point(lambda v: min(255, round(v * (1 - warm))))
        img = Image.merge("RGB", (r, g, b))
    return img


def arch(canvas, path, box, fx=0.5, fy=0.5, zoom=1.0, **kw):
    """위가 둥근 아치 창 안에 사진을 넣고 금색 테두리를 두른다."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    img = enhance(Image.open(path).convert("RGB"), **kw)
    s = max(w / img.width, h / img.height) * zoom
    img = img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS)
    left = min(max(round(img.width * fx - w / 2), 0), img.width - w)
    top = min(max(round(img.height * fy - h / 2), 0), img.height - h)
    img = img.crop((left, top, left + w, top + h))
    r = w // 2
    mask = Image.new("L", (w, h), 0)
    md = ImageDraw.Draw(mask)
    md.ellipse((0, 0, w, 2 * r), fill=255)
    md.rectangle((0, r, w, h), fill=255)
    canvas.paste(img, (x0, y0), mask)
    d = ImageDraw.Draw(canvas)
    g = 14  # 바깥 금색 테두리
    d.arc((x0 - g, y0 - g, x1 + g, y0 + 2 * r + g), 180, 360, fill=GOLD_LINE, width=3)
    d.line((x0 - g, y0 + r, x0 - g, y1 + g), fill=GOLD_LINE, width=3)
    d.line((x1 + g, y0 + r, x1 + g, y1 + g), fill=GOLD_LINE, width=3)
    d.line((x0 - g, y1 + g, x1 + g, y1 + g), fill=GOLD_LINE, width=3)


def ornament(d, y, half=150):
    cx = W / 2
    d.line((cx - half, y, cx - 18, y), fill=GOLD_LINE, width=2)
    d.line((cx + 18, y, cx + half, y), fill=GOLD_LINE, width=2)
    d.polygon([(cx, y - 9), (cx + 9, y), (cx, y + 9), (cx - 9, y)], fill=GOLD)


def pill(d, y, text, f, fg=CREAM, bg=RED):
    w = f.getlength(text)
    d.rounded_rectangle(((W - w) / 2 - 24, y - 8, (W + w) / 2 + 24, y + f.size + 14), radius=12, fill=bg)
    center(d, y, text, f, fg)


def slide1():
    img = base(1, 3)
    d = ImageDraw.Draw(img)
    center(d, 112, "2027 정미년", pret("Bold", 32), GOLD, spacing=6)
    center(d, 180, "새해 복", song(128), CREAM)
    center(d, 322, "많이 받으세요", song(112), GOLD)
    arch(img, ROOT / "source/moduem_plate.jpg", (170, 500, 910, 1180), fx=0.6, fy=0.56, zoom=1.2, warm=-0.04)
    center(d, 1232, "연안부두 어시장 50년 · 정현상회", pret("Medium", 28), SOFT)
    return img


def slide2():
    img = base(2, 3)
    d = ImageDraw.Draw(img)
    arch(img, ROOT / "source/daebangeo_plate.jpg", (170, 120, 910, 800), fx=0.5, fy=0.36)
    pill(d, 876, "새해 첫 회는", pret("Bold", 34))
    center(d, 950, "기름 오른", song(104), CREAM)
    center(d, 1068, "제철 대방어", song(104), GOLD)
    center(d, 1200, "두툼하게 썰어 한 접시 가득 담아 드려요", pret("Medium", 32), SOFT)
    center(d, 1262, "원산지: 방어(일본산)", pret("Medium", 24), (150, 140, 128))
    return img


def slide3():
    img = base(3, 3)
    d = ImageDraw.Draw(img)
    ornament(d, 200)
    center(d, 250, "올 한 해도", song(104), CREAM)
    center(d, 372, "건강하고 맛있게", song(104), GOLD)
    ornament(d, 530)
    center(d, 600, "예약은 인어교주해적단 앱에서!", pret("Bold", 40), CREAM)
    # 검색창 모양: 돋보기 + 정현상회
    bx0, by0, bx1, by1 = 230, 690, 850, 800
    d.rounded_rectangle((bx0, by0, bx1, by1), radius=55, outline=GOLD, width=4)
    cx, cy = bx0 + 70, (by0 + by1) / 2
    d.ellipse((cx - 22, cy - 26, cx + 18, cy + 14), outline=GOLD, width=6)
    d.line((cx + 12, cy + 8, cx + 30, cy + 26), fill=GOLD, width=8)
    fs = pret("Black", 50)
    d.text((cx + 64, cy - 34), "정현상회", font=fs, fill=CREAM)
    f = pret("Bold", 30)
    d.text((bx1 - 40 - f.getlength("검색"), cy - 18), "검색", font=f, fill=GOLD)
    steps = ["메뉴 고르고 포장 선택", "픽업 시간 선택", "결제하면 예약 완료"]
    fn, ft = pret("Black", 30), pret("Medium", 34)
    y = 860
    x = (W - (64 + max(ft.getlength(t) for t in steps))) / 2  # 세 줄을 한 줄 기준으로 맞춘다
    for i, s in enumerate(steps, 1):
        d.ellipse((x, y, x + 48, y + 48), fill=RED)
        d.text((x + 24 - fn.getlength(str(i)) / 2, y + 6), str(i), font=fn, fill=CREAM)
        d.text((x + 64, y + 3), s, font=ft, fill=CREAM)
        y += 74
    center(d, 1104, "집에서 받고 싶으면 포장 대신 퀵배달 선택!", pret("Medium", 30), GOLD)
    center(d, 1240, "정현상회 · 연안부두 종합어시장 5번 출구", pret("Medium", 26), SOFT)
    return img


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for i, fn in enumerate((slide1, slide2, slide3), 1):
        p = OUT / f"{i:02d}.png"
        fn().save(p, optimize=True)
        print(p)


if __name__ == "__main__":
    main()
