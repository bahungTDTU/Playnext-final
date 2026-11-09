"""Exercise the Linux RSS abort guard in a disposable, bounded Docker job."""
import argparse
import json
from pathlib import Path
import subprocess

from scripts.f1_common import ROOT, save, now


def check(image, destination):
    destination = Path(destination).resolve()
    destination.mkdir(parents=True, exist_ok=False)
    worker = ('from pathlib import Path\nimport time\n'
              'from scripts.f1_linux_monitor import LinuxMonitor\n'
              'with LinuxMonitor(Path("/guard/linux-memory.json"), rss_limit_bytes=1):\n'
              '    time.sleep(5)\n')
    command = ['docker', 'run', '--rm', '--network', 'none', '--memory', '128m',
               '--memory-swap', '128m', '--cpus', '1', '--mount',
               f'type=bind,source={destination},target=/guard', '--entrypoint', 'python', image,
               '-c', worker]
    result = subprocess.run(command, capture_output=True, text=True, timeout=30)
    memory = json.loads((destination / 'linux-memory.json').read_text(encoding='utf-8'))
    checks = {'worker_exit_86': result.returncode == 86,
              'rss_breach_reported': memory['breach'] == 'process tree RSS budget',
              'aborted': memory['status'] == 'aborted',
              'cgroup_measured': memory['cgroup_peak_bytes'] > 0,
              'container_limit_exact': memory['cgroup_limit_bytes'] == 128 * 1024 ** 2,
              'rss_measured': memory['peak_tree_rss_bytes'] > 1}
    report = {'checked_at_utc': now(), 'status': 'passed' if all(checks.values()) else 'failed',
              'checks': checks, 'exit_code': result.returncode, 'command': command,
              'stdout': result.stdout, 'stderr': result.stderr,
              'limit': 'Forced 1-byte RSS budget tests abort logic; no physical OOM experiment.'}
    save(destination / 'verification.json', report)
    assert all(checks.values()), checks
    print(json.dumps({'status': report['status'], 'cgroup_version': memory['cgroup_version'],
                      'exit_code': result.returncode}, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--image', required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    check(args.image, ROOT / args.output)
