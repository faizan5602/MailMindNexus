from kivy.uix.screenmanager import Screen
from kivy.lang import Builder
from smtp_client import send_email

Builder.load_file('ui/email.kv')

class EmailScreen(Screen):
    def send_email_from_app(self):
        receiver_email = self.ids.receiver.text
        subject = self.ids.subject.text
        body = self.ids.body.text

        if receiver_email and subject and body:
            success = send_email(receiver_email, subject, body)
            if success:
                print("Email sent successfully!")
            else:
                print("Failed to send email.")
        else:
            print("Please fill in all fields.")

    def go_back(self):
        self.manager.current = 'login'
