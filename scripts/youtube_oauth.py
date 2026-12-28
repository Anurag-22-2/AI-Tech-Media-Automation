from pathlib import Path
from google_auth_oauthlib.flow import InstalledAppFlow

root = Path(__file__).resolve().parents[1]
flow = InstalledAppFlow.from_client_secrets_file(
    str(root / "client_secrets.json"),
    ["https://www.googleapis.com/auth/youtube.upload"]
)
credentials = flow.run_local_server(port=0, access_type="offline", prompt="consent")
(root / "token.json").write_text(credentials.to_json(), encoding="utf-8")
print("token.json created. Do not commit it.")
