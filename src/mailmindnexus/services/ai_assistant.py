"""Optional, explicitly invoked OpenAI-compatible email drafting helper."""

import json
import os
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from mailmindnexus.services.network_activity import record_activity

API_URL = "https://api.openai.com/v1/chat/completions"


def is_configured():
    return bool(os.environ.get("OPENAI_API_KEY"))


def generate_draft(subject, brief):
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "AI drafting is optional. Set OPENAI_API_KEY to enable it."
        )
    if not brief.strip():
        raise ValueError("Describe what the email should say.")

    payload = {
        "model": os.environ.get("MAILMIND_AI_MODEL", "gpt-4o-mini"),
        "messages": [
            {
                "role": "system",
                "content": (
                    "Write a concise, professional email body. Return only the "
                    "draft, with no subject line or commentary."
                ),
            },
            {
                "role": "user",
                "content": f"Subject: {subject.strip() or '(not set)'}\n\nRequest: {brief.strip()}",
            },
        ],
        "temperature": 0.6,
    }
    request = Request(
        API_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    started = time.monotonic()
    try:
        with urlopen(request, timeout=30) as response:
            result = json.loads(response.read().decode("utf-8"))
            draft = result["choices"][0]["message"]["content"].strip()
        if not draft:
            raise RuntimeError("The AI service returned an empty draft.")
        record_activity(
            "Optional AI drafting",
            "Success",
            "Draft generated over HTTPS; review it before sending",
            time.monotonic() - started,
        )
        return draft
    except (HTTPError, URLError, KeyError, IndexError, ValueError, RuntimeError) as error:
        record_activity(
            "Optional AI drafting",
            "Error",
            f"{type(error).__name__}: {error}",
            time.monotonic() - started,
        )
        raise
