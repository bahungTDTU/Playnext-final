"""Real native Spark SQL ETL. Only bounded, cleaned pilot outputs reach Python."""
import argparse
import contextlib
import io
import json
import os
from pathlib import Path
import platform
import time
from scripts.f1_common import ROOT, save, verify_conversion, now
from scripts.reference_f1 import QUALITY_KEYS


def etl(spark, conversion, output, report_dir, max_rows=100000):
    from pyspark.sql import functions as F, types as T, Window
    from pyspark import StorageLevel
    start = time.perf_counter()
    m = verify_conversion(conversion)
    if m['status'] != 'completed':
        raise ValueError('Conversion must be completed')
    out = Path(output)
    out.mkdir(parents=True, exist_ok=False)
    report_dir = Path(report_dir)
    report_dir.mkdir(parents=True, exist_ok=True)
    schemas = {
        'metadata': T.StructType([T.StructField('row_index', T.LongType()),
                                  T.StructField('source_id', T.StringType()),
                                  T.StructField('title', T.StringType()),
                                  T.StructField('tags', T.ArrayType(T.StringType(), False)),
                                  T.StructField('genres', T.ArrayType(T.StringType(), False))]),
        'reviews': T.StructType([T.StructField('row_index', T.LongType()),
                                 T.StructField('review_index', T.LongType()),
                                 T.StructField('user_id', T.StringType()),
                                 T.StructField('source_id', T.StringType()),
                                 T.StructField('recommend', T.BooleanType()),
                                 T.StructField('posted', T.StringType())]),
        'selected': T.StructType([T.StructField('user_id', T.StringType())]),
        'users': T.StructType([T.StructField('row_index', T.LongType()),
                               T.StructField('user_id', T.StringType())])}
    def read(kind):
        paths = [(Path(conversion) / c['path']).resolve().as_posix() for c in m['chunks'][kind]]
        if not paths:
            raise ValueError(f'No input chunks: {kind}')
        return spark.read.schema(schemas[kind]).option('mode', 'FAILFAST').json(paths)
    quality = dict.fromkeys(QUALITY_KEYS, 0)
    metadata = read('metadata').withColumn('source_id', F.trim('source_id')).persist(StorageLevel.MEMORY_AND_DISK)
    valid_id = F.col('source_id').isNotNull() & F.col('source_id').rlike('^[0-9]+$')
    quality['metadata_rows'] = metadata.count()
    quality['metadata_invalid_id'] = metadata.filter(~F.coalesce(valid_id, F.lit(False))).count()
    valid_meta = metadata.filter(valid_id)
    quality['metadata_duplicate_id'] = valid_meta.count() - valid_meta.select('source_id').distinct().count()
    games = (valid_meta.withColumn('_rank', F.row_number().over(Window.partitionBy('source_id').orderBy('row_index')))
             .filter('_rank = 1').select('source_id', 'title', 'tags', 'genres')
             .persist(StorageLevel.MEMORY_AND_DISK))
    selected = read('selected')
    nusers = selected.count()
    if nusers > max_rows or selected.select('user_id').distinct().count() != nusers:
        raise ValueError('Selected user budget/uniqueness failed')
    if selected.filter(F.col('user_id').isNull() | (F.length(F.trim('user_id')) == 0)).count():
        raise ValueError('Invalid selected user')
    # Spark independently verifies retained IDs exist in complete raw user rows.
    raw_users = read('users').filter(F.col('user_id').isNotNull() & (F.length(F.trim('user_id')) > 0))
    if selected.join(raw_users.select('user_id').distinct(), 'user_id', 'left_anti').count():
        raise ValueError('Sample contains a non-source user')
    reviews = (read('reviews').join(F.broadcast(selected), 'user_id', 'inner')
               .withColumn('source_id', F.trim('source_id')).persist(StorageLevel.MEMORY_AND_DISK))
    quality['selected_review_rows'] = reviews.count()
    quality['invalid_item_id'] = reviews.filter(~F.coalesce(valid_id, F.lit(False))).count()
    with_id = reviews.filter(valid_id)
    quality['invalid_label'] = with_id.filter(F.col('recommend').isNull()).count()
    valid = (with_id.filter(F.col('recommend').isNotNull())
             .withColumn('posted_date', F.try_to_timestamp(
                 F.regexp_replace(F.regexp_replace('posted', '^Posted ', ''), r'\.$', ''),
                 F.lit('MMMM d, yyyy')).cast('date')))
    summary = valid.agg(F.count('*').alias('rows'), F.count('posted_date').alias('dated'),
                        F.sum(F.col('recommend').cast('int')).alias('positive')).first()
    quality.update(complete_date=summary.dated, incomplete_date=summary.rows - summary.dated,
                   positive_rows=summary.positive or 0, negative_rows=summary.rows - (summary.positive or 0))
    groups = (valid.groupBy('user_id', 'source_id').agg(
        F.count('*').alias('observations'), F.min(F.col('recommend').cast('int')).alias('min_label'),
        F.max(F.col('recommend').cast('int')).alias('max_label'), F.min('posted_date').alias('posted_date'))
        .persist(StorageLevel.MEMORY_AND_DISK))
    q = groups.agg(F.sum(F.col('observations') - 1).alias('duplicates'),
                   F.sum((F.col('min_label') != F.col('max_label')).cast('int')).alias('conflicts'),
                   F.sum((F.col('max_label') == 0).cast('int')).alias('negatives')).first()
    quality.update(duplicate_pair_rows=q.duplicates or 0, conflicting_pairs_removed=q.conflicts or 0,
                   negative_pairs_removed=q.negatives or 0)
    positive = groups.filter((F.col('min_label') == 1) & (F.col('max_label') == 1))
    quality['positive_pairs_without_metadata'] = positive.join(games, 'source_id', 'left_anti').count()
    mask = lambda: F.sha2(F.concat(F.lit('ucsd-steam-v1:'), F.col('user_id')), 256)
    interactions = (positive.join(games.select('source_id'), 'source_id', 'inner')
                    .select(mask().alias('user_id'), 'source_id', F.lit(True).alias('positive'), 'posted_date')
                    .persist(StorageLevel.MEMORY_AND_DISK))
    ni = interactions.count()
    if ni > max_rows:
        raise ValueError('Cleaned interaction export budget exceeded')
    final_games = games.join(interactions.select('source_id').distinct(), 'source_id', 'inner')
    users = (selected.select(mask().alias('user_id'))
             .join(interactions.groupBy('user_id').count().withColumnRenamed('count', 'history_count'), 'user_id', 'left')
             .fillna(0, ['history_count']))
    tag_counts = final_games.select(F.explode('tags').alias('feature')).groupBy('feature').count()
    genre_counts = final_games.select(F.explode('genres').alias('feature')).groupBy('feature').count()
    tables = {'interactions': interactions, 'games': final_games, 'users': users,
              'tag_stats': tag_counts, 'genre_stats': genre_counts}
    save(report_dir / 'quality.json', quality)
    plans = {}
    tables_info = {}
    write_start = time.perf_counter()
    for name, df in tables.items():
        text = io.StringIO()
        with contextlib.redirect_stdout(text):
            df.explain(mode='formatted')
        plans[name] = text.getvalue()
        df.coalesce(2).write.mode('errorifexists').parquet((out / name).resolve().as_posix())
        # Audit the persisted Parquet, rather than just a pre-write DataFrame.
        persisted = spark.read.parquet((out / name).resolve().as_posix())
        tables_info[name] = {'rows': persisted.count(), 'schema': persisted.schema.jsonValue(),
                             'partitions_before_write': df.rdd.getNumPartitions(),
                             'parquet_files': len(list((out / name).glob('*.parquet'))),
                             'bytes': sum(p.stat().st_size for p in (out / name).rglob('*') if p.is_file())}
    etl_seconds = time.perf_counter() - start
    save(report_dir / 'plans.json', plans)
    # Compact audit exports have explicit row gates, no whole-raw collect/toPandas.
    def compact(name, order):
        persisted = spark.read.parquet((out / name).resolve().as_posix())
        if tables_info[name]['rows'] > max_rows:
            raise ValueError(f'Compact {name} row budget exceeded')
        return [r.asDict() for r in persisted.orderBy(*order).toLocalIterator()]
    u = compact('users', ['user_id'])
    i = compact('interactions', ['user_id', 'source_id'])
    for row in i:
        row['posted_date'] = row['posted_date'].isoformat() if row['posted_date'] else None
    from collections import Counter
    canonical = {'users': [r['user_id'] for r in u], 'games': compact('games', ['source_id']),
                 'interactions': i, 'quality': quality,
                 'eligibility': {str(k): sum(r['history_count'] >= k + 1 for r in u) for k in (1, 3, 5)},
                 'history_histogram': dict(sorted(Counter(r['history_count'] for r in u).items())),
                 'tag_counts': {r['feature']: r['count'] for r in compact('tag_stats', ['feature'])},
                 'genre_counts': {r['feature']: r['count'] for r in compact('genre_stats', ['feature'])}}
    save(report_dir / 'canonical.json', canonical)
    summary = {'status': 'completed', 'at_utc': now(), 'etl_wall_seconds': etl_seconds,
               'write_and_readback_seconds': etl_seconds - (write_start - start),
               'compact_audit_seconds': time.perf_counter() - start - etl_seconds,
               'tables': tables_info, 'quality': quality, 'eligibility': canonical['eligibility'],
               'selected_users': nusers, 'interactions': ni, 'spark': spark.version,
               'python': platform.python_version(),
               'java': spark.sparkContext._jvm.java.lang.System.getProperty('java.version'),
               'conf': dict(spark.sparkContext.getConf().getAll()),
               'limits': ['Local[2], one JVM contains driver and local executors; no cluster scalability claim.',
                          'Two maximum Parquet parts per table chosen for this small pilot, not high-cardinality user partition folders.',
                          'Exact parity exports only cleaned/compact bounded output; raw reviews never collected.']}
    save(report_dir / 'etl.json', summary)
    for df in (interactions, groups, reviews, games, metadata):
        df.unpersist()
    return summary


