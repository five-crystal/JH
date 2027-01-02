"""2027 새해 인사 캐러셀(A 포스터 스타일).

꽉 찬 사진 + 아래 먹색 그라데이션 + 금색 윤곽 큰 글씨 + 빨간 띠 + 굵은 흰 글씨.
색은 기존 사진형 캐러셀(먹색, 금빛, 낙관 빨강)과 같아 피드 그리드에서 어울린다.

사용법:
    python3 content/tools/make_newyear.py
결과: content/2027-01-02_newyear/newyear/01~03.png
"""

from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageOps

from make_notice import pret, song

ROOT = Path(__file__).parent.parent / "2027-01-02_newyear"
OUT = ROOT / "newyear"
W, H = 1080, 1350
SHADE = (15, 12, 10)
GOLD = (255, 214, 120)
CREAM = (243, 237, 226)
RED = (179, 38, 30)
WHITE = (255, 255, 255)
SOFT = (230, 224, 214)
DIM = (190, 182, 170)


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


def fit(img, fx=0.5, fy=0.5, zoom=1.0):
    s = max(W / img.width, H / img.height) * zoom
    img = img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS)
    l = min(max(round(img.width * fx - W / 2), 0), img.width - W)
    t = min(max(round(img.height * fy - H / 2), 0), img.height - H)
    return img.crop((l, t, l + W, t + H))


def background(name, fx, fy, zoom, start=0.35, strength=235, blur=0, dim=0, **kw):
    img = fit(enhance(Image.open(ROOT / "source" / name).convert("RGB"), **kw), fx, fy, zoom)
    if blur:
        img = img.filter(ImageFilter.GaussianBlur(blur))
    img = img.convert("RGBA")
    shade = Image.new("L", (W, H), 0)
    sd = ImageDraw.Draw(shade)
    for y in range(H):
        t = max(0, (y - H * start) / (H * (1 - start)))
        sd.line((0, y, W, y), fill=min(255, int(strength * t ** 1.2 + dim)))
    img.paste(Image.new("RGBA", (W, H), (*SHADE, 255)), (0, 0), shade)
    return img


def cx(d, y, text, f, fill):
    d.text(((W - d.textlength(text, font=f)) / 2, y), text, font=f, fill=fill)


BIG_FONT = ("brush", "", 0)  # (종류, 굵기, 글자 사이 간격). 사장님이 붓글씨로 고름


def big_font(size):
    kind, weight, _ = BIG_FONT
    if kind == "song":
        return song(size)
    if kind == "brush":
        from make_notice import FONT_DIR
        from PIL import ImageFont
        return ImageFont.truetype(str(FONT_DIR / "EastSeaDokdo-Regular.ttf"), size)
    return pret(weight, size)


def outline(img, y, text, size, width=5):
    """꽉 찬 흰 글씨(뒤에 어두운 번짐). 글씨체는 BIG_FONT로 바꾼다."""
    f = big_font(size)
    sp = BIG_FONT[2]
    outer, inner = Image.new("L", (W, H), 0), Image.new("L", (W, H), 0)
    tw = sum(f.getlength(c) for c in text) + sp * (len(text) - 1)
    x = (W - tw) / 2
    for c in text:
        ImageDraw.Draw(outer).text((x, y), c, font=f, fill=255, stroke_width=width, stroke_fill=255)
        ImageDraw.Draw(inner).text((x, y), c, font=f, fill=255)
        x += f.getlength(c) + sp
    glow = outer.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(18)).point(lambda v: int(v * 0.75))
    img.paste(Image.new("RGBA", (W, H), (*SHADE, 255)), (0, 0), glow)  # 사진 위에서도 읽히게 어두운 번짐
    img.paste(Image.new("RGBA", (W, H), (*WHITE, 255)), (0, 0), inner)  # 테두리 없이 꽉 찬 흰 글씨


def tag(d, y, text):
    f = pret("Bold", 34)
    w = d.textlength(text, font=f)
    d.rounded_rectangle(((W - w) / 2 - 22, y, (W + w) / 2 + 22, y + 58), radius=10, fill=RED)
    cx(d, y + 8, text, f, CREAM)


def chrome(img, page, total):
    """페이지 번호와 넘겨보기(기존 캐러셀과 같은 자리)."""
    d = ImageDraw.Draw(img)
    pf = font = pret("Bold", 28)
    t = f"{page}/{total}"
    pw = d.textlength(t, font=pf)
    d.rounded_rectangle((W - 56 - pw - 36, 56, W - 56, 114), radius=29, fill=(*SHADE, 255))
    d.text((W - 56 - pw - 18, 70), t, font=font, fill=WHITE)
    if page < total:
        af = pret("Bold", 34)
        a = "넘겨보기 →"
        d.text((W - 64 - d.textlength(a, font=af), H - 78), a, font=af, fill=WHITE)


