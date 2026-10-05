from kivy.uix.screenmanager import Screen
from kivy.lang import Builder
from smtp_client import send_email

Builder.load_file('ui/send_email.kv')

class SendEmailScreen(Screen):
    def send_email_from_app(self):
        to_email = self.ids.to_email.text
        subject = self.ids.subject.text
        message = self.ids.message.text

        result = send_email(to_email, subject, message)

        if result:
            print("Email sent successfully!")
            self.ids.status.text = "Email sent!"
        else:
            print("Failed to send email.")
            self.ids.status.text = "Failed to send email."

    def go_back_home(self):
        self.manager.current = 'home'
