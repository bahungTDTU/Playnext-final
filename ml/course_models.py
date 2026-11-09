"""Bounded Apriori and catalog clustering, fitted only on a training context."""
from collections import Counter, defaultdict
from itertools import combinations
import json
import math
from pathlib import Path
import numpy as np
from scipy import sparse
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score, adjusted_rand_score
from threadpoolctl import threadpool_limits


def apriori(baskets, min_count, max_size=3, max_candidates=200000):
    """Level-wise join/prune; vertical sets only accelerate candidate counting.

    Empty baskets remain in the denominator. This is bounded Apriori, not ECLAT.
    """
    if min_count < 1 or not 1 <= max_size <= 3 or max_candidates < 1:
        raise ValueError('Invalid mining budget')
    baskets = [tuple(sorted(set(b))) for b in baskets]
    tids = defaultdict(set)
    for tid, basket in enumerate(baskets):
        for item in basket:
            tids[item].add(tid)
    counts = {(item,): len(ids) for item, ids in sorted(tids.items()) if len(ids) >= min_count}
    if len(counts) > max_candidates:
        raise ValueError('Singleton budget exceeded')
    level = set(counts)
    trace = [{'size': 1, 'candidates': len(tids), 'frequent': len(level)}]
    for size in range(2, max_size+1):
        groups = defaultdict(list)
        for itemset in sorted(level):
            groups[itemset[:-1]].append(itemset)
        candidates = set()
        for group in groups.values():
            for a, b in combinations(group, 2):
                candidate = tuple(sorted(set(a) | set(b)))
                if len(candidate) == size and all(tuple(s) in level for s in combinations(candidate, size-1)):
                    candidates.add(candidate)
                    if len(candidates) > max_candidates:
                        raise ValueError('Candidate budget exceeded; do not silently truncate')
        next_level = set()
        for candidate in sorted(candidates):
            sets = sorted((tids[item] for item in candidate), key=len)
            matching = sets[0].intersection(*sets[1:])
            if len(matching) >= min_count:
                counts[candidate] = len(matching)
                next_level.add(candidate)
        trace.append({'size': size, 'candidates': len(candidates), 'frequent': len(next_level)})
        level = next_level
        if not level:
            break
    return counts, trace


def association_rules(counts, transactions, min_count, min_confidence, min_lift=1., max_rules=50000):
    if transactions < 1 or min_count < 1 or not 0 <= min_confidence <= 1 or min_lift < 1:
        raise ValueError('Invalid rule thresholds')
    rules = []
    for items, count in sorted(counts.items()):
        if len(items) < 2 or count < min_count:
            continue
        for consequent in items:
            antecedent = tuple(i for i in items if i != consequent)
            confidence = count/counts[antecedent]
            lift = confidence/(counts[(consequent,)]/transactions)
            if confidence >= min_confidence and lift > min_lift:
                rules.append({'antecedent': list(antecedent), 'consequent': consequent,
                              'count': count, 'antecedent_count': counts[antecedent],
                              'consequent_count': counts[(consequent,)],
                              'support': count/transactions, 'confidence': confidence, 'lift': lift,
                              'weight': confidence*math.log2(lift)})
                if len(rules) > max_rules:
                    raise ValueError('Rule budget exceeded; do not silently truncate')
    return rules


