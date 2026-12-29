"""Kivy-safe helpers for running network and database work off the UI thread."""

import threading

from kivy.clock import Clock


def run_in_background(owner, operation, on_success, on_error, on_finished=None):
    owner.set_busy(True)

    def worker():
        try:
            result = operation()
        except Exception as error:
            Clock.schedule_once(lambda _dt, failure=error: on_error(failure), 0)
        else:
            Clock.schedule_once(lambda _dt: on_success(result), 0)
        finally:
            def finish(_dt):
                owner.set_busy(False)
                if on_finished:
                    on_finished()

            Clock.schedule_once(finish, 0)

    threading.Thread(target=worker, daemon=True).start()
