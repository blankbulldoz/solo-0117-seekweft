from dataclasses import dataclass
from .fields import number, Refusal
from .records import ROW


def lower(file, n, target):
    lo = 0
    while lo < n:
        mid = (lo + n) // 2
        file.seek(mid * ROW.size)
        raw = file.read(ROW.size)
        if len(raw) != ROW.size:
            raise OSError('轨迹不足')
        if ROW.unpack(raw)[0] < target:
            lo = mid + 1
        else:
            n = mid
    return lo


@dataclass(frozen=True)
class Span:
    start: int
    stop: int
    limits: dict

    def describe(self):
        return dict(start=self.start, stop=self.stop, limits=self.limits,
                    total=sum(end - pos for pos, end in self.limits.values()))


def locate(tracks, body):
    start, stop = number(body, 'start'), number(body, 'stop')
    lanes = body.get('lanes')
    if start >= stop:
        raise Refusal(400, '结束拍必须大于起始拍')
    if not isinstance(lanes, list) or not lanes or any(type(i) is not int or i not in tracks for i in lanes) or len(set(lanes)) != len(lanes):
        raise Refusal(400, '请选择有效且不重复的处理器')
    limits = {}
    for lane in sorted(lanes):
        track = tracks[lane]
        with track.path.open('rb') as f:
            limits[lane] = lower(f, track.count, start), lower(f, track.count, stop)
    return Span(start, stop, limits)
