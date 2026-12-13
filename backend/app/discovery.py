"""Player-facing discovery over listed catalog metadata, independent of model artifacts."""
from collections import Counter, defaultdict, deque
from datetime import date, timedelta
from heapq import nsmallest
import math
from threading import Lock
import re

from sqlalchemy import func, select
from backend.app.models import DiscoveryRevision, Game, GameTag, Tag

# Tags with a concrete play style; broad marketing and presentation tags cannot be bridges.
BRIDGES = set('Puzzle|Physics|Exploration|Stealth|Survival|Crafting|Platformer|Resource Management|Co-op|Online Co-Op|Turn-Based|Tactical|Base Building|Automation|Driving|Deckbuilding|Hidden Object|Point & Click|City Builder|Metroidvania|Roguelike|Roguelite|Time Management|Choices Matter|Tower Defense|Sandbox|Building|Precision Platformer'.split('|'))
# Genre-only seeds can establish a shared genre, but cannot establish a mechanic.
GENRE_BRIDGES = {'Racing', 'Sports', 'Simulation', 'Strategy', 'RPG'}
DISCOVERY_PAGE_SIZE = 12
BROAD = {'Indie', 'Free to Play', 'Early Access'}
SOFTWARE = {'Utilities', 'Audio Production', 'Video Production', 'Software Training',
            'Web Publishing', 'Animation &amp; Modeling', 'Design &amp; Illustration'}


EXTRA_CONTENT = re.compile(r'\b(?:dlc|demo|soundtrack|season pass|expansion pack|artbook|dedicated server)\b', re.I)


def catalog_rows(db):
    tags = (select(GameTag.game_id, func.array_agg(Tag.name).label('tags'))
            .join(Tag, Tag.id == GameTag.tag_id).group_by(GameTag.game_id).subquery())
    query = (select(Game.id, Game.source_id, Game.title, Game.genres, Game.train_popularity,
                    Game.store_record, tags.c.tags).outerjoin(tags, tags.c.game_id == Game.id)
             .where(Game.listed.is_(True)))
    return [dict(row, tags=sorted(row['tags'] or [])) for row in db.execute(query).mappings()]


class CatalogSnapshot:
    def __init__(self):
        self.lock = Lock()
        self.version = None
        self.rows = []

    def read(self, db):
        with self.lock:
            version = db.scalar(select(DiscoveryRevision.revision).where(DiscoveryRevision.id == 1))
            if version is None or self.version != version:
                self.rows = catalog_rows(db)
                self.version = version
            return self.rows, version


def rating(record):
    n = record.get('review_count') or 0
    if n < 20 or record.get('positive_percent') is None:
        return None
    # Steam publishes a rounded percentage. Shrink it toward 50% with 30 prior reviews.
    return (n * record['positive_percent'] + 30 * 50) / (n + 30)


def family(game):
    franchise = (game['store_record'] or {}).get('franchise')
    if franchise:
        return franchise.casefold()
    title = game['title'].replace('™','').replace('®','').strip()
    stem = re.split(r'[:–—]|\s+-\s+|\s+(?:\d+|[IVXLCDM]+)\b', title, maxsplit=1)[0]
    return (stem or title).strip().casefold()


