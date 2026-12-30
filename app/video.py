import asyncio
import math
import re
import shutil
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
import edge_tts

from .config import OUTPUT_DIR


W, H = 1080, 1920


def get_font(size, bold=True):
    candidates = [
        r"C:\Windows\Fonts\NirmalaB.ttf" if bold else r"C:\Windows\Fonts\Nirmala.ttf",
        r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for candidate in candidates:
        if Path(candidate).exists():
            try:
                return ImageFont.truetype(candidate, size)
            except OSError:
                pass
    return ImageFont.load_default()


def wrap_text(draw, text, font, max_width):
    words = text.split()
    lines = []
    current = ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if current and draw.textbbox((0, 0), candidate, font=font)[2] > max_width:
            lines.append(current)
            current = word
        else:
            current = candidate
    if current:
        lines.append(current)
    return lines


def draw_centered_lines(draw, lines, font, top, fill, line_gap=22):
    y = top
    for line in lines:
        box = draw.textbbox((0, 0), line, font=font)
        x = (W - (box[2] - box[0])) // 2
        draw.text((x, y), line, font=font, fill=fill, stroke_width=1, stroke_fill=(8, 14, 30))
        y += box[3] - box[1] + line_gap
    return y


def make_scene(data, text, index, total, path, is_hook=False, is_end=False):
    image = Image.new("RGB", (W, H))
    pixels = image.load()
    for y in range(H):
        for x in range(W):
            glow = max(0, 1 - math.sqrt(((x - 850) / 900) ** 2 + ((y - 250) / 1100) ** 2))
            pixels[x, y] = (
                int(7 + 10 * glow),
                int(13 + 18 * glow),
                int(32 + 38 * glow),
            )

    draw = ImageDraw.Draw(image, "RGBA")
    draw.ellipse((760, 80, 1260, 580), fill=(40, 110, 255, 24), outline=(90, 160, 255, 70), width=5)
    draw.ellipse((-260, 1280, 340, 1880), fill=(130, 70, 255, 18), outline=(130, 100, 255, 55), width=4)
    draw.rounded_rectangle((58, 70, 1022, 205), radius=38, fill=(17, 31, 61, 235), outline=(75, 140, 255, 180), width=3)
    draw.text((100, 102), "AI TECH HINDI", font=get_font(52), fill=(245, 249, 255, 255))
    draw.text((100, 165), "AI  /  TOOLS  /  TECHNOLOGY", font=get_font(23, False), fill=(135, 195, 255, 255))

    label = "QUICK AI TIP" if not is_end else "FOLLOW FOR MORE"
    draw.rounded_rectangle((80, 330, 1000, 415), radius=28, fill=(36, 76, 145, 180), outline=(105, 165, 255, 180), width=2)
    label_font = get_font(30)
    label_box = draw.textbbox((0, 0), label, font=label_font)
    draw.text(((W - (label_box[2] - label_box[0])) // 2, 350), label, font=label_font, fill=(190, 220, 255, 255))

    if is_hook:
        heading = "AAJ KI SMART TIP"
        draw_centered_lines(draw, wrap_text(draw, heading, get_font(56), 850), get_font(56), 560, (90, 190, 255, 255))
        body_font = get_font(78)
    elif is_end:
        body_font = get_font(70)
    else:
        body_font = get_font(62)

    lines = wrap_text(draw, text, body_font, 850)
    if len(lines) > 6:
        body_font = get_font(52)
        lines = wrap_text(draw, text, body_font, 850)
    total_height = sum(draw.textbbox((0, 0), line, font=body_font)[3] + 18 for line in lines)
    top = max(650, (1250 - total_height) // 2)
    draw_centered_lines(draw, lines[:8], body_font, top, (255, 255, 255, 255), 24)

    draw.rounded_rectangle((90, 1510, 990, 1526), radius=8, fill=(45, 65, 100, 220))
    draw.rounded_rectangle((90, 1510, 90 + int(900 * index / total), 1526), radius=8, fill=(70, 170, 255, 255))
    footer = "SAVE THIS TIP" if not is_end else "LIKE  •  SHARE  •  SUBSCRIBE"
    footer_font = get_font(34)
    footer_box = draw.textbbox((0, 0), footer, font=footer_font)
    draw.text(((W - (footer_box[2] - footer_box[0])) // 2, 1600), footer, font=footer_font, fill=(170, 215, 255, 255))
    draw.text((90, 1790), f"{index:02d} / {total:02d}", font=get_font(25, False), fill=(125, 155, 205, 255))
    image.convert("RGB").save(path, quality=94)


def split_scenes(data):
    voiceover = re.sub(r"\s+", " ", data.get("voiceover", "")).strip()
    sentences = [part.strip() for part in re.split(r"(?<=[.!?।])\s+", voiceover) if part.strip()]
    if not sentences:
        sentences = [data.get("title", "AI Tech Hindi")]
    hook = data.get("hook") or data.get("title") or "AI Tech Hindi"
    chunks = []
    current = ""
    for sentence in sentences:
        if current and len(current) + len(sentence) > 105:
            chunks.append(current)
            current = sentence
        else:
            current = f"{current} {sentence}".strip()
    if current:
        chunks.append(current)
    return [hook] + chunks[:5] + ["Aise hi practical AI tips ke liye follow karein!"]


async def voice(text, path):
    await edge_tts.Communicate(text, voice="hi-IN-SwaraNeural", rate="+2%", volume="+0%").save(str(path))


def audio_duration(path):
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        check=True, capture_output=True, text=True
    )
    return max(float(result.stdout.strip()), 8.0)


def build_video(data):
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        raise RuntimeError("FFmpeg/ffprobe missing. Install FFmpeg and add bin to PATH.")

    audio = OUTPUT_DIR / "voice.mp3"
    video = OUTPUT_DIR / "ai-tech-short.mp4"
    scenes_dir = OUTPUT_DIR / "scenes"
    scenes_dir.mkdir(parents=True, exist_ok=True)

    voiceover = data.get("voiceover", "")
    asyncio.run(voice(voiceover, audio))
    scene_texts = split_scenes(data)
    scene_paths = []
    for index, text in enumerate(scene_texts, start=1):
        scene_path = scenes_dir / f"scene-{index:02d}.jpg"
        make_scene(
            data, text, index, len(scene_texts), scene_path,
            is_hook=index == 1, is_end=index == len(scene_texts)
        )
        scene_paths.append(scene_path)

    duration = audio_duration(audio)
    per_scene = duration / len(scene_paths)
    concat_file = OUTPUT_DIR / "scenes.txt"
    with concat_file.open("w", encoding="utf-8") as handle:
        for scene_path in scene_paths:
            escaped = str(scene_path.resolve()).replace("\\", "/").replace("'", "'\\''")
            handle.write(f"file '{escaped}'\n")
            handle.write(f"duration {per_scene:.3f}\n")
        escaped = str(scene_paths[-1].resolve()).replace("\\", "/").replace("'", "'\\''")
        handle.write(f"file '{escaped}'\n")

    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_file),
        "-i", str(audio), "-map", "0:v:0", "-map", "1:a:0",
        "-vf", "fps=30,format=yuv420p", "-c:v", "libx264", "-preset", "medium",
        "-crf", "20", "-c:a", "aac", "-b:a", "160k", "-shortest",
        "-movflags", "+faststart", str(video)
    ], check=True, capture_output=True)
    return video
