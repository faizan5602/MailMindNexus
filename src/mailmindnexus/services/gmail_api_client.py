"""Gmail OAuth and HTTPS API operations."""

import base64
import json
import os
import time
from email.header import decode_header, make_header
from pathlib import Path

from mailmindnexus.services.network_activity import record_activity

SCOPES = ["https://mail.google.com/"]
KEYRING_SERVICE = "MailMindNexus"
KEYRING_USERNAME = "gmail-oauth"


def _load_credentials():
    try:
        import keyring
        from google.oauth2.credentials import Credentials
    except ImportError as error:
        raise RuntimeError(
            "Google OAuth dependencies are missing. Install requirements.txt."
        ) from error

    raw_credentials = keyring.get_password(KEYRING_SERVICE, KEYRING_USERNAME)
    if not raw_credentials:
        return None, keyring
    return Credentials.from_authorized_user_info(json.loads(raw_credentials)), keyring


def get_credentials():
    """Return credentials with current Gmail scopes, refreshing or authorizing as needed."""
    try:
        from google.auth.transport.requests import Request
        from google_auth_oauthlib.flow import InstalledAppFlow
    except ImportError as error:
        raise RuntimeError(
            "Google OAuth dependencies are missing. Install requirements.txt."
        ) from error

    started = time.monotonic()
    record_activity("OAuth", "Started", "Checking secure Gmail credentials")
    try:
        credentials, keyring = _load_credentials()
        if credentials and not credentials.has_scopes(SCOPES):
            credentials = None
        if credentials and credentials.expired and credentials.refresh_token:
            refresh_started = time.monotonic()
            credentials.refresh(Request())
            keyring.set_password(
                KEYRING_SERVICE, KEYRING_USERNAME, credentials.to_json()
            )
            record_activity(
                "OAuth token refresh",
                "Success",
                "Google accepted the token refresh over HTTPS",
                time.monotonic() - refresh_started,
            )
        elif not credentials or not credentials.valid:
            client_file = Path(
                os.environ.get("GOOGLE_OAUTH_CLIENT_FILE", "credentials.json")
            ).expanduser()
            if not client_file.is_file():
                raise FileNotFoundError(
                    "OAuth client file not found. Set GOOGLE_OAUTH_CLIENT_FILE "
                    "to your downloaded Google Desktop OAuth client JSON."
                )
            flow = InstalledAppFlow.from_client_secrets_file(
                str(client_file), SCOPES
            )
            credentials = flow.run_local_server(
                host="127.0.0.1", port=0, open_browser=True
            )
            keyring.set_password(
                KEYRING_SERVICE, KEYRING_USERNAME, credentials.to_json()
            )
            record_activity(
                "OAuth authorization",
                "Success",
                "Google authorization completed; token stored in OS keyring",
                time.monotonic() - started,
            )

        if not credentials or not credentials.valid:
            raise RuntimeError("Google did not return valid OAuth credentials.")
        record_activity(
            "OAuth",
            "Success",
            "Gmail authorization is valid and stored in the OS keyring",
            time.monotonic() - started,
        )
        return credentials
    except Exception as error:
        record_activity(
            "OAuth",
            "Error",
            f"{type(error).__name__}: {error}",
            time.monotonic() - started,
        )
        raise


def authenticate_gmail():
    """Return an authenticated Gmail service using securely stored OAuth credentials."""
    try:
        from googleapiclient.discovery import build
    except ImportError as error:
        raise RuntimeError(
            "Google API dependencies are missing. Install requirements.txt."
        ) from error
    credentials = get_credentials()
    try:
        service = build("gmail", "v1", credentials=credentials, cache_discovery=False)
        return service
    except Exception as error:
        record_activity("Gmail API client", "Error", f"{type(error).__name__}: {error}")
        raise


def get_access_token():
    credentials = get_credentials()
    if not credentials.token:
        raise RuntimeError("Google did not provide an SMTP access token.")
    return credentials.token


def get_profile():
    """Authenticate and retrieve the actual Gmail account profile over HTTPS."""
    service = authenticate_gmail()
    started = time.monotonic()
    try:
        profile = service.users().getProfile(userId="me").execute()
        record_activity(
            "Gmail profile HTTPS",
            "Success",
            f"Google returned HTTP 200; account {profile.get('emailAddress', 'unknown')}",
            time.monotonic() - started,
        )
        return profile
    except Exception as error:
        record_activity(
            "Gmail profile HTTPS",
            "Error",
            f"{type(error).__name__}: {error}",
            time.monotonic() - started,
        )
        raise


def _decode_header_value(value):
    try:
        return str(make_header(decode_header(value or "")))
    except (UnicodeDecodeError, LookupError, TypeError):
        return value or ""


def _extract_plain_text(payload):
    """Find a readable text/plain body, including nested multipart messages."""
    parts = payload.get("parts", [])
    for part in parts:
        if part.get("mimeType") == "text/plain":
            data = part.get("body", {}).get("data")
            if data:
                try:
                    return base64.urlsafe_b64decode(data + "==").decode(
                        "utf-8", errors="replace"
                    )
                except (ValueError, TypeError):
                    return ""
        nested = _extract_plain_text(part)
        if nested:
            return nested

    if not parts and payload.get("mimeType") == "text/plain":
        data = payload.get("body", {}).get("data")
        if data:
            try:
                return base64.urlsafe_b64decode(data + "==").decode(
                    "utf-8", errors="replace"
                )
            except (ValueError, TypeError):
                return ""
    return ""


def fetch_emails(max_results=20):
    """Fetch inbox messages from Gmail; errors are raised for the UI to report."""
    service = authenticate_gmail()
    started = time.monotonic()
    try:
        response = (
            service.users()
            .messages()
            .list(userId="me", labelIds=["INBOX"], maxResults=max_results)
            .execute()
        )
        ids = response.get("messages", [])
        record_activity(
            "Gmail inbox HTTPS",
            "Success",
            f"Google returned HTTP 200; {len(ids)} message(s) listed",
            time.monotonic() - started,
        )

        emails = []
        for item in ids:
            message_started = time.monotonic()
            message = (
                service.users()
                .messages()
                .get(userId="me", id=item["id"], format="full")
                .execute()
            )
            payload = message.get("payload", {})
            headers = {
                header.get("name", "").lower(): _decode_header_value(
                    header.get("value", "")
                )
                for header in payload.get("headers", [])
            }
            emails.append(
                {
                    "id": message.get("id", item["id"]),
                    "sender": headers.get("from", "Unknown sender"),
                    "subject": headers.get("subject", "No subject"),
                    "body": _extract_plain_text(payload) or "(No plain-text body)",
                    "date": headers.get("date", ""),
                    "snippet": message.get("snippet", ""),
                }
            )
            record_activity(
                "Gmail message HTTPS",
                "Success",
                f"Google returned message {item['id']}",
                time.monotonic() - message_started,
            )
        return emails
    except Exception as error:
        record_activity(
            "Gmail inbox HTTPS",
            "Error",
            f"{type(error).__name__}: {error}",
            time.monotonic() - started,
        )
        raise
