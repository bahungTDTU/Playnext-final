"""Decode the immutable Spark Zstd event log using the locked JVM codec, no ETL rerun."""
import argparse
from collections import Counter
import json
from pathlib import Path
from scripts.f1_common import ROOT, save, sha, safe_run_id


if __name__ == '__main__':
    import pyspark
    from py4j.java_gateway import JavaGateway
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--run-id', required=True)
    a = p.parse_args()
    base = ROOT / 'experiments/final' / safe_run_id(a.run_id) / 'spark'
    gateway = JavaGateway.launch_gateway(classpath=str(Path(pyspark.__file__).parent / 'jars' / '*'),
                                         javaopts=['-Xmx256m'], die_on_exit=True)
    counts = Counter()
    io = Counter()
    stages = []
    inputs = {}
    expanded = 0
    try:
        for path in sorted((base / 'events').rglob('*.zstd')):
            inputs[path.relative_to(base).as_posix()] = sha(path)
            j = gateway.jvm
            stream = j.com.github.luben.zstd.ZstdInputStream(j.java.io.FileInputStream(str(path.resolve())))
            reader = j.java.io.BufferedReader(j.java.io.InputStreamReader(stream, 'UTF-8'))
            try:
                while True:
                    line = reader.readLine()
                    if line is None:
                        break
                    expanded += len(line.encode('utf-8'))
                    if expanded > 128 * 1024 * 1024 or len(line) > 16 * 1024 * 1024:
                        raise ValueError('Event audit expanded/line budget exceeded')
                    event = json.loads(line)
                    kind = event['Event']
                    counts[kind] += 1
                    if kind == 'SparkListenerStageCompleted':
                        s = event['Stage Info']
                        stages.append({k: s.get(k) for k in ('Stage ID', 'Stage Attempt ID', 'Stage Name',
                                                            'Number of Tasks', 'Submission Time', 'Completion Time', 'Failure Reason')})
                    if kind == 'SparkListenerTaskEnd':
                        metrics = event.get('Task Metrics', {})
                        for label, group, key in (
                            ('input_bytes', 'Input Metrics', 'Bytes Read'), ('input_rows', 'Input Metrics', 'Records Read'),
                            ('output_bytes', 'Output Metrics', 'Bytes Written'), ('output_rows', 'Output Metrics', 'Records Written'),
                            ('shuffle_read_bytes', 'Shuffle Read Metrics', 'Local Bytes Read'),
                            ('shuffle_write_bytes', 'Shuffle Write Metrics', 'Shuffle Bytes Written')):
                            io[label] += metrics.get(group, {}).get(key, 0)
            finally:
                reader.close()
        if not inputs or not stages or counts['SparkListenerApplicationEnd'] != 1:
            raise ValueError('Event log incomplete')
        save(base / 'event-summary.json', {'status': 'passed', 'inputs': inputs, 'event_counts': dict(counts),
                                          'stages': stages, 'logical_task_io': dict(io), 'expanded_bytes': expanded,
                                          'limits': ['Task counters include repeated actions and shuffles; not unique input size or physical disk traffic.',
                                                     'This decodes historical job events with a small JVM, no data/model rerun.']})
        print(json.dumps({'status': 'passed', 'completed_stages': len(stages), 'task_io': dict(io)}, indent=2))
    finally:
        gateway.shutdown()
