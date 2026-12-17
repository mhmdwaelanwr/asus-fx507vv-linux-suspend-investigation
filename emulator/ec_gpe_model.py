"""Abstract EC queue and level-triggered SCI model; not a hardware emulator."""
from collections import deque

class Controller:
    def __init__(self):
        self._pending = deque()
        self._enabled = False

    @property
    def sci(self):
        return self._enabled and bool(self._pending)

    def enable(self):
        self._enabled = True

    def inject(self, event):
        self._pending.append(event)

    def service(self):
        notifications = []
        while self.sci:
            if self._pending.popleft() == 0x18:
                notifications.append(0x80)
        return notifications
