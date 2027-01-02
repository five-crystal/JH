"""정현상회 인스타그램 캐러셀 생성기.

사용법:
    python3 content/tools/make_carousel.py content/2026-12-23_daebangeo/carousel.json

JSON 안의 슬라이드 정의(사진, 문구, 자르기 위치)를 읽어
1080x1350(4:5) PNG를 슬라이드 수만큼 만든다.
문구 안에서 {중괄호}로 감싼 부분은 포인트 색(노랑)으로 칠해진다.
"""

import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1350
FONT_DIR = Path(__file__).parent / "fonts"

# 브랜드 색(A안: 먹색 · 한지색 · 낙관 빨강). JSON의 "theme"으로 바꿀 수 있다.
THEME = {
    "shade": (20, 18, 16),        # 사진 위 어둡게 덮는 색(먹색)
    "highlight": (255, 214, 120),  # {강조} 글씨 색(한지에 비친 금빛)
    "kicker_bg": (179, 38, 30),    # 작은 제목 띠(낙관 빨강)
    "kicker_fg": (243, 237, 226),  # 작은 제목 글씨(한지색)
}
WHITE = (255, 255, 255)
SOFT_WHITE = (236, 232, 224)


def font(weight, size):
    return ImageFont.truetype(str(FONT_DIR / f"Pretendard-{weight}.otf"), size)


def cover(img, focus_x=0.5, focus_y=0.5, zoom=1.0):
    """사진을 4:5 캔버스에 꽉 차게 맞추고, focus 지점을 중심으로 자른다."""
    scale = max(W / img.width, H / img.height) * zoom
    img = img.resize((round(img.width * scale), round(img.height * scale)), Image.LANCZOS)
    left = min(max(round(img.width * focus_x - W / 2), 0), img.width - W)
    top = min(max(round(img.height * focus_y - H / 2), 0), img.height - H)
    return img.crop((left, top, left + W, top + H))


def gradient(position, strength):
    """사진 위 글씨가 잘 보이도록 위나 아래를 어둡게 덮는 그라데이션."""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    px = layer.load()
    span = int(H * 0.62)
    for y in range(H):
        d = (H - y) if position == "bottom" else y
        t = max(0.0, 1 - d / span)
        a = int(255 * strength * (t ** 1.4))
        for x in range(W):
            px[x, y] = (*THEME["shade"], a)
    return layer


def parse_marked(line):
    """'일본산 {대방어}' -> [('일본산 ', False), ('대방어', True)]"""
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


class Shadowed:
    """글자를 그릴 때 그림자 레이어에도 같이 그려, 밝은 사진 위에서도 읽히게 한다."""

    def __init__(self, draw, shadow_draw):
        self.draw, self.shadow = draw, shadow_draw

    def text(self, xy, text, font, fill):
        self.shadow.text(xy, text, font=font, fill=(0, 0, 0, 200))
        self.draw.text(xy, text, font=font, fill=fill)

    def textlength(self, text, font):
        return self.draw.textlength(text, font=font)


def draw_marked(draw, xy, line, fnt, base=WHITE):
    x, y = xy
    for text, hot in parse_marked(line):
        draw.text((x, y), text, font=fnt, fill=THEME["highlight"] if hot else base)
        x += draw.textlength(text, font=fnt)


def text_block_height(lines, fnt, gap):
    return len(lines) * (fnt.size + gap) - gap if lines else 0


def paste_with_shadow(canvas, img, xy):
    shadow = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    mask = img.split()[3].point(lambda a: int(a * 0.75))
    shadow.paste(Image.new("RGBA", img.size, (0, 0, 0, 255)), xy, mask)
    canvas.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(8)))
    canvas.alpha_composite(img, xy)


