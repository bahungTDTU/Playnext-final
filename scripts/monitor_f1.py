"""Monitor an owned subprocess tree and terminate only that tree at budget breach."""
import json
from pathlib import Path
import shutil
import subprocess
import time
import psutil
from scripts.f1_common import ROOT, GIB, now, save


def measured(command, report_dir, budgets, size_paths=(), require_gate=True, abort_callback=None):
    report_dir = Path(report_dir)
    report_dir.mkdir(parents=True, exist_ok=False)
    gate = []
    for _ in range(3):
        gate.append(psutil.virtual_memory().available / GIB)
        time.sleep(0.2)
    disk = shutil.disk_usage(ROOT).free / GIB
    if require_gate and (min(gate) < budgets['ram_available_min_gib_before_launch'] or
                         disk < budgets['disk_free_min_gib']):
        result = {'status': 'gate-blocked', 'at_utc': now(), 'ram_available_gib': gate,
                  'disk_free_gib': disk, 'command': command}
        save(report_dir / 'monitor.json', result)
        return result
    start = time.perf_counter()
    owned = {}
    samples = []
    breach = None
    size_max = 0
    stdout = (report_dir / 'stdout.txt').open('w', encoding='utf-8')
    stderr = (report_dir / 'stderr.txt').open('w', encoding='utf-8')
    child = subprocess.Popen(command, cwd=ROOT, stdout=stdout, stderr=stderr)
    root = psutil.Process(child.pid)

    def alive_owned():
        result = []
        for pid, created in list(owned.items()):
            try:
                p = psutil.Process(pid)
                if p.create_time() == created:
                    result.append(p)
            except psutil.Error:
                pass
        return result

    def stop_owned():
        processes = alive_owned()
        for p in reversed(processes):
            try:
                p.terminate()
            except psutil.Error:
                pass
        _, alive = psutil.wait_procs(processes, timeout=3)
        for p in alive:
            try:
                p.kill()
            except psutil.Error:
                pass

    try:
        while child.poll() is None:
            try:
                processes = [root] + root.children(recursive=True)
            except psutil.Error:
                processes = alive_owned()
            cells = []
            for p in processes:
                try:
                    owned[p.pid] = p.create_time()
                    io = p.io_counters()
                    cells.append({'pid': p.pid, 'name': p.name(), 'rss_bytes': p.memory_info().rss,
                                  'read_bytes': io.read_bytes, 'write_bytes': io.write_bytes})
                except psutil.Error:
                    pass
            elapsed = time.perf_counter() - start
            available = psutil.virtual_memory().available
            rss = sum(p['rss_bytes'] for p in cells)
            if len(samples) % 4 == 0:
                size = sum(p.stat().st_size for folder in size_paths for p in Path(folder).rglob('*') if p.is_file())
                size_max = max(size_max, size)
                if size > budgets['output_and_temp_max_gib'] * GIB:
                    breach = 'output/temp budget'
            samples.append({'elapsed_seconds': elapsed, 'available_bytes': available,
                            'tree_rss_bytes': rss, 'processes': cells})
            if rss > budgets['process_tree_rss_max_gib'] * GIB:
                breach = 'process tree RSS budget'
            elif available < budgets['ram_available_abort_below_gib'] * GIB:
                breach = 'system RAM floor'
            elif elapsed > budgets['stage_timeout_seconds']:
                breach = 'stage timeout'
            if breach:
                if abort_callback:
                    abort_callback()
                stop_owned()
                break
            time.sleep(budgets['resource_poll_seconds'])
        code = child.wait(timeout=10)
        remaining = alive_owned()
        if remaining:
            _, remaining = psutil.wait_procs(remaining, timeout=2)
            if remaining:
                stop_owned()
    finally:
        stdout.close()
        stderr.close()
    result = {'status': 'aborted' if breach else ('passed' if code == 0 else 'failed'),
              'at_utc': now(), 'command': command, 'exit_code': code, 'breach': breach,
              'elapsed_seconds': time.perf_counter() - start, 'gate_ram_gib': gate, 'gate_disk_gib': disk,
              'peak_tree_rss_bytes': max((s['tree_rss_bytes'] for s in samples), default=0),
              'peak_python_rss_bytes': max((sum(p['rss_bytes'] for p in s['processes'] if 'python' in p['name'].lower()) for s in samples), default=0),
              'peak_jvm_rss_bytes': max((sum(p['rss_bytes'] for p in s['processes'] if 'java' in p['name'].lower()) for s in samples), default=0),
              'min_available_gib': min((s['available_bytes'] / GIB for s in samples), default=min(gate)),
              'max_output_temp_bytes_observed': size_max, 'samples': samples,
              'limits': ['0.5s sampling can miss short spikes; summed RSS may double-count shared pages.',
                         'Python/JVM peaks need not coincide; local executors share the driver JVM.',
                         'OS process read/write counters are logical I/O, not isolated physical disk traffic.',
                         'This is an ETL process tree measurement, not API latency or per-model RAM.']}
    save(report_dir / 'monitor.json', result)
    return result
