"""Hashed row preservation receipts; never export account/session values."""
from collections import Counter
import hashlib
import json
from sqlalchemy import text


def snapshot(db):
    tables=db.scalars(text("SELECT tablename FROM pg_tables WHERE schemaname=current_schema() ORDER BY tablename")).all()
    result={}
    for table in tables:
        if not table.replace('_','').isalnum():
            raise ValueError('Unsafe table identifier')
        rows=db.execute(text(f'SELECT row_to_json(t)::text FROM "{table}" t')).scalars()
        hashes=sorted(hashlib.sha256(json.dumps(json.loads(row),sort_keys=True).encode()).hexdigest() for row in rows)
        result[table]={'count':len(hashes),'row_hashes':hashes}
        if table=='discovery_revision':
            result[table]['revision']=db.scalar(text('SELECT revision FROM discovery_revision WHERE id=1'))
    return result


def assert_insert_only(before,after):
    for name,value in before.items():
        if name=='discovery_revision' and value!=after[name]:
            # A catalog insert must invalidate the snapshot. Still verify every actual catalog/user row below.
            if (value['count']==after[name]['count']==1 and after[name]['revision']>value['revision']
                    and any(after[t]['count']>before[t]['count'] for t in ('games','tags','game_tags'))):
                continue
        if Counter(value['row_hashes'])-Counter(after[name]['row_hashes']):
            raise ValueError('Existing DB rows changed: '+name)