def run(plan, conversion, output, report_dir):
    from pyspark.sql import SparkSession
    r = plan['runtime_candidate']
    os.environ.setdefault('SPARK_LOCAL_IP', '127.0.0.1')
    # No Python UDF/workers required by ETL; any future worker uses this venv.
    import sys
    os.environ['PYSPARK_PYTHON'] = sys.executable
    started = time.perf_counter()
    builder = (SparkSession.builder.appName('Playnext-F1-bounded-pilot').master(r['master'])
               .config('spark.driver.memory', r['spark.driver.memory'])
               .config('spark.driver.bindAddress', r['bind_address'])
               .config('spark.driver.host', r['bind_address'])
               .config('spark.sql.shuffle.partitions', r['spark.sql.shuffle.partitions'])
               .config('spark.sql.adaptive.enabled', str(r['spark.sql.adaptive.enabled']).lower())
               .config('spark.ui.enabled', str(r['spark.ui.enabled']).lower())
               .config('spark.local.dir', str(Path(report_dir).resolve() / 'spark-temp'))
               .config('spark.eventLog.enabled', 'true')
               .config('spark.eventLog.dir', (Path(report_dir).resolve() / 'events').as_uri()))
    (Path(report_dir) / 'events').mkdir(parents=True, exist_ok=True)
    spark = builder.getOrCreate()
    startup = time.perf_counter() - started
    spark.sparkContext.setLogLevel('WARN')
    try:
        summary = etl(spark, conversion, output, report_dir)
        summary['jvm_startup_seconds'] = startup
        save(Path(report_dir) / 'etl.json', summary)
    finally:
        spark.stop()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('plan', 'conversion', 'output', 'report-dir'):
        parser.add_argument('--' + name, type=Path, required=True)
    a = parser.parse_args()
    try:
        from scripts.f1_linux_monitor import LinuxMonitor
        plan = json.loads(a.plan.read_text(encoding='utf-8'))
        monitor = LinuxMonitor(a.report_dir / 'linux-memory.json',
                               int(plan['budgets']['process_tree_rss_max_gib'] * 1024 ** 3)) if platform.system() == 'Linux' else contextlib.nullcontext()
        with monitor:
            run(plan, a.conversion, a.output, a.report_dir)
    except Exception as e:
        save(a.report_dir / 'failure.json', {'status': 'failed', 'at_utc': now(),
                                             'error_type': type(e).__name__, 'error': str(e)[:2000]})
        raise
