import asyncio
import re
import shutil
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
import edge_tts

from .config import OUTPUT_DIR

W, H = 1080, 1920
BG = (8, 13, 29)
BLUE = (67, 145, 255)
CYAN = (91, 222, 255)
WHITE = (246, 249, 255)
MUTED = (156, 177, 211)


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
    lines, current = [], ""
    for word in str(text).split():
        candidate = f"{current} {word}".strip()
        if current and draw.textbbox((0, 0), candidate, font=font)[2] > max_width:
            lines.append(current)
            current = word
        else:
            current = candidate
    if current:
        lines.append(current)
    return lines


def draw_centered(draw, text, y, font, fill=WHITE, max_width=880, gap=20):
    lines = wrap_text(draw, text, font, max_width)
    for line in lines:
        box = draw.textbbox((0, 0), line, font=font)
        x = (W - (box[2] - box[0])) // 2
        draw.text((x, y), line, font=font, fill=fill, stroke_width=1, stroke_fill=(4, 8, 18))
        y += box[3] - box[1] + gap
    return y


def draw_visual(draw, kind, center=(540, 820)):
    cx, cy = center
    draw.rounded_rectangle((180, 540, 900, 1110), radius=62, fill=(17, 31, 59), outline=(54, 116, 204), width=5)
    draw.rounded_rectangle((220, 580, 860, 1070), radius=38, fill=(10, 20, 42), outline=(40, 75, 130), width=3)
    if kind == "chat":
        draw.rounded_rectangle((300, 660, 770, 790), radius=30, fill=(32, 76, 142), outline=CYAN, width=3)
        draw.ellipse((340, 705, 365, 730), fill=CYAN)
        draw.ellipse((395, 705, 420, 730), fill=CYAN)
        draw.ellipse((450, 705, 475, 730), fill=CYAN)
        draw.rounded_rectangle((400, 845, 790, 965), radius=28, fill=(38, 53, 82), outline=(112, 147, 198), width=3)
        draw.line((445, 885, 735, 885), fill=WHITE, width=8)
        draw.line((445, 925, 665, 925), fill=MUTED, width=8)
    elif kind == "shield":
        points = [(540, 635), (735, 720), (705, 900), (540, 1010), (375, 900), (345, 720)]
        draw.polygon(points, fill=(24, 73, 118), outline=CYAN)
        draw.line((450, 825, 520, 895, 650, 750), fill=WHITE, width=20)
    elif kind == "code":
        draw.text((330, 680), "</>", font=get_font(150), fill=CYAN)
        for i, width in enumerate((330, 260, 390, 220)):
            draw.rounded_rectangle((350, 880 + i * 38, 350 + width, 895 + i * 38), radius=7, fill=(90, 145 + i * 15, 220))
    elif kind == "brain":
        draw.ellipse((375, 650, 705, 980), fill=(45, 72, 140), outline=CYAN, width=7)
        for x, y in ((470, 735), (590, 720), (520, 830), (630, 860), (440, 900)):
            draw.ellipse((x - 22, y - 22, x + 22, y + 22), fill=CYAN)
        draw.line((470, 735, 520, 830, 630, 860), fill=WHITE, width=8)
        draw.line((590, 720, 520, 830, 440, 900), fill=WHITE, width=8)
    elif kind == "chart":
        draw.line((340, 950, 340, 690, 780, 690), fill=MUTED, width=7)
        bars = [(390, 850, 465, 950), (500, 780, 575, 950), (610, 720, 685, 950), (720, 650, 795, 950)]
        for box in bars:
            draw.rounded_rectangle(box, radius=12, fill=(57, 145, 255), outline=CYAN, width=3)
    else:
        draw.ellipse((380, 660, 700, 980), outline=CYAN, width=12)
        draw.line((540, 700, 540, 850, 650, 900), fill=WHITE, width=16)


def choose_kind(text):
    value = text.lower()
    if any(word in value for word in ("prompt", "chat", " सवाल", "जवाब", "assistant", "chatgpt")):
        return "chat"
    if any(word in value for word in ("security", "safe", "verify", "सुरक्षित", "सही", "सावधान")):
        return "shield"
    if any(word in value for word in ("code", "coding", "developer", "program", "कोड")):
        return "code"
    if any(word in value for word in ("data", "analysis", "report", "डेटा", "विश्लेषण")):
        return "chart"
    if any(word in value for word in ("ai", "machine", "learning", "दिमाग", "सीख")):
        return "brain"
    return "chat"


