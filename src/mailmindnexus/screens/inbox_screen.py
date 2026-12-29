from kivy.app import App
from kivy.uix.button import Button
from kivy.uix.screenmanager import Screen

from mailmindnexus.services.gmail_api_client import fetch_emails
from mailmindnexus.screens.async_support import run_in_background
from mailmindnexus.services.storage import cache_emails, get_cached_emails
from mailmindnexus.ui import load_layout

load_layout("inbox.kv")


class InboxScreen(Screen):
    def on_enter(self, *args):
        self.refresh_inbox()

    def refresh_inbox(self):
        self.ids.status.text = "Refreshing your inbox securely…"
        self.ids.refresh_button.disabled = True
        account = App.get_running_app().user_email
        run_in_background(
            self,
            lambda: self._load_messages(account),
            self._show_messages,
            self._load_failed,
            self._finished,
        )

    @staticmethod
    def _load_messages(account):
        try:
            emails = fetch_emails(max_results=30)
        except Exception as live_error:
            try:
                cached = get_cached_emails(account)
            except Exception as cache_error:
                raise RuntimeError(
                    f"Live inbox failed ({live_error}); local cache failed "
                    f"({cache_error})."
                ) from live_error
            return cached, f"Live inbox failed: {live_error}. Showing local cache."

        try:
            cache_emails(account, emails)
        except Exception as cache_error:
            return emails, f"Live inbox loaded; local cache unavailable: {cache_error}"
        return emails, "Inbox synced with Gmail and saved to the local MySQL cache."

    def _show_messages(self, result):
        emails, status = result
        self.ids.status.text = status
        container = self.ids.email_container
        container.clear_widgets()
        if not emails:
            self.ids.empty_state.text = "Your inbox is empty."
            self.ids.empty_state.opacity = 1
            self.ids.empty_state.disabled = False
            return
        self.ids.empty_state.opacity = 0
        self.ids.empty_state.disabled = True
        for email in emails:
            button = Button(
                text=f"{email.get('sender', 'Unknown sender')}\n"
                f"{email.get('subject', 'No subject')}\n"
                f"{email.get('snippet', email.get('date', ''))}",
                size_hint_y=None,
                height=86,
                halign="left",
                valign="middle",
                text_size=(None, None),
                background_normal="",
                background_color=(1, 1, 1, 1),
                color=(0.12, 0.16, 0.23, 1),
                font_size="14sp",
                padding=(18, 12),
            )
            button.bind(
                size=lambda instance, _size: setattr(
                    instance, "text_size", (instance.width - 36, None)
                )
            )
            button.bind(
                on_press=lambda _instance, selected=email: self.open_email(selected)
            )
            container.add_widget(button)

    def _load_failed(self, error):
        self.ids.status.text = f"Could not load inbox: {error}"
        self.ids.empty_state.text = "Unable to load messages. Check Network Activity."
        self.ids.empty_state.opacity = 1
        self.ids.empty_state.disabled = False

    def _finished(self):
        self.ids.refresh_button.disabled = False

    def set_busy(self, busy):
        self.ids.refresh_button.disabled = busy
        if busy:
            self.ids.refresh_button.text = "Refreshing…"
        else:
            self.ids.refresh_button.text = "Refresh"

    def open_email(self, email):
        screen = self.manager.get_screen("read_email")
        screen.display_email(email)
        self.manager.current = "read_email"

    def go_back_home(self):
        self.manager.current = "home"
