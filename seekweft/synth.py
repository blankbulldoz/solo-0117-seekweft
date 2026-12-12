import os
from tempfile import TemporaryDirectory
from .records import ROW


def produce(lane, pairs):
    pending = []
    for i in range(pairs):
        tick = (i // 4) * (5 if lane < 4 else 37) + lane % 2
        op = 2 if (i + lane) % 3 == 0 else 0
        fields = ((i * 17 + lane * 3) % 8192, i % 32, 1 << (i % 4))
        pending.append((tick, i, fields, op))
        pending.append((tick + 1 + (i * 7 + lane) % 13, i, fields, op + 1))
    for tick, _, fields, op in sorted(pending):
        yield ROW.pack(tick, *fields, op)


def prepare(root, pairs=8192):
    if root.exists():
        return
    root.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=root.parent) as temp:
        from pathlib import Path
        stage = Path(temp) / 'trace'
        stage.mkdir()
        for lane in range(6):
            with (stage / f'cpu{lane}.swt').open('wb') as out:
                out.writelines(produce(lane, pairs))
        os.rename(stage, root)
