"""Local HTTP benchmark in an owned PostgreSQL schema; no public mutations.

SQL instrumentation exists only in this QA wrapper. Raw samples contain no
credentials, response bodies, query parameters, account IDs or session values.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import asynccontextmanager
from contextvars import ContextVar
import json
import os
from pathlib import Path
import platform
import secrets
import shutil
import socket
import subprocess
import sys
import threading
import time
import uuid
import httpx
import psutil
from sqlalchemy import create_engine, event, text, select
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session
from alembic import command
from alembic.config import Config
from backend.app.config import ROOT,database_url
from backend.app.main import create_app,PASSWORDS
from backend.app.models import User,Game
from scripts.f4_database import snapshot
from scripts.prepare_f5 import read,digest,verify_parent
from scripts.f5_measurements import summarize

SQL=ContextVar('f5_sql',default=None)


def private_url(schema):
    if not schema.startswith('qa_f5_') or len(schema)!=38 or any(c not in '0123456789abcdef' for c in schema[6:]):
        raise ValueError('Not an owned F5 schema')
    return make_url(database_url()).update_query_dict({'options':f'-csearch_path={schema}'})


def qa_app():
    schema=os.environ['F5_SCHEMA']
    app=create_app(private_url(schema))
    original=app.router.lifespan_context
    @asynccontextmanager
    async def lifespan(application):
        with_context=original(application)
        async with with_context:
            def before(conn,cursor,statement,parameters,context,many):
                context._f5_start=time.perf_counter()
            def after(conn,cursor,statement,parameters,context,many):
                metrics=SQL.get()
                if metrics is not None:
                    metrics['count']+=1
                    metrics['ms']+=(time.perf_counter()-context._f5_start)*1000
            engine=application.state.engine
            event.listen(engine,'before_cursor_execute',before)
            event.listen(engine,'after_cursor_execute',after)
            try:yield
            finally:
                event.remove(engine,'before_cursor_execute',before)
                event.remove(engine,'after_cursor_execute',after)
    app.router.lifespan_context=lifespan
    @app.middleware('http')
    async def sql_metrics(request,call_next):
        metrics={'count':0,'ms':0.0};token=SQL.set(metrics)
        started=time.perf_counter()
        try:
            response=await call_next(request)
            response.headers['X-F5-SQL-Count']=str(metrics['count'])
            response.headers['X-F5-SQL-Ms']=str(metrics['ms'])
            response.headers['X-F5-Handler-Ms']=str((time.perf_counter()-started)*1000)
            return response
        finally:SQL.reset(token)
    return app


def write(path,value):
    with path.open('x',encoding='utf-8') as file:json.dump(value,file,indent=2);file.write('\n')


def request_sample(client,path,expected=None):
    start=time.perf_counter();row={'status':0,'correct':False,'elapsed_ms':0,'error':None}
    try:
        response=client.get(path)
        row.update(status=response.status_code,bytes=len(response.content),
                   sql_count=int(response.headers.get('X-F5-SQL-Count',0)),
                   sql_ms=float(response.headers.get('X-F5-SQL-Ms',0)),
                   handler_ms=float(response.headers.get('X-F5-Handler-Ms',0)))
        row['correct']=response.status_code==200
        if expected and row['correct']:
            value=response.json();ids=[e['source_id'] for e in value['items']]
            row['correct']=(value['context']=='f3' and value['model_version']==expected['version']
                and value['effective_support_count']==expected['support'] and len(ids)==expected['k']
                and len(set(ids))==len(ids) and not set(ids)&set(expected['excluded']))
    except (httpx.HTTPError,ValueError,KeyError,TypeError) as exc:
        row['error']=type(exc).__name__
    row['elapsed_ms']=(time.perf_counter()-start)*1000
    return row


def run(output,smoke=False,revision=None):
    if output.exists():raise FileExistsError('Use a new run directory')
    output.mkdir(parents=True)
    config=read(ROOT/'configs/final/f5.json')
    replacements=read(revision)['replacements'] if revision else None
    verify_parent(config,replacements=replacements)
    if revision:write(output/'source-revision.json',read(revision))
    write(output/'plan.json',config)
    pins=['scripts/run_f5.py','scripts/prepare_f5.py','scripts/f5_measurements.py','backend/app/main.py','backend/app/models.py','backend/app/login_throttle.py']
    for name in pins:
        dest=output/'source'/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/name,dest)
    report={'status':'running','scope':'smoke only' if smoke else 'frozen local HTTP workload',
            'source_hashes':{name:digest(ROOT/name) for name in pins},'config_sha256':digest(ROOT/'configs/final/f5.json'),
            'environment':{'os':platform.platform(),'python':platform.python_version(),'cpus':psutil.cpu_count(),
                'ram_gib':psutil.virtual_memory().total/2**30},'cells':[]}
    report['launch_available_gib']=psutil.virtual_memory().available/2**30
    if report['launch_available_gib']<config['minimum_launch_available_gib']:
        report['status']='blocked_resources';write(output/'report.json',report);return report
    port=config['port']
    with socket.socket() as probe:
        probe.bind(('127.0.0.1',port))
    engine=create_engine(database_url(),connect_args={'connect_timeout':5})
    schema='qa_f5_'+uuid.uuid4().hex
    child=None;private=None;created=False;clients=[];before=None
    stop=threading.Event();violations=[];monitors=[];monitor=None;owned_processes={}
    start=time.monotonic()
    try:
        with engine.connect() as db:before=snapshot(db)
        with engine.begin() as db:db.execute(text(f'CREATE SCHEMA "{schema}"'));created=True
        private=create_engine(private_url(schema))
        config_migration=Config(str(ROOT/'backend/alembic.ini'))
        with private.begin() as db:
            config_migration.attributes['connection']=db;command.upgrade(config_migration,'head')
            for table in ('games','tags','game_tags','model_versions','experiment_runs'):
                db.execute(text(f'INSERT INTO "{table}" SELECT * FROM public."{table}"'))
        password=secrets.token_urlsafe(24);password_hash=PASSWORDS.hash(password)
        with Session(private) as db:
            for i in range(10):db.add(User(email=f'f5-{i}@example.com',password_hash=password_hash))
            db.commit()
            catalog=read(ROOT/config['stage']/'bundle/catalog.json')
            sources=[g['source_id'] for g in catalog[:5]]
            mapping=dict(db.execute(select(Game.source_id,Game.id)).all())
            ids=[mapping[s] for s in sources]
        environment=os.environ.copy();environment['F5_SCHEMA']=schema
        environment['ALLOWED_ORIGINS']=f'http://127.0.0.1:{port}'
        server_log=(output/'server.log').open('w',encoding='utf-8')
        launch=time.perf_counter()
        child=subprocess.Popen([sys.executable,'-m','uvicorn','scripts.run_f5:qa_app','--factory','--host','127.0.0.1','--port',str(port),'--no-access-log','--no-proxy-headers'],cwd=ROOT,env=environment,stdout=server_log,stderr=subprocess.STDOUT)
        owned_processes[child.pid]=psutil.Process(child.pid)
        def watch():
            process=psutil.Process(child.pid)
            while not stop.wait(.5):
                try:
                    processes=[process,*process.children(recursive=True)]
                    owned_processes.update({p.pid:p for p in processes})
                    rss=sum(p.memory_info().rss for p in processes if p.is_running())
                    free=psutil.virtual_memory().available/2**30
                    monitors.append({'elapsed_s':time.monotonic()-start,'server_rss_bytes':rss,'owned_process_count':len(processes),'available_gib':free})
                    if free<config['minimum_running_available_gib'] or rss/2**30>config['maximum_server_rss_gib'] or time.monotonic()-start>config['maximum_runtime_seconds']:
                        violations.append('Resource/time budget exceeded');stop.set()
                        for p in processes:
                            try:p.terminate()
                            except psutil.NoSuchProcess:pass
                except psutil.NoSuchProcess:return
        monitor=threading.Thread(target=watch,daemon=True);monitor.start()
        base=f'http://127.0.0.1:{port}'
        with httpx.Client(base_url=base,timeout=2,trust_env=False) as health:
            for _ in range(120):
                if child.poll() is not None:raise RuntimeError('Owned API exited before health')
                try:
                    if health.get('/api/health').json()['status']=='ok':break
                except (httpx.HTTPError,ValueError,KeyError):pass
                time.sleep(.25)
            else:raise RuntimeError('API health timeout')
        report['startup_to_health_seconds']=time.perf_counter()-launch
        for i in range(10):
            client=httpx.Client(base_url=base,headers={'Origin':base},timeout=config['timeout_seconds'],trust_env=False)
            clients.append(client)
            response=client.post('/api/auth/login',json={'email':f'f5-{i}@example.com','password':password})
            if response.status_code!=200:raise RuntimeError('Synthetic login failed')
            client.headers['X-CSRF-Token']=response.json()['csrf_token']
        methods=config['methods'][:1] if smoke else config['methods']
        supports=[0] if smoke else config['supports']
        levels=[1] if smoke else config['clients']
        repeats=1 if smoke else config['repeats']
        iterations=2 if smoke else config['measured_requests_per_client']
        with (output/'requests.jsonl').open('x',encoding='utf-8') as raw:
            for support in supports:
                for client in clients:
                    if client.put('/api/me/preferences',json={'game_ids':ids[:support],'tag_ids':[]}).status_code!=200:
                        raise RuntimeError('Profile setup failed')
                for method in methods:
                    path=f'/api/me/recommendations?context=f3&model={method}&k={config["k"]}'
                    expected={'version':config['model_version'],'support':support,'k':config['k'],'excluded':sources[:support]}
                    for concurrency in levels:
                        for repeat in range(repeats):
                            if stop.is_set():raise RuntimeError('Budget monitor stopped run')
                            for client in clients[:concurrency]:
                                for _ in range(config['warmup_requests_per_client']):
                                    if not request_sample(client,path,expected)['correct']:raise RuntimeError('Warmup correctness failure')
                            def actor(index):
                                rows=[]
                                for request_index in range(iterations):
                                    if stop.is_set():break
                                    row=request_sample(clients[index],path,expected)
                                    rows.append({**row,'actor':index,'request_index':request_index})
                                return rows
                            batch=time.perf_counter()
                            with ThreadPoolExecutor(max_workers=concurrency) as pool:rows=[r for group in pool.map(actor,range(concurrency)) for r in group]
                            elapsed=time.perf_counter()-batch
                            cell={'method':method,'support':support,'clients':concurrency,'repeat':repeat}
                            for row in rows:raw.write(json.dumps({**cell,**row})+'\n')
                            raw.flush()
                            if len(rows)!=iterations*concurrency:raise RuntimeError('Incomplete measured cell')
                            report['cells'].append({**cell,**summarize(rows,elapsed),
                                'sql_count_min':min(r.get('sql_count',0) for r in rows),'sql_count_max':max(r.get('sql_count',0) for r in rows)})
                            print(json.dumps({'cell':cell,'p95_ms':report['cells'][-1]['all_attempts_p95_ms'],'failed':report['cells'][-1]['failed']}),flush=True)
        report['status']='passed_smoke' if smoke else 'completed_measurement'
        report['measured_requests']=sum(c['attempts'] for c in report['cells'])
        report['failed_requests']=sum(c['failed'] for c in report['cells'])
        target=[c for c in report['cells'] if c['clients']==10]
        report['target_10client_each_cell_passed']=bool(target) and all(c['failed']==0 and c['all_attempts_p95_ms']<config['target_warm_p95_ms'] for c in target)
    except Exception as exc:
        report['status']='failed';report['error_type']=type(exc).__name__;report['error']=str(exc)
        raise
    finally:
        stop.set()
        if child:
            if monitor:monitor.join(timeout=2)
            try:owned_processes.update({p.pid:p for p in psutil.Process(child.pid).children(recursive=True)})
            except psutil.NoSuchProcess:pass
            for p in list(owned_processes.values()):
                try:p.terminate()
                except psutil.NoSuchProcess:pass
            _,alive=psutil.wait_procs(list(owned_processes.values()),timeout=5)
            for p in alive:
                try:p.kill()
                except psutil.NoSuchProcess:pass
            if child.poll() is None:
                child.terminate()
                try:child.wait(timeout=10)
                except subprocess.TimeoutExpired:child.kill();child.wait(timeout=5)
            server_log.close()
        for client in clients:client.close()
        if private:private.dispose()
        removed=False;after=None;cleanup_error=None
        try:
            if created:
                private_url(schema)
                with engine.begin() as db:db.execute(text(f'DROP SCHEMA "{schema}" CASCADE'))
                removed=True
            with engine.connect() as db:after=snapshot(db)
        except Exception as exc:
            cleanup_error=type(exc).__name__
            report['status']='failed_cleanup'
        finally:engine.dispose()
        report['cleanup']={'schema_removed':removed,'owned_api_stopped':child is None or child.poll() is not None,
                           'public_unchanged':before==after if after is not None else None,
                           'error_type':cleanup_error,'schema':schema if not removed else None}
        report['resource_violations']=violations
        report['limits']=['Local HTTP with QA SQL instrumentation overhead; not deployment latency.','RSS is sampled owned API process tree (including Windows venv launcher) with all models loaded, not isolated per-model peak or Docker/client memory.','No browser metrics or SQL EXPLAIN in this runner.']
        write(output/'resources.json',monitors)
        write(output/'report.json',report)
        if after is not None and before!=after:raise RuntimeError('Public database changed during benchmark')
    return report


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--smoke',action='store_true')
    parser.add_argument('--revision',type=Path,help='Explicit source supersession receipt with original snapshots and current hashes')
    args=parser.parse_args()
    result=run(ROOT/args.output,args.smoke,ROOT/args.revision if args.revision else None)
    sys.exit(0 if result['status'] in ('passed_smoke','completed_measurement') else 2)
