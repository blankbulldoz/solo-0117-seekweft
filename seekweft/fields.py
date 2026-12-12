class Refusal(Exception):
    def __init__(self, code, reason):
        self.code = code
        super().__init__(reason)


def number(body, key, low=0, high=2**53-1):
    val = body.get(key)
    if type(val) is not int or not low <= val <= high:
        raise Refusal(400, f'{key} 需要 {low} 至 {high} 的整数')
    return val


def identity(body, key):
    value = body.get(key)
    if not isinstance(value, str) or not value:
        raise Refusal(400, f'缺少有效标识 {key}')
    return value
