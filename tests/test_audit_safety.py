"""Regression boundaries for real serving failures and immutable audit records."""
import json
import pytest
from backend.app.recommender import RecommendationService
from ml.models import Baselines


def adapter():
    service=RecommendationService.__new__(RecommendationService)
    service.model=Baselines().fit({'train':['a','b']},
        {'a':{'tags':['action']},'b':{'tags':['puzzle']}})
    service.feature_names={v:k for k,v in service.model.vocabulary.items()}
    return service


def test_tag_recommendations_with_no_eligible_candidates_return_empty():
    service=adapter()
    entries,method,reason=service.recommend([],service.model.catalog,['action'],10)
    assert entries==[] and method=='tags' and reason is None


def test_tag_exclusion_keeps_existing_scores_and_does_not_change_model():
    service=adapter();before=service.model.features.copy()
    entries,method,_=service.recommend([],['b'],['action'],10)
    assert method=='tags' and len(entries)==1
    assert entries[0]['source_id']=='a' and entries[0]['score']==pytest.approx(1)
    assert entries[0]['explanation']['shared_tags']==['action']
    assert (before!=service.model.features).nnz==0


def test_audit_destination_defaults_to_read_only(tmp_path):
    from scripts.audit_output import audit_destination
    folder=tmp_path/'accepted';folder.mkdir()
    old=folder/'verification.json';old.write_text('accepted bytes')
    assert audit_destination(folder) is None
    assert old.read_text()=='accepted bytes'


def test_record_and_output_never_replace_existing_files(tmp_path):
    from scripts.audit_output import audit_destination,write_audit
    folder=tmp_path/'run';folder.mkdir()
    first=audit_destination(folder,record=True)
    write_audit(first,{'status':'passed'})
    before=first.read_bytes()
    with pytest.raises(FileExistsError):audit_destination(folder,record=True)
    with pytest.raises(FileExistsError):write_audit(first,{'status':'failed'})
    with pytest.raises(ValueError):audit_destination(folder,output=folder/'metrics.json')
    with pytest.raises(ValueError):audit_destination(folder,record=True,output=tmp_path/'new.json')
    assert first.read_bytes()==before
    fresh=audit_destination(folder,output=tmp_path/'new/verification.json')
    write_audit(fresh,{'status':'passed'})
    assert json.loads(fresh.read_text())['status']=='passed'


@pytest.mark.parametrize('module',['scripts.verify_m1','scripts.verify_m4','scripts.verify_semantic'])
def test_verifier_rejects_existing_record_before_any_replay(tmp_path,monkeypatch,module):
    import importlib
    verifier=importlib.import_module(module)
    family={'scripts.verify_m1':'m1','scripts.verify_m4':'m4','scripts.verify_semantic':'semantic'}[module]
    folder=tmp_path/'experiments'/family/'run';folder.mkdir(parents=True)
    file=folder/'verification.json';file.write_text('old acceptance')
    monkeypatch.setattr(verifier,'ROOT',tmp_path)
    with pytest.raises(FileExistsError):verifier.verify('run',record=True)
    assert file.read_text()=='old acceptance'


@pytest.mark.parametrize('module',['scripts.verify_m1','scripts.verify_m4','scripts.verify_semantic'])
def test_verifier_cli_documents_its_explicit_write_mode(module):
    import subprocess,sys
    result=subprocess.run([sys.executable,'-m',module,'--help'],capture_output=True,text=True)
    assert result.returncode==0,result.stderr
    assert '--record' in result.stdout and '--output' in result.stdout


def test_regression_runs_in_one_directory_use_separate_m1_evidence(tmp_path,monkeypatch):
    from types import SimpleNamespace
    import scripts.check_m2 as gate
    commands=[]
    def capture(args,**kwargs):
        commands.append(args)
        return SimpleNamespace(returncode=0,stdout='',stderr='')
    monkeypatch.setattr(gate.subprocess,'run',capture)
    for name in ['first.json','second.json']:
        monkeypatch.setattr(gate.sys,'argv',['check_m2','--output',str(tmp_path/name)])
        gate.main()
    paths=[args[-1] for args in commands if 'scripts.verify_m1' in args]
    assert len(paths)==2 and len(set(paths))==2
    assert all(str(tmp_path) in value for value in paths)
    before=(tmp_path/'second.json').read_bytes()
    with pytest.raises(FileExistsError):gate.main()
    assert (tmp_path/'second.json').read_bytes()==before


@pytest.mark.parametrize('module,family',[('scripts.check_m1','m1'),('scripts.check_m3','m3')])
def test_legacy_regression_wrappers_refuse_accepted_record_before_subprocess(tmp_path,monkeypatch,module,family):
    import importlib
    wrapper=importlib.import_module(module)
    folder=tmp_path/'experiments'/family;folder.mkdir(parents=True)
    file=folder/'verification.json';file.write_text('accepted evidence')
    monkeypatch.setattr(wrapper,'ROOT',tmp_path)
    monkeypatch.setattr('sys.argv',['check','--record'])
    def never_run(*args,**kwargs):
        raise AssertionError('Must reject existing acceptance before launching commands')
    monkeypatch.setattr(wrapper.subprocess,'run',never_run)
    with pytest.raises(FileExistsError):wrapper.main()
    assert file.read_text()=='accepted evidence'
