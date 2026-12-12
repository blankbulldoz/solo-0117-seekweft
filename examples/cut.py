"""获取一段可供下游重放的原始 JSON 行流。每行一份完整回执。"""
import json
from argparse import ArgumentParser
from contextlib import nullcontext
from .client import local, Client


def capture(api, args):
    point = api('open', start=args.start, stop=args.stop, size=args.size, lanes=args.lanes)
    key = point['cursor']
    try:
        print(json.dumps(point))
        page = 0
        while True:
            receipt = api('page', cursor=key, page=page)
            print(json.dumps(receipt, ensure_ascii=False))
            if page in args.repeat:
                print(json.dumps(api('page', cursor=key, page=page), ensure_ascii=False))
            if receipt['done']:
                break
            page += 1
    finally:
        api('close', cursor=key)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--url')
    parser.add_argument('--start', type=int, default=0)
    parser.add_argument('--stop', type=int, default=16)
    parser.add_argument('--size', type=int, default=7)
    parser.add_argument('--lanes', type=int, nargs='+', default=list(range(6)))
    parser.add_argument('--repeat', type=int, nargs='+', default=[])
    args = parser.parse_args()
    with (nullcontext(Client(args.url)) if args.url else local()) as api:
        capture(api, args)
