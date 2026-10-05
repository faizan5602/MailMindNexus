from kivy.uix.screenmanager import Screen
from kivy.lang import Builder
from gmail_api_client import fetch_emails

Builder.load_file('ui/inbox.kv')

class InboxScreen(Screen):
    def on_enter(self):
        # Fetch emails when the screen is entered
        emails = fetch_emails(max_results=5)
        self.display_emails(emails)

    def display_emails(self, emails):
        container = self.ids.email_container
        container.clear_widgets()
        for email in emails:
            from kivy.uix.button import Button
            btn = Button(
                text=f"From: {email['sender']}\nSubject: {email['subject']}",
                size_hint_y=None,
                height=100,
                halign='left',
                valign='middle',
                text_size=(self.width - 40, None)  # important: wrap text nicely
            )
            btn.text_size = (btn.width, None)
            btn.bind(size=lambda instance, value: setattr(instance, 'text_size', (instance.width - 40, None)))
            btn.bind(on_press=lambda instance: self.open_email(email))
            container.add_widget(btn)

    def open_email(self, email):
        from screens.read_email_screen import ReadEmailScreen
        screen = self.manager.get_screen('read_email')
        screen.display_email(email)
        self.manager.current = 'read_email'

    def go_back_home(self):
        self.manager.current = 'home'
