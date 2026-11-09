from itertools import combinations
from collections import Counter
import copy
import numpy as np
import pytest
from scipy import sparse
from ml.models import Baselines
from ml.course_models import apriori, association_rules, Association, catalog_clusters
from ml.course_analysis import describe, paired_interval, uncertainty, error_analysis


def test_stability_initializations_are_independent_of_primary_seeds():
    import json
    from pathlib import Path
    config=json.loads((Path(__file__).resolve().parents[1]/'configs/course-study.json').read_text(encoding='utf-8'))
    assert set(config['seeds']).isdisjoint(config['clustering']['stability_seeds'])


def fixture_base():
    games={i:{'source_id':i,'title':i,'tags':[tag],'genres':[]} for i,tag in
           [('a','Action'),('b','Action'),('c','Puzzle'),('d','Puzzle'),('e','Story'),('f','Story')]}
    histories={'u1':['a','b'],'u2':['a','b'],'u3':['a'],'u4':['c','d'],'u5':['e','f'],'u6':[]}
    return Baselines().fit(histories,games),games,histories


def test_apriori_exact_counts_join_prune_and_empty_basket_denominator():
    baskets=[['a','b','c'],['a','b'],['a','c'],['b','c'],[],['a','a']]
    counts,trace=apriori(baskets,2)
    expected=Counter()
    for basket in baskets:
        for k in (1,2,3): expected.update(combinations(sorted(set(basket)),k))
    assert counts=={k:v for k,v in expected.items() if v>=2}
    assert trace[-1]=={'size':3,'candidates':1,'frequent':0}
    rules=association_rules(counts,len(baskets),2,.1)
    rule=next(r for r in rules if r['antecedent']==['a'] and r['consequent']=='b') if any(r['antecedent']==['a'] and r['consequent']=='b' for r in rules) else None
    # This fixture's A=>B lift is exactly 1, excluded by strict lift > 1.
    assert rule is None


def test_rule_support_confidence_lift_by_hand():
    baskets=[['a','b'],['a','b'],['a'],['c'],[]]
    counts,_=apriori(baskets,1)
    rules=association_rules(counts,5,1,.1)
    rule=next(r for r in rules if r['antecedent']==['a'] and r['consequent']=='b')
    assert rule['support']==pytest.approx(2/5)
    assert rule['confidence']==pytest.approx(2/3)
    assert rule['lift']==pytest.approx(5/3)
    assert rule['weight']==pytest.approx((2/3)*np.log2(5/3))


def test_candidate_and_rule_budgets_fail_instead_of_truncating():
    with pytest.raises(ValueError): apriori([['a','b','c']],1,max_candidates=2)
    with pytest.raises(ValueError): association_rules({('a',):1,('b',):1,('a','b'):1},3,1,0,max_rules=1)


def test_association_support_only_exclusions_and_backfill():
    base,_,histories=fixture_base()
    counts,_=apriori(histories.values(),1)
    model=Association(base,association_rules(counts,len(histories),1,.1))
    ranking,reason=model.recommend('association',['a'],3)
    assert ranking[0][0]=='b' and ranking[0][1]>0
    assert reason=='popular_backfill' and all(score<0 for _,score in ranking[1:])
    assert 'a' not in {item for item,_ in ranking}
    hidden,_=model.recommend('association',['a'],3,hidden=['b'])
    assert not {'a','b'} & {item for item,_ in hidden}
    assert model.recommend('association',[],3)[1]=='no_known_support'
    assert model.recommend('association',['unknown'],3)[1]=='no_known_support'
    assert model.recommend('association',['a'],3)==model.recommend('association',['a','a'],3)
    assert model.recommend('association',base.catalog,3)[0]==[]


def test_empty_rules_and_invalid_request():
    base,_,_=fixture_base();model=Association(base,[])
    assert model.recommend('association',['a'])[1]=='no_applicable_rule'
    with pytest.raises(ValueError): model.recommend('other',[])


def test_rules_cannot_reference_an_item_outside_training_catalog():
    base,_,_=fixture_base()
    rule={'antecedent':['a'],'consequent':'heldout-only-item','weight':1.}
    with pytest.raises(ValueError,match='training catalog'):
        Association(base,[rule])


def test_quantiles_and_outlier_flags_do_not_remove_values():
    values=[0,1,1,1,100];before=list(values)
    result=describe(values)
    assert result['median']==1 and result['iqr']==0 and result['outside_iqr_fences']==2
    assert result['count']==5 and values==before
    assert describe([])=={'count':0}
    with pytest.raises(ValueError):describe([float('nan')])


def test_paired_bootstrap_preserves_pairing_and_direction():
    a=np.array([0.,1.,0.,1.]);b=a-.25
    ci=paired_interval(a,b,resamples=100)
    assert ci['mean_difference']==ci['lower']==ci['upper']==.25
    reverse=paired_interval(b,a,resamples=100)
    assert reverse['lower']==reverse['upper']==-.25
    identical=paired_interval(a,a,resamples=100)
    assert identical['lower']==identical['upper']==0
    assert paired_interval([1],[0],resamples=100)['lower'] is None
    with pytest.raises(ValueError):paired_interval([1,2],[1],resamples=100)


def test_paired_uncertainty_rejects_mismatched_users_and_queries():
    rows=[]
    for support in (1,3,5):
        for model in ('a','b'):
            for user in ('u1','u2'):
                rows.append({'split':'test','cohort':'common','support_size':support,'model':model,'user_id':user,
                             'support':['a'],'query':['b'],'recall_at_10':.5,'ndcg_at_10':.3})
    config={'comparisons':[['a','b']],'resamples':100,'confidence':.95,'seed':1}
    assert all(r['lower']==r['upper']==0 for r in uncertainty(rows,config,42,'a'))
    bad=copy.deepcopy(rows);bad[-1]['query']=['c']
    with pytest.raises(ValueError):uncertainty(bad,config,42,'a')
    with pytest.raises(ValueError):uncertainty(rows[:-1],config,42,'a')


def test_clustering_has_real_assignments_and_intrinsic_selection():
    base,games,_=fixture_base()
    config={'k_grid':[2,3],'n_init':3,'silhouette_sample':100,'stability_seeds':[9]}
    result,centers=catalog_clusters(base,games,config,42)
    assert result['selected_k']==3
    assert result['assignments']['a']==result['assignments']['b']
    assert result['assignments']['c']==result['assignments']['d']
    assert result['assignments']['a']!=result['assignments']['c']
    assert sum(c['size'] for c in result['clusters'])==len(base.catalog)
    assert centers.shape==(3,base.features.shape[1])
    assert result['stability'][0]['adjusted_rand']==1
    assert 'ranking' not in result


def test_error_buckets_use_training_popularity_and_empty_is_null():
    base,games,_=fixture_base()
    row={'split':'test','cohort':'common','support_size':1,'model':'association','user_id':'heldout',
         'support':['a'],'query':['b'],'ranking':['b','c'],'ndcg_at_10':1.,'fallback':None}
    result=error_analysis([row],base,games)
    assert any(r['macro_target_recall_at_10']==1 for r in result['segments'])
    assert any(r['macro_target_recall_at_10'] is None for r in result['segments'])
    assert {r['selection'] for r in result['examples']}=={'low','median','high'}
