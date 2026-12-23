"""정현상회 릴스(세로 1080x1920) 생성기.

사용법:
    python3 content/tools/make_reel.py content/2026-12-23_reel/reel.json

reel.json에 정의한 구간을 원본 영상에서 잘라 세로로 맞추고,
얼굴 모자이크(지정한 영역의 얼굴은 제외) → 자막 → 마무리 화면 순으로 붙인다.
결과물:
    reel_captions.mp4   자막이 들어간 완성본(캡컷에서 음악·TTS만 얹으면 됨)
    reel_clean.mp4      자막 없는 편집본
    reel_captions.srt   자막 파일(캡컷 자막 가져오기 → 텍스트 음성 변환용)
"""

import json
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
TOOLS = Path(__file__).parent
FONT_DIR = TOOLS / "fonts"
YUNET = TOOLS / "face_detection_yunet_2023mar.onnx"

INK = (20, 18, 16)
GOLD = (255, 214, 120)
SEAL = (179, 38, 30)
HANJI = (243, 237, 226)


def run(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def font(weight, size):
    return ImageFont.truetype(str(FONT_DIR / f"Pretendard-{weight}.otf"), size)


def probe_size(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height",
         "-of", "csv=p=0", str(path)], capture_output=True, text=True, check=True).stdout.strip()
    w, h = map(int, out.split(",")[:2])
    return w, h


def has_audio(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries",
                          "stream=index", "-of", "csv=p=0", str(path)], capture_output=True, text=True).stdout
    return bool(out.strip())


# ---------- 1. 구간 자르기 ----------

