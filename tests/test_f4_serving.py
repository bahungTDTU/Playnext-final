"""Synthetic staged-serving contracts, not HTTP/DB or model quality evidence."""
from concurrent.futures import ThreadPoolExecutor
import json
import numpy as np
import pytest
from ml.models import Baselines
from ml.advanced import Advanced, BPR
from ml.semantic import Semantic
from ml.course_models import Association
from backend.app.final_recommender import FinalRecommendationService, METHODS
from scripts.prepare_f3 import write_new
from scripts.f1_common import sha


@pytest.fixture
def staged(tmp_path):
    games = {str(i): {'source_id': str(i), 'title': f'Game{i}', 'tags': ['shared', f'tag{i}'], 'genres': ['test']} for i in range(1,9)}
    base = Baselines().fit({'a': ['1','2','3'], 'b': ['2','4','5'], 'c': ['3','6','7','8']}, games, 2)
    params = dict(dimension=4, regularization=.1, epochs=1, learning_rate=.03, batch_size=8,
                  fold_epochs=2, fold_negatives_per_positive=2, fold_learning_rate=.1)
    advanced = Advanced(base, BPR().fit(base.interactions, params, 42))
    advanced.save(tmp_path/'model')
    (tmp_path/'model/base/interactions.npz').unlink()
    vectors = np.eye(8,384,dtype=np.float32)
    np.save(tmp_path/'embeddings.npy',vectors,allow_pickle=False)
    write_new(tmp_path/'selection.json',{'seed':42,'bpr':params,'semantic_alpha':.5})
    write_new(tmp_path/'rules.json',[])
    write_new(tmp_path/'catalog.json',[games[i] for i in base.catalog])
    manifest={'schema':'f4-serving.1','seed':42,'methods':list(METHODS),'catalog_items':8,
              'catalog_sha256':sha(tmp_path/'catalog.json'),'model_version':'synthetic42','dataset_id':'synthetic',
              'protocol_version':'v1','context_id':'synthetic-stage','code_pins':{},
              'files':{p.relative_to(tmp_path).as_posix():sha(p) for p in tmp_path.rglob('*') if p.is_file()}}
    write_new(tmp_path/'manifest.json',manifest)
    service=FinalRecommendationService(tmp_path,sha(tmp_path/'manifest.json'))
    return service,advanced,Semantic(advanced,vectors),Association(base,[])


@pytest.mark.parametrize('method',METHODS)
def test_online_parity_exclusions_and_versions(staged,method):
    service,advanced,semantic,association=staged
    model=association if method=='association' else semantic if method.startswith('semantic') else advanced
    for support in ([],['1'],['1','2','3'],['1','2','3','4','5']):
        result=service.recommend(support,['7'],k=5,method=method)
        expected,_=model.recommend(method,support,5,['7'])
        assert [(e['source_id'],e['score']) for e in result['items']]==expected
        assert result['context_id']=='synthetic-stage' and result['effective_support_count']==len(support)
        assert not set(e['source_id'] for e in result['items']) & set(support+['7'])
        for entry in result['items']:
            components=entry['explanation'].get('score_components')
            if components:
                left=components.get('content',components.get('semantic',0))
                assert left+components['collaborative']==pytest.approx(components['base_relevance'])


def test_out_of_catalog_tags_and_all_hidden(staged):
    service,*_=staged
    result=service.recommend(['missing'],[],method='bpr')
    assert result['support_count']==1 and result['out_of_catalog_support_count']==1
    assert result['effective_support_count']==0 and result['fallback_reason']=='no_known_support'
    assert service.recommend([],[],tags=['shared'])['method']=='tags'
    for method in ('default',*METHODS):
        assert service.recommend(['1'],service.model.catalog,tags=['shared'],method=method)['items']==[]


def test_mapping_must_be_complete_unique_and_preserve_extra_games(staged):
    service,*_=staged
    mapping={item:i+1 for i,item in enumerate(service.model.catalog)}
    mapping['legacy-only']=900
    assert len(service.bind_catalog(mapping))==8 and mapping['legacy-only']==900
    with pytest.raises(ValueError):service.bind_catalog({'1':1})
    mapping['2']=mapping['1']
    with pytest.raises(ValueError):service.bind_catalog(mapping)


def test_request_cache_isolation_and_immutable_factors(staged):
    service,*_=staged
    before=service.advanced.bpr.items.copy()
    inputs=[['1'],['2','3']]*4
    with ThreadPoolExecutor(max_workers=2) as pool:
        results=list(pool.map(lambda support:service.recommend(support,[],method='hybrid_fixed'),inputs))
    assert results[0]==results[2] and results[1]==results[3]
    assert not service.advanced._cache and np.array_equal(before,service.advanced.bpr.items)


def test_trusted_hash_tamper_and_no_private_training_payload(staged):
    service,*_=staged
    assert service.model.interactions is None
    assert not (service.folder/'model/base/interactions.npz').exists()
    with pytest.raises(ValueError):FinalRecommendationService(service.folder,'0'*64)
    (service.folder/'rules.json').write_text('[{}]')
    with pytest.raises(ValueError):FinalRecommendationService(service.folder,sha(service.folder/'manifest.json'))


def test_invalid_method_and_k(staged):
    service,*_=staged
    with pytest.raises(ValueError):service.recommend([],[],method='unknown')
    with pytest.raises(ValueError):service.recommend([],[],k=51)
