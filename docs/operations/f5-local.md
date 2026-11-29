# F5 local measurements and login limits

Run from `cuoi-ki/` with the locked `.venv`. Keep all earlier output directories immutable. No public accounts are benchmark subjects. The runner copies catalog/model metadata only into a new `qa_f5_<uuid>` schema and generates synthetic accounts.

```powershell
# DB must be available; do not delete its volume.
docker compose up -d db
# Explicit source supersession verifies original F4 snapshots and current hashes.
.venv/Scripts/python.exe -m scripts.prepare_f5 --revision output/final/f6/20261109-01/source-revision-local-art.json --output output/final/f5/NEW-PREFLIGHT.json
# This creates a private schema, starts one owned API and performs the frozen workload.
.venv/Scripts/python.exe -m scripts.run_f5 --revision output/final/f6/20261109-01/source-revision-local-art.json --output output/final/f5/NEW-RUN
```

Preflight exit2 means resources blocked. Run directories must be new. A separate `--smoke` run validates startup/one cell; it does not count as full workload acceptance. Full workload is 28,160 measured requests plus setup/login/warmup: 11methods/default, supports0/1/3/5, clients1/5/10, two repeats and20requests/client/cell. A completed measurement can still fail latency/error targets; inspect report status, counts, target flag and cleanup, not just CLI exit0.

Launch requires2GiB available RAM. Runtime monitors availableRAMfloor1.25GiB, owned API process-treeRSSlimit1GiB and1800s walltime. Windows venv launcher and its descendants are included in revised sampler; older25/10 samples measured only launcher and cannot validate API RAM. Client and Docker memory are excluded. Run alone without concurrent builds/tests/browser tasks. Raw request rows retain timeout/status/incorrect responses; all-attempt and successful-only percentiles are separate. Reported API timings include QA SQL instrumentation overhead and are local, not production latency.

The runner preserves an original exception and writes cleanup failure status if DB connection is lost. A failed cleanup leaves the literal owned schema name in the report; verify that exact schema before removing it on resume. Never drop `public`, unrelated schemas or Docker volumes. Original files/failed runs remain for audit.

## Login security

Production login now reserves an attempt before SQL lookup/password verification. Fixed60swindow caps:5per account+peer,10per account,30per peer; max4096opaqueHMAC buckets. HTTP429 includes Retry-After, generic bilingual message and private no-store response. Rejections do not extend expiry. In-memory state resets at app startup and is singleprocess; it is not a multiworker/distributed limiter. Capacity exhaustion fails closed for new keys until expiry and may temporarily affect legitimate users.

For a direct local server, do not accept forwarded headers:

```powershell
.venv/Scripts/python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --no-proxy-headers --no-access-log
```

For an HTTPS deployment, configure a genuinely trusted proxy explicitly and set COOKIE_SECURE=true. Do not blindly trust client X-Forwarded-For. No external deployment was performed. Registration throttling, distributed abuse controls and independent penetration testing are outside the implemented login slice.

## Gate and remaining work

```powershell
$env:PYTEST_ADDOPTS='--basetemp=output/final/f5/NEW-TEST-TEMP'
.venv/Scripts/python.exe -m scripts.check_m2 --output output/final/f5/NEW-GATE.json
node scripts/check_i18n.cjs
```

See `docs/testing/f5-performance-20261027.md` for measured scope and open LCP gate. Do not equate scripted interaction-to-render time with INP or lab samples with fieldp75. No new cache/index/model ranking change is justified solely by these measurements. F6 fresh-install/backup-restore/CI and F7 final deliverables are separate milestones.


Cache ảnh từ 31/10: RAM/process, 32 entries × tối đa512 KiB; 4 fetch đồng thời, chờ600 ms/fetch tổng4 s, TTL1h và negative30s. Restart xóa cache. 404 no-store dùng fallback; không bật proxy environment/redirect. Đây là đường presentation, không model cache. Xem báo cáo f5-artwork-cache-20261031.md.
