import os
from .records import ROW, event


class SliceReader:
    """缓存只属于这一页。下一页从实际交付位置重开。"""
    def __init__(self, stack, track, end, grain):
        self.track, self.end, self.grain = track, end, grain
        self.stack, self.file = stack, None
        self.base, self.data = 0, b''
        self.reads = self.fetched = 0

    def peek(self, index):
        if index >= self.end:
            return None
        if not self.base <= index < self.base + len(self.data) // ROW.size:
            if self.file is None:
                self.file = self.stack.enter_context(self.track.path.open('rb', buffering=0))
            size = ROW.size * min(self.grain, self.end - index)
            self.data = os.pread(self.file.fileno(), size, index * ROW.size)
            if len(self.data) != size:
                raise OSError('轨迹中途截断')
            self.reads += 1
            self.base = index
            self.fetched += size // ROW.size
        return event(self.data, (index - self.base) * ROW.size, self.track.lane, index)
