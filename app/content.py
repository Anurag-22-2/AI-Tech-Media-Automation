import json
import re
import requests
from .config import GEMINI_API_KEY, GEMINI_MODEL, CHANNEL_NAME

FALLBACK = {
    "topic": "AI tools for students",
    "hook": "AI use karte ho? Ye practical tip try karo!",
    "voiceover": "AI tool use karne se pehle apna task clearly define karo. Example ke liye, notes ko summarize karne ke liye tool ko topic, length aur format batao. Phir answer ko apne original notes se compare karo. AI kabhi kabhi galat information bhi de sakta hai, isliye important facts ko official source se verify karna zaroori hai. Smart use karo, blindly trust mat karo.",
    "title": "AI ko smart tareeke se kaise use karein",
    "description": "Hindi mein practical AI aur technology tips. Important information ko original source se verify karein.",
    "hashtags": ["#AI", "#Technology", "#HindiTech", "#AITools"],
    "source_urls": ["https://ai.google.dev/"]
}


def generate():
    if not GEMINI_API_KEY:
        return FALLBACK
    prompt = f"""You write original Hindi/Hinglish AI-tech Shorts for {CHANNEL_NAME}.
Create a useful 35-50 second script about one practical AI/technology tip for Indian students and developers.
No invented breaking news, fake statistics, copied scripts, guaranteed claims or copyrighted lyrics.
Return ONLY JSON with keys topic, hook, voiceover, title, description, hashtags (array), source_urls (array).
Include official source URLs when factual claims are made."""
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent?key={GEMINI_API_KEY}"
    response = requests.post(
        url,
        json={
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0.6, "responseMimeType": "application/json"}
        },
        timeout=60
    )
    response.raise_for_status()
    raw = response.json()["candidates"][0]["content"]["parts"][0]["text"]
    raw = re.sub(r"^\`\`\`(?:json)?|\`\`\`$", "", raw.strip(), flags=re.I | re.M).strip()
    data = json.loads(raw[raw.find("{"):raw.rfind("}") + 1])
    for key, value in FALLBACK.items():
        data.setdefault(key, value)
    return data
