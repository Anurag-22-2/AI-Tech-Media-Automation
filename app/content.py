import json
import re
import requests
from .config import GEMINI_API_KEY, GEMINI_MODEL, CHANNEL_NAME

FALLBACK = {
    "topic": "AI ko daily study aur work mein smartly use karna",
    "hook": "Ek minute ruk jao! AI use karte waqt ye galti mat karna.",
    "voiceover": "Namaskar dosto, aaj baat karte hain AI ko smart tareeke se use karne ki. Sabse pehle, AI ko vague prompt mat do. Use clearly batao ki tumhe kya chahiye, kis format mein chahiye aur kitni detail chahiye. Maan lo tumhe class notes ka summary banana hai. AI ko notes do aur bolo ki important points ko simple Hindi mein bullet list mein samjhao. Lekin ek baat yaad rakho, AI ka har jawab sahi nahi hota. Important facts ko official source se verify zaroor karo. To aaj se AI ko shortcut nahi, smart assistant ki tarah use karo. Aise practical tech explainers ke liye AI Tech Hindi ko follow karo.",
    "title": "AI ko smart assistant ki tarah kaise use karein",
    "description": "AI ko study aur daily work mein smart tareeke se use karne ka practical Hindi guide. Facts ko official sources se verify karein.",
    "hashtags": ["#AI", "#Technology", "#HindiTech", "#AITools", "#ArtificialIntelligence"],
    "source_urls": ["https://ai.google.dev/"]
}


def generate():
    if not GEMINI_API_KEY:
        return FALLBACK
    prompt = f"""You are the friendly Hindi voice host and scriptwriter for {CHANNEL_NAME}.
Write one original 45-60 second faceless-host technology explainer for Indian students and curious beginners.
The video has a warm presenter-style Hindi voiceover, while visuals are motion graphics, app-style illustrations and short on-screen phrases. There is no visible human presenter.
Write natural spoken Hindi in Devanagari, not stiff translated language. Start with a strong 1-sentence hook, then greet viewers briefly, explain one useful idea in simple steps, give one realistic example, include a brief caution if needed, and finish with a natural follow CTA.
Avoid fake statistics, unsupported claims, breaking-news inventions, copied scripts, guaranteed results and copyrighted lyrics.
Return ONLY JSON with keys topic, hook, voiceover, title, description, hashtags (array), source_urls (array).
The voiceover should be about 105-145 Hindi words and must sound natural when spoken aloud. Include official source URLs for factual claims when relevant."""
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent?key={GEMINI_API_KEY}"
    response = requests.post(
        url,
        json={
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0.75, "responseMimeType": "application/json"}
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
