from kivy.uix.screenmanager import Screen
from kivy.lang import Builder

Builder.load_file('ui/home.kv')

class HomeScreen(Screen):
    def go_to_inbox(self):
        self.manager.current = 'inbox'

    def go_to_send_email(self):
        self.manager.current = 'send_email'

    def logout(self):
        self.manager.current = 'login'
