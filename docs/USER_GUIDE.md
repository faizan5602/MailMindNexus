# User guide

## Connect your Google account

1. Start MailMind Nexus with `python main.py`.
2. Select **Continue with Google** on the welcome screen.
3. Approve the requested Google consent in the browser. The app returns to the
   workspace after authorization.

The app requires a Google Desktop OAuth client JSON in the repository root as
`credentials.json`, or a path supplied with `GOOGLE_OAUTH_CLIENT_FILE`.

## Navigate the workspace

- **Overview** provides shortcuts to the inbox, compose, and network activity.
- **Inbox** refreshes recent Gmail messages. A configured MySQL cache is
  optional and may be used if a live refresh fails.
- Select a message to open its sender, subject, date, and plain-text body.
- **Compose** sends through Gmail SMTP over STARTTLS. Check the recipient,
  subject, and body before selecting **Send email**.
- **Network activity** runs explicit Gmail, SMTP, or database checks and shows
  the recorded results.
- The header's minimize and close buttons minimize or close the desktop app.

## Optional AI drafts

Set `OPENAI_API_KEY` before starting the application to enable **Draft with
AI**. Enter a short brief and optionally a subject, generate a draft, review
and edit it in the message field, then send only if it is ready.
