"""Gmail SMTP submission with authenticated STARTTLS."""

import smtplib
import ssl
import time
from email.message import EmailMessage
from email.utils import parseaddr

from mailmindnexus.services.gmail_api_client import get_access_token, get_profile
from mailmindnexus.services.network_activity import record_activity

SMTP_HOST = "smtp.gmail.com"
SMTP_PORT = 587


def _settings(sender_email=None):
    sender = (sender_email or "").strip()
    if not sender:
        sender = get_profile().get("emailAddress", "").strip()
    if parseaddr(sender)[1] != sender or "@" not in sender:
        raise ValueError("A valid Gmail account must be connected before sending.")
    return sender, get_access_token()


def _validate_recipient(receiver_email):
    recipient = (receiver_email or "").strip()
    if parseaddr(recipient)[1] != recipient or "@" not in recipient:
        raise ValueError("Enter a valid recipient email address.")
    return recipient


def _connect_and_login(sender_email=None):
    sender, access_token = _settings(sender_email)
    started = time.monotonic()
    server = smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=20)
    try:
        code, response = server.ehlo()
        record_activity(
            "SMTP EHLO",
            "Success" if code == 250 else "Error",
            f"{code} {response.decode('utf-8', errors='replace')}",
            time.monotonic() - started,
        )
        if code != 250:
            raise smtplib.SMTPResponseException(code, response)
        tls_started = time.monotonic()
        try:
            code, response = server.starttls(context=ssl.create_default_context())
        except Exception as error:
            record_activity(
                "SMTP STARTTLS",
                "Error",
                f"{type(error).__name__}: {error}",
                time.monotonic() - tls_started,
            )
            raise
        record_activity(
            "SMTP STARTTLS",
            "Success" if code == 220 else "Error",
            f"{code} {response.decode('utf-8', errors='replace')}",
            time.monotonic() - tls_started,
        )
        if code != 220:
            raise smtplib.SMTPResponseException(code, response)
        server.ehlo()
        auth_started = time.monotonic()
        auth_string = f"user={sender}\x01auth=Bearer {access_token}\x01\x01".encode(
            "utf-8"
        )
        try:
            code, response = server.auth(
                "XOAUTH2", lambda _challenge=None: auth_string
            )
        except Exception as error:
            record_activity(
                "SMTP OAuth2 authentication",
                "Error",
                f"{type(error).__name__}: {error}",
                time.monotonic() - auth_started,
            )
            raise
        record_activity(
            "SMTP OAuth2 authentication",
            "Success" if code == 235 else "Error",
            f"{code} {response.decode('utf-8', errors='replace')}",
            time.monotonic() - auth_started,
        )
        return server, sender
    except Exception:
        server.close()
        raise


def test_smtp_connection(sender_email=None):
    """Perform a real SMTP connection, TLS handshake, and Gmail authentication."""
    started = time.monotonic()
    record_activity("SMTP connection", "Started", f"Connecting to {SMTP_HOST}:{SMTP_PORT}")
    try:
        server, sender = _connect_and_login(sender_email)
        server.quit()
        record_activity(
            "SMTP connection",
            "Success",
            f"Authenticated as {sender}; STARTTLS active",
            time.monotonic() - started,
        )
        return sender
    except Exception as error:
        record_activity(
            "SMTP connection",
            "Error",
            f"{type(error).__name__}: {error}",
            time.monotonic() - started,
        )
        raise


def send_email(receiver_email, subject, body, sender_email=None):
    """Send an email through Gmail SMTP over STARTTLS."""
    recipient = _validate_recipient(receiver_email)
    if not (subject or "").strip():
        raise ValueError("Enter a subject before sending.")
    if not (body or "").strip():
        raise ValueError("Write a message before sending.")

    started = time.monotonic()
    record_activity("SMTP send", "Started", "Submitting one message through Gmail SMTP")
    try:
        server, sender = _connect_and_login(sender_email)
        message = EmailMessage()
        message["From"] = sender
        message["To"] = recipient
        message["Subject"] = subject.strip()
        message.set_content(body)
        refused = server.send_message(message)
        server.quit()
        if refused:
            raise RuntimeError(f"SMTP refused delivery to: {', '.join(refused)}")
        record_activity(
            "SMTP send",
            "Success",
            "Gmail SMTP accepted one message",
            time.monotonic() - started,
        )
        return True
    except Exception as error:
        record_activity(
            "SMTP send",
            "Error",
            f"{type(error).__name__}: {error}",
            time.monotonic() - started,
        )
        raise
