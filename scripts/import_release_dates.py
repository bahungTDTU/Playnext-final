"""Attach dated observations from the pinned historical Steam metadata to existing games."""
import argparse
import ast
from datetime import date, datetime
import gzip
import json
import re

from sqlalchemy import select, text
from backend.app.config import ROOT
from backend.app.db import connect
from backend.app.models import DiscoveryBatch, Game, now
from scripts.import_discovery import resolve
from collections import defaultdict
from backend.app.recommender import sha

BATCH = 'ucsd-steam-dates-v1'


def attach(db, withdraw=False):
    config = json.loads((ROOT/'configs/m1-data.json').read_text())
    archive = ROOT/config['metadata']
    expected = config['expected_sha256']['metadata']
    observed = now()
    if not archive.exists() and (ROOT/'submission-data/dates-source.json').is_file():
        projection = json.loads((ROOT/'submission-data/dates-source.json').read_text())
        if projection['source_sha256'] != expected:
            raise ValueError('Release-date projection has a different source')
        archive = ROOT/'submission-data/dates.json.gz'
        expected = projection['sha256']
        observed = datetime.fromisoformat(projection['observed_at'])
    if sha(archive) != expected:
        raise ValueError('UCSD metadata checksum mismatch')
    db.execute(text('select pg_advisory_xact_lock(71360122)'))
    layers=defaultdict(list)
    for batch in db.scalars(select(DiscoveryBatch).where(DiscoveryBatch.active)):
        for row in batch.records: layers[row['source_id']].append((batch.version,row))
    def original(game):
        return game.discovery_base.get('record') if game.discovery_base else game.store_record
    def assign(game,record):
        if not game.discovery_base:
            game.store_record=record
            return
        game.discovery_base={**game.discovery_base,'record':record}
        game.store_record=resolve(game.discovery_base,layers[game.source_id])['record']
    games={g.source_id:g for g in db.scalars(select(Game))
           if (not g.discovery_base or g.discovery_base['listed']) and
           (not original(g) or original(g).get('batch')==BATCH)}
    if withdraw:
        attached=[g for g in games.values() if original(g)]
        for game in attached: assign(game,None)
        return {'removed_dates':len(attached)}
    dates = {}
    with gzip.open(archive, 'rt', encoding='utf8') as rows:
        for line in rows:
            row = ast.literal_eval(line)
            appid = str(row.get('id', ''))
            value = row.get('release_date', '')
            if appid not in games or not isinstance(value, str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}', value):
                continue
            try:
                day = date.fromisoformat(value)
            except ValueError:
                continue
            if day <= observed.date():
                dates.setdefault(appid, set()).add(value)
    added = 0
    for appid, values in dates.items():
        game = games[appid]
        if len(values) == 1 and not original(game):
            assign(game, {'batch': BATCH, 'origin': 'archive', 'released': next(iter(values)),
                                 'url': 'https://cseweb.ucsd.edu/~wckang/steam_games.json.gz',
                                 'observed_at': observed.isoformat()})
            added += 1
    return {'added_dates': added, 'unambiguous': sum(len(v)==1 for v in dates.values())}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--withdraw', action='store_true')
    engine, sessions = connect()
    with sessions.begin() as db:
        result = attach(db, parser.parse_args().withdraw)
    print(json.dumps(result))
