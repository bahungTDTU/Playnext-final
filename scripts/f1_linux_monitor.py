"""Procfs/cgroup sampler inside the single-job Docker container, no psutil needed."""
import os
from pathlib import Path
import threading
import time
from scripts.f1_common import save, now


def cgroup_memory(root=Path('/sys/fs/cgroup')):
    """Read kernel counters, preserving unavailable as null rather than zero."""
    version = 2 if (root / 'memory.current').exists() else 1
    names = (('memory.current', 'memory.peak', 'memory.max') if version == 2 else
             ('memory/memory.usage_in_bytes', 'memory/memory.max_usage_in_bytes', 'memory/memory.limit_in_bytes'))
    values = []
    for name in names:
        path = root / name
        value = path.read_text().strip() if path.exists() else None
        values.append(int(value) if value and value.isdigit() else None)
    return {'cgroup_version': version if any(v is not None for v in values) else None,
            'cgroup_current_bytes': values[0], 'cgroup_peak_bytes': values[1], 'cgroup_limit_bytes': values[2]}


class LinuxMonitor:
    def __init__(self, path, rss_limit_bytes=2 * 1024 ** 3):
        self.path = Path(path)
        self.samples = []
        self.stop_event = threading.Event()
        self.start = time.perf_counter()
        self.thread = threading.Thread(target=self.guarded_loop, daemon=True)
        self.rss_limit_bytes = rss_limit_bytes
        self.breach = None

    def guarded_loop(self):
        try:
            self.loop()
        except Exception as error:
            self.breach = 'resource sampler failure: ' + type(error).__name__
            self.write_report()
            os._exit(87)

    def loop(self):
        while not self.stop_event.is_set():
            processes = []
            for folder in Path('/proc').glob('[0-9]*'):
                try:
                    status = dict(line.split(':', 1) for line in (folder / 'status').read_text().splitlines() if ':' in line)
                    counters = dict(line.split(':', 1) for line in (folder / 'io').read_text().splitlines())
                    processes.append({'pid': int(folder.name), 'name': status['Name'].strip(),
                                      'rss_bytes': int(status.get('VmRSS', '0 kB').split()[0]) * 1024,
                                      'read_bytes': int(counters['read_bytes']), 'write_bytes': int(counters['write_bytes'])})
                except (FileNotFoundError, PermissionError, ProcessLookupError):
                    pass
            self.samples.append({'elapsed_seconds': time.perf_counter() - self.start,
                                 'processes': processes, 'tree_rss_bytes': sum(p['rss_bytes'] for p in processes),
                                 **cgroup_memory()})
            if self.samples[-1]['tree_rss_bytes'] > self.rss_limit_bytes:
                self.breach = 'process tree RSS budget'
                self.write_report()
                # The parent/container owns this worker; never signal unrelated host tasks.
                os._exit(86)
            self.stop_event.wait(0.5)

    def __enter__(self):
        self.thread.start()
        return self

    def __exit__(self, *_):
        self.stop_event.set()
        self.thread.join(timeout=2)
        self.write_report()

    def write_report(self):
        peaks = [s['cgroup_peak_bytes'] for s in self.samples if s['cgroup_peak_bytes'] is not None]
        save(self.path, {'at_utc': now(), 'status': 'aborted' if self.breach else 'passed',
                         'breach': self.breach, 'rss_limit_bytes': self.rss_limit_bytes,
                         'scope': 'All processes in isolated single-job Linux container; driver/local executors share one JVM',
                         'peak_tree_rss_bytes': max((s['tree_rss_bytes'] for s in self.samples), default=0),
                         'peak_python_rss_bytes': max((sum(p['rss_bytes'] for p in s['processes'] if 'python' in p['name']) for s in self.samples), default=0),
                         'peak_jvm_rss_bytes': max((sum(p['rss_bytes'] for p in s['processes'] if 'java' in p['name']) for s in self.samples), default=0),
                         'cgroup_version': self.samples[-1]['cgroup_version'] if self.samples else None,
                         'cgroup_peak_bytes': max(peaks) if peaks else None,
                         'cgroup_limit_bytes': self.samples[-1]['cgroup_limit_bytes'] if self.samples else None,
                         'samples': self.samples,
                         'limits': ['RSS sum can double-count shared pages; 0.5s sampling can miss transient RSS spikes.',
                                    'Cgroup peak also includes page cache, not isolated process RSS; Docker enforces2GiB including cache.']})
