"""Compatibility alias for the original compose screen name."""

from mailmindnexus.screens.send_email_screen import SendEmailScreen


class EmailScreen(SendEmailScreen):
    def go_back(self):
        self.manager.current = "login"
