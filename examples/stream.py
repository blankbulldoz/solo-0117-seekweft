"""并发回放与现场换代。只对隔离演示实例使用。"""
import json
from argparse import ArgumentParser
from concurrent.futures import ThreadPoolExecutor
from contextlib import nullcontext
from math import ceil
from threading import Barrier
from time import perf_counter
from .client import local, Client


def scan(api, key, gate):
    gate.wait(10)
    page, elapsed, counts = 0, [], {}
    try:
        while True:
            start = perf_counter()
            item = api('page', cursor=key, page=page)
            elapsed.append((perf_counter() - start) * 1000)
            rev = item['rev']
            counts[rev] = counts.get(rev, 0) + len(item['rows'])
            if item['done']:
                return elapsed, item['chain'], counts
            page += 1
    finally:
        api('close', cursor=key)


def replay(api, size, grain, switch, workers):
    start = api('desk')
    rev = api('tune', grain=grain, expected=start['history'][0]['rev'])['rev']
    keys = []
    try:
        for _ in range(workers):
            opened = api('open', lanes=list(range(6)), start=0, stop=2**53-1, size=size)
            keys.append(opened['cursor'])
    except Exception:
        for key in keys:
            api('close', cursor=key)
        raise
    before = api('desk')
    overlap = None
    with ThreadPoolExecutor(workers) as pool:
        gate = Barrier(workers + 1)
        futures = [pool.submit(scan, api, key, gate) for key in keys]
        begin = perf_counter()
        gate.wait(10)
        if switch:
            while not all(f.done() for f in futures):
                shot = api('desk')['load']
                if shot['active'] and shot['pages'] > before['load']['pages']:
                    change = api('tune', expected=rev, grain=switch)
                    overlap = dict(active=shot['active'], published=change, after=api('desk')['load']['active'])
                    break
        results = [f.result() for f in futures]
        wall = perf_counter() - begin
    after = api('desk')
    ms = sorted(t for times, _, _ in results for t in times)
    delta = {k: after['load'][k] - before['load'][k] for k in ('pages','rows','reads','fetched','failed')}
    return dict(**delta, seconds=round(wall, 4), p95_ms=round(ms[ceil(.95 * len(ms))-1], 3),
                rows_per_second=int(delta['rows'] / wall), boot=[before['boot'], after['boot']],
                process=[before['process'], after['process']], overlap=overlap,
                deliveries=[dict(chain=chain, by_revision=counts) for _, chain, counts in results])


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--url')
    parser.add_argument('--size', type=int, default=1024)
    parser.add_argument('--grain', type=int, default=64)
    parser.add_argument('--switch', type=int)
    parser.add_argument('--workers', type=int, choices=range(1, 9), default=4)
    args = parser.parse_args()
    with (nullcontext(Client(args.url)) if args.url else local()) as api:
        print(json.dumps(replay(api, args.size, args.grain, args.switch, args.workers)))
