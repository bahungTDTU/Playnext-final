from datetime import date

from backend.app.discovery import rank
from scripts.import_discovery import validate
import pytest


def game(appid, genres=('Strategy',), tags=('Physics',), day=None, reviews=None, franchise=None):
    count, pct = reviews or (None, None)
    return dict(id=appid, source_id=str(appid), title=f'Title-{chr(65+appid)}', genres=list(genres),
                tags=list(tags), train_popularity=0, store_record=dict(released=day, review_count=count,
                positive_percent=pct, franchise=franchise))


def order(games, **kwargs):
    return [x['game']['id'] for x in rank(games, set(), [], [], today=date(2026,12,12), **kwargs)['items']]


def test_date_rating_ties_and_unknown():
    rows = [game(14, reviews=(1,100)), game(12, day='2026-12-10',reviews=(20,90)),
            game(10, day='2026-12-10',reviews=(20,90)), game(11, day='2026-12-09',reviews=(1000,85))]
    assert order(rows, sort='newest') == [10,12,11,14]
    assert order(rows, sort='rating') == [11,10,12,14]
    assert order(rows, shelf='notable', sort='newest') == [11]
    assert order(rows+[game(1,day='2026-09-13'),game(2,day='2026-09-14')], shelf='recent') == [10,12,11,2]


def test_outside_requires_bridge_novel_genre_respects_hidden_and_family():
    rows = [game(1),game(2,('Racing',),franchise='A'),game(3,('Racing',),franchise='A'),
            game(4,('Racing',),('Singleplayer',)),game(5,('Sports',)),game(6)]
    feed = rank(rows,{1},[],[5],shelf='outside')
    assert [x['game']['id'] for x in feed['items']] == [2]
    assert feed['items'][0]['reason'] == dict(kind='outside',bridge='Physics',different='Racing',reference=rows[0]['title'])
    assert [x['game']['id'] for x in rank(rows,{1},[],[],genre='Sports',shelf='outside')['items']] == [5]
    assert not rank(rows,set(),[],[],shelf='outside')['items']


def test_rejects_demo_and_source_mismatch():
    record = dict(source_id='42',url='https://store.steampowered.com/app/42/',type='demo',title='Game')
    with pytest.raises(ValueError,match='base games'):
        validate(record)
    with pytest.raises(ValueError,match='source URL'):
        validate({**record,'url':'https://store.steampowered.com/app/99/'})


def test_legacy_extra_content_and_synthetic_catalog():
    base = game(4)
    demo = dict(game(2),title='A game - playable demo')
    fixture = dict(game(3),source_id='fixture-3')
    assert order([fixture,demo,base]) == [4,3]

def test_sparse_seed_explains_shared_genre_without_inventing_a_mechanic():
    seed = game(1, ('Racing',), ('Racing',))
    crossover = game(2, ('Racing', 'Sports'), ('Driving',))
    tag_only = game(3, ('Sports',), ('Racing', 'Driving'))
    same_genre = game(4, ('Racing',), ('Driving',))
    broad_seed = game(5, ('Indie',), ('Indie',))
    indie_item = game(6, ('Indie', 'Action'), ('Combat',))
    rows = [seed, crossover, tag_only, same_genre, broad_seed, indie_item]
    feed = rank(rows, {1}, [], [], shelf='outside')
    assert [x['game']['id'] for x in feed['items']] == [2]
    assert feed['items'][0]['reason'] == dict(kind='outside', bridge_kind='genre',
        bridge='Racing', different='Sports', reference=seed['title'])
    assert not rank(rows, {5}, [], [], shelf='outside')['items']
    assert not rank(rows, {1}, [], [2], shelf='outside')['items']


def test_outside_prefers_unseen_fit_alternatives_across_page_sizes():
    seed = game(1, ('Action',), ('Physics',))
    rows = [seed] + [game(i, ('Sports',), ('Physics', 'Team-Based')) for i in range(2, 28)]
    def ids(shelf, limit, offset=0):
        feed = rank(rows, {1}, [], [], shelf=shelf, genre='Sports', k=limit, offset=offset)
        return [x['game']['id'] for x in feed['items']]
    fit = ids('main', 12)
    outside = ids('outside', 26)
    assert not set(fit).intersection(outside[:12])
    assert set(fit) <= set(outside)
    assert ids('outside', 5) + ids('outside', 7, 5) == outside[:12]
    assert ids('outside', 14, 12) == outside[12:]


def test_filtered_outside_rotates_substantive_genres_before_repeating():
    seed = game(1, ('Action',), ('Physics',))
    fit_page = [game(i, ('Action', 'Sports'), ('Physics',)) for i in range(2, 14)]
    favorite = game(14, ('Sports', 'Simulation'), reviews=(1000, 95))
    similar = game(15, ('Simulation', 'Sports', 'Indie'), reviews=(1000, 80))
    alternative = game(16, ('Sports', 'Simulation', 'Strategy'))
    rows = [seed, *fit_page, favorite, similar, alternative]

    def page(limit, offset=0, hidden=()):
        result = rank(rows, {1}, [], hidden, genre='Sports', shelf='outside', k=limit, offset=offset)
        return [item['game']['id'] for item in result['items']]

    assert page(3) == [14, 16, 15]
    assert page(1) + page(2, offset=1) == page(3)
    assert page(3, hidden=[16]) == [14, 15]
