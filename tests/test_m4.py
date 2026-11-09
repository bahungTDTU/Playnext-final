"""Synthetic fixtures test mathematics/leakage boundaries, not research results."""
import inspect
import numpy as np
import pytest
from ml.advanced import BPR, Advanced, minmax, triplet_gradients
from ml.models import Baselines


def fixture():
    games={str(i):{'tags':['action' if i<3 else 'puzzle'],'genres':[]} for i in range(6)}
    base=Baselines().fit({'u1':['0','1'],'u2':['1','2'],'u3':['3','4'],'u4':['4','5']},games,2)
    config={'dimension':4,'regularization':.01,'epochs':10,'learning_rate':.03,'batch_size':4,
            'fold_epochs':40,'fold_negatives_per_positive':16,'fold_learning_rate':.1}
    bpr=BPR().fit(base.interactions,config,42)
    return Advanced(base,bpr)


def test_bpr_gradient_matches_finite_difference():
    u=np.array([[.2,-.1]]);p=np.array([[.4,.7]]);n=np.array([[-.3,.1]]);reg=.1
    arrays=[u,p,n];gradients=triplet_gradients(u,p,n,reg)
    def objective():
        return -np.logaddexp(0,-np.sum(u*(p-n)))-reg/2*sum(np.sum(a*a) for a in arrays)
    for arr,grad in zip(arrays,gradients):
        for j in range(2):
            old=arr[0,j];arr[0,j]=old+1e-6;high=objective();arr[0,j]=old-1e-6;low=objective();arr[0,j]=old
            assert grad[0,j]==pytest.approx((high-low)/2e-6,abs=1e-8)


def test_fold_in_improves_support_margin_and_freezes_items():
    m=fixture();before=m.bpr.items.copy()
    m.bpr.items=np.array([[1.,0.],[.8,0.],[-1.,0.],[-.8,0.]])
    m.bpr.items.flags.writeable=False
    frozen=m.bpr.items.copy();v=m.bpr.fold_in([0,1])
    assert (m.bpr.items[:2]@v).mean()>(m.bpr.items[2:]@v).mean()
    np.testing.assert_array_equal(frozen,m.bpr.items)
    np.testing.assert_array_equal(v,m.bpr.fold_in([1,0,0]))
    np.testing.assert_array_equal(m.bpr.fold_in([]),np.zeros(2))
    assert 'query' not in inspect.signature(BPR.fit).parameters
    assert 'query' not in inspect.signature(BPR.fold_in).parameters
    assert not hasattr(m.bpr,'users')


def test_reproducibility_roundtrip_and_no_support_or_hidden(tmp_path):
    m=fixture();other=fixture()
    np.testing.assert_array_equal(m.bpr.items,other.bpr.items)
    m.save(tmp_path);loaded=Advanced.load(tmp_path)
    for name in ('bpr','hybrid_fixed','hybrid_adaptive','hybrid_mmr'):
        ranking=m.recommend(name,['0'],k=3,hidden=['1'])[0]
        assert ranking==loaded.recommend(name,['0'],k=3,hidden=['1'])[0]
        assert len(ranking)==3 and not {'0','1'}&{i for i,_ in ranking}
        assert m.recommend(name,[])[0]==m.base.recommend('popular',[])[0]
        assert m.recommend(name,['unknown'])[1]=='no_known_support'
    with pytest.raises(ValueError):m.recommend('invalid',['0'])
    with pytest.raises(ValueError):m.recommend('bpr',['0'],k=0)


def test_hybrid_ablation_endpoints_mmr_identity_and_scaling():
    m=fixture();support=['0'];allowed=np.arange(1,6)
    m.selection['alpha']=0.
    assert m.recommend('hybrid_fixed',support)==m.recommend('bpr',support)
    m.selection['alpha']=1.
    assert [i for i,_ in m.recommend('hybrid_fixed',support)[0]]==[i for i,_ in m.base.recommend('content',support)[0]]
    m.selection['mmr_lambda']=1.
    assert m.recommend('hybrid_fixed',support)==m.recommend('hybrid_mmr',support)
    x=np.array([1000.,-2.,0.,2.,1.,1.])
    np.testing.assert_allclose(minmax(x,allowed)[allowed],[0.,.5,1.,.75,.75])
    np.testing.assert_array_equal(minmax(np.ones(6),allowed),np.zeros(6))


def test_heldout_query_changes_evaluation_not_rankings():
    from ml.evaluation import evaluate
    m=fixture();case={'user_id':'never-trained','support':['0'],'query':['1']}
    a=evaluate(m,'bpr',[case])[1][0]
    b=evaluate(m,'bpr',[{**case,'query':['5']}])[1][0]
    assert a['ranking']==b['ranking']
    assert a['query']!=b['query']


def test_all_items_positive_cannot_sample_negatives():
    from scipy import sparse
    m=fixture()
    with pytest.raises(ValueError,match='No BPR triples'):
        BPR().fit(sparse.csr_matrix(np.ones((2,6))),m.bpr.config,42)


def test_online_explanation_components_and_profile_updates():
    from backend.app.advanced_recommender import AdvancedService
    service=AdvancedService.__new__(AdvancedService)
    service.model=fixture()
    for method in ('bpr','hybrid_fixed','hybrid_adaptive','hybrid_mmr'):
        entries,_,_=service.recommend(['0'],['1'],3,method)
        assert not {'0','1'}&{e['source_id'] for e in entries}
        for e in entries:
            c=e['explanation']['score_components']
            assert c['content']+c['collaborative']==pytest.approx(e['score'])
        next_entries,_,_=service.recommend(['0','2'],['1'],3,method)
        assert '2' not in {e['source_id'] for e in next_entries}
        cold,method_out,reason=service.recommend([],[],3,method)
        assert method_out=='popular' and reason=='no_known_support'
        assert all(e['explanation']['type']=='popular' for e in cold)


def test_audit_gate_rejects_unverified_or_tampered_report(tmp_path,monkeypatch):
    import json
    import backend.app.advanced_recommender as adapter
    from backend.app.recommender import sha
    monkeypatch.setattr(adapter,'ROOT',tmp_path)
    folder=tmp_path/'experiments/m4/run';folder.mkdir(parents=True)
    (folder/'metrics.json').write_text('[]')
    manifest={'artifact_path':'artifacts/m4/run','report_hashes':{'metrics.json':sha(folder/'metrics.json')},'artifact_hashes':{}}
    (folder/'manifest.json').write_text(json.dumps(manifest))
    (folder/'verification.json').write_text(json.dumps({'status':'failed','manifest_sha256':sha(folder/'manifest.json')}))
    with pytest.raises(ValueError,match='audit'):adapter.verified_run('run')
    (folder/'verification.json').write_text(json.dumps({'status':'passed','manifest_sha256':sha(folder/'manifest.json')}))
    (folder/'metrics.json').write_text('[1]')
    with pytest.raises(ValueError,match='checksum'):adapter.verified_run('run')
    with pytest.raises(ValueError):adapter.verified_run('../run')
