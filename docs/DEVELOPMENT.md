# Development

## Requirements

- Python 3.10 or newer
- Windows, macOS, or Linux with a working Kivy-supported graphics environment
- Gmail Desktop OAuth client JSON for live email features
- Optional MySQL server for inbox caching
- Optional OpenAI API key for AI drafting

## Local setup

From the repository root on Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python main.py
```

Use the equivalent `.venv/bin/activate` command on macOS/Linux. See the root
README for OAuth, MySQL, and optional AI configuration.

## Making changes

- Keep application code under `src/mailmindnexus/`. Put screen behavior in
  `screens/`, service/network logic in `services/`, and Kivy layouts in `ui/`.
- Keep reusable visual rules in `ui/theme.kv`; screen-specific layout belongs
  in the matching `ui/*.kv` file. Load layouts through `mailmindnexus.ui` so
  the app works regardless of the current working directory.
- Keep credentials, generated tokens, and local environment files out of git.
- Perform blocking network and database work with `run_in_background` rather
  than on Kivy's UI thread.

## Validation

Check Python syntax without opening the desktop window:

```powershell
python -m compileall main.py src/mailmindnexus
```

Then launch `python main.py` to validate KV loading, screen navigation, and
window controls in a graphical session. Live service actions require their
respective configuration.
