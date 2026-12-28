import asyncio
import shutil
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import edge_tts
from .config import OUTPUT_DIR


def get_font(size):
    candidates = [
        r"C:\Windows\Fonts\segoeuib.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    ]
    for candidate in candidates:
        if Path(candidate).exists():
            try:
                return ImageFont.truetype(candidate, size)
            except OSError:
                pass
    return ImageFont.load_default()


def make_card(data, path):
    image = Image.new("RGB", (1080, 1920), (10, 20, 45))
    draw = ImageDraw.Draw(image)
    for y in range(1920):
        value = 20 + int(y / 100)
        draw.line((0, y, 1080, y), fill=(8, min(value, 48), min(value + 25, 90)))
    draw.rounded_rectangle((65, 120, 1015, 350), radius=35, fill=(22, 48, 85), outline=(90, 155, 230), width=3)
    draw.text((110, 185), "AI TECH HINDI", font=get_font(64), fill="white")
    draw.text((110, 275), "AI  •  TOOLS  •  TECHNOLOGY", font=get_font(30), fill=(170, 215, 255))
    hook = data.get("hook", data["title"])
    words = hook.split()
    lines = []
    line = ""
    font = get_font(76)
    for word in words:
        test = (line + " " + word).strip()
        if draw.textbbox((0, 0), test, font=font)[2] > 850:
            lines.append(line)
            line = word
        else:
            line = test
    if line:
        lines.append(line)
    y = 650
    for line in lines[:5]:
        draw.text((90, y), line, font=font, fill="white")
        y += 105
    draw.rounded_rectangle((80, 1450, 1000, 1650), radius=30, fill=(20, 45, 80), outline=(90, 155, 230), width=2)
    draw.text((120, 1510), "Follow for practical AI tips", font=get_font(42), fill=(220, 240, 255))
    image.save(path)


async def voice(text, path):
    await edge_tts.Communicate(text, voice="hi-IN-SwaraNeural").save(str(path))


def build_video(data):
    if not shutil.which("ffmpeg"):
        raise RuntimeError("FFmpeg missing. Install it and add bin to PATH.")
    image = OUTPUT_DIR / "cover.jpg"
    audio = OUTPUT_DIR / "voice.mp3"
    video = OUTPUT_DIR / "ai-tech-short.mp4"
    make_card(data, image)
    asyncio.run(voice(data["voiceover"], audio))
    subprocess.run([
        "ffmpeg", "-y", "-loop", "1", "-i", str(image), "-i", str(audio),
        "-vf", "scale=1080:1920,format=yuv420p", "-c:v", "libx264",
        "-tune", "stillimage", "-c:a", "aac", "-b:a", "128k",
        "-shortest", "-movflags", "+faststart", str(video)
    ], check=True, capture_output=True)
    return video