def render_slide(slide, index, total, base_dir, spec_opts):
    if slide.get("photo"):
        img = Image.open(base_dir / slide["photo"]).convert("RGB")
        if slide.get("rotate"):
            img = img.rotate(slide["rotate"], resample=Image.BICUBIC, expand=False)
        if slide.get("enhance"):  # 어두운 사진 밝기·대비·색감 보정
            from PIL import ImageEnhance, ImageOps
            e = slide["enhance"]
            if e.get("auto"):
                img = ImageOps.autocontrast(img, cutoff=e["auto"])
            for key, cls in (("brightness", ImageEnhance.Brightness), ("contrast", ImageEnhance.Contrast),
                             ("color", ImageEnhance.Color), ("sharpness", ImageEnhance.Sharpness)):
                if key in e:
                    img = cls(img).enhance(e[key])
            if e.get("warm") is not None:  # 노란 실내 조명을 덜어 낸다(음수: 차갑게)
                r, g, bl = img.split()
                k = e["warm"]
                r = r.point(lambda v: max(0, min(255, round(v * (1 + k)))))
                bl = bl.point(lambda v: max(0, min(255, round(v * (1 - k)))))
                img = Image.merge("RGB", (r, g, bl))
        canvas = cover(img, slide.get("focus_x", 0.5), slide.get("focus_y", 0.5), slide.get("zoom", 1.0))
        if slide.get("blur"):
            canvas = canvas.filter(ImageFilter.GaussianBlur(slide["blur"]))
    else:
        canvas = Image.new("RGB", (W, H), THEME["shade"])
    canvas = canvas.convert("RGBA")

    pos = slide.get("text_position", "bottom")
    canvas = Image.alpha_composite(canvas, gradient(pos, slide.get("shade", 0.92)))
    if slide.get("dim"):
        canvas = Image.alpha_composite(canvas, Image.new("RGBA", (W, H), (*THEME["shade"], int(255 * slide["dim"]))))
    if slide.get("card"):  # 약도 같은 카드 이미지를 사진 위에 얹는다
        card = Image.open(base_dir / slide["card"]).convert("RGBA")
        cw = slide.get("card_width", 900)
        card = card.resize((cw, round(card.height * cw / card.width)), Image.LANCZOS)
        m = Image.new("L", card.size, 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, *card.size), radius=28, fill=255)
        from PIL import ImageChops
        card.putalpha(ImageChops.multiply(card.getchannel("A"), m))  # 투명 약도는 투명 그대로
        paste_with_shadow(canvas, card, ((W - cw) // 2, slide.get("card_y", 420)))
    plain = ImageDraw.Draw(canvas)
    text_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    shadow_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = Shadowed(ImageDraw.Draw(text_layer), ImageDraw.Draw(shadow_layer))

    # 상단 로고(없으면 텍스트 태그)와 페이지 번호
    logo_path = spec_opts.get("logo")
    if logo_path and not slide.get("big_logo"):
        logo = Image.open(base_dir / logo_path).convert("RGBA")
        lw = spec_opts.get("logo_width", 330)
        logo = logo.resize((lw, round(logo.height * lw / logo.width)), Image.LANCZOS)
        paste_with_shadow(canvas, logo, (48, 48))
    elif not logo_path and not spec_opts.get("no_logo"):
        tag_font = font("Bold", 30)
        tag = "정현상회 · 연안부두 어시장 50년"
        tw = plain.textlength(tag, font=tag_font)
        plain.rounded_rectangle((56, 56, 56 + tw + 44, 56 + 58), radius=29, fill=THEME["kicker_bg"])
        plain.text((78, 68), tag, font=tag_font, fill=THEME["kicker_fg"])
    page = f"{index}/{total}"
    pf = font("Bold", 28)
    pw = plain.textlength(page, font=pf)
    plain.rounded_rectangle((W - 56 - pw - 36, 56, W - 56, 114), radius=29, fill=(*THEME["shade"], 255))
    plain.text((W - 56 - pw - 18, 70), page, font=pf, fill=WHITE)

    kicker_f = font("Bold", 38)
    head_f = font("Black", slide.get("headline_size", 88))
    sub_f = font("Medium", 38)
    kicker = slide.get("kicker", "")
    head = slide.get("headline", "").split("\n")
    sub = slide.get("sub", "").split("\n") if slide.get("sub") else []

    head_gap, sub_gap = 18, 16
    block = (
        (kicker_f.size + 28 if kicker else 0)
        + text_block_height(head, head_f, head_gap)
        + (36 + text_block_height(sub, sub_f, sub_gap) if sub else 0)
    )
    x = 64
    y = (H - 110 - block) if pos == "bottom" else 250
    if slide.get("text_y") is not None:  # 사진 속 빈 공간에 글자를 직접 배치
        y = slide["text_y"]
    elif pos == "center":
        if slide.get("big_logo") and spec_opts.get("logo_large"):
            lg = Image.open(base_dir / spec_opts["logo_large"])
            block += round(lg.height * spec_opts.get("logo_large_width", 620) / lg.width) + 70
        y = (H - block) // 2

    if slide.get("big_logo") and spec_opts.get("logo_large"):
        big = Image.open(base_dir / spec_opts["logo_large"]).convert("RGBA")
        bw = spec_opts.get("logo_large_width", 620)
        big = big.resize((bw, round(big.height * bw / big.width)), Image.LANCZOS)
        paste_with_shadow(canvas, big, ((W - bw) // 2, y))
        y += big.height + 70
    if kicker:
        kw = plain.textlength(kicker, font=kicker_f)
        plain.rounded_rectangle((x - 4, y - 10, x + kw + 28, y + kicker_f.size + 12), radius=10, fill=(*THEME["kicker_bg"], 255))
        draw.text((x + 12, y - 2), kicker, font=kicker_f, fill=THEME["kicker_fg"])
        y += kicker_f.size + 28
    centered = bool(slide.get("big_logo"))

    def line_x(line, fnt):
        if not centered:
            return x
        return (W - draw.textlength(line.replace("{", "").replace("}", ""), fnt)) / 2

    for line in head:
        draw_marked(draw, (line_x(line, head_f), y), line, head_f)
        y += head_f.size + head_gap
    if sub:
        y += 36 - head_gap
        for line in sub:
            draw_marked(draw, (line_x(line, sub_f), y), line, sub_f, base=SOFT_WHITE)
            y += sub_f.size + sub_gap

    # 하단 안내 문구(넘기기 유도, 원산지 표기 등)
    foot = slide.get("footer")
    if foot:
        ff = font("Medium", 28)
        draw.text((line_x(foot, ff), H - 72), foot, font=ff, fill=(200, 208, 218))
    if index < total:
        af = font("Bold", 34)
        arrow = "넘겨보기 →"
        draw.text((W - 64 - draw.textlength(arrow, font=af), H - 78), arrow, font=af, fill=WHITE)

    canvas = Image.alpha_composite(canvas, shadow_layer.filter(ImageFilter.GaussianBlur(10)))
    canvas = Image.alpha_composite(canvas, text_layer)
    return canvas.convert("RGB")


def main(spec_path):
    spec_path = Path(spec_path)
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    base = spec_path.parent
    out_dir = base / spec.get("output_dir", "carousel")
    out_dir.mkdir(parents=True, exist_ok=True)
    for k, v in spec.get("theme", {}).items():
        THEME[k] = tuple(v)
    slides = spec["slides"]
    for i, slide in enumerate(slides, 1):
        out = out_dir / f"{i:02d}.png"
        render_slide(slide, i, len(slides), base, spec).save(out, optimize=True)
        print(out)


if __name__ == "__main__":
    main(sys.argv[1])
