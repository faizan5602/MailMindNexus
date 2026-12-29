from kivy.uix.screenmanager import Screen

from mailmindnexus.ui import load_layout

load_layout("read_email.kv")


class ReadEmailScreen(Screen):
    def display_email(self, email):
        self.ids.email_sender.text = email.get("sender", "Unknown sender")
        self.ids.email_subject.text = email.get("subject", "No subject")
        self.ids.email_date.text = email.get("date", "")
        self.ids.email_body.text = email.get("body", "(No plain-text body)")

    def go_back_inbox(self):
        self.manager.current = "inbox"
