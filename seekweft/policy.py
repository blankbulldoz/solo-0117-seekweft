from collections import deque
from dataclasses import dataclass
from threading import Lock
from .fields import Refusal, number


@dataclass(frozen=True)
class Revision:
    rev: int
    grain: int
    origin: int = 0

    def public(self):
        return dict(rev=self.rev, grain=self.grain, origin=self.origin)


class Policies:
    def __init__(self):
        self.lock = Lock()
        self.history = deque([Revision(1, 64)], maxlen=32)

    def current(self):
        with self.lock:
            return self.history[-1]

    def recent(self):
        with self.lock:
            return [r.public() for r in reversed(self.history)]

    def change(self, body, restore=False):
        expected = number(body, 'expected', 1)
        with self.lock:
            if self.history[-1].rev != expected:
                raise Refusal(409, '策略已更新，请先核对当前代号')
            if restore:
                origin = number(body, 'origin', 1)
                match = next((r for r in self.history if r.rev == origin), None)
                if not match:
                    raise Refusal(404, '目标代不在保留范围')
                grain = match.grain
            else:
                origin, grain = 0, number(body, 'grain', 1, 4096)
            result = Revision(expected + 1, grain, origin)
            self.history.append(result)
            return result.public()
