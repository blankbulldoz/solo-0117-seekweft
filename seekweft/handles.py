from contextlib import contextmanager
from secrets import token_hex
from threading import Lock
from .fields import Refusal


class Handles:
    def __init__(self):
        self.items = {}
        self.lock = Lock()

    def add(self, value):
        with self.lock:
            if len(self.items) >= 64:
                raise Refusal(429, '名额已满，请先释放闲置项')
            key = token_hex(12)
            self.items[key] = value
            return key

    def get(self, key, remove=False):
        with self.lock:
            if key not in self.items:
                raise Refusal(404, '标识不存在或已释放')
            return self.items.pop(key) if remove else self.items[key]

    def count(self):
        with self.lock:
            return len(self.items)

    @contextmanager
    def active(self, key):
        cursor = self.get(key)
        with cursor.lock:
            if cursor.closed:
                raise Refusal(404, '读口已关闭')
            yield cursor
