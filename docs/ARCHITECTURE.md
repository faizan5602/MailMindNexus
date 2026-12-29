# Architecture

MailMind Nexus is a Kivy desktop application. `main.py` configures the window,
loads the shared KV theme, and mounts the application screens in a
`ScreenManager`. The shared application header exposes minimize and close
actions.

## Layers

- `screens/` contains screen controllers and the Kivy-safe background worker.
  Controllers own user interaction and update widgets on Kivy's UI thread.
- `ui/` contains the Kivy language layouts. Shared buttons, input styling,
  navigation, and the window header are defined in `theme.kv`.
- `services/` contains integrations that do not own UI state:
  - `gmail_api_client.py` handles OAuth and Gmail HTTPS requests.
  - `smtp_client.py` sends email through authenticated SMTP STARTTLS.
  - `storage.py` stores and reads the optional MySQL inbox cache.
  - `ai_assistant.py` creates user-requested drafts through OpenAI.
  - `network_activity.py` records integration operations for the activity UI.

## Typical flows

1. Google sign-in starts a local OAuth redirect flow and stores credentials in
   the operating-system keyring.
2. Inbox refresh fetches Gmail messages, then attempts to update the optional
   local MySQL cache.
3. Compose validates a message and sends it only after the user selects
   **Send email**. AI-generated content is a draft and still requires review.
4. Network Activity displays operations recorded by the integration layer.

Long-running I/O is started through `screens/async_support.py`; completion
callbacks are scheduled onto Kivy's event loop so UI widgets are not mutated
from worker threads.
