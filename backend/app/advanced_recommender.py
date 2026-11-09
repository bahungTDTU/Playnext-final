"""Optional M4 demo adapter: only audited, registered runs sharing the M1 catalog."""
import json
import numpy as np
from ml.advanced import Advanced, minmax
from backend.app.config import ROOT
from backend.app.recommender import checked_path, sha

METHODS = ('bpr','hybrid_fixed','hybrid_adaptive','hybrid_mmr')


def verified_run(run_id):
    if not run_id or '/' in run_id or '\\' in run_id or run_id.startswith('.'):
        raise ValueError('Invalid M4 run ID')
    folder=ROOT/'experiments/m4'/run_id
    manifest=json.loads((folder/'manifest.json').read_text(encoding='utf-8'))
    audit=json.loads((folder/'verification.json').read_text(encoding='utf-8'))
    if audit.get('status')!='passed' or audit.get('manifest_sha256')!=sha(folder/'manifest.json'):
        raise ValueError('M4 run has not passed audit')
    artifact=checked_path(ROOT,manifest['artifact_path'])
    for name,expected in manifest['report_hashes'].items():
        if sha(checked_path(folder,name))!=expected:raise ValueError('M4 report checksum mismatch')
    for name,expected in manifest['artifact_hashes'].items():
        if name.replace('\\','/').startswith('model/') and sha(checked_path(artifact,name))!=expected:
            raise ValueError('M4 model checksum mismatch')
    return folder,manifest,artifact


class AdvancedService:
    def __init__(self,run_id,catalog):
        self.run_id=run_id
        self.folder,self.manifest,artifact=verified_run(run_id)
        self.model=Advanced.load(artifact/'model')
        if self.model.catalog!=catalog:raise ValueError('M4 demo must share the live catalog')

    def recommend(self,support,hidden,k,method):
        m=self.model
        # Request-local score cache avoids sharing mutable arrays across user requests.
        local=Advanced(m.base,m.bpr,m.selection)
        ranking,fallback=local.recommend(method,support,k,hidden)
        allowed=np.array([i for i,item in enumerate(m.catalog) if item not in set(support)|set(hidden)],dtype=int)
        strategy=m.selection['mmr_base'] if method=='hybrid_mmr' else method
        n=len(set(support)&m.index.keys())
        alpha=0. if strategy=='bpr' else m.selection['a']/(m.selection['a']+n) if strategy=='hybrid_adaptive' else m.selection['alpha']
        if not fallback:
            content,collab=local.components(support)
            content,collab=minmax(content,allowed),minmax(collab,allowed)
        entries=[]
        for item,score in ranking:
            if fallback:
                explanation={'type':'popular','text':'Được nhiều người đánh giá tích cực trong dữ liệu tham chiếu.','shared_tags':[],'reference_source_ids':[]}
            else:
                i=m.index[item]
                text=('Xếp hạng từ sở thích đã chọn và các mẫu tương tác cộng tác.' if method=='bpr'
                      else 'Kết hợp độ tương đồng nội dung và tín hiệu cộng tác từ sở thích đã chọn.')
                if method=='hybrid_mmr' and m.selection['mmr_lambda']<1:
                    text+=' Thứ tự có điều chỉnh để giảm trùng lặp nội dung.'
                explanation={'type':method,'text':text,'shared_tags':[],'reference_source_ids':sorted(set(support)&m.index.keys()),
                    'score_components':{'content_weight':alpha,'content':float(alpha*content[i]),
                        'collaborative':float((1-alpha)*collab[i]),'base_relevance':score},
                    'reranking_lambda':m.selection['mmr_lambda'] if method=='hybrid_mmr' else None}
            entries.append({'source_id':item,'score':score,'explanation':explanation})
        return entries,'popular' if fallback else method,fallback
