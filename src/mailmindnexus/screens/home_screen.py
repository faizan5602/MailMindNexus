from kivy.app import App
from kivy.uix.screenmanager import Screen

from mailmindnexus.ui import load_layout

load_layout("home.kv")


class HomeScreen(Screen):
    def on_pre_enter(self, *args):
        account = getattr(App.get_running_app(), "user_email", "")
        self.ids.account_label.text = account or "Google account not connected"

    def set_account_status(self, account, database_status):
        self.ids.account_label.text = account
        self.ids.database_label.text = database_status

    def go_to_inbox(self):
        self.manager.current = "inbox"

    def go_to_send_email(self):
        self.manager.current = "send_email"

    def go_to_network(self):
        self.manager.current = "network"

    def logout(self):
        App.get_running_app().user_email = ""
        self.manager.current = "login"
