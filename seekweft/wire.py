import json
from .fields import Refusal


def body_of(req):
    if req.headers.get_content_type() != 'application/json':
        raise Refusal(415, '请求需要 JSON')
    size = req.headers.get('Content-Length', '')
    if not size.isdecimal() or len(size) > 6 or int(size) > 8192:
        raise Refusal(413, '请求长度无效或超过 8192 字节')
    try:
        body = json.loads(req.rfile.read(int(size)).decode())
    except (ValueError, RecursionError):
        raise Refusal(400, '无法解读 JSON') from None
    if not isinstance(body, dict):
        raise Refusal(400, '请求须为对象')
    return body


def respond(req, status, data, kind='application/json'):
    if not isinstance(data, bytes):
        data = json.dumps(data, ensure_ascii=False, separators=(',', ':')).encode()
    req.send_response(status)
    req.send_header('Content-Type', kind + '; charset=utf-8')
    req.send_header('Content-Length', str(len(data)))
    req.send_header('Cache-Control', 'no-store')
    req.end_headers()
    req.wfile.write(data)
