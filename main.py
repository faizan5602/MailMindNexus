from kivy.app import App
from kivy.uix.screenmanager import ScreenManager
from screens.login_screen import LoginScreen
from screens.home_screen import HomeScreen
from screens.inbox_screen import InboxScreen
from screens.send_email_screen import SendEmailScreen
from screens.read_email_screen import ReadEmailScreen

class EmailSenderApp(App):
    def build(self):
        sm = ScreenManager()
        sm.add_widget(LoginScreen(name='login'))
        sm.add_widget(HomeScreen(name='home'))
        sm.add_widget(InboxScreen(name='inbox'))
        sm.add_widget(SendEmailScreen(name='send_email'))
        sm.add_widget(ReadEmailScreen(name='read_email'))
        return sm

if __name__ == "__main__":
    EmailSenderApp().run()
