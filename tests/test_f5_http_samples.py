import httpx
import pytest
from scripts.run_f5 import request_sample,private_url


def test_transport_failure_is_retained():
    def handle(request):raise httpx.ReadTimeout('synthetic timeout')
    with httpx.Client(transport=httpx.MockTransport(handle),base_url='http://qa') as client:
        row=request_sample(client,'/api')
    assert row['status']==0 and not row['correct'] and row['error']=='ReadTimeout'
    assert row['elapsed_ms']>=0


@pytest.mark.parametrize('change',[{'context':'legacy'},{'model_version':'wrong'},{'effective_support_count':3},
                                 {'items':[{'source_id':'excluded'}]},{'items':[]}])
def test_success_status_with_wrong_contract_is_not_success(change):
    body={'context':'f3','model_version':'model','effective_support_count':1,'items':[{'source_id':'good'}],**change}
    with httpx.Client(transport=httpx.MockTransport(lambda _:httpx.Response(200,json=body)),base_url='http://qa') as client:
        row=request_sample(client,'/api',{'version':'model','support':1,'k':1,'excluded':['excluded']})
    assert row['status']==200 and not row['correct']


def test_valid_response_and_sql_instrumentation():
    body={'context':'f3','model_version':'model','effective_support_count':0,'items':[{'source_id':'good'}]}
    with httpx.Client(transport=httpx.MockTransport(lambda _:httpx.Response(200,json=body,
                     headers={'X-F5-SQL-Count':'9','X-F5-SQL-Ms':'6.5'})),base_url='http://qa') as client:
        row=request_sample(client,'/api',{'version':'model','support':0,'k':1,'excluded':[]})
    assert row['correct'] and row['sql_count']==9 and row['sql_ms']==6.5


@pytest.mark.parametrize('schema',['public','qa_f5_public','qa_f5_'+('0'*31)+';','qa_f5_'+('0'*33)])
def test_cleanup_rejects_non_owned_schema(schema):
    with pytest.raises(ValueError):private_url(schema)


def test_cleanup_failure_still_writes_report(tmp_path,monkeypatch):
    import json
    from types import SimpleNamespace
    import scripts.run_f5 as runner
    class Fake:
        def __enter__(self):return self
        def __exit__(self,*args):pass
        def connect(self):return self
        def begin(self):return self
        def dispose(self):pass
        def bind(self,*args):pass
        def execute(self,statement):
            if str(statement).startswith('DROP'):raise RuntimeError('synthetic cleanup failure')
    monkeypatch.setattr(runner,'verify_parent',lambda *a,**k:None)
    monkeypatch.setattr(runner,'create_engine',lambda *a,**k:Fake())
    monkeypatch.setattr(runner,'snapshot',lambda db:{'synthetic':True})
    monkeypatch.setattr(runner.socket,'socket',lambda *a,**k:Fake())
    monkeypatch.setattr(runner.psutil,'virtual_memory',lambda:SimpleNamespace(total=16*2**30,available=4*2**30))
    def fail(*args):raise RuntimeError('synthetic setup failure')
    monkeypatch.setattr(runner.command,'upgrade',fail)
    output=tmp_path/'run'
    with pytest.raises(RuntimeError,match='synthetic setup failure'):runner.run(output,smoke=True)
    report=json.loads((output/'report.json').read_text())
    assert report['status']=='failed_cleanup'
    assert report['cleanup']['schema_removed'] is False
    assert report['cleanup']['public_unchanged'] is None
    assert report['cleanup']['error_type']=='RuntimeError'
