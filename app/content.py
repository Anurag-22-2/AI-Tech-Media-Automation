import json
import re
from datetime import date, datetime
from zoneinfo import ZoneInfo
from pathlib import Path
import requests
from .config import GEMINI_API_KEY, GEMINI_MODEL, CHANNEL_NAME, ROOT

SERIES_PATH = ROOT / "data" / "horror_series.json"


def current_episode():
    series = json.loads(SERIES_PATH.read_text(encoding="utf-8"))
    today = datetime.now(ZoneInfo("Asia/Kolkata")).date()
    start = date.fromisoformat(series["start_date"])
    number = (today - start).days + 1
    if number < 1:
        number = 1
    if number > len(series["episodes"]):
        raise RuntimeError("The 50-part horror series is complete. Add a new season before the next scheduled run.")
    title, beat, cliffhanger = series["episodes"][number - 1]
    return series, number, title, beat, cliffhanger


def generate():
    series, number, episode_title, beat, cliffhanger = current_episode()
    fallback = {
        "topic": f"{series['series_title']} — भाग {number}",
        "hook": f"रात के सन्नाटे में जो हुआ, उसने आरव की दुनिया बदल दी… भाग {number}।",
        "voiceover": (
            f"तेरहवीं मंज़िल, कमरा नंबर तेरह। भाग {number}। {beat} "
            f"आरव ने हिम्मत करके आगे कदम बढ़ाया, लेकिन हवेली की खामोशी में कुछ ऐसा था "
            f"जो उसकी हर सांस सुन रहा था। तभी उसे एक पुराना राज समझ आने लगा। "
            f"वह पीछे मुड़ा, मगर गलियारा पहले जैसा नहीं था। {cliffhanger} "
            f"आखिर उस हवेली में कौन है? अगला भाग देखने के लिए AI Tech Hindi को सब्सक्राइब करें।"
        ),
        "title": f"तेरहवीं मंज़िल | भाग {number}: {episode_title} | Hindi Horror Story",
        "description": f"{series['series_title']} की 50 भागों वाली मौलिक काल्पनिक हॉरर मिस्ट्री। आज का भाग {number}: {episode_title}. अगला भाग रोज़।",
        "hashtags": ["#HindiHorrorStory", "#HorrorSeries", "#HindiKahani", "#AITechHindi", f"#Part{number}"],
        "source_urls": []
    }
    if not GEMINI_API_KEY:
        fallback["episode_number"] = number
        fallback["series_title"] = series["series_title"]
        return fallback
    prompt = f"""Write episode {number}/50 of an original Hindi supernatural mystery for the faceless voiceover channel {CHANNEL_NAME}.
Series: {series['series_title']}. Episode title: {episode_title}.
This episode's required plot beat: {beat}
Setting: a haunted 13-storey Indian building; the central mystery is locked Room 13 on the 13th floor. Keep this setting consistent in every episode.
End with this cliffhanger idea, without resolving it: {cliffhanger}
Continuity: keep names and events consistent; protagonist is Aarav (आरव), and this is one connected story, not an anthology.
Write natural spoken Hindi in Devanagari, around 115-150 words, suspenseful but suitable for a general YouTube audience. No graphic gore, no real-person claims, no copied plots or copyrighted text. Make the first sentence a strong hook. Include episode number in title. Return only JSON with keys topic, hook, voiceover, title, description, hashtags (array), source_urls (array)."""
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent?key={GEMINI_API_KEY}"
    try:
        response = requests.post(url, json={
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0.85, "responseMimeType": "application/json"}
        }, timeout=60)
        response.raise_for_status()
        raw = response.json()["candidates"][0]["content"]["parts"][0]["text"]
        raw = re.sub(r"^```(?:json)?|```$", "", raw.strip(), flags=re.I | re.M).strip()
        data = json.loads(raw[raw.find("{"):raw.rfind("}") + 1])
        for key, value in fallback.items():
            data.setdefault(key, value)
    except (requests.RequestException, ValueError, KeyError, IndexError, TypeError) as exc:
        print(f"Gemini generation unavailable; using built-in episode script. Reason: {exc}")
        data = fallback.copy()
    data["episode_number"] = number
    data["series_title"] = series["series_title"]
    return data
