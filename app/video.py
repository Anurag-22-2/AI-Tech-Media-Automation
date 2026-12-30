import asyncio
import re
import shutil
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
import edge_tts

from .config import OUTPUT_DIR

W, H = 1080, 1920
NAVY = (5, 10, 25)
BLUE = (53, 132, 255)
CYAN = (87, 226, 255)
WHITE = (247, 250, 255)
MUTED = (166, 185, 216)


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
        draw.text((x, y), line, font=font, fill=fill, stroke_width=1, stroke_fill=(3, 7, 17))
        y += box[3] - box[1] + gap
    return y


def make_background():
    image = Image.new("RGB", (W, H), NAVY)
    draw = ImageDraw.Draw(image, "RGBA")
    for y in range(H):
        blend = y / H
        color = (int(5 + 7 * blend), int(10 + 13 * blend), int(25 + 34 * blend))
        draw.line((0, y, W, y), fill=color)
    draw.ellipse((-330, 250, 560, 1140), fill=(22, 93, 190, 28))
    draw.ellipse((600, 780, 1390, 1650), fill=(0, 170, 210, 20))
    for i in range(12):
        x = (i * 173 + 65) % W
        y = (i * 271 + 170) % H
        draw.ellipse((x, y, x + 5, y + 5), fill=(115, 205, 255, 95))
    draw.rounded_rectangle((28, 28, W - 28, H - 28), radius=46, outline=(70, 145, 235, 65), width=3)
    return image


def draw_visual(draw, kind):
    draw.rounded_rectangle((115, 490, 965, 1125), radius=58, fill=(12, 27, 55, 245), outline=(69, 151, 245, 220), width=4)
    draw.rounded_rectangle((145, 520, 935, 1095), radius=42, outline=(74, 210, 255, 80), width=2)
    if kind == "chat":
        draw.rounded_rectangle((250, 640, 820, 815), radius=38, fill=(28, 76, 145), outline=CYAN, width=4)
        draw.ellipse((315, 708, 350, 743), fill=CYAN)
        draw.ellipse((395, 708, 430, 743), fill=CYAN)
        draw.ellipse((475, 708, 510, 743), fill=CYAN)
        draw.rounded_rectangle((370, 865, 810, 1010), radius=34, fill=(35, 55, 91), outline=(116, 168, 226), width=3)
        draw.line((425, 915, 750, 915), fill=WHITE, width=10)
        draw.line((425, 960, 675, 960), fill=MUTED, width=9)
    elif kind == "shield":
        points = [(540, 600), (755, 700), (720, 915), (540, 1040), (360, 915), (325, 700)]
        draw.polygon(points, fill=(21, 91, 139), outline=CYAN)
        draw.line((430, 820, 520, 910, 670, 735), fill=WHITE, width=24)
    elif kind == "code":
        draw.text((340, 615), "</>", font=get_font(175), fill=CYAN)
        for i, width in enumerate((390, 300, 455, 245, 350)):
            y = 850 + i * 39
            draw.rounded_rectangle((330, y, 330 + width, y + 17), radius=8, fill=(65 + i * 8, 145 + i * 9, 235))
    elif kind == "chart":
        draw.line((300, 1000, 300, 650, 805, 650), fill=MUTED, width=8)
        bars = [(365, 850, 455, 1000), (485, 770, 575, 1000), (605, 690, 695, 1000), (725, 610, 815, 1000)]
        for box in bars:
            draw.rounded_rectangle(box, radius=16, fill=(48, 135, 255), outline=CYAN, width=3)
    elif kind == "horror":
        draw.ellipse((700, 565, 850, 715), fill=(205, 214, 235), outline=(120, 133, 170), width=5)
        draw.polygon([(180, 970), (180, 800), (340, 650), (500, 800), (500, 970)], fill=(9, 12, 27), outline=(116, 92, 158))
        draw.polygon([(135, 810), (340, 615), (545, 810)], fill=(13, 15, 34), outline=(143, 106, 179))
        for x in (270, 400):
            draw.rectangle((x, 820, x + 48, 890), fill=(181, 65, 45), outline=(240, 145, 96), width=3)
        draw.rectangle((610, 790, 890, 1030), fill=(8, 10, 24), outline=(103, 88, 139), width=5)
        draw.arc((620, 835, 880, 1120), 180, 360, fill=(95, 105, 142), width=8)
        for y in (1015, 1045, 1075):
            draw.line((170, y, 910, y - 35), fill=(108, 116, 151, 65), width=5)
    else:
        draw.ellipse((365, 620, 715, 970), fill=(37, 74, 150), outline=CYAN, width=8)
        nodes = ((465, 735), (590, 700), (545, 830), (650, 885), (435, 900))
        for x, y in nodes:
            draw.ellipse((x - 24, y - 24, x + 24, y + 24), fill=CYAN)
        draw.line((465, 735, 545, 830, 650, 885), fill=WHITE, width=8)
        draw.line((590, 700, 545, 830, 435, 900), fill=WHITE, width=8)


def choose_kind(text):
    value = text.lower()
    if any(word in value for word in ("हवेली", "भूत", "परछाईं", "अंधेरे", "डर", "कमरा", "रात", "कुएँ", "मीरा", "कबीर")):
        return "horror"
    if any(word in value for word in ("prompt", "chat", "सवाल", "जवाब", "assistant", "chatgpt")):
        return "chat"
    if any(word in value for word in ("security", "safe", "verify", "सुरक्षित", "सही", "सावधान", "password")):
        return "shield"
    if any(word in value for word in ("code", "coding", "developer", "program", "कोड")):
        return "code"
    if any(word in value for word in ("data", "analysis", "report", "डेटा", "विश्लेषण")):
        return "chart"
    return "brain"


