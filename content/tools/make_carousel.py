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

NAVY = (12, 27, 46)
YELLOW = (255, 204, 0)
WHITE = (255, 255, 255)
SOFT_WHITE = (232, 236, 242)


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
            px[x, y] = (*NAVY, a)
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
        draw.text((x, y), text, font=fnt, fill=YELLOW if hot else base)
        x += draw.textlength(text, font=fnt)


def text_block_height(lines, fnt, gap):
    return len(lines) * (fnt.size + gap) - gap if lines else 0


def render_slide(slide, index, total, base_dir):
    if slide.get("photo"):
        img = Image.open(base_dir / slide["photo"]).convert("RGB")
        if slide.get("rotate"):
            img = img.rotate(slide["rotate"], resample=Image.BICUBIC, expand=False)
        canvas = cover(img, slide.get("focus_x", 0.5), slide.get("focus_y", 0.5), slide.get("zoom", 1.0))
        if slide.get("blur"):
            canvas = canvas.filter(ImageFilter.GaussianBlur(slide["blur"]))
    else:
        canvas = Image.new("RGB", (W, H), NAVY)
    canvas = canvas.convert("RGBA")

    pos = slide.get("text_position", "bottom")
    canvas = Image.alpha_composite(canvas, gradient(pos, slide.get("shade", 0.92)))
    if slide.get("dim"):
        canvas = Image.alpha_composite(canvas, Image.new("RGBA", (W, H), (*NAVY, int(255 * slide["dim"]))))
    plain = ImageDraw.Draw(canvas)
    text_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    shadow_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = Shadowed(ImageDraw.Draw(text_layer), ImageDraw.Draw(shadow_layer))

    # 상단 브랜드 태그와 페이지 번호
    tag_font = font("Bold", 30)
    tag = "정현상회 · 연안부두 어시장 50년"
    tw = draw.textlength(tag, font=tag_font)
    plain.rounded_rectangle((56, 56, 56 + tw + 44, 56 + 58), radius=29, fill=YELLOW)
    plain.text((78, 68), tag, font=tag_font, fill=NAVY)
    page = f"{index}/{total}"
    pf = font("Bold", 28)
    pw = plain.textlength(page, font=pf)
    plain.rounded_rectangle((W - 56 - pw - 36, 56, W - 56, 114), radius=29, fill=(*NAVY, 255))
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
    y = (H - 110 - block) if pos == "bottom" else 190
    if pos == "center":
        y = (H - block) // 2

    if kicker:
        kw = plain.textlength(kicker, font=kicker_f)
        plain.rounded_rectangle((x - 4, y - 10, x + kw + 28, y + kicker_f.size + 12), radius=10, fill=(*NAVY, 255))
        draw.text((x + 12, y - 2), kicker, font=kicker_f, fill=YELLOW)
        y += kicker_f.size + 28
    for line in head:
        draw_marked(draw, (x, y), line, head_f)
        y += head_f.size + head_gap
    if sub:
        y += 36 - head_gap
        for line in sub:
            draw_marked(draw, (x, y), line, sub_f, base=SOFT_WHITE)
            y += sub_f.size + sub_gap

    # 하단 안내 문구(넘기기 유도, 원산지 표기 등)
    foot = slide.get("footer")
    if foot:
        ff = font("Medium", 28)
        draw.text((x, H - 72), foot, font=ff, fill=(200, 208, 218))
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
    slides = spec["slides"]
    for i, slide in enumerate(slides, 1):
        out = out_dir / f"{i:02d}.png"
        render_slide(slide, i, len(slides), base).save(out, optimize=True)
        print(out)


if __name__ == "__main__":
    main(sys.argv[1])
