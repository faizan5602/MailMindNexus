from kivy.uix.screenmanager import Screen
from kivy.lang import Builder

Builder.load_file('ui/read_email.kv')

class ReadEmailScreen(Screen):
    def display_email(self, email):
        sender = email.get('sender', 'Unknown Sender')
        subject = email.get('subject', 'No Subject')
        body = email.get('body', 'No Body')

        self.ids.email_sender.text = f"From: {sender}"
        self.ids.email_subject.text = f"Subject: {subject}"
        self.ids.email_body.text = body

    def go_back_inbox(self):
        self.manager.current = 'inbox'
