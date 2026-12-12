from collections import Counter
from contextlib import contextmanager
from threading import Lock
from time import perf_counter_ns


class Meter:
    def __init__(self):
        self.lock, self.live = Lock(), Counter()
        self.totals = Counter(pages=0, rows=0, reads=0, fetched=0, replay=0, failed=0, busy_us=0)

    def replayed(self):
        with self.lock:
            self.totals['replay'] += 1

    @contextmanager
    def measure(self, revision):
        start = perf_counter_ns()
        with self.lock:
            self.live[revision.rev] += 1
        sample = {}
        try:
            yield sample
        finally:
            with self.lock:
                self.live[revision.rev] -= 1
                if not self.live[revision.rev]:
                    del self.live[revision.rev]
                self.totals['busy_us'] += (perf_counter_ns() - start) // 1000
                if not sample:
                    self.totals['failed'] += 1
                else:
                    self.totals.update(pages=1, rows=sample['rows'])
                    for item in sample['io'].values():
                        self.totals.update(item)

    def publish(self, policies, body, restore):
        # 在同一临界区读取在途集合，确保这些归并不会在换代前退出。
        with self.lock:
            result = policies.change(body, restore)
            return dict(**result, active=dict(self.live))

    def snapshot(self):
        with self.lock:
            return dict(active=dict(self.live), **self.totals)
