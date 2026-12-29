import logging

from kivy.config import Config

Config.set("graphics", "width", "1440")
Config.set("graphics", "height", "900")
Config.set("graphics", "minimum_width", "1080")
Config.set("graphics", "minimum_height", "700")

# requests-oauthlib includes token response data in DEBUG messages.
logging.getLogger("requests_oauthlib").setLevel(logging.WARNING)

from kivy.app import App
from kivy.core.window import Window
from kivy.lang import Builder
from kivy.properties import ObjectProperty, StringProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.screenmanager import FadeTransition, ScreenManager

from mailmindnexus.ui import load_layout

load_layout("theme.kv")

from mailmindnexus.screens.home_screen import HomeScreen
from mailmindnexus.screens.inbox_screen import InboxScreen
from mailmindnexus.screens.login_screen import LoginScreen
from mailmindnexus.screens.network_screen import NetworkScreen
from mailmindnexus.screens.read_email_screen import ReadEmailScreen
from mailmindnexus.screens.send_email_screen import SendEmailScreen


class EmailSenderApp(App):
    user_email = StringProperty("")
    screen_manager = ObjectProperty(None)

    def build(self):
        self.title = "MailMind Nexus"
        manager = ScreenManager(transition=FadeTransition(duration=0.16))
        manager.add_widget(LoginScreen(name="login"))
        manager.add_widget(HomeScreen(name="home"))
        manager.add_widget(InboxScreen(name="inbox"))
        manager.add_widget(SendEmailScreen(name="send_email"))
        manager.add_widget(ReadEmailScreen(name="read_email"))
        manager.add_widget(NetworkScreen(name="network"))
        manager.current = "login"
        self.screen_manager = manager
        root = BoxLayout(orientation="vertical", spacing=0)
        root.add_widget(Builder.load_string("WindowHeader:"))
        root.add_widget(manager)
        return root

    @staticmethod
    def minimize_window():
        Window.minimize()

    def close_window(self):
        self.stop()