def make_scene(text, index, total, path, hook=False, ending=False):
    image = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(image, "RGBA")
    for i in range(9):
        x = -200 + i * 180
        draw.ellipse((x, 150 + (i % 3) * 90, x + 520, 670 + (i % 3) * 90), outline=(30, 78, 150, 35), width=5)
    draw.rounded_rectangle((58, 70, 1022, 218), radius=38, fill=(17, 31, 61), outline=(65, 135, 225), width=3)
    draw.ellipse((92, 110, 160, 178), fill=BLUE)
    draw.text((111, 119), "A", font=get_font(38), fill=WHITE)
    draw.text((190, 96), "AI TECH HINDI", font=get_font(48), fill=WHITE)
    draw.text((192, 158), "TECH EXPLAINED IN HINDI", font=get_font(22, False), fill=CYAN)

    if hook:
        tag = "AAJ KA TECH EXPLAINER"
    elif ending:
        tag = "FOLLOW FOR MORE"
    else:
        tag = f"POINT {index - 1:02d}"
    tag_font = get_font(29)
    tag_box = draw.textbbox((0, 0), tag, font=tag_font)
    draw.rounded_rectangle((300, 300, 780, 375), radius=25, fill=(25, 66, 123), outline=(72, 160, 240), width=2)
    draw.text(((W - (tag_box[2] - tag_box[0])) // 2, 317), tag, font=tag_font, fill=(207, 233, 255))

    if not ending:
        draw_visual(draw, choose_kind(text))
    body_font = get_font(61 if hook else 55 if ending else 52)
    lines = wrap_text(draw, text, body_font, 900)
    if len(lines) > 5:
        body_font = get_font(45)
    y = 1190 if not ending else 760
    draw_centered(draw, text, y, body_font, WHITE, 900, 22)

    draw.rounded_rectangle((90, 1570, 990, 1588), radius=9, fill=(39, 57, 87))
    draw.rounded_rectangle((90, 1570, 90 + int(900 * index / total), 1588), radius=9, fill=BLUE)
    footer = "SUNO • SAMAJHO • APPLY KARO" if not ending else "LIKE  •  SHARE  •  SUBSCRIBE"
    footer_font = get_font(31)
    footer_box = draw.textbbox((0, 0), footer, font=footer_font)
    draw.text(((W - (footer_box[2] - footer_box[0])) // 2, 1660), footer, font=footer_font, fill=CYAN)
    draw.text((90, 1800), f"{index:02d} / {total:02d}", font=get_font(24, False), fill=MUTED)
    image.save(path, quality=94)


def split_scenes(data):
    voiceover = re.sub(r"\s+", " ", data.get("voiceover", "")).strip()
    sentences = [part.strip() for part in re.split(r"(?<=[.!?।])\s+", voiceover) if part.strip()]
    if not sentences:
        sentences = [data.get("title", "AI Tech Hindi")]
    hook = data.get("hook") or data.get("title") or "AI Tech Hindi"
    chunks, current = [], ""
    for sentence in sentences:
        if current and len(current) + len(sentence) > 115:
            chunks.append(current)
            current = sentence
        else:
            current = f"{current} {sentence}".strip()
    if current:
        chunks.append(current)
    return [hook] + chunks[:6] + ["Aise practical Hindi tech explainers ke liye AI Tech Hindi ko follow karein!"]


async def create_voice(text, path):
    await edge_tts.Communicate(text, voice="hi-IN-SwaraNeural", rate="-2%", volume="+0%").save(str(path))


def get_duration(path):
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        check=True, capture_output=True, text=True
    )
    return max(float(result.stdout.strip()), 8.0)


def build_video(data):
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        raise RuntimeError("FFmpeg/ffprobe missing. Install it and add the bin folder to PATH.")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    audio = OUTPUT_DIR / "voice.mp3"
    video = OUTPUT_DIR / "ai-tech-short.mp4"
    scenes_dir = OUTPUT_DIR / "scenes"
    scenes_dir.mkdir(parents=True, exist_ok=True)

    voiceover = data.get("voiceover", "").strip()
    if not voiceover:
        raise ValueError("The generated script has no voiceover text.")
    asyncio.run(create_voice(voiceover, audio))

    scene_texts = split_scenes(data)
    scene_paths = []
    for index, text in enumerate(scene_texts, start=1):
        scene_path = scenes_dir / f"scene-{index:02d}.jpg"
        make_scene(
            text, index, len(scene_texts), scene_path,
            hook=index == 1, ending=index == len(scene_texts)
        )
        scene_paths.append(scene_path)

    duration = get_duration(audio)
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
        "-vf", "zoompan=z='min(zoom+0.00035,1.045)':d=1:s=1080x1920:fps=30,format=yuv420p",
        "-c:v", "libx264", "-preset", "medium", "-crf", "19",
        "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart",
        str(video)
    ], check=True, capture_output=True)
    return video
