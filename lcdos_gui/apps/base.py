"""Minimal interface shared by internal desktop applications."""

class BaseApp:
    title = "Application"

    def on_open(self):
        pass

    def handle_event(self, event, context):
        pass

    def draw(self, surface, area, fonts):
        raise NotImplementedError
