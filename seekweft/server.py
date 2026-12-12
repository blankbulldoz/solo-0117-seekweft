from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit
from .assets import files
from .fields import Refusal
from .service import Service
from .wire import body_of, respond


class Endpoint(BaseHTTPRequestHandler):
    timeout = 12

    def do_GET(self):
        path = urlsplit(self.path).path
        if path == '/weft/desk':
            respond(self, 200, self.server.app.desk())
        elif path in self.server.assets:
            kind, raw = self.server.assets[path]
            respond(self, 200, raw, kind)
        else:
            respond(self, 404, {'error': '路径不存在'})

    def do_POST(self):
        try:
            path = urlsplit(self.path).path
            if not path.startswith('/weft/'):
                raise Refusal(404, '路径不存在')
            result = self.server.app.execute(path[6:], body_of(self))
        except Refusal as exc:
            respond(self, exc.code, {'error': str(exc)})
        except OSError:
            respond(self, 503, {'error': '轨迹读取失败，请检查介质后重试'})
        else:
            respond(self, 200, result)

    def log_message(self, fmt, *args):
        if self.server.verbose:
            super().log_message(fmt, *args)


class Station(ThreadingHTTPServer):
    request_queue_size = 64

    def __init__(self, address, root, verbose=False):
        self.app, self.assets, self.verbose = Service(root), files(), verbose
        super().__init__(address, Endpoint)
