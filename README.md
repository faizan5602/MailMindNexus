# MailMind Nexus

MailMind Nexus is a desktop email client built with Python and Kivy. Gmail
reading uses Google's OAuth 2.0 flow and Gmail HTTPS API. Sending uses Gmail
SMTP with authenticated STARTTLS. Inbox messages can be cached in a local
MySQL database; the optional AI writer is independent of email access.

## Setup

Use Python 3.10 or newer. From the project directory:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Gmail reading (OAuth 2.0)

1. In Google Cloud, enable the Gmail API and create an OAuth client with the
   **Desktop app** application type.
2. Download its client JSON and save it outside version control. By default,
   the application looks for `credentials.json` in the project directory. To
   use another path, set `GOOGLE_OAUTH_CLIENT_FILE`.
3. Use **Continue with Google**. Google opens its consent page in the browser;
   the application requests the Gmail scope needed for inbox reading and SMTP
   XOAUTH2 (`https://mail.google.com/`).
4. OAuth credentials are stored in the operating system keyring. The requested
   `https://mail.google.com/` scope is required by Google's SMTP XOAUTH2 flow
   and is broader than read-only access. Signing out changes the visible
   application account only; it does not revoke or erase saved OAuth
   credentials.

### Gmail sending (SMTP over TLS)

The connected Google account's OAuth access token is used for SMTP XOAUTH2.
Connections use port 587 and STARTTLS with certificate verification. The
application does not send anything until **Send email** is explicitly selected.

### Local MySQL inbox cache

Create the database and configure a MySQL account with access to it:

```sql
CREATE DATABASE email_sender CHARACTER SET utf8mb4;
```

Set the connection values before launch (the database and user can be
customized):

```powershell
$env:MYSQL_HOST = "127.0.0.1"
$env:MYSQL_PORT = "3306"
$env:MYSQL_USER = "mailmind"
$env:MYSQL_PASSWORD = "use-a-local-secret"
$env:MYSQL_DATABASE = "email_sender"
```

Grant the configured user permission to create and use tables in this database.
The app creates its `mail_cache` table on first use and stores messages by
Google account and message ID. If MySQL is not configured or unavailable, Gmail
reading still works and the UI reports that local caching failed; a cached
inbox is used when a live inbox refresh fails and the cache is reachable.

### Optional AI writing assistant

Set `OPENAI_API_KEY` to enable the explicitly invoked draft helper. Optionally
set `MAILMIND_AI_MODEL` (defaults to `gpt-4o-mini`). The brief and subject are
sent to the OpenAI HTTPS endpoint only after selecting **Draft with AI**. The
resulting text is placed in the compose editor for
review; it is never sent automatically. Email access and sending do not depend
on this setting.

## Application

```powershell
python main.py
```

The Network Activity screen records actual OAuth/API, SMTP/STARTTLS, and MySQL
operations, including server responses, elapsed time, and errors. Its check
buttons perform real requests and may require the corresponding credentials
and local services.

## Project layout

```text
MailMindNexus/
├── docs/                         # Architecture, development, security, user guides
├── src/
│   └── mailmindnexus/
│       ├── screens/              # Kivy screen controllers and async UI helpers
│       ├── services/             # Gmail, SMTP, AI, MySQL, activity integrations
│       ├── ui/                   # Kivy layouts and shared theme components
│       └── app.py                # Desktop application composition and window setup
├── main.py                       # Repository-level application launcher
├── requirements.txt              # Runtime dependencies
└── README.md                     # Setup and product overview
```

See the [architecture guide](docs/ARCHITECTURE.md), [development guide](docs/DEVELOPMENT.md),
[security notes](docs/SECURITY.md), and [user guide](docs/USER_GUIDE.md) for details.

## Configuration and security

- Never commit OAuth client JSON, passwords, API keys, or `.env` files.
- Keep environment variables in a protected user/session configuration.
- OAuth tokens are held in the OS keyring rather than a plaintext token file.
- Messages are cached in MySQL according to the host database's access and
  at-rest encryption configuration.
- AI drafting is optional and is disabled unless its API key is configured.