def slide1():
    img = background("daebangeo_plate.jpg", 0.5, 0.33, 1.05, start=0.22, strength=250)
    outline(img, 600, "2027", 380, width=6)
    d = ImageDraw.Draw(img)
    tag(d, 958, "정미년 새해")
    cx(d, 1040, "새해 복 많이 받으세요", pret("Black", 88), WHITE)
    cx(d, 1168, "올해도 싱싱한 한 접시로 보답할게요", pret("Medium", 36), SOFT)
    cx(d, 1262, "정현상회 · 원산지: 방어(일본산)", pret("Medium", 26), DIM)
    chrome(img, 1, 2)
    return img.convert("RGB")


def slide2():
    img = background("daebangeo_plate.jpg", 0.5, 0.33, 1.05, start=0.22, strength=250)
    outline(img, 676, "제철", 240, width=6)
    d = ImageDraw.Draw(img)
    tag(d, 972, "새해 첫 회는")
    cx(d, 1052, "기름 오른 대방어", pret("Black", 92), WHITE)
    cx(d, 1180, "두툼하게 썰어 한 접시 가득 담아 드려요", pret("Medium", 36), SOFT)
    cx(d, 1262, "원산지: 방어(일본산)", pret("Medium", 26), DIM)
    chrome(img, 2, 3)
    return img.convert("RGB")


def slide3():
    img = background("daebangeo_plate.jpg", 0.5, 0.36, 1.05, start=0.0, strength=120, blur=8, dim=120)
    outline(img, 110, "예약", 320)
    d = ImageDraw.Draw(img)
    tag(d, 440, "예약은 인어교주해적단 앱에서")
    cx(d, 530, "올 한 해도 건강하고 맛있게", pret("Black", 72), WHITE)
    # 검색창
    bx0, by0, bx1, by1 = 190, 660, 890, 780
    d.rounded_rectangle((bx0, by0, bx1, by1), radius=60, fill=(255, 255, 255, 235))
    c, cy = bx0 + 76, (by0 + by1) / 2
    d.ellipse((c - 24, cy - 28, c + 20, cy + 16), outline=SHADE, width=7)
    d.line((c + 13, cy + 9, c + 33, cy + 29), fill=SHADE, width=9)
    fs = pret("Black", 54)
    d.text((c + 66, cy - 36), "정현상회", font=fs, fill=SHADE)
    f = pret("Bold", 30)
    d.rounded_rectangle((bx1 - 150, by0 + 22, bx1 - 22, by1 - 22), radius=38, fill=RED)
    d.text((bx1 - 86 - f.getlength("검색") / 2, cy - 19), "검색", font=f, fill=CREAM)
    steps = ["메뉴 고르고 {포장} 선택", "{픽업 시간} 선택", "{결제}하면 예약 완료"]
    fn, ft = pret("Black", 32), pret("Bold", 40)
    plain = [s.replace("{", "").replace("}", "") for s in steps]
    x = (W - (76 + max(ft.getlength(p) for p in plain))) / 2
    y = 840
    for i, s in enumerate(steps, 1):
        d.ellipse((x, y, x + 54, y + 54), fill=RED)
        d.text((x + 27 - fn.getlength(str(i)) / 2, y + 7), str(i), font=fn, fill=CREAM)
        tx, hot, buf = x + 76, False, ""
        for ch in s + "\0":
            if ch in "{}\0":
                d.text((tx, y + 2), buf, font=ft, fill=GOLD if hot else WHITE)
                tx += ft.getlength(buf)
                buf, hot = "", ch == "{"
            else:
                buf += ch
        y += 86
    cx(d, 1120, "집에서 받고 싶으면 포장 대신 퀵배달 선택!", pret("Medium", 34), GOLD)
    cx(d, 1262, "정현상회 · 연안부두 종합어시장 5번 출구 · 원산지: 방어(일본산)", pret("Medium", 24), DIM)
    chrome(img, 2, 2)
    return img.convert("RGB")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("*.png"):
        old.unlink()
    for i, fn in enumerate((slide1, slide3), 1):  # 2장(제철)은 빼기로 함
        p = OUT / f"{i:02d}.png"
        fn().save(p, optimize=True)
        print(p)


if __name__ == "__main__":
    main()