def rank(games, support, preferred_tags, hidden, genre='', sort='fit', shelf='main', k=12, today=None, offset=0):
    today = today or date.today()
    seeds = [g for g in games if g['id'] in support]
    seed_sets = [set(g['tags'] + g['genres']) for g in seeds]
    taste = Counter(v for features in seed_sets for v in features)
    taste.update(set(preferred_tags))
    genres = {v for g in seeds for v in g['genres']} | set(preferred_tags)
    banned = set(support) | set(hidden)
    seed_families = {family(s) for s in seeds}
    norm = max(1, sum(n*n for n in taste.values()))
    candidates = []
    fit_scores = []
    sparse_genres = {}
    if shelf == 'outside':
        for seed, features in zip(seeds, seed_sets):
            if len(features) == 1 and features <= GENRE_BRIDGES and features == set(seed['genres']):
                sparse_genres[next(iter(features))] = seed['title']
    for g in games:
        if g['id'] in banned or (genre and genre not in g['genres']) or SOFTWARE.intersection(g['genres']):
            continue
        if EXTRA_CONTENT.search(g['title']) and (g['store_record'] or {}).get('type') != 'game':
            continue
        features = set(g['tags'] + g['genres'])
        if not features and not g['train_popularity']:
            continue
        record = g['store_record'] or {}
        released = date.fromisoformat(record['released']) if record.get('released') else None
        score = rating(record)
        overlap = sorted(features & taste.keys(), key=lambda v: (v not in BRIDGES, -taste[v], v))
        similarity = max((len(features & seed) / max(1, len(features | seed)) for seed in seed_sets), default=0)
        match = sum(taste[v] for v in features) / math.sqrt(max(1, len(features)) * norm)
        popularity = g['train_popularity']
        quality = score / 100 if score is not None else min(.85, math.log1p(popularity) / 10)
        fit_score = match + .12 * quality
        appid = g['source_id']
        tie = (0, int(appid)) if appid.isdecimal() else (1, appid)
        reason = {'kind': 'shared', 'labels': overlap[:2]} if overlap else (
            {'kind': 'reviews', 'percent': record['positive_percent'], 'count': record['review_count']} if score is not None
            else {'kind': 'historical' if popularity else 'metadata', 'labels': g['genres'][:2] or g['tags'][:2]})
        if shelf == 'mechanics':
            mechanic = record.get('mechanic')
            if not mechanic:
                continue
            reason = {'kind':'mechanic', 'vi':mechanic['vi'], 'en':mechanic['en']}
            priority = 1
        elif shelf == 'outside':
            fit_scores.append((-fit_score, tie, g['id']))
            bridge = [v for v in overlap if v in BRIDGES]
            if not seeds and not bridge:
                bridge = sorted(features & set(preferred_tags) - BROAD - {'Singleplayer','Multiplayer','Casual'})
            genre_bridge = False
            if not bridge and sparse_genres:
                bridge = sorted(sparse_genres.keys() & set(g['genres']))
                genre_bridge = bool(bridge)
            different = sorted(set(g['genres']) - genres - taste.keys() - BROAD)
            if not bridge or not different or similarity > .5 or family(g) in seed_families:
                continue
            reason = {'kind': 'outside', 'bridge': bridge[0], 'different': different[0]}
            reference = next((s['title'] for s in seeds if bridge[0] in s['tags'] + s['genres']), None)
            if genre_bridge:
                reason.update(bridge_kind='genre', reference=sparse_genres[bridge[0]])
            elif reference:
                reason['reference'] = reference
            priority = quality * .45 + (1 - similarity) * .35 + .2 * min(1, len(bridge)/2)
        elif shelf == 'recent' or (shelf == 'main' and sort == 'newest'):
            known = released is not None and released <= today
            if shelf == 'recent' and (not known or released < today - timedelta(days=89)):
                continue
            priority = released.toordinal() if known else -1
            reason = {'kind': 'released', 'date': released.isoformat()} if known else {'kind': 'undated'}
        elif shelf == 'notable' or sort == 'rating':
            if shelf == 'notable' and (score is None or score < 75):
                continue
            priority = score if score is not None else -1
            reason = {'kind': 'reviews', 'percent': record['positive_percent'], 'count': record['review_count']} if score is not None else {'kind': 'unrated'}
        else:
            priority = fit_score
        if reason['kind']=='reviews':
            reason['observed_at'] = record.get('provenance',{}).get('reviews',{}).get('observed_at',record.get('observed_at'))
        added = record.get('added_at')
        if added and released and released < today - timedelta(days=89):
            reason['new_here'] = 0 <= (today - date.fromisoformat(added[:10])).days < 30
        candidates.append((priority, tie, g, reason))
    candidates.sort(key=lambda row: (-row[0], row[1]))
    total = len(candidates)
    if shelf == 'outside':
        # Use the same first fit page for every offset and page size.
        fit_page = {game_id for _, _, game_id in nsmallest(DISCOVERY_PAGE_SIZE, fit_scores)}
        total = len({family(g) for _,_,g,_ in candidates})
        # Each queue shares its ranking adjustments. The original score and
        # App ID ordering therefore make its head the best remaining member.
        groups = defaultdict(deque)
        for row in candidates:
            game = row[2]
            signature = frozenset(game['genres']).difference(BROAD) if genre else frozenset()
            groups[game['id'] in fit_page, row[3]['different'], signature].append((row, family(game)))
        chosen, used, exposure = [], set(), Counter()
        signature_count = Counter()
        # Sum of Jaccard similarities to already selected genre sets.
        similarity_sum = dict.fromkeys((group[2] for group in groups), 0.0) if genre else {}
        while groups and len(chosen) < k + offset:
            best_group = None
            best_key = None
            for group, queue in list(groups.items()):
                while queue and queue[0][1] in used:
                    queue.popleft()
                if not queue:
                    del groups[group]
                    continue
                (score, tie, _, _), _series = queue[0]
                in_fit, new_genre, signature = group
                cost = .18 * exposure[new_genre] - score
                if genre and chosen:
                    cost += .35 * similarity_sum[signature] / len(chosen)
                key = (len(chosen) < DISCOVERY_PAGE_SIZE and in_fit,
                       signature_count[signature] if genre else 0, cost, -score, tie)
                if best_key is None or key < best_key:
                    best_key, best_group = key, group
            if best_group is None:
                break
            row, series = groups[best_group].popleft()
            chosen.append(row)
            used.add(series)
            exposure[best_group[1]] += 1
            if genre:
                selected = best_group[2]
                signature_count[selected] += 1
                for signature in similarity_sum:
                    union = signature | selected
                    similarity_sum[signature] += len(signature & selected) / len(union) if union else 1.0
        candidates = chosen
    items = [{'game': {key: g[key] for key in ('id','source_id','title','tags','genres')},
              'reason': reason} for _, _, g, reason in candidates[offset:offset+k]]
    for item, (_,_,g,_) in zip(items,candidates[offset:offset+k]):
        header = (g['store_record'] or {}).get('header')
        if header: item['game']['header'] = header
    return {'items': items, 'eligible': total, 'next_offset': offset+len(items) if offset+len(items)<total else None, 'has_profile': bool(taste),
            'genres': sorted({v for g in games for v in g['genres']} - SOFTWARE)}
