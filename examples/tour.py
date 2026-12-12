"""按操作选看真实回执，输出适合终端阅读的摘录。"""
import json
import sys
from urllib.error import HTTPError
from .client import local


def show(data):
    print(json.dumps(data, ensure_ascii=False))


def tour(client, action, alternative):
    span = dict(lanes=[5, 0, 2, 4, 1, 3], start=0, stop=100000)
    if action in ('bounds', 'open'):
        if alternative:
            span.update(start=90000) if action == 'bounds' else span.update(lanes=[2, 2])
        return client(action, size=7, **span)
    if action in ('tune', 'restore'):
        show(client('tune', expected=1, grain=1))
        return client(action, expected=1 if alternative else 2, grain=128, origin=1)
    if action == 'web':
        with client.opener.open(client.url[:-5] + ('unknown' if alternative else '')) as resp:
            show(resp.read().decode().split('<title>')[1].split('</title>')[0])
        return client('desk')['process']
    key = client('open', size=7, **span)['cursor']
    first = client('page', cursor=key, page=0)
    show(first)
    if action == 'page':
        return client('page', cursor=key, page=3 if alternative else 1)
    if action == 'retry':
        client('tune', expected=1, grain=256)
        if alternative:
            client('page', cursor=key, page=1)
        return client('page', cursor=key, page=0)
    if action == 'position':
        if alternative:
            client('page', cursor=key, page=1)
        return client('position', cursor=key)
    if action == 'close':
        result = client('close', cursor=key)
        return client('position', cursor=key) if alternative else result
    mark = client('mark', cursor=key)
    show(mark)
    client('close', cursor=key)
    if action == 'mark':
        return client('mark', cursor=key) if alternative else mark
    if action == 'forget':
        result = client('forget', mark=mark['mark'])
        return client('forget', mark=mark['mark']) if alternative else result
    if action == 'resume':
        if alternative:
            client('forget', mark=mark['mark'])
        resumed = client('resume', mark=mark['mark'])
        return client('page', cursor=resumed['cursor'], page=resumed['next'])
    raise ValueError(action)


if __name__ == '__main__':
    with local() as api:
        try:
            show(tour(api, sys.argv[1], '--other' in sys.argv))
        except HTTPError as exc:
            if '--other' not in sys.argv or exc.code >= 500:
                raise
            show(dict(status=exc.code, **json.load(exc)))
