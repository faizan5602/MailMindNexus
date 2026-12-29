from kivy.app import App
from kivy.uix.screenmanager import Screen

from mailmindnexus.screens.async_support import run_in_background
from mailmindnexus.services import ai_assistant
from mailmindnexus.services.smtp_client import send_email
from mailmindnexus.ui import load_layout

load_layout("send_email.kv")


class SendEmailScreen(Screen):
    def on_pre_enter(self, *args):
        if ai_assistant.is_configured():
            self.ids.ai_status.text = "Optional AI drafting is ready"
            self.ids.ai_button.disabled = False
        else:
            self.ids.ai_status.text = "AI is off — set OPENAI_API_KEY to enable"
            self.ids.ai_button.disabled = True

    def send_email_from_app(self):
        recipient = self.ids.to_email.text.strip()
        subject = self.ids.subject.text
        body = self.ids.message.text
        self.ids.status.text = "Connecting to Gmail SMTP over TLS…"
        sender = App.get_running_app().user_email
        run_in_background(
            self,
            lambda: send_email(recipient, subject, body, sender),
            self._sent,
            self._send_failed,
        )

    def _sent(self, _result):
        self.ids.status.text = "Message accepted by Gmail SMTP."
        self.ids.message.text = ""

    def _send_failed(self, error):
        self.ids.status.text = f"Send failed: {error}"

    def generate_with_ai(self):
        subject = self.ids.subject.text
        brief = self.ids.ai_brief.text
        self.ids.ai_status.text = "Generating a draft over HTTPS…"
        run_in_background(
            self,
            lambda: ai_assistant.generate_draft(subject, brief),
            self._draft_ready,
            self._draft_failed,
        )

    def _draft_ready(self, draft):
        self.ids.message.text = draft
        self.ids.ai_status.text = "Draft ready — review it before sending"

    def _draft_failed(self, error):
        self.ids.ai_status.text = f"AI draft failed: {error}"

    def set_busy(self, busy):
        self.ids.send_button.disabled = busy
        self.ids.ai_button.disabled = busy or not ai_assistant.is_configured()
        if busy:
            self.ids.send_button.text = "Working…"
        else:
            self.ids.send_button.text = "Send email"

    def go_back_home(self):
        self.manager.current = "home"
