"""Launch MailMind Nexus from a repository checkout."""

import sys
from pathlib import Path

SOURCE_ROOT = Path(__file__).resolve().parent / "src"
sys.path.insert(0, str(SOURCE_ROOT))

from mailmindnexus.app import EmailSenderApp


if __name__ == "__main__":
    EmailSenderApp().run()
