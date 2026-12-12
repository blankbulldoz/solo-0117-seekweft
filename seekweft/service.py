from secrets import token_hex
from .bookmarks import capture, release
from .bounds import locate
from .cursors import Cursor, Progress
from .fields import Refusal, identity, number
from .handles import Handles
from .media import catalog
from .meter import Meter
from .policy import Policies
from .process import observe


class Service:
    def __init__(self, root):
        self.tracks = catalog(root)
        self.boot = token_hex(10)
        self.meter, self.policies = Meter(), Policies()
        self.cursors, self.marks = Handles(), Handles()

    def desk(self):
        return dict(boot=self.boot, process=observe(), load=self.meter.snapshot(),
                    cursors=self.cursors.count(), marks=self.marks.count(),
                    tracks=[t.describe() for t in self.tracks.values()],
                    history=self.policies.recent())

    def attach(self, point):
        return dict(cursor=self.cursors.add(Cursor(point)), **point.describe())

    def execute(self, action, body):
        if action in ('bounds', 'open'):
            span = locate(self.tracks, body)
            if action == 'bounds':
                return span.describe()
            size = number(body, 'size', 1, 4096)
            return self.attach(Progress(span, size, {k: v[0] for k, v in span.limits.items()}))
        if action == 'resume':
            return self.attach(self.marks.get(identity(body, 'mark')))
        if action == 'forget':
            return release(self.marks, identity(body, 'mark'))
        if action in ('tune', 'restore'):
            return self.meter.publish(self.policies, body, action == 'restore')
        if action not in ('page', 'position', 'mark', 'close'):
            raise Refusal(404, '没有此操作')
        key = identity(body, 'cursor')
        with self.cursors.active(key) as cursor:
            if action == 'page':
                return cursor.turn(self, number(body, 'page'))
            if action == 'mark':
                return capture(self.marks, cursor)
            if action == 'position':
                return cursor.point.describe()
            self.cursors.get(key, remove=True)
            cursor.closed = True
            return dict(closed=key, **cursor.point.describe())
