import hashlib
import json


def extend(previous, rows):
    payload = json.dumps(rows, ensure_ascii=False, separators=(',', ':')).encode()
    digest = hashlib.sha256(payload).digest()
    return digest.hex(), hashlib.sha256(bytes.fromhex(previous) + digest).hexdigest()
