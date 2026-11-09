"""M4 models. Training and inference accept no held-out queries or user IDs.

BPR uses synchronous mini-batch SUM gradients (per-triple L2 penalty).
Fold-in optimizes only a fresh user vector, with frozen item factors.
"""
import hashlib
import json
from pathlib import Path
import numpy as np
from scipy.special import expit
from ml.models import Baselines


def triplet_gradients(u, positive, negative, reg):
    delta = positive - negative
    g = expit(-np.einsum('ij,ij->i', u, delta))[:, None]
    return g * delta - reg * u, g * u - reg * positive, -g * u - reg * negative


class BPR:
    def fit(self, interactions, config, seed):
        self.config, self.seed = dict(config), int(seed)
        rng = np.random.default_rng(seed)
        matrix = interactions.tocsr()
        n_users, n_items = matrix.shape
        if n_items < 2:
            raise ValueError('BPR requires at least two items')
        positive = [set(matrix.indices[matrix.indptr[u]:matrix.indptr[u+1]]) for u in range(n_users)]
        coo = matrix.tocoo()
        valid = np.array([len(positive[u]) < n_items for u in coo.row])
        rows, cols = coo.row[valid], coo.col[valid]
        if not len(rows):
            raise ValueError('No BPR triples available')
        users = rng.normal(0, .05, (n_users, config['dimension']))
        items = rng.normal(0, .05, (n_items, config['dimension']))
        self.loss_history = []
        for epoch in range(config['epochs']):
            # Bootstrap observed pairs uniformly; negatives uniform among unobserved items.
            chosen = rng.integers(len(rows), size=len(rows))
            us, pos = rows[chosen], cols[chosen]
            neg = rng.integers(n_items, size=len(us))
            bad = np.array([j in positive[u] for u, j in zip(us, neg)])
            while bad.any():
                neg[bad] = rng.integers(n_items, size=int(bad.sum()))
                bad = np.array([j in positive[u] for u, j in zip(us, neg)])
            loss = 0.
            for start in range(0, len(us), config['batch_size']):
                u, i, j = us[start:start+config['batch_size']], pos[start:start+config['batch_size']], neg[start:start+config['batch_size']]
                a, b, c = users[u].copy(), items[i].copy(), items[j].copy()
                margin = np.einsum('ij,ij->i', a, b-c)
                loss += float(np.logaddexp(0, -margin).sum())
                du, di, dj = triplet_gradients(a, b, c, config['regularization'])
                rate = config['learning_rate']
                np.add.at(users, u, rate*du)
                np.add.at(items, i, rate*di)
                np.add.at(items, j, rate*dj)
            if not np.isfinite(items).all() or not np.isfinite(users).all():
                raise ValueError('Non-finite BPR factors')
            self.loss_history.append({'epoch': epoch+1, 'sampled_pair_log_loss': loss/len(us)})
        # Historical train-user factors deliberately discarded, never used for new users.
        self.items = items
        self.items.flags.writeable = False
        return self

    def fold_in(self, support_indices):
        support = np.array(sorted(set(support_indices)), dtype=int)
        n, d = self.items.shape
        if np.any(support < 0) or np.any(support >= n):
            raise ValueError('Support index outside catalog')
        vector = np.zeros(d)
        if not len(support):
            return vector
        negatives = np.setdiff1d(np.arange(n), support)
        if not len(negatives):
            return vector
        # Same support -> same vector across processes, independent of query and identity.
        seed = int.from_bytes(hashlib.sha256(f'{self.seed}:{support.tolist()}'.encode()).digest()[:8], 'little')
        rng = np.random.default_rng(seed)
        positives = np.repeat(support, self.config['fold_negatives_per_positive'])
        for _ in range(self.config['fold_epochs']):
            neg = rng.choice(negatives, size=len(positives))
            delta = self.items[positives] - self.items[neg]
            grad = (expit(-(delta @ vector))[:, None]*delta).mean(axis=0)
            vector += self.config['fold_learning_rate']*(grad-self.config['regularization']*vector)
        return vector


def minmax(scores, allowed):
    """Normalize over eligible candidates only, without relevance labels."""
    out = np.zeros_like(scores, dtype=float)
    if len(allowed):
        low, high = scores[allowed].min(), scores[allowed].max()
        if high > low:
            out[allowed] = (scores[allowed]-low)/(high-low)
    return out


