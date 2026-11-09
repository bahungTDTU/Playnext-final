"""Serve precomputed audited embeddings; no encoder/deep-learning runtime in API."""
import json
import numpy as np
from backend.app.config import ROOT
from backend.app.recommender import sha,checked_path
from backend.app.advanced_recommender import AdvancedService
from ml.advanced import Advanced,minmax
from ml.semantic import Semantic

METHODS=('semantic','semantic_hybrid')


def verified_semantic(run_id):
    if not run_id or '/' in run_id or '\\' in run_id or run_id.startswith('.'):
        raise ValueError('Invalid semantic run ID')
    folder=ROOT/'experiments/semantic'/run_id
    read=lambda name:json.loads((folder/name).read_text(encoding='utf-8'))
    meta,audit=read('manifest.json'),read('verification.json')
    if audit.get('status')!='passed' or audit.get('manifest_sha256')!=sha(folder/'manifest.json'):
        raise ValueError('Semantic audit missing or stale')
    artifact=checked_path(ROOT,meta['artifact_path'])
    for name,expected in meta['report_hashes'].items():
        if sha(checked_path(folder,name))!=expected:raise ValueError('Semantic report checksum mismatch')
    for name in ('embeddings.npy','catalog.json'):
        if sha(artifact/name)!=meta['artifact_hashes'][name]:raise ValueError('Semantic artifact checksum mismatch')
    return folder,meta,artifact


class SemanticService:
    def __init__(self,run_id,catalog):
        self.run_id=run_id
        self.folder,self.manifest,artifact=verified_semantic(run_id)
        self.advanced=AdvancedService(self.manifest['base_run'],catalog)
        if sha(self.advanced.folder/'manifest.json')!=self.manifest['base_manifest_sha256']:
            raise ValueError('Semantic base model mismatch')
        if json.loads((artifact/'catalog.json').read_text())!=catalog:raise ValueError('Semantic catalog mismatch')
        self.vectors=np.load(artifact/'embeddings.npy',allow_pickle=False)
        if self.vectors.shape!=(len(catalog),384) or not np.isfinite(self.vectors).all():raise ValueError('Invalid embeddings')
        self.vectors.flags.writeable=False
        self.alpha=json.loads((self.folder/'selection.json').read_text())['alpha']

    def recommend(self,support,hidden,k,method):
        base=self.advanced.model
        local=Advanced(base.base,base.bpr,base.selection)
        model=Semantic(local,self.vectors,self.alpha)
        ranking,fallback=model.recommend(method,support,k,hidden)
        ix=sorted({model.index[i] for i in support if i in model.index})
        components=None
        if not fallback:
            profile=self.vectors[ix].sum(axis=0);profile/=np.linalg.norm(profile)
            scores=self.vectors@profile
            if method=='semantic_hybrid':
                allowed=np.array([i for i,item in enumerate(model.catalog) if item not in set(support)|set(hidden)],dtype=int)
                _,bpr=local.components(support)
                components=(self.alpha*minmax(scores,allowed),(1-self.alpha)*minmax(bpr,allowed))
        entries=[]
        for item,score in ranking:
            if fallback:
                explanation={'type':'popular','text':'Được nhiều người đánh giá tích cực trong dữ liệu tham chiếu.','shared_tags':[],'reference_source_ids':[]}
            else:
                text=('Tương đồng ngữ nghĩa giữa tags và thể loại của game với sở thích đã chọn.' if method=='semantic'
                    else 'Kết hợp tương đồng ngữ nghĩa tags/thể loại và tín hiệu cộng tác từ sở thích đã chọn.')
                i=model.index[item]
                explanation={'type':method,'text':text,'shared_tags':[],'reference_source_ids':sorted(set(support)&model.index.keys()),
                    'score_components':{'semantic':float(components[0][i]) if components else score,
                        'collaborative':float(components[1][i]) if components else 0.,'semantic_weight':self.alpha if components else 1.,'base_relevance':score}}
            entries.append({'source_id':item,'score':score,'explanation':explanation})
        return entries,'popular' if fallback else method,fallback
