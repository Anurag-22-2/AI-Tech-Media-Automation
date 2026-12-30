import json
from .config import OUTPUT_DIR, enabled
from .content import generate
from .video import build_video


def main():
    data = generate()
    (OUTPUT_DIR / "metadata.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )
    video = build_video(data)
    print("VIDEO:", video)
    print("TITLE:", data["title"])
    if data.get("episode_number"):
        print(f"HORROR SERIES EPISODE: {data['episode_number']}/50")
    if enabled("PUBLISH_YOUTUBE"):
        from .youtube import upload
        print("YOUTUBE_ID:", upload(video, data))
    else:
        print("YouTube publishing skipped (PUBLISH_YOUTUBE=false)")
    if enabled("PUBLISH_INSTAGRAM"):
        from .meta import instagram_reel
        print("INSTAGRAM:", instagram_reel())
    if enabled("PUBLISH_FACEBOOK"):
        from .meta import facebook_video
        print("FACEBOOK:", facebook_video(video))


if __name__ == "__main__":
    main()
