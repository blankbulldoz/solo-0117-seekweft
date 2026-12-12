import os
import resource
import sys
from pathlib import Path


def observe():
    linux = sys.platform.startswith('linux')
    usage = resource.getrusage(resource.RUSAGE_SELF)
    data = dict(pid=os.getpid(), cpu=round(usage.ru_utime + usage.ru_stime, 6),
                peak_kib=usage.ru_maxrss // (1024 if sys.platform == 'darwin' else 1))
    if linux:
        try:
            for line in Path('/proc/self/io').read_text().splitlines():
                key, value = line.split(':')
                if key in ('rchar', 'syscr', 'read_bytes'):
                    data[key] = int(value)
            data['fds'] = len(os.listdir('/proc/self/fd')) - 1
        except OSError:
            pass
    return data
