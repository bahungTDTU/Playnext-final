import json
import math
import pytest
from scripts.prepare_f5 import verify_parent,digest,resource_gate
from scripts.f5_measurements import summarize,percentile


def test_failures_are_retained_in_latency_and_throughput():
    rows=[{'status':200,'correct':True,'elapsed_ms':100},
          {'status':200,'correct':False,'elapsed_ms':200},
          {'status':503,'correct':False,'elapsed_ms':400},
          {'status':0,'correct':False,'elapsed_ms':30000}]
    result=summarize(rows,31)
    assert result['attempts']==4 and result['failed']==3
    assert result['error_rate']==.75 and result['successful_p95_ms']==100
    assert result['all_attempts_p95_ms']==pytest.approx(25560)
    assert result['successful_per_second']==pytest.approx(1/31)


def test_no_successful_samples_do_not_produce_fake_percentiles():
    result=summarize([{'status':0,'correct':False,'elapsed_ms':30000}],30)
    assert result['successful_p95_ms'] is None and result['error_rate']==1
    assert result['all_attempts_p95_ms']==30000


@pytest.mark.parametrize('duration',[float('nan'),float('inf'),-1])
def test_invalid_raw_duration_rejected(duration):
    with pytest.raises(ValueError):summarize([{'status':200,'correct':True,'elapsed_ms':duration}],1)


def test_small_sample_interpolation_and_resource_boundary():
    assert percentile([10,30],.5)==20
    assert percentile([30],.95)==30
    assert percentile([],.95) is None
    assert not resource_gate([{'available_gib':2.1},{'available_gib':1.999}],{'minimum_launch_available_gib':2})
    assert resource_gate([{'available_gib':2}],{'minimum_launch_available_gib':2})


@pytest.mark.parametrize('status',[True,7,600])
def test_invalid_http_status_rejected(status):
    with pytest.raises(ValueError):summarize([{'status':status,'correct':True,'elapsed_ms':1}],1)


@pytest.fixture
def frozen(tmp_path):
    def write(name,value):
        p=tmp_path/name;p.parent.mkdir(parents=True,exist_ok=True)
        p.write_text(json.dumps(value),encoding='utf-8');return p
    code=write('adapter.py',{'synthetic':'fixture'})
    payload=write('bundle/payload.json',{'synthetic':'fixture'})
    manifest=write('bundle/manifest.json',{'model_version':'fixture','methods':['popular'],
        'files':{'payload.json':digest(payload)},'code_pins':{'adapter.py':digest(code)}})
    write('stage/stage.json',{'bundle':'bundle'})
    receipt=write('accepted.json',{'status':'passed_local_core','manifest_sha256':digest(manifest),'files':{'adapter.py':digest(code)}})
    config={'parent_acceptance':'accepted.json','parent_sha256':digest(receipt),'stage':'stage','model_version':'fixture','methods':['default','popular']}
    return tmp_path,config


def test_parent_verified_without_loading_models(frozen):
    root,config=frozen
    assert verify_parent(config,root)['accepted_files']==1


@pytest.mark.parametrize('target',['adapter.py','bundle/payload.json','bundle/extra.json','accepted.json'])
def test_tampering_rejected(frozen,target):
    root,config=frozen
    (root/target).write_text('changed',encoding='utf-8')
    with pytest.raises(ValueError):verify_parent(config,root)


def test_wrong_model_context_rejected(frozen):
    root,config=frozen
    with pytest.raises(ValueError):verify_parent({**config,'model_version':'other'},root)


def test_source_revision_requires_original_snapshot_and_current_hash(frozen):
    root,config=frozen
    original=root/'adapter.py';backup=root/'old.py';backup.write_bytes(original.read_bytes())
    original.write_text('new code',encoding='utf-8')
    replacements={'adapter.py':{'snapshot':'old.py','current_sha256':digest(original)}}
    # Code-pinned serving modules remain immutable even with a source revision.
    with pytest.raises(ValueError,match='Serving code changed'):verify_parent(config,root,replacements)
    backup.write_text('wrong snapshot',encoding='utf-8')
    with pytest.raises(ValueError,match='Invalid source supersession'):verify_parent(config,root,replacements)
