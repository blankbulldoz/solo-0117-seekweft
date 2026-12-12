from .fields import Refusal


def capture(registry, cursor):
    point = cursor.point
    if point.done:
        raise Refusal(410, '末页之后没有可接读的内容')
    key = registry.add(point)
    return dict(mark=key, **point.describe())


def release(registry, key):
    point = registry.get(key, remove=True)
    return dict(released=key, chain=point.chain, next=point.page)
