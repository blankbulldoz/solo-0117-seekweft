import hashlib
from dataclasses import dataclass
from pathlib import Path
from .records import ROW


@dataclass(frozen=True)
class Track:
    lane: int
    path: Path
    count: int
    last: int
    fingerprint: str

    def describe(self):
        return dict(lane=self.lane, count=self.count, last=self.last, sha256=self.fingerprint)


def inspect_track(path, lane):
    previous = -1
    active = {}
    digest = hashlib.sha256()
    count = 0
    with path.open('rb') as src:
        for raw in iter(lambda: src.read(65536), b''):
            if len(raw) % ROW.size:
                raise ValueError(f'{path} 含残行')
            digest.update(raw)
            for tick, sector, tag, length, phase in ROW.iter_unpack(raw):
                if tick < previous or phase > 3 or not length:
                    raise ValueError(f'{path} 行 {count} 内容或次序异常')
                identity = (sector, length, phase // 2)
                if phase % 2:
                    if active.pop(tag, None) != identity:
                        raise ValueError(f'{path} 完成无对应发起')
                elif tag in active:
                    raise ValueError(f'{path} 标签占用')
                else:
                    active[tag] = identity
                previous, count = tick, count + 1
    if active or not count:
        raise ValueError(f'{path} 为空或尚未完成')
    return Track(lane, path, count, previous, digest.hexdigest())


def catalog(root):
    return {lane: inspect_track(root / f'cpu{lane}.swt', lane) for lane in range(6)}
