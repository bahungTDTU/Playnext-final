"""Staged F3 serving context. No DB writes, fitting, encoder runtime or active pointer.

Callers must supply a trusted manifest hash and bind the complete catalog to DB IDs
before activation. Existing explanation adapters are reused through their explicit
model-only interfaces; all request caches remain local to those adapters.
"""
from pathlib import Path
from types import SimpleNamespace
import json
import numpy as np
from scipy import sparse
from ml.models import Baselines
from ml.advanced import Advanced, BPR
from ml.course_models import Association
from backend.app.config import ROOT
from backend.app.recommender import RecommendationService, checked_path, sha
from backend.app.advanced_recommender import AdvancedService
from backend.app.semantic_recommender import SemanticService
from backend.app.course_service import CourseService

METHODS = ('popular', 'content', 'itemcf', 'bpr', 'hybrid_fixed', 'hybrid_adaptive',
           'hybrid_mmr', 'semantic', 'semantic_hybrid', 'association')


class FinalRecommendationService:
    def __init__(self, folder, expected_manifest_sha256):
        self.folder = Path(folder).resolve()
        if sha(self.folder / 'manifest.json') != expected_manifest_sha256:
            raise ValueError('F4 manifest trust anchor mismatch')
        self.manifest = json.loads((self.folder / 'manifest.json').read_text(encoding='utf-8'))
        m = self.manifest
        if m['schema'] != 'f4-serving.1' or m['seed'] != 42 or m['methods'] != list(METHODS):
            raise ValueError('Unsupported F4 context')
        for name, expected in m['files'].items():
            if sha(checked_path(self.folder, name)) != expected:
                raise ValueError('F4 bundle checksum mismatch')
        for name, expected in m['code_pins'].items():
            if sha(checked_path(ROOT, name)) != expected:
                raise ValueError('F4 serving code changed')
        allowed = set(m['files']) | {'manifest.json'}
        actual = {p.relative_to(self.folder).as_posix() for p in self.folder.rglob('*') if p.is_file()}
        if actual != allowed:
            raise ValueError('Unexpected bundle payload')
        read = lambda name: json.loads((self.folder / name).read_text(encoding='utf-8'))
        base = Baselines()
        meta = read('model/base/model.json')
        if meta['schema_version'] != 'm1.1':
            raise ValueError('Base schema mismatch')
        base.catalog, base.vocabulary, base.neighbors = meta['catalog'], meta['vocabulary'], meta['neighbors']
        if base.catalog != sorted(set(base.catalog)) or len(base.catalog) != m['catalog_items']:
            raise ValueError('Catalog mismatch')
        base.index = {item: i for i, item in enumerate(base.catalog)}
        base.features = sparse.load_npz(self.folder / 'model/base/features.npz')
        base.cf = sparse.load_npz(self.folder / 'model/base/cf.npz')
        with np.load(self.folder / 'model/base/arrays.npz', allow_pickle=False) as arrays:
            base.popularity, base.idf = arrays['popularity'], arrays['idf']
        # Training interactions are deliberately absent from this serving-only bundle.
        base.interactions = None
        advanced_meta = read('model/advanced.json')
        if advanced_meta['schema'] != 'm4.1' or advanced_meta['seed'] != m['seed']:
            raise ValueError('Advanced context mismatch')
        bpr = BPR()
        bpr.config, bpr.seed = advanced_meta['config'], advanced_meta['seed']
        with np.load(self.folder / 'model/bpr.npz', allow_pickle=False) as arrays:
            bpr.items = arrays['items']
        bpr.items.flags.writeable = False
        self.advanced = Advanced(base, bpr, advanced_meta['selection'])
        self.vectors = np.load(self.folder / 'embeddings.npy', allow_pickle=False)
        self.vectors.flags.writeable = False
        n = len(base.catalog)
        if (base.features.shape[0] != n or base.cf.shape != (n, n) or base.popularity.shape != (n,) or
                len(base.idf) != base.features.shape[1] or self.vectors.shape != (n, 384) or
                bpr.items.shape != (n, bpr.config['dimension'])):
            raise ValueError('Serving array dimensions mismatch')
        if any(not np.isfinite(a).all() for a in (base.features.data, base.cf.data, base.popularity, base.idf, bpr.items, self.vectors)):
            raise ValueError('Nonfinite serving arrays')
        selection = read('selection.json')
        if selection['seed'] != m['seed'] or selection['bpr'] != bpr.config:
            raise ValueError('Selection context mismatch')
        self.games = read('catalog.json')
        if [g['source_id'] for g in self.games] != base.catalog:
            raise ValueError('Catalog metadata mapping mismatch')
        self.model = base
        self.run_id = m['model_version']
        self._default = SimpleNamespace(model=base, run_id=self.run_id,
            feature_names={index: name for name, index in base.vocabulary.items()})
        self._advanced = SimpleNamespace(model=self.advanced)
        self._semantic = SimpleNamespace(advanced=self._advanced, vectors=self.vectors, alpha=selection['semantic_alpha'])
        self._association = SimpleNamespace(model=Association(base, read('rules.json')))

    def bind_catalog(self, source_to_db):
        """Validate externally read DB mapping; never import, truncate or rewrite data."""
        missing = sorted(set(self.model.catalog)-set(source_to_db))
        if missing:
            raise ValueError(f'F4 catalog not imported: {len(missing)} items missing')
        ids = [source_to_db[item] for item in self.model.catalog]
        if len(ids) != len(set(ids)) or any(not isinstance(i, int) or isinstance(i, bool) or i <= 0 for i in ids):
            raise ValueError('Invalid/duplicate database game mapping')
        return {item: source_to_db[item] for item in self.model.catalog}

    def recommend(self, support, hidden, tags=(), k=10, method='default'):
        if method not in ('default', *METHODS) or not 1 <= k <= 50:
            raise ValueError('Invalid F4 recommendation request')
        support, hidden = sorted(set(support)), sorted(set(hidden))
        known = sorted(set(support) & self.model.index.keys())
        if method == 'default':
            entries, actual, fallback = RecommendationService.recommend(self._default, known, hidden, tags, k)
        elif method in ('bpr', 'hybrid_fixed', 'hybrid_adaptive', 'hybrid_mmr'):
            entries, actual, fallback = AdvancedService.recommend(self._advanced, known, hidden, k, method)
        elif method.startswith('semantic'):
            entries, actual, fallback = SemanticService.recommend(self._semantic, known, hidden, k, method)
        elif method == 'association':
            entries, actual, fallback = CourseService.recommend(self._association, known, hidden, k)
        else:
            ranking, fallback = self.model.recommend(method, known, k, hidden)
            entries = [{'source_id': item, 'score': score, 'explanation': {
                'type': 'popular' if fallback else method, 'shared_tags': [], 'reference_source_ids': known,
                'text': 'Được nhiều người đánh giá tích cực trong dữ liệu tham chiếu.' if method=='popular' or fallback else
                        'Có đặc điểm chung: ' if method=='content' else 'Xếp hạng từ sở thích đã chọn và các mẫu tương tác cộng tác.'}}
                       for item, score in ranking]
            actual = 'popular' if fallback else method
            if method == 'content' and known:
                # Preserve exact TF-IDF component explanations from the existing adapter.
                entries, actual, fallback = RecommendationService.recommend(self._default, known, hidden, (), k)
        if support and not known and not tags:
            fallback = 'no_known_support'
        return {'items': entries, 'method': actual, 'requested_model': method, 'fallback_reason': fallback,
                'dataset_version': self.manifest['dataset_id'], 'protocol_version': self.manifest['protocol_version'],
                'model_version': self.run_id, 'catalog_version': self.manifest['catalog_sha256'],
                'context_id': self.manifest['context_id'], 'support_count': len(support),
                'effective_support_count': len(known), 'out_of_catalog_support_count': len(support)-len(known),
                'available_models': ['default', *METHODS]}
