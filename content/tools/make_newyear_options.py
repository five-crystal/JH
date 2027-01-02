"""새해 인사 캐러셀 표지 시안 3가지(A 포스터 · B 한지 반반 · C 해돋이).

사용법:
    python3 content/tools/make_newyear_options.py
결과: content/2027-01-02_newyear/options/cover_{a,b,c}.png, options.jpg
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

from make_newyear import CREAM, GOLD, RED, enhance  # noqa: F401
from make_notice import pret, song

ROOT = Path(__file__).parent.parent / "2027-01-02_newyear"
OUT = ROOT / "options"
W, H = 1080, 1350
PHOTO = ROOT / "source/moduem_plate.jpg"
INK = (40, 30, 22)
PAPER = (240, 231, 212)


def fit(img, w, h, fx=0.5, fy=0.5, zoom=1.0):
    s = max(w / img.width, h / img.height) * zoom
    img = img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS)
    l = min(max(round(img.width * fx - w / 2), 0), img.width - w)
    t = min(max(round(img.height * fy - h / 2), 0), img.height - h)
    return img.crop((l, t, l + w, t + h))


def photo():
    return enhance(Image.open(PHOTO).convert("RGB"), warm=-0.04)


def cx(d, y, text, f, fill, **kw):
    d.text(((W - d.textlength(text, font=f)) / 2, y), text, font=f, fill=fill, **kw)


def option_a():
    """포스터형: 꽉 찬 사진 + 금색 윤곽 2027 + 굵은 인사말."""
    img = fit(photo(), W, H, 0.6, 0.56, 1.3).convert("RGBA")
    shade = Image.new("L", (W, H), 0)
    sd = ImageDraw.Draw(shade)
    for y in range(H):
        t = max(0, (y - H * 0.35) / (H * 0.65))
        sd.line((0, y, W, y), fill=int(235 * t ** 1.2))
    img.alpha_composite(Image.composite(Image.new("RGBA", (W, H), (15, 12, 10, 255)),
                                        Image.new("RGBA", (W, H), (0, 0, 0, 0)), shade))
    # 금색 윤곽만 있는 2027: 따로 그린 뒤 속을 파낸다
    f27 = pret("Black", 300)
    outer = Image.new("L", (W, H), 0)
    inner = Image.new("L", (W, H), 0)
    x27 = (W - ImageDraw.Draw(outer).textlength("2027", font=f27)) / 2
    ImageDraw.Draw(outer).text((x27, 640), "2027", font=f27, fill=255, stroke_width=5, stroke_fill=255)
    ImageDraw.Draw(inner).text((x27, 640), "2027", font=f27, fill=255)
    from PIL import ImageChops
    ring = ImageChops.subtract(outer, inner)
    img.paste(Image.new("RGBA", (W, H), (*GOLD, 255)), (0, 0), ring)
    d = ImageDraw.Draw(img)
    f = pret("Bold", 34)
    tag = "정미년 새해"
    w = d.textlength(tag, font=f)
    d.rounded_rectangle(((W - w) / 2 - 22, 958, (W + w) / 2 + 22, 1016), radius=10, fill=RED)
    cx(d, 966, tag, f, CREAM)
    cx(d, 1040, "새해 복 많이 받으세요", pret("Black", 88), (255, 255, 255))
    cx(d, 1170, "올해도 싱싱한 한 접시로 보답할게요", pret("Medium", 36), (230, 224, 214))
    cx(d, 1262, "정현상회 · 연안부두 어시장 50년", pret("Medium", 26), (190, 182, 170))
    return img.convert("RGB")


def option_b():
    """한지 반반: 위 사진, 아래 한지 판에 먹 글씨와 빨간 도장."""
    img = Image.new("RGB", (W, H), PAPER)
    ph = 760
    img.paste(fit(photo(), W, ph, 0.6, 0.5, 1.25), (0, 0))
    d = ImageDraw.Draw(img)
    d.line((0, ph, W, ph), fill=RED, width=8)
    f = pret("Bold", 30)
    d.text((80, ph + 56), "2027 정미년", font=f, fill=RED)
    d.text((76, ph + 104), "새해 복", font=song(120), fill=INK)
    d.text((76, ph + 236), "많이 받으세요", font=song(104), fill=INK)
    d.text((80, ph + 380), "올해도 정현상회가 싱싱한 한 접시로 보답할게요", font=pret("Medium", 30), fill=(110, 92, 74))
    # 빨간 도장
    s = 150
    x0, y0 = W - 80 - s, ph + 110
    d.rounded_rectangle((x0, y0, x0 + s, y0 + s), radius=10, fill=RED)
    d.rectangle((x0 + 10, y0 + 10, x0 + s - 10, y0 + s - 10), outline=CREAM, width=3)
    fs = song(50)
    for i, t in enumerate(("정현", "상회")):
        d.text((x0 + (s - fs.getlength(t)) / 2, y0 + 22 + i * 56), t, font=fs, fill=CREAM)
    return img


def option_c():
    """해돋이: 먹색 바탕, 떠오르는 해처럼 둥근 사진, 금색 물결."""
    img = Image.new("RGB", (W, H), (18, 16, 14))
    glow = Image.new("L", (W, H), 0)
    ImageDraw.Draw(glow).ellipse((140, 420, 940, 1220), fill=110)
    glow = glow.filter(ImageFilter.GaussianBlur(90))
    img = Image.composite(Image.new("RGB", (W, H), (120, 80, 30)), img, glow)
    r = 330
    c = (W // 2, 860)
    circ = fit(photo(), 2 * r, 2 * r, 0.6, 0.55, 1.1)
    m = Image.new("L", (2 * r, 2 * r), 0)
    ImageDraw.Draw(m).ellipse((0, 0, 2 * r, 2 * r), fill=255)
    m.paste(0, (0, r + 150, 2 * r, 2 * r))  # 아랫부분은 물결 아래로 잠긴다
    img.paste(circ, (c[0] - r, c[1] - r), m)
    d = ImageDraw.Draw(img)
    d.arc((c[0] - r - 14, c[1] - r - 14, c[0] + r + 14, c[1] + r + 14), 200, 340, fill=GOLD, width=4)
    wy = c[1] + 150
    for k, (amp, y) in enumerate(((16, wy), (12, wy + 44), (9, wy + 84))):
        pts = []
        for x in range(90, W - 89, 6):
            import math
            pts.append((x, y + amp * math.sin((x + k * 40) / 46)))
        d.line(pts, fill=GOLD, width=5 - k, joint="curve")
    cx(d, 120, "2027 정미년", pret("Bold", 34), GOLD)
    cx(d, 180, "새해 복", song(124), CREAM)
    cx(d, 316, "많이 받으세요", song(108), GOLD)
    cx(d, 1250, "정현상회 · 연안부두 어시장 50년", pret("Medium", 28), (190, 180, 165))
    return img


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    ims = []
    for k, fn in (("a", option_a), ("b", option_b), ("c", option_c)):
        im = fn()
        im.save(OUT / f"cover_{k}.png", optimize=True)
        ims.append(im)
    w, h, gap = 540, 675, 24
    sheet = Image.new("RGB", (3 * w + 4 * gap, h + 110), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    f = pret("Black", 44)
    for i, (im, name) in enumerate(zip(ims, ("A 포스터", "B 한지 반반", "C 해돋이"))):
        x = gap + i * (w + gap)
        sheet.paste(im.resize((w, h), Image.LANCZOS), (x, 90))
        d.text((x + (w - d.textlength(name, font=f)) / 2, 22), name, font=f, fill=(30, 30, 30))
    sheet.save(OUT / "options.jpg", quality=92)


if __name__ == "__main__":
    main()
