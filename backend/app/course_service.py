"""Optional audited course study; immutable files, no database/model-default mutation."""
import json
import re
from ml.course_models import Association
from backend.app.config import ROOT
from backend.app.recommender import checked_path, sha


class CourseService:
    def __init__(self, pointer, base):
        run=pointer['run_id']
        if not re.fullmatch(r'[A-Za-z0-9_-]+',run) or pointer['seed']!=42:
            raise ValueError('Invalid course demo pointer')
        self.run_id=run
        self.folder=ROOT/'experiments/course'/run
        if sha(self.folder/'manifest.json')!=pointer['manifest_sha256'] or sha(self.folder/'verification.json')!=pointer['verification_sha256']:
            raise ValueError('Course acceptance pointer mismatch')
        manifest=json.loads((self.folder/'manifest.json').read_text(encoding='utf-8'))
        audit=json.loads((self.folder/'verification.json').read_text(encoding='utf-8'))
        if audit.get('status')!='passed' or audit.get('manifest_sha256')!=pointer['manifest_sha256']:
            raise ValueError('Course study is not audited')
        artifact=checked_path(ROOT,manifest['artifact_path'])
        for name,expected in manifest['report_hashes'].items():
            if sha(checked_path(self.folder,name))!=expected:raise ValueError('Course report changed')
        for name,expected in manifest['artifact_hashes'].items():
            if sha(checked_path(artifact,name))!=expected:raise ValueError('Course artifact changed')
        if sha(ROOT/'ml/course_models.py')!=manifest['code_hashes']['ml/course_models.py']:
            raise ValueError('Course model implementation changed')
        parent=next(p for p in manifest['parents'] if p['m4'].endswith('seed42'))
        parent_folder=ROOT/'experiments/m4'/parent['m4']
        if sha(parent_folder/'manifest.json')!=parent['m4_manifest_sha256']:
            raise ValueError('Parent context changed')
        parent_manifest=json.loads((parent_folder/'manifest.json').read_text(encoding='utf-8'))
        catalog=json.loads((checked_path(ROOT,parent_manifest['artifact_path'])/'model/base/model.json').read_text(encoding='utf-8'))['catalog']
        if catalog!=base.catalog:raise ValueError('Course/live catalogs differ')
        self.model=Association(base,json.loads((artifact/'seed42/rules.json').read_text(encoding='utf-8')))
        self.summary=json.loads((self.folder/'summary.json').read_text(encoding='utf-8'))

    def recommend(self,support,hidden,k):
        ranking,fallback=self.model.recommend('association',support,k,hidden)
        matches=self.model.matching(support,hidden)
        entries=[]
        for item,score in ranking:
            rule=matches.get(item)
            explanation={'type':'popular','text':'Bổ sung bằng game phổ biến khi chưa có luật phù hợp.',
                         'shared_tags':[],'reference_source_ids':[]}
            if rule:
                explanation={'type':'association','text':'Luật đồng xuất hiện từ những game bạn đã chọn.',
                    'shared_tags':[],'reference_source_ids':rule['antecedent'],
                    'rule':{key:rule[key] for key in ('antecedent','consequent','count','support','confidence','lift','weight')},
                    'score_is_probability':False}
            entries.append({'source_id':item,'score':score,'explanation':explanation})
        return entries,'popular' if fallback in ('no_known_support','no_applicable_rule') else 'association',fallback
