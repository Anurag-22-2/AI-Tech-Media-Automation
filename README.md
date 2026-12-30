# AI Tech Media Automation

Hindi AI-tech faceless-host content pipeline: presenter-style Hindi script → natural Hindi narration → branded illustrated scenes with subtle motion → vertical MP4 → optional YouTube upload. The host is voice-only; videos use motion graphics and on-screen explainers rather than a visible presenter. Includes GitHub Actions scheduling and an n8n manual-dispatch template.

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

## Video format\n\nThe generator creates 9:16 faceless-host explainers with a Hindi voiceover, an opening hook, short visual chapters, topic-matched vector illustrations, subtle zoom motion, channel branding and a closing follow CTA. The visuals are locally drawn graphics, not stock footage or a real screen recording. Review the generated MP4 and adjust the script before publishing.\n\n## Quality and safety

Review scripts and videos before enabling public publishing. Use original explanations and visuals, verify claims against official sources, and avoid repetitive or copied AI content. Reach and monetization are never guaranteed.