def make_scene(text, index, total, path, hook=False, ending=False):
    image = make_background()
    draw = ImageDraw.Draw(image, "RGBA")

    draw.rounded_rectangle((65, 72, 1015, 230), radius=42, fill=(14, 30, 61, 245), outline=(72, 153, 242, 190), width=3)
    draw.ellipse((100, 112, 176, 188), fill=BLUE)
    draw.text((121, 122), "A", font=get_font(42), fill=WHITE)
    draw.text((205, 99), "AI TECH HINDI", font=get_font(48), fill=WHITE)
    draw.text((208, 163), "TECH • AI • DIGITAL WORLD", font=get_font(23, False), fill=CYAN)

    tag = "TODAY'S TECH STORY" if hook else "FOLLOW FOR MORE" if ending else f"KEY POINT  {index - 1:02d}"
    tag_font = get_font(27)
    tag_box = draw.textbbox((0, 0), tag, font=tag_font)
    tag_width = tag_box[2] - tag_box[0]
    draw.rounded_rectangle((W // 2 - tag_width // 2 - 35, 300, W // 2 + tag_width // 2 + 35, 380), radius=28, fill=(24, 72, 135), outline=CYAN, width=2)
    draw.text((W // 2 - tag_width // 2, 322), tag, font=tag_font, fill=WHITE)

    if not ending:
        draw_visual(draw, choose_kind(text))

    body_font = get_font(59 if hook else 54 if ending else 50)
    lines = wrap_text(draw, text, body_font, 900)
    if len(lines) > 4:
        body_font = get_font(43)
    caption_top = 1190 if not ending else 820
    draw.rounded_rectangle((82, caption_top - 42, 998, caption_top + 340), radius=42, fill=(8, 18, 39, 238), outline=(64, 137, 220, 190), width=3)
    draw_centered(draw, text, caption_top + 35, body_font, WHITE, 820, 20)

    draw.rounded_rectangle((95, 1600, 985, 1620), radius=10, fill=(35, 54, 85))
    progress = max(1, int(890 * index / total))
    draw.rounded_rectangle((95, 1600, 95 + progress, 1620), radius=10, fill=BLUE)
    footer = "SEEKHO  •  SAMAJHO  •  APPLY KARO" if not ending else "LIKE  •  SHARE  •  SUBSCRIBE"
    footer_font = get_font(30)
    footer_box = draw.textbbox((0, 0), footer, font=footer_font)
    draw.text(((W - (footer_box[2] - footer_box[0])) // 2, 1690), footer, font=footer_font, fill=CYAN)
    draw.text((95, 1810), f"{index:02d} / {total:02d}", font=get_font(25, False), fill=MUTED)
    image.save(path, quality=95)


def split_scenes(data):
    voiceover = re.sub(r"\s+", " ", data.get("voiceover", "")).strip()
    sentences = [part.strip() for part in re.split(r"(?<=[.!?।])\s+", voiceover) if part.strip()]
    if not sentences:
        sentences = [data.get("title", "AI Tech Hindi")]
    hook = data.get("hook") or data.get("title") or "AI Tech Hindi"
    chunks, current = [], ""
    for sentence in sentences:
        if current and len(current) + len(sentence) > 105:
            chunks.append(current)
            current = sentence
        else:
            current = f"{current} {sentence}".strip()
    if current:
        chunks.append(current)
    return [hook] + chunks[:8] + ["Aise practical Hindi tech explainers ke liye AI Tech Hindi ko follow karein!"]


async def create_voice(text, path):
    await edge_tts.Communicate(text, voice="hi-IN-SwaraNeural", rate="-3%", volume="+0%").save(str(path))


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
    episode = int(data.get("episode_number", 0))
    video = OUTPUT_DIR / (f"horror-episode-{episode:02d}.mp4" if episode else "ai-tech-short.mp4")
    scenes_dir = OUTPUT_DIR / "scenes"
    scenes_dir.mkdir(parents=True, exist_ok=True)

    voiceover = data.get("voiceover", "").strip()
    if not voiceover:
        raise ValueError("The generated script has no voiceover text.")
    asyncio.run(create_voice(voiceover, audio))

    scene_texts = split_scenes(data)
    scene_paths = []
    for index, scene_text in enumerate(scene_texts, start=1):
        scene_path = scenes_dir / f"scene-{index:02d}.jpg"
        make_scene(scene_text, index, len(scene_texts), scene_path, hook=index == 1, ending=index == len(scene_texts))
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

    fade_start = max(duration - 0.45, 0)
    video_filter = (
        "zoompan=z='min(zoom+0.00045,1.055)':d=1:s=1080x1920:fps=30,"
        f"fade=t=in:st=0:d=0.45,fade=t=out:st={fade_start:.3f}:d=0.45,"
        "format=yuv420p"
    )
    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_file),
        "-i", str(audio), "-map", "0:v:0", "-map", "1:a:0",
        "-vf", video_filter, "-t", f"{duration:.3f}",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18",
        "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart",
        str(video)
    ], check=True, capture_output=True)
    return video
