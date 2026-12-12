from argparse import ArgumentParser
from pathlib import Path
from .server import Station
from .synth import prepare


def main():
    parser = ArgumentParser(description='寻序 · 块设备轨迹归并')
    parser.add_argument('--host', default='127.0.0.1')
    parser.add_argument('--port', type=int, default=8717)
    parser.add_argument('--root', type=Path, default=Path('.seekweft'))
    parser.add_argument('--pairs', type=int, default=8192)
    parser.add_argument('--verbose', action='store_true')
    args = parser.parse_args()
    if not 1 <= args.pairs <= 262144:
        parser.error('每路发起数需在 1 至 262144 之间')
    prepare(args.root, args.pairs)
    with Station((args.host, args.port), args.root, args.verbose) as station:
        print(f'寻序已就绪 http://{args.host}:{station.server_port}', flush=True)
        try:
            station.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == '__main__':
    main()