def cut_segment(seg, src_dir, out):
    src = src_dir / seg["src"]
    sw, sh = probe_size(src)
    speed = seg.get("speed", 1.0)
    vf = []
    if sw / sh > W / H:  # 가로 영상 → 세로로 자르기
        cw = round(sh * W / H)
        cx = seg.get("crop_x", 0.5)
        x = min(max(round(sw * cx - cw / 2), 0), sw - cw)
        vf.append(f"crop={cw}:{sh}:{x}:0")
    if seg.get("zoom", 1.0) != 1.0:
        z = seg["zoom"]
        vf.append(f"crop=iw/{z}:ih/{z}:(iw-iw/{z})*{seg.get('zoom_x', 0.5)}:(ih-ih/{z})*{seg.get('zoom_y', 0.5)}")
    vf += [f"scale={W}:{H}:flags=lanczos", "setsar=1", f"setpts=PTS/{speed}", f"fps={FPS}"]
    if seg.get("eq"):
        vf.append(f"eq={seg['eq']}")
    dur_out = seg["dur"] / speed
    vol = seg.get("volume", 1.0)
    cmd = ["ffmpeg", "-y", "-ss", str(seg["start"]), "-t", str(seg["dur"]), "-i", str(src)]
    if has_audio(src) and vol > 0:
        af = f"atempo={speed},volume={vol},aresample=48000,aformat=channel_layouts=stereo"
        cmd += ["-filter_complex", f"[0:v]{','.join(vf)}[v];[0:a]{af}[a]", "-map", "[v]", "-map", "[a]"]
    else:
        cmd += ["-f", "lavfi", "-t", str(dur_out), "-i", "anullsrc=r=48000:cl=stereo",
                "-filter_complex", f"[0:v]{','.join(vf)}[v]", "-map", "[v]", "-map", "1:a"]
    cmd += ["-t", f"{dur_out:.3f}", "-c:v", "libx264", "-preset", "medium", "-crf", "17",
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", str(out)]
    run(cmd)
    return dur_out


# ---------- 2. 얼굴 모자이크 ----------

def pixelate(frame, x0, y0, x1, y1, block=18):
    x0, y0 = max(x0, 0), max(y0, 0)
    x1, y1 = min(x1, frame.shape[1]), min(y1, frame.shape[0])
    if x1 - x0 < 4 or y1 - y0 < 4:
        return
    roi = frame[y0:y1, x0:x1]
    small = cv2.resize(roi, (max(1, (x1 - x0) // block), max(1, (y1 - y0) // block)), interpolation=cv2.INTER_LINEAR)
    frame[y0:y1, x0:x1] = cv2.resize(small, (x1 - x0, y1 - y0), interpolation=cv2.INTER_NEAREST)


def track_pos(track, t):
    if t < track[0][0] - 0.3 or t > track[-1][0] + 0.3:
        return None, None
    if t <= track[0][0]:
        return track[0][1], track[0][2]
    for (t0, x0, y0), (t1, x1, y1) in zip(track, track[1:]):
        if t0 <= t <= t1:
            a = (t - t0) / (t1 - t0)
            return x0 + (x1 - x0) * a, y0 + (y1 - y0) * a
    return track[-1][1], track[-1][2]


def blur_faces(path, rule, out):
    """rule: {"keep": [[x0,x1,y0,y1], ...]  화면 비율 영역 안에 얼굴 중심이 있으면 모자이크 안 함(사장님),
              "manual": [{"t0":..,"t1":..,"box":[x0,y0,x1,y1]}]  자동 인식이 놓치는 얼굴을 직접 가림,
              "track": [[t, cx, cy], ...] 지정하면 이 경로 근처 얼굴만 가림,
              "score": 인식 기준(기본 0.6)}"""
    cap = cv2.VideoCapture(str(path))
    det = cv2.FaceDetectorYN.create(str(YUNET), "", (W, H), rule.get("score", 0.6), 0.3, 5000)
    tmp = out.with_suffix(".noaudio.mp4")
    wr = cv2.VideoWriter(str(tmp), cv2.VideoWriter_fourcc(*"mp4v"), FPS, (W, H))
    keep = rule.get("keep", [])
    track = rule.get("track")  # [[t, cx, cy], ...] 이 경로 근처의 얼굴만 가림(특정 인물만 모자이크)
    memory = []  # 최근에 찾은 얼굴(놓친 프레임에서도 잠시 유지)
    hold = rule.get("hold", 8)  # 얼굴을 놓쳤을 때 모자이크를 유지할 프레임 수
    i = 0
    found_total = 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        t = i / FPS
        boxes = []
        for scale in (1.0, 0.5):  # 작은 얼굴은 원본 크기, 큰 얼굴은 축소본에서 잘 잡힘
            img = frame if scale == 1.0 else cv2.resize(frame, (int(W * scale), int(H * scale)))
            det.setInputSize((img.shape[1], img.shape[0]))
            _, faces = det.detect(img)
            if faces is not None:
                for f in faces:
                    x, y, w, h = (f[:4] / scale).tolist()
                    cx, cy = (x + w / 2) / W, (y + h / 2) / H
                    if any(k[0] <= cx <= k[1] and k[2] <= cy <= k[3] for k in keep):
                        continue
                    if track:
                        tx, ty = track_pos(track, t)
                        if tx is None or abs(cx - tx) > 0.08 or abs(cy - ty) > 0.08:
                            continue
                    boxes.append((x, y, w, h))
        if boxes:
            found_total += len(boxes)
            memory = [(b, i) for b in boxes] + [(b, j) for b, j in memory if i - j <= hold]
        else:
            memory = [(b, j) for b, j in memory if i - j <= hold]
        for (x, y, w, h), _ in memory:
            pad = 0.35
            pixelate(frame, int(x - w * pad), int(y - h * pad), int(x + w * (1 + pad)), int(y + h * (1 + pad)))
        for m in rule.get("manual", []):
            if m["t0"] <= t <= m["t1"]:
                b = m["box"]
                pixelate(frame, int(b[0] * W), int(b[1] * H), int(b[2] * W), int(b[3] * H), block=24)
        wr.write(frame)
        i += 1
    wr.release()
    cap.release()
    run(["ffmpeg", "-y", "-i", str(tmp), "-i", str(path), "-map", "0:v", "-map", "1:a", "-c:v", "libx264",
         "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "copy", str(out)])
    tmp.unlink()
    return found_total


# ---------- 3. 자막 ----------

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


def caption_png(text, out, y_center=1240, size=86):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d, sd = ImageDraw.Draw(img), ImageDraw.Draw(shadow)
    f = font("Black", size)
    lines = text.split("\n")
    gap = int(size * 0.32)
    total = len(lines) * size + (len(lines) - 1) * gap
    y = y_center - total // 2
    for line in lines:
        plain = line.replace("{", "").replace("}", "")
        x = (W - d.textlength(plain, font=f)) / 2
        for part, hot in parse_marked(line):
            kw = dict(font=f, stroke_width=9, stroke_fill=(0, 0, 0, 255))
            sd.text((x, y + 6), part, fill=(0, 0, 0, 160), **kw)
            d.text((x, y), part, fill=GOLD if hot else (255, 255, 255), **kw)
            x += d.textlength(part, font=f)
        y += size + gap
    out_img = Image.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(8)), img)
    out_img.save(out)


def srt_time(t):
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


# ---------- 4. 마무리 화면 ----------

def end_card(spec, base, work, dur):
    bg_frame = work / "end_bg.png"
    src = base / spec["bg_src"]
    run(["ffmpeg", "-y", "-ss", str(spec.get("bg_time", 0)), "-i", str(src), "-frames:v", "1", str(bg_frame)])
    bg = Image.open(bg_frame).convert("RGB")
    s = max(W / bg.width, H / bg.height)
    bg = bg.resize((round(bg.width * s), round(bg.height * s)))
    left, top = (bg.width - W) // 2, (bg.height - H) // 2
    bg = bg.crop((left, top, left + W, top + H)).filter(ImageFilter.GaussianBlur(14)).convert("RGBA")
    bg = Image.alpha_composite(bg, Image.new("RGBA", (W, H), (*INK, 175)))
    d = ImageDraw.Draw(bg)
    y = 620
    if spec.get("logo"):
        logo = Image.open(base / spec["logo"]).convert("RGBA")
        lw = 700
        logo = logo.resize((lw, round(logo.height * lw / logo.width)), Image.LANCZOS)
        bg.alpha_composite(logo, ((W - lw) // 2, y))
        y += logo.height + 60
    for text, size, color, weight in spec["lines"]:
        f = font(weight, size)
        d.text(((W - d.textlength(text, font=f)) / 2, y), text, font=f, fill=tuple(color))
        y += size + 26
    png = work / "end_card.png"
    bg.convert("RGB").save(png)
    out = work / "seg_end.mp4"
    run(["ffmpeg", "-y", "-loop", "1", "-t", str(dur), "-i", str(png), "-f", "lavfi", "-t", str(dur),
         "-i", "anullsrc=r=48000:cl=stereo", "-vf", f"fps={FPS},format=yuv420p,fade=t=in:st=0:d=0.3",
         "-c:v", "libx264", "-crf", "17", "-c:a", "aac", "-b:a", "192k", "-shortest", str(out)])
    return out


def main(spec_path):
    spec_path = Path(spec_path)
    base = spec_path.parent
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    src_dir = base / spec.get("source_dir", "source")
    work = base / "work"
    work.mkdir(exist_ok=True)

    seg_files, timeline, t = [], [], 0.0
    for n, seg in enumerate(spec["segments"]):
        raw = work / f"seg_{n:02d}_raw.mp4"
        dur = cut_segment(seg, src_dir, raw)
        final = work / f"seg_{n:02d}.mp4"
        if seg.get("blur"):
            found = blur_faces(raw, seg["blur"], final)
            print(f"  구간 {n:02d}: 얼굴 {found}건 모자이크")
        else:
            raw.replace(final)
        seg_files.append(final)
        if seg.get("caption"):
            timeline.append((t + 0.05, t + dur - 0.05, seg["caption"]))
        t += dur
        print(f"구간 {n:02d} {seg['src']} {seg['start']}s +{seg['dur']}s → {dur:.2f}s")

    end = spec.get("end_card")
    if end:
        f = end_card(end, base, work, end["dur"])
        seg_files.append(f)
        t += end["dur"]

    concat_list = work / "concat.txt"
    concat_list.write_text("".join(f"file '{p.name}'\n" for p in seg_files))
    clean = base / "reel_clean.mp4"
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_list), "-c:v", "libx264", "-preset",
         "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
         str(clean)])

    # 자막 입히기
    inputs, filters, last = ["-i", str(clean)], [], "0:v"
    srt = []
    for k, (a, b, text) in enumerate(timeline):
        png = work / f"cap_{k:02d}.png"
        caption_png(text, png, y_center=spec.get("caption_y", 1240))
        inputs += ["-i", str(png)]
        filters.append(f"[{last}][{k + 1}:v]overlay=0:0:enable='between(t,{a:.2f},{b:.2f})'[v{k}]")
        last = f"v{k}"
        srt.append(f"{k + 1}\n{srt_time(a)} --> {srt_time(b)}\n{text.replace('{', '').replace('}', '')}\n")
    out = base / "reel_captions.mp4"
    run(["ffmpeg", "-y", *inputs, "-filter_complex", ";".join(filters), "-map", f"[{last}]", "-map", "0:a",
         "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "copy",
         "-movflags", "+faststart", str(out)])
    (base / "reel_captions.srt").write_text("\n".join(srt), encoding="utf-8")
    print(f"완성: {out} ({t:.1f}초)")


if __name__ == "__main__":
    main(sys.argv[1])
