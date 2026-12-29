# Security notes

## Credentials and account access

- Google access uses OAuth 2.0 with the Gmail scope needed for reading and
  Gmail SMTP XOAUTH2. OAuth tokens are stored in the operating-system keyring.
- The OAuth client file is local configuration. Do not commit it, token files,
  API keys, passwords, or `.env` files.
- Signing out changes the visible account in the UI; it does not revoke the
  Google grant or erase saved credentials.

## Network and message handling

- Gmail API requests use HTTPS.
- SMTP uses port 587 and certificate-verified STARTTLS before XOAUTH2.
- A message is sent only after the user selects **Send email**. AI output is
  inserted into the compose editor and is not sent automatically.
- When enabled, the MySQL cache stores message content in the configured
  database. Apply appropriate access control and at-rest protection to that
  database.
- AI drafting is optional. Only the user-provided brief and subject are sent
  to the configured OpenAI endpoint when **Draft with AI** is selected.

## Operational guidance

Use environment variables for MySQL and AI configuration, and keep their
values in a protected local environment. The Network Activity screen reports
service operations and errors; avoid sharing its output if it contains
account-identifying information.
