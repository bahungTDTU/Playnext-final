import json
import zipfile
import pytest
from scripts.package_project import build, verify_archive


def test_handoff_excludes_private_runtime_and_verifies(tmp_path):
    for name in ['README.md', '.env.example', '.env', 'frontend/src/App.tsx',
                 'frontend/node_modules/private.json', 'data/raw/reviews.json',
                 'artifacts/model.json', 'backend/__pycache__/secret.py',
                 'experiments/result.csv', '.venv/secret.py', 'configs/m4-serving.json','configs/semantic-serving.json']:
        path=tmp_path/name; path.parent.mkdir(parents=True,exist_ok=True); path.write_text('test')
    archive=build(tmp_path)
    assert verify_archive(archive)==4
    with zipfile.ZipFile(archive) as z:
        assert set(z.namelist())=={'README.md','.env.example','frontend/src/App.tsx','experiments/result.csv','HANDOFF_MANIFEST.json'}


def test_handoff_rejects_tampered_contents(tmp_path):
    path=tmp_path/'tampered.zip'
    with zipfile.ZipFile(path,'w') as z:
        z.writestr('README.md','changed')
        z.writestr('HANDOFF_MANIFEST.json',json.dumps({'files':{'README.md':'invalid'}}))
    with pytest.raises(ValueError,match='Checksum mismatch'):
        verify_archive(path)
