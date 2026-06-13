import hashlib
import hmac
import json
import os
from datetime import datetime, timezone

import requests

SECRET = b"hello-there-from-b12"
URL = "https://b12.io/apply/submission"


def iso_timestamp():
    now = datetime.now(timezone.utc)
    return now.isoformat(timespec="milliseconds").replace("+00:00", "Z")


repository_link = f"https://github.com/{os.environ['GITHUB_REPOSITORY']}"
action_run_link = (
    f"https://github.com/{os.environ['GITHUB_REPOSITORY']}"
    f"/actions/runs/{os.environ['GITHUB_RUN_ID']}"
)

payload = {
    "action_run_link": action_run_link,
    "email": os.environ["EMAIL"],
    "name": os.environ["NAME"],
    "repository_link": repository_link,
    "resume_link": os.environ["RESUME_LINK"],
    "timestamp": iso_timestamp(),
}

body = json.dumps(
    payload,
    sort_keys=True,
    separators=(",", ":"),
    ensure_ascii=False,
)

body_bytes = body.encode("utf-8")

print("Payload:", body)

signature = hmac.new(
    SECRET,
    body_bytes,
    hashlib.sha256,
).hexdigest()

headers = {
    "Content-Type": "application/json",
    "X-Signature-256": f"sha256={signature}",
}

response = requests.post(
    URL,
    data=body_bytes,
    headers=headers,
    timeout=30,
)

response.raise_for_status()

result = response.json()

print("Receipt:", result["receipt"])
