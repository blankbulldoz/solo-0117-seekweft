from dataclasses import dataclass
from threading import Lock
from .fields import Refusal
from .merge import collect
from .receipt import extend


@dataclass(frozen=True)
class Progress:
    span: object
    size: int
    positions: dict
    page: int = 0
    chain: str = '00' * 32
    done: bool = False

    def describe(self):
        return dict(**self.span.describe(), size=self.size, positions=self.positions,
                    next=self.page, chain=self.chain, done=self.done)


class Cursor:
    def __init__(self, point):
        self.lock = Lock()
        self.point, self.last, self.closed = point, None, False

    def turn(self, service, page):
        p = self.point
        if self.last is not None and page == p.page - 1:
            service.meter.replayed()
            return self.last
        if page != p.page:
            raise Refusal(409, '只能读取下一页或重取最近交付页')
        if p.done:
            raise Refusal(410, '已经到达末页')
        revision = service.policies.current()
        with service.meter.measure(revision) as sample:
            rows, after, io = collect(service.tracks, p.span, p.positions, p.size, revision.grain)
            digest, chain = extend(p.chain, rows)
            done = all(pos == p.span.limits[k][1] for k, pos in after.items())
            receipt = dict(page=page, rows=rows, positions=after, done=done,
                           sha256=digest, chain=chain, io=io, **revision.public())
            sample.update(rows=len(rows), io=io)
            self.point = Progress(p.span, p.size, after, page + 1, chain, done)
            self.last = receipt
            return receipt