class Association:
    """Single-consequent rules; max positive rule weight, Popular backfill.

    Weight is a ranking utility, not a calibrated preference probability.
    """
    def __init__(self, base, rules):
        self.base, self.rules = base, rules
        for name in ('catalog', 'index', 'features', 'popularity'):
            setattr(self, name, getattr(base, name))
        self.by_antecedent = defaultdict(list)
        for rule in rules:
            if any(i not in self.index for i in [*rule['antecedent'], rule['consequent']]):
                raise ValueError('Rule outside training catalog')
            self.by_antecedent[tuple(rule['antecedent'])].append(rule)

    def matching(self, support, hidden=()):
        support = set(support) & self.index.keys()
        blocked = support | set(hidden)
        best = {}
        for size in (1, 2):
            for antecedent in combinations(sorted(support), size):
                for rule in self.by_antecedent.get(antecedent, []):
                    target = rule['consequent']
                    if target not in blocked and (target not in best or rule['weight'] > best[target]['weight']):
                        best[target] = rule
        return best

    def recommend(self, name, support, k=10, hidden=()):
        if name != 'association' or not 1 <= k <= 100:
            raise ValueError('Invalid recommendation request')
        known = set(support) & self.index.keys()
        best = self.matching(known, hidden)
        if not best:
            ranking, _ = self.base.recommend('popular', support, k, hidden)
            return ranking, 'no_known_support' if not known else 'no_applicable_rule'
        # Negative scores reserve all positive scores for actual matching rules.
        scores = -1./(1.+self.popularity)
        for item, rule in best.items():
            scores[self.index[item]] = rule['weight']
        blocked = set(support) | set(hidden)
        allowed = np.array([i for i, item in enumerate(self.catalog) if item not in blocked], dtype=int)
        order = allowed[np.lexsort((allowed, -scores[allowed]))[:k]]
        return [(self.catalog[i], float(scores[i])) for i in order], 'popular_backfill' if len(best) < len(order) else None


def catalog_clusters(base, games, config, seed):
    """Intrinsic selection on TRAIN catalog metadata, never ranking query labels."""
    valid = np.flatnonzero(base.features.getnnz(axis=1))
    x = base.features[valid].tocsr()
    if len(valid) < 3:
        raise ValueError('Not enough nonempty training vectors for clustering')
    trials = []
    candidates = []
    with threadpool_limits(limits=1):
        for k in config['k_grid']:
            if not 2 <= k < len(valid):
                continue
            estimator = KMeans(n_clusters=k, random_state=seed, n_init=config['n_init'], algorithm='lloyd')
            labels = estimator.fit_predict(x)
            effective = len(set(labels))
            score = None
            if 2 <= effective < min(len(valid), config['silhouette_sample']):
                score = float(silhouette_score(x, labels, metric='euclidean',
                    sample_size=min(len(valid), config['silhouette_sample']), random_state=seed))
            trials.append({'k': k, 'effective_k': effective, 'inertia': float(estimator.inertia_),
                           'silhouette': score, 'silhouette_metric': 'euclidean',
                           'silhouette_sample': min(len(valid), config['silhouette_sample'])})
            if score is not None:
                candidates.append((score, k, estimator, labels))
        if not candidates:
            raise ValueError('No valid clustering configuration')
        _, k, estimator, labels = sorted(candidates, key=lambda v: (-v[0], v[1]))[0]
        stability = []
        for alternate in config['stability_seeds']:
            other = KMeans(n_clusters=k, random_state=alternate, n_init=config['n_init'], algorithm='lloyd').fit_predict(x)
            stability.append({'initialization_seed': alternate, 'adjusted_rand': float(adjusted_rand_score(labels, other))})
    names = {value: name for name, value in base.vocabulary.items()}
    clusters = []
    for label in sorted(set(labels)):
        positions = np.flatnonzero(labels == label)
        center = estimator.cluster_centers_[label]
        distances = np.asarray(x[positions].multiply(x[positions]).sum(axis=1)).ravel() - 2*np.asarray(x[positions]@center).ravel() + float(center@center)
        nearest = positions[np.argsort(distances, kind='stable')[:6]]
        clusters.append({'cluster': int(label), 'size': len(positions),
            'top_features': [{'feature': names[int(i)], 'weight': float(center[i])} for i in np.argsort(-center, kind='stable')[:6] if center[i] > 0],
            'representatives': [{'source_id': base.catalog[valid[i]], 'title': games[base.catalog[valid[i]]].get('title') or base.catalog[valid[i]]} for i in nearest]})
    result = {'space': 'Train-catalog TF-IDF tags/genres, L2 normalized; Euclidean KMeans',
              'purpose': 'Catalog exploration only; never candidate filtering or a ranking improvement claim',
              'selected_k': k, 'selection': 'maximum sampled train-only silhouette, tie smaller k',
              'seed': seed, 'trials': trials, 'stability': stability, 'clusters': clusters,
              'items_clustered': len(valid), 'empty_feature_items_excluded': len(base.catalog)-len(valid),
              'assignments': {base.catalog[valid[i]]: int(label) for i, label in enumerate(labels)}}
    return result, estimator.cluster_centers_
