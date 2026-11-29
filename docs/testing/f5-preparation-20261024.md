# F5 preparation — 24/10/2026

**Prepared, runtime blocked by resources. F5 is not accepted.** The user's next-step request follows F4. This turn added executable preparation/integrity checks, a frozen measurement plan, failure-aware summary functions and an independently tested login-throttling candidate. It did not measure HTTP latency or enable new login protection.

## Evidence

Root `output/final/f5/20261024/`:

- `preflight-01.json`:3samples,1.210–1.227GiB available, launchbudget2GiB.
- `preparation-02.json`:1.346–1.352GiB, blocked(exit2).
- `preparation-final.json`:1.255–1.275GiB, blocked(exit2), disk61.123GiB,15.788GiB installedRAM/16logicalCPUs/Python3.11.5.41F4acceptedfiles and serving payload/codepins match; preparation source/config hashes recorded.
- `tests-final.txt`:**26passed in0.18s**, lightweight deterministic unit tests; earlier23passed subset retained in `tests-01.txt`.
- `acceptance.json`:bounded preparation acceptance and hashes; not F5 runtime acceptance.

The first preparation invocation reached integrity verification then failed because Windows psutil.disk_usage expected str rather than Path. It was corrected to str(ROOT); later real CLI executions produced explicit resource-blocked receipts. No result was fabricated or reused. Test fixture timings are not application-performance data.

## Frozen workload

`configs/final/f5.json` pins F4 acceptanceSHA and F3 seed42 context. Plan:11choices(including productdefault),support0/1/3/5,K10,concurrency1/5/10,2repeats,20measured requests/client/cell; total**28,160planned requests**, plus separate2warmups/client/cell and setup/login. No requests ran. Use synthetic app accounts in a disposable `qa_f5_<uuid>` schema, deterministic sortedcatalog support selection, no research user/case/profile/query input.

A future runner must use one APIworker on127.0.0.1:8002, record raw attempt elapsed/status/correctness, batchwalltime, versions, dataset/catalog, CPU/runtime/thread settings, payloadbytes and cache policy. Resource budgets are launch2GiB, runningfloor1.25GiB, sampledserverRSSmax1GiB, total1800s. Stop on violation and retain partial/failure samples. These are proposed runner limits, not already enforced at runtime by prepare.

Report modelstartup separately from warmAPI and SQLtime. `scripts/f5_measurements.py` preserves unsuccessful HTTP/timeout/wrong-response attempts; reports all-attempt and successful-only p50/p95 and both attempt/success throughput. Successfulp95 is null if none succeed. Linear percentile interpolation at(n−1)*p is explicitly named. The target warm10clientp95<1000ms is **unmeasured**, not promised. Before/after must share thisplan/data/machine/cache policy; no cache/index/algorithm optimization was introduced.

## Candidate login throttling

`backend/app/login_throttle.py` is deliberately **not imported or called by production login**. It reserves attempts under a lock before expensivepasswordverification, with a monotonic60swindow, pair5/account10/peer30 and max4096opaqueHMAC buckets. Every attempt counts; successfullogin does not reset securitybudget. Expired buckets are removed; rejected attempts do not extendexpiry. At capacity newkeys failclosed until earliestexpiry, preserving existing counters. No raw email/IP retained in buckets or logged.

11candidate tests cover boundary/ceilRetryAfter/expiry, email normalization, rotatingpeers/accounts, memorycapacity, concurrent100attempts(5allowed), perinstance separation and invalidconfiguration. The remaining15tests cover measurementfailure handling/validation and frozencontext integrity/resource boundary. This does not establish HTTPmiddleware behavior, real attack resilience or production security.

Before integration: preserve exceptionheaders through the app HTTPerror handler so Retry-After reaches clients; generic429text and Englishmapping; obtain peer from a trusted connection, not arbitrary X-Forwarded-For. Add deterministic HTTPtests for limit/recovery, successfullogin counting, CSRF/Origin, revoked/expiredsessions, admin/ownership, normalization/idempotency and no cross-account clientstate. Accountbudget permits bounded temporarylockout; no permanentlockout. State is singleprocess and resets onrestart; multiworker/distributed deployment needs coordinated state. Capacity exhaustion can temporarily deny newlegitimate keys and must be evaluated in security/load tests.

## Preservation and resume

ProductionAPI/UI, F4pointer, F3model/artifacts, publicDB, sourceparent and frozenmidterm deliverables were unchanged. No Docker/API/browser was started, no user processes were stopped. DBnotready/resourceblocked means `scripts.check_m2` was NOTRUN this turn; prior142tests/27browser assertions remain F4evidence only.

Run from projectroot with a freshoutput name:

```powershell
.venv/Scripts/python.exe -m scripts.prepare_f5 --output output/final/f5/NEW-ATTEMPT.json
```

Exit0 means preparation/resourcesready, exit2 means blockedresources. It never launchesDB/API/load. When ready, implement and validate isolatedHTTP/SQL runner and cleanup; snapshot F4source before changing API so its old acceptance remains historically auditable. Do not edit the old receipt to match changed source. Add SQLquerycounts/EXPLAIN and labbrowser LCP/CLS/interaction traces, then performance-based changes only if measurements justify them. TBT is not INP and labdata is not fieldp75. Finish limiterHTTPintegration, fullgates and runtimepreservation before acceptingF5. F6operations/F7academicfinalization remain later stages.
