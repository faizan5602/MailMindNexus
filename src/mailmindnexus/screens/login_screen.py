from kivy.app import App
from kivy.uix.screenmanager import Screen

from mailmindnexus.screens.async_support import run_in_background
from mailmindnexus.services.gmail_api_client import get_profile
from mailmindnexus.services.storage import check_connection
from mailmindnexus.ui import load_layout

load_layout("login.kv")


class LoginScreen(Screen):
    def connect_gmail(self):
        self.ids.status.text = "Opening Google secure sign-in…"
        run_in_background(
            self,
            self._connect_services,
            self._connected,
            self._connection_failed,
        )

    @staticmethod
    def _connect_services():
        profile = get_profile()
        try:
            database_status = f"MySQL connected (server {check_connection()})"
        except Exception as error:
            database_status = f"MySQL unavailable: {error}"
        return profile, database_status

    def _connected(self, result):
        profile, database_status = result
        account = profile.get("emailAddress", "").strip()
        if not account:
            self._connection_failed(
                RuntimeError("Google returned a profile without an email address.")
            )
            return
        App.get_running_app().user_email = account
        self.manager.current = "home"
        home = self.manager.get_screen("home")
        home.set_account_status(account, database_status)

    def _connection_failed(self, error):
        self.ids.status.text = f"Sign-in failed: {error}"

    def set_busy(self, busy):
        self.ids.connect_button.disabled = busy
        self.ids.connect_button.text = (
            "Connecting securely…" if busy else "Continue with Google"
        )