class Advanced:
    def __init__(self, base, bpr, selection=None):
        self.base, self.bpr = base, bpr
        self.selection = selection or {'alpha': .5, 'a': 3., 'mmr_base': 'hybrid_fixed', 'mmr_lambda': .75, 'mmr_pool_size': 50}
        for key in ('catalog', 'index', 'features', 'popularity'):
            setattr(self, key, getattr(base, key))
        self._cache = {}  # bounded, local to a loaded immutable model; support only

    def components(self, support):
        key = tuple(sorted({i for i in support if i in self.index}))
        if key not in self._cache:
            content, _ = self.base.scores('content', key)
            vector = self.bpr.fold_in([self.index[i] for i in key])
            if len(self._cache) >= 4096:
                self._cache.clear()
            self._cache[key] = (content, self.bpr.items @ vector)
        return self._cache[key]

    def recommend(self, model, support, k=10, hidden=()):
        if model in ('popular', 'content', 'itemcf'):
            return self.base.recommend(model, support, k, hidden)
        if model not in ('bpr', 'hybrid_fixed', 'hybrid_adaptive', 'hybrid_mmr'):
            raise ValueError('Unknown model')
        if not 1 <= k <= 100:
            raise ValueError('k must be between 1 and 100')
        support, hidden = set(support), set(hidden)
        known = support & self.index.keys()
        if not known:
            ranking, _ = self.base.recommend('popular', support, k, hidden)
            return ranking, 'no_known_support'
        allowed = np.array([i for i, item in enumerate(self.catalog) if item not in support|hidden], dtype=int)
        if not len(allowed):
            return [], None
        content, collaborative = self.components(known)
        content, collaborative = minmax(content, allowed), minmax(collaborative, allowed)
        strategy = self.selection['mmr_base'] if model == 'hybrid_mmr' else model
        alpha = (self.selection['a']/(self.selection['a']+len(known)) if strategy == 'hybrid_adaptive'
                 else self.selection['alpha'])
        scores = collaborative if strategy == 'bpr' else alpha*content+(1-alpha)*collaborative
        order = allowed[np.lexsort((allowed, -scores[allowed]))]
        if model != 'hybrid_mmr':
            return [(self.catalog[i], float(scores[i])) for i in order[:k]], None
        pool = order[:max(k, self.selection['mmr_pool_size'])]
        similarity = (self.features[pool] @ self.features[pool].T).toarray()
        chosen, available = [], list(range(len(pool)))
        lam = self.selection['mmr_lambda']
        for _ in range(min(k, len(pool))):
            penalties = similarity[:, chosen].max(axis=1) if chosen else np.zeros(len(pool))
            objective = lam*scores[pool]-(1-lam)*penalties
            picked = min(available, key=lambda j: (-objective[j], pool[j]))
            chosen.append(picked)
            available.remove(picked)
        # Returned score is base relevance; MMR order additionally uses diversity penalty.
        return [(self.catalog[pool[j]], float(scores[pool[j]])) for j in chosen], None

    def save(self, path):
        path = Path(path)
        self.base.save(path/'base')
        np.savez_compressed(path/'bpr.npz', items=self.bpr.items)
        (path/'advanced.json').write_text(json.dumps({'schema':'m4.1', 'config':self.bpr.config,
            'seed':self.bpr.seed, 'selection':self.selection}, sort_keys=True), encoding='utf-8')

    @classmethod
    def load(cls, path):
        path = Path(path)
        meta = json.loads((path/'advanced.json').read_text(encoding='utf-8'))
        if meta['schema'] != 'm4.1':
            raise ValueError('Unknown M4 schema')
        base = Baselines.load(path/'base')
        bpr = BPR()
        bpr.config, bpr.seed = meta['config'], meta['seed']
        with np.load(path/'bpr.npz', allow_pickle=False) as arrays:
            bpr.items = arrays['items']
        if bpr.items.shape != (len(base.catalog), bpr.config['dimension']) or not np.isfinite(bpr.items).all():
            raise ValueError('Invalid BPR artifact')
        bpr.items.flags.writeable = False
        return cls(base, bpr, meta['selection'])
