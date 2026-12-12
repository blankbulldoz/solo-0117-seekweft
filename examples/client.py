"""短连接回放客户端，既可连接运行中的服务，也可以打开临时独立现场。"""
import json
import tempfile
from contextlib import contextmanager
from pathlib import Path
from threading import Thread
from urllib.request import Request, build_opener, ProxyHandler
from seekweft.server import Station
from seekweft.synth import prepare


class Client:
    def __init__(self, url):
        self.url = url.rstrip('/') + '/weft/'
        self.opener = build_opener(ProxyHandler({}))

    def __call__(self, action, **payload):
        data = None if action == 'desk' else json.dumps(payload).encode()
        req = Request(self.url + action, data, {'Content-Type': 'application/json'})
        with self.opener.open(req, timeout=15) as response:
            return json.load(response)


@contextmanager
def local():
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder) / 'raw'
        prepare(root)
        with Station(('127.0.0.1', 0), root) as service:
            worker = Thread(target=service.serve_forever, args=(0.03,))
            worker.start()
            try:
                yield Client(f'http://127.0.0.1:{service.server_port}')
            finally:
                service.shutdown()
                worker.join()
