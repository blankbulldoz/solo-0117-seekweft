import heapq
from contextlib import ExitStack
from .readers import SliceReader


def collect(tracks, span, positions, size, grain):
    positions = positions.copy()
    rows, heads = [], []
    with ExitStack() as stack:
        readers = {}
        for lane, pos in positions.items():
            reader = SliceReader(stack, tracks[lane], span.limits[lane][1], grain)
            readers[lane] = reader
            head = reader.peek(pos)
            if head:
                heapq.heappush(heads, head)
        while heads and len(rows) < size:
            row = heapq.heappop(heads)
            rows.append(row)
            lane = row[1]
            positions[lane] += 1
            if len(rows) < size:
                head = readers[lane].peek(positions[lane])
                if head:
                    heapq.heappush(heads, head)
        io = {k: dict(reads=r.reads, fetched=r.fetched) for k, r in readers.items()}
    return rows, positions, io
