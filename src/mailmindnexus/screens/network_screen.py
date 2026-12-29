from kivy.app import App
from kivy.graphics import Color, RoundedRectangle
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.screenmanager import Screen

from mailmindnexus.services.gmail_api_client import get_profile
from mailmindnexus.services.network_activity import get_activity
from mailmindnexus.screens.async_support import run_in_background
from mailmindnexus.services.smtp_client import test_smtp_connection
from mailmindnexus.services.storage import check_connection
from mailmindnexus.ui import load_layout

load_layout("network.kv")


class ActivityRow(BoxLayout):
    def __init__(self, event, **kwargs):
        super().__init__(orientation="vertical", size_hint_y=None, height=76, **kwargs)
        with self.canvas.before:
            Color(1, 1, 1, 1)
            self._background = RoundedRectangle(pos=self.pos, size=self.size, radius=[10])
        self.bind(
            pos=lambda *_: self._update_background(),
            size=lambda *_: self._update_background(),
        )
        status_color = (
            (0.12, 0.53, 0.37, 1)
            if event["status"] == "Success"
            else (0.72, 0.26, 0.25, 1)
            if event["status"] == "Error"
            else (0.38, 0.40, 0.47, 1)
        )
        duration = (
            f" / {event['duration'] * 1000:.0f} ms"
            if event.get("duration") is not None
            else ""
        )
        top = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(32))
        title = Label(
            text=f"{event['operation']}  /  {event['time']}",
            color=(0.12, 0.16, 0.23, 1),
            font_size="13sp",
            bold=True,
            halign="left",
            valign="middle",
            text_size=(None, None),
        )
        title.bind(
            width=lambda instance, width: setattr(
                instance, "text_size", (max(0, width - dp(8)), None)
            )
        )
        status = Label(
            text=event["status"] + duration,
            color=status_color,
            font_size="12sp",
            halign="right",
            valign="middle",
            text_size=(None, None),
            size_hint_x=None,
            width=dp(165),
        )
        top.add_widget(title)
        top.add_widget(status)
        self.add_widget(top)
        detail = Label(
            text=event["detail"],
            color=(0.38, 0.42, 0.49, 1),
            font_size="11sp",
            halign="left",
            valign="top",
            size_hint_y=None,
            height=dp(38),
        )
        detail.bind(
            width=lambda instance, width: setattr(
                instance, "text_size", (max(0, width - dp(8)), None)
            )
        )
        self.add_widget(detail)

    def _update_background(self):
        self._background.pos = self.pos
        self._background.size = self.size

class NetworkScreen(Screen):
    def on_enter(self, *args):
        self.refresh_activity()

    def refresh_activity(self):
        container = self.ids.activity_container
        container.clear_widgets()
        events = get_activity()
        self.ids.activity_count.text = f"{len(events)} recorded operation(s)"
        if not events:
            self.ids.empty_state.opacity = 1
            self.ids.empty_state.disabled = False
            self.ids.empty_state.height = dp(62)
        else:
            self.ids.empty_state.opacity = 0
            self.ids.empty_state.disabled = True
            self.ids.empty_state.height = 0
            for event in events:
                container.add_widget(ActivityRow(event))
        container.height = container.minimum_height

    def check_gmail(self):
        self._run_check("Checking Gmail OAuth and HTTPS…", get_profile)

    def check_smtp(self):
        sender = App.get_running_app().user_email
        self._run_check(
            "Checking Gmail SMTP and STARTTLS…",
            lambda: test_smtp_connection(sender),
        )

    def check_mysql(self):
        self._run_check("Checking local MySQL connection…", check_connection)

    def _run_check(self, message, operation):
        self.ids.status.text = message
        run_in_background(
            self,
            operation,
            self._check_succeeded,
            self._check_failed,
            self._check_finished,
        )

    def _check_succeeded(self, result):
        if isinstance(result, dict):
            detail = result.get("emailAddress", "Gmail account connected")
        else:
            detail = str(result)
        self.ids.status.text = f"Connection succeeded: {detail}"
        self.refresh_activity()

    def _check_failed(self, error):
        self.ids.status.text = f"Connection failed: {error}"
        self.refresh_activity()

    def _check_finished(self):
        self.set_busy(False)

    def set_busy(self, busy):
        for button_id in ("gmail_button", "smtp_button", "mysql_button"):
            self.ids[button_id].disabled = busy

    def back_home(self):
        self.manager.current = "home"
