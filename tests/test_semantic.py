import numpy as np
import pytest
from ml.semantic import item_text,masked_pool,Semantic
from ml.advanced import Advanced,BPR
from ml.models import Baselines


def test_pool_excludes_padding_and_normalizes():
    tokens=np.array([[[1.,0.],[0.,1.],[100.,100.]]])
    np.testing.assert_allclose(masked_pool(tokens,[[1,1,0]]),[[2**-.5,2**-.5]])
    np.testing.assert_array_equal(masked_pool(tokens,[[0,0,0]]),[[0,0]])


def test_text_never_reads_review_title_or_query():
    a={'tags':['Action','Co-op','Action'],'genres':['RPG']}
    assert item_text(a)==item_text({**a,'title':'secret','review':'query-like text','query':['target']})
    assert item_text(a)=='tags: action, co-op. genres: rpg'


def test_semantic_cosine_profile_exclusions_and_fallback():
    games={i:{'tags':['Action'],'genres':[]} for i in 'abcd'}
    base=Baselines().fit({'x':['a','b'],'y':['c','d']},games,2)
    bpr=BPR();bpr.items=np.ones((4,2));bpr.seed=42
    bpr.config={'fold_epochs':1,'fold_negatives_per_positive':1,'fold_learning_rate':.1,'regularization':.01}
    model=Semantic(Advanced(base,bpr),np.array([[1.,0.],[.8,.6],[0.,1.],[-1.,0.]]))
    assert [i for i,_ in model.recommend('semantic',['a'],k=2)[0]]==['b','c']
    assert [i for i,_ in model.recommend('semantic',['a'],hidden=['b'],k=2)[0]]==['c','d']
    assert model.recommend('semantic',[])[1]=='no_known_support'
    model.alpha=1
    assert [i for i,_ in model.recommend('semantic_hybrid',['a'])[0]]==['b','c','d']
    with pytest.raises(ValueError):model.recommend('semantic',['a'],k=0)


def test_new_user_query_independence_and_online_components():
    from backend.app.semantic_recommender import SemanticService
    from types import SimpleNamespace
    games={i:{'tags':['Action'],'genres':[]} for i in 'abcd'}
    base=Baselines().fit({'x':['a','b'],'y':['c','d']},games,2)
    bpr=BPR();bpr.items=np.array([[1.,0.],[.5,.2],[-1.,0.],[0.,1.]]);bpr.seed=42
    bpr.config={'fold_epochs':2,'fold_negatives_per_positive':2,'fold_learning_rate':.1,'regularization':.01}
    adapter=SemanticService.__new__(SemanticService)
    adapter.advanced=SimpleNamespace(model=Advanced(base,bpr));adapter.alpha=.5
    adapter.vectors=np.array([[1.,0.],[.8,.6],[0.,1.],[-1.,0.]])
    for name in ('semantic','semantic_hybrid'):
        entries,_,_=adapter.recommend(['a'],['d'],2,name)
        assert {r['source_id'] for r in entries}=={'b','c'}
        for row in entries:
            c=row['explanation']['score_components']
            assert c['semantic']+c['collaborative']==pytest.approx(row['score'])
        assert adapter.recommend([],[],2,name)[1:] == ('popular','no_known_support')
