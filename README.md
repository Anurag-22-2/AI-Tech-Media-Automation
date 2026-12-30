# AI Tech Media Automation

AI Tech Hindi faceless voiceover pipeline. The current daily series is **तेरहवीं मंज़िल: कमरा नंबर 13**, an original 50-part Hindi supernatural mystery. It generates one connected episode per day, Hindi narration, cinematic horror scenes with an optional photo background asset, subtle motion, a vertical MP4, metadata, and an optional YouTube upload. The host is voice-only; there is no visible presenter. Includes GitHub Actions scheduling and an n8n manual-dispatch template.

## Windows 11 setup

Install Python 3.12, Git and FFmpeg, then add FFmpeg's bin directory to PATH.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
ffmpeg -version
python -m app.main
```

If activation is blocked, run:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

## Gemini

Create an API key at https://aistudio.google.com/app/apikey and set GEMINI_API_KEY in .env. Without a key, the project uses a fallback script. Free quotas can change.

## YouTube OAuth

1. Create a project at https://console.cloud.google.com/.
2. Enable YouTube Data API v3.
3. Configure the OAuth consent screen and create an OAuth Client ID for a Desktop app.
4. Download the JSON file as client_secrets.json in the project root.
5. Run python scripts/youtube_oauth.py and authorize the app.
6. Keep client_secrets.json and token.json private.
7. Add YOUTUBE_CLIENT_SECRETS_JSON and YOUTUBE_TOKEN_JSON as GitHub repository secrets. Add GEMINI_API_KEY if used.
8. Test with PUBLISH_YOUTUBE=false. After verification, enable the PUBLISH_YOUTUBE repository variable and keep YOUTUBE_PRIVACY_STATUS=private initially.

Official upload guide: https://developers.google.com/youtube/v3/guides/uploading_a_video

## GitHub Actions

Allow Actions in Settings → Actions → General. Run Actions → Daily AI Tech Content → Run workflow. The scheduled job is configured for 10:15 AM India time (04:45 UTC). Scheduled jobs may be delayed and are not 24/7 compute. Public repository schedules may be disabled after 60 days without repository activity. Generated MP4 files are stored as artifacts for 7 days.

## Instagram and Facebook

Meta publishing is disabled by default. Instagram Reels publishing requires a Professional account, app permissions, an access token, account ID and a publicly reachable HTTPS media URL. GitHub Actions artifacts are not a permanent public media host. Facebook Page video publishing requires a Page token and permissions. Never automate personal-profile posting through unofficial methods.

## n8n

Import n8n/workflow_manual_trigger.json into self-hosted n8n. Replace OWNER, REPO and the placeholder GitHub token with your own values. Prefer an n8n Header Auth credential instead of hardcoding a token. Local n8n is not cloud hosting or 24/7 compute.

## Video format\n\nThe generator creates 9:16 faceless-host videos with Hindi narration, an opening hook, illustrated horror scenes, subtle zoom motion, channel branding and a cliffhanger CTA. The 50-part story outline is in `data/horror_series.json`. Episode 1 is scheduled for 1 January 2027 (India time); the episode number is derived from the India date, so rerunning the workflow on the same date regenerates that same part. The horror renderer supports a cinematic photo background at `assets/horror_haveli.jpg`; if that optional asset is absent, it falls back to locally drawn horror graphics. Review the generated MP4 before enabling public publishing.\n\n## Quality and safety

Review scripts and videos before enabling public publishing. Use original explanations and visuals, verify claims against official sources, and avoid repetitive or copied AI content. Reach and monetization are never guaranteed.
\n\n## Daily horror-series publishing\n\nThe GitHub Actions workflow runs daily at 10:15 AM India time. It generates the episode for that India date and saves the MP4 as a downloadable artifact. To publish to YouTube automatically, add `YOUTUBE_CLIENT_SECRETS_JSON` and `YOUTUBE_TOKEN_JSON` as repository Actions secrets, add `GEMINI_API_KEY` for richer episode scripts, and set the repository Actions variable `PUBLISH_YOUTUBE` to `true`. Keep `YOUTUBE_PRIVACY_STATUS` set to `private` for initial tests; change it to `public` only after you have reviewed test uploads. Without the YouTube secrets and variable, the workflow only generates the video artifact. Do not paste API keys or OAuth tokens into chat or commit them to Git.\n