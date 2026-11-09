"""Insert-only F4 import and atomic pointer switch; restart API after switching."""
import argparse
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from fastapi.testclient import TestClient
from backend.app.config import ROOT
from backend.app.db import connect
from backend.app.main import create_app
from backend.seed_final import seed_final
from scripts.prepare_f3 import read
from scripts.verify_f3 import verify
from scripts.f4_database import snapshot, assert_insert_only


def activate(stage, parity, output, disable=False):
    output=Path(output)
    if output.exists():
        raise FileExistsError('Choose a new evidence directory')
    output.mkdir(parents=True)
    pointer=ROOT/'configs/f4-serving.json'
    previous=pointer.read_bytes() if pointer.exists() else None
    (output/'previous-pointer.json').write_bytes(previous or b'false\n')
    descriptor=False if disable else read(Path(stage)/'stage.json')
    if descriptor:
        receipt=read(Path(parity))
        if receipt['status']!='passed_staging_only' or receipt['manifest_sha256']!=descriptor['manifest_sha256'] or receipt['predictions_replayed']!=41020:
            raise ValueError('Missing matching full parity receipt')
        manifest=read(ROOT/descriptor['bundle']/'manifest.json')
        verify(ROOT/manifest['source_run'])
    engine,sessions=connect()
    try:
        with sessions() as db:
            before=snapshot(db)
            result=seed_final(db,descriptor) if descriptor else {'disabled':True}
            after=snapshot(db)
            assert_insert_only(before,after)
            db.commit()
        # Startup health checks the registry and complete catalog mapping.
        with TestClient(create_app(final_pointer=descriptor)) as client:
            assert client.get('/api/health').json()['status']=='ok'
            if descriptor:
                service=client.app.state.final
                assert service and service.run_id==descriptor['model_version']
                for method in ('default',*service.manifest['methods']):
                    assert len(service.recommend([],[],k=10,method=method)['items'])==10
            else:
                assert client.app.state.final is None
        active={**descriptor,'status':'active','activation':True,'database_import':'passed'} if descriptor else False
        temporary=pointer.with_suffix('.json.next')
        with temporary.open('x',encoding='utf-8') as file:
            json.dump(active,file,indent=2);file.write('\n');file.flush();os.fsync(file.fileno())
        os.replace(temporary,pointer)
        report={'status':'passed','checked_at_utc':datetime.now(timezone.utc).isoformat(),
                'import':result,'existing_rows_preserved':True,'health_and_models':'passed',
                'pointer':str(pointer.relative_to(ROOT)), 'restart_required':True,
                'before':before,'after':after}
        (output/'receipt.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
        print(json.dumps({k:v for k,v in report.items() if k not in ('before','after')}))
    finally:
        engine.dispose()


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage',type=Path)
    parser.add_argument('--parity',type=Path)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--disable',action='store_true')
    args=parser.parse_args()
    if not args.disable and (not args.stage or not args.parity):
        parser.error('--stage and --parity are required for activation')
    activate(args.stage,args.parity,args.output,args.disable)
