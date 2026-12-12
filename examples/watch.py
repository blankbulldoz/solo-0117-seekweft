"""观察已启动的独立归并进程，进程更换后重新开始计数。"""
import json
import time
from argparse import ArgumentParser
from .client import Client


def samples(api, seconds, interval):
    end = time.monotonic() + seconds
    last = None
    while time.monotonic() < end:
        data = api('desk')
        now = time.monotonic()
        counters = {**data['load'], **data['process']}
        delta = None
        if last and last[0] == data['boot']:
            delta = {k: counters[k] - last[1][k] for k in
                     ('rows', 'reads', 'fetched', 'pages', 'failed', 'syscr', 'cpu')
                     if k in counters and k in last[1]}
            delta['interval'] = round(now - last[2], 6)
        yield dict(boot=data['boot'], pid=counters['pid'], current=data['history'][0],
                   active=counters['active'], delta=delta)
        last = data['boot'], counters, now
        time.sleep(max(0, min(end - time.monotonic(), interval)))


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--url', default='http://127.0.0.1:8717')
    parser.add_argument('--seconds', type=int, default=5)
    parser.add_argument('--interval', type=float, default=0.25)
    args = parser.parse_args()
    if not 1 <= args.seconds <= 600 or not 0.01 <= args.interval <= 60:
        parser.error('观察时长 1–600 秒，间隔 0.01–60 秒')
    for row in samples(Client(args.url), args.seconds, args.interval):
        print(json.dumps(row), flush=True)
