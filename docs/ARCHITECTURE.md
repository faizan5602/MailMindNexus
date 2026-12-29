# Architecture

MailMind Nexus is a Kivy desktop application. The repository-level `main.py`
adds `src/` to the import path and launches `mailmindnexus.app`. The app module
configures the window, loads the shared KV theme, and mounts the application
screens in a `ScreenManager`. The shared application header exposes minimize
and close actions.

## Layers

- `src/mailmindnexus/screens/` contains screen controllers and the Kivy-safe background worker.
  Controllers own user interaction and update widgets on Kivy's UI thread.
- `src/mailmindnexus/ui/` contains the Kivy language layouts. Shared buttons,
  input styling, navigation, and the window header are defined in `theme.kv`;
  `load_layout` resolves layouts relative to the package rather than the
  process working directory.
- `src/mailmindnexus/services/` contains integrations that do not own UI state:
  - `gmail_api_client.py` handles OAuth and Gmail HTTPS requests.
  - `smtp_client.py` sends email through authenticated SMTP STARTTLS.
  - `storage.py` stores and reads the optional MySQL inbox cache.
  - `ai_assistant.py` creates user-requested drafts through OpenAI.
  - `network_activity.py` records integration operations for the activity UI.

## Typical flows

1. Google  sign-in starts a local OAuth redirect flow and stores credentials in
   the operating-system keyring.
2. Inbox refresh fetches Gmail messages, then attempts to update the optional
   local MySQL cache.
3. Compose validates a message and sends it only after the user selects
   **Send email**. AI-generated content is a draft and still requires review.
4. Network Activity displays operations recorded by the integration layer.

Long-running I/O is started through
`src/mailmindnexus/screens/async_support.py`; completion callbacks are
scheduled onto Kivy's event loop so UI widgets are not mutated from worker
threads.
