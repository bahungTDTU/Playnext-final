"""Pure summaries for future real HTTP samples; never synthesize measurements."""
import math


def percentile(values, probability):
    values=sorted(values)
    if not values:return None
    if not 0 <= probability <= 1:raise ValueError('Invalid probability')
    index=(len(values)-1)*probability
    low,high=math.floor(index),math.ceil(index)
    return values[low]+(values[high]-values[low])*(index-low)


def summarize(samples, elapsed_seconds):
    if not samples or not math.isfinite(elapsed_seconds) or elapsed_seconds <= 0:
        raise ValueError('Nonempty samples and positive batch wall time required')
    for row in samples:
        if not math.isfinite(row['elapsed_ms']) or row['elapsed_ms'] < 0:
            raise ValueError('Every attempt, including timeout, needs elapsed_ms')
        if type(row['status']) is not int or (row['status'] != 0 and not 100 <= row['status'] <= 599):
            raise ValueError('HTTP status or zero for transport failure required')
        if type(row['correct']) is not bool:
            raise ValueError('Explicit response correctness required')
    successful=[r for r in samples if 200 <= r['status'] < 300 and r['correct']]
    all_times=[r['elapsed_ms'] for r in samples]
    good_times=[r['elapsed_ms'] for r in successful]
    return {'attempts':len(samples),'successful':len(successful),'failed':len(samples)-len(successful),
            'error_rate':1-len(successful)/len(samples),'elapsed_seconds':elapsed_seconds,
            'attempts_per_second':len(samples)/elapsed_seconds,'successful_per_second':len(successful)/elapsed_seconds,
            'all_attempts_p50_ms':percentile(all_times,.5),'all_attempts_p95_ms':percentile(all_times,.95),
            'successful_p50_ms':percentile(good_times,.5),'successful_p95_ms':percentile(good_times,.95),
            'percentile_method':'linear interpolation at (n-1)*p; failures retained separately and in all_attempts'}
