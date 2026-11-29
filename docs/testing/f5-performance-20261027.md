# F5 local performance/security — 27/10/2026

**API workload and implemented security slice PASS; full F5 remains open for the LCP target.** No claim of deployment latency, field INP, complete security audit, F6/F7 or M5/M6 completion. Evidence is retained under `output/final/f5/20261027/`, full run `output/final/f5/f5-tree-20261027-a` and earlier25/10 browser/SQL namespaces.

## Final measured results

| Gate | Result | Evidence |
|---|---|---|
| Frozen HTTP workload |28,160requests,264cells,0failures;11choices×4support×3concurrency×2repeats | run `requests.jsonl`, `report.json` |
| Warm API p95 at10clients | Worst cell247.497ms; all88cells below1000ms | `measurement-audit.json`, `cells.csv` |
| Owned API tree memory | Sampled peak278.059MiB,2processes (Windows launcher + Python); hostmin3.406GiB | run `resources.json` |
| Startup |4.882s launch to baselinehealth; includes process/model startup, not recommendation latency | run report |
| Full local gate |184testsPASS,1Starlette/anyio deprecation warning; pip/Alembic/build/M1auditPASS | `runtime.json` |
| SQL profiling |16requests across6paths;4read-onlyEXPLAIN ANALYZE plans | `../20261025/sql-profile.json` |
| Browser CLS | Mobile~0.216before→~0.044after; desktopafter~0.077 |25/10 vitals result files |
| Browser LCP | Afterfix48–3428ms desktop,40–48ms mobile;1of6samples exceeds2500ms: **FAIL target** | `../20261025/browser-vitals-after-result-02.txt` |
| Interaction | Six visible-tab context changes35.9–55.1ms fromchangeevent to render+2frames; **not INP** | `interactions-result.txt` |
| Preservation | All public hashedrows unchanged;5users/2685games; port8002closed | `preservation.json` |
| Frozen research | F3accepted114files intact; F4parent checked with explicit original-source snapshots | `f3-integrity.json`, preservation |

Independent raw-sample audit regroups every method/support/client/repeat cell, verifies exact20requests/client counts, success/correctness/positiveSQLcounts and recomputes p95 with standard-library inclusive quantiles. Failures/timeouts are retained rather than discarded. `cells.csv` contains per-cellp50/p95/throughput/querycounts; no aggregate hides a slowmodel. Setup/login/two warmups perclient are outside measured samples. Profiles use first5sorted sourceIDs, supports0/1/3/5, no declaredtags/hiddenitems, K10; all account identities are synthetic private-schema accounts.

This is a local one-worker closed-loop HTTP workload with SQL instrumentation overhead. Resource samples cover the owned process tree with all models resident, excluding client/PostgreSQL/Docker memory; not isolatedper-model peaks. RAMgate2GiB, hostfloor1.25GiB, treebudget1GiB and1800swall budget were respected. Models, context, catalog and ranking parameters are unchanged; no API speedup versus an earlier date is claimed.

## Changes and security verification

- `backend/app/main.py` initializes LoginThrottle at lifespanstartup, reserves before DB/passwordlookup, returns generic429 and preserves Retry-After through HTTPexceptionhandler. `frontend/src/en.json` maps the newmessage.
- Caps are5account+peer/10account/30peer attempts per60s, max4096HMAC-keyed buckets. Rejects do not extend expiry; capacityexhaustion failsclosed until expiry. Singleprocess only, reset onrestart; no claim of distributed protection or permanent lockout.
- Three new PostgreSQL tests in `backend/tests/test_f5_security.py` exercise5wrong attempts→429with60s/1sRetry-After→recovery, zeroSQL onblockedlogin, forgedforwardingheader behavior, no-store/noPIIresponse, missing/wrongCSRF, untrustedOrigin/CORS, anonymous/admin denial, logout revocation, expiredsession andSecurecookieconfiguration. Existing isolation/idempotency/profile tests also pass in fullgate.
- Local Uvicorn should run with `--no-proxy-headers`; a real deployment must explicitly define trusted proxies and HTTPS/Securecookies. Accountlimits can cause temporarydenial and memorycapacity limits may affect newlegitimatekeys; these bounded tradeoffs are documented. No external attack/deployment or full pentest was performed.

## SQL findings and decisions

Measured query counts: catalog3, filteredcatalog3, preferences7, wishlist5, recommendations11 for5support, feedback11. Four read-only plan executiontimes on thisfixture: catalog0.535ms, filter1.451ms, preferences0.025ms, wishlist0.052ms. These are EXPLAIN/ASGI measurements, not end-to-endHTTP or scalability results. Queries use existing relationships/keys; no growing N+1 was established in this workload. Therefore no speculative index/cache, extra worker or model pruning was added. Broader multi-tenantgrowth workloads may motivate further changes.

## Browser diagnosis and measured fix

Skills used: Playwright CLI for realChrome; ui-ux-pro-max for layout-shift diagnosis/reservedspace. Six cold-browser-cache discovery navigations (1440/390px,3each) observed LCP/CLS for4seconds. API was warm, external artwork/network uncontrolled. These are labobservations, not fieldp75.

`shift-diagnosis.txt` identified the footer moving out ofview when the compact session-loading placeholder became a fullpage, plus scrollbar-induced horizontalmovement. `App.tsx` now renders public discovery while sessionbootstrap continues; private routes keep their loading/authguard. `product-ux.css` reserves scrollbargutter. Mobile screenshot visually reviewed, no horizontaloverflow in measuredsamples; browserregistration/zero-history, contextswitch, ENreload andlogout functioned.

Beforefix mobileCLS~.21558, desktop.08006–.15042; finalvisible afterfix mobile.04353–.04354, desktop.07723–.07750. Six afterfixLCPsamples included3428ms, so the LCPgate remains open. Do not infer the outlier's precise cause from these observers alone: next capture LCPelement/resource timing and isolate network/artwork/API contribution before optimizing. No LCP speedup is claimed.

An initial afterfix run had no LCP/FCPentries while Chrome was backgrounded; its0LCP is invalid, not a fastload result. Initial interactionmeasurements~2s were background-throttled and rejected for performanceassessment.27/10rerun explicitly brought tabforward and recorded visibility=visible for all six35.9–55.1ms samples. This scripted duration is not INP and includes automation synchronization plus twoframes.

## Retained failures and source history

-24/10baseline stopped after3640requests including148errors when PostgreSQL connection aborted. Rootcause beyond DBdisconnect not established. Cleanup also failed; rawdata/logs retained, summary recovered to `../20261025/prior-run-recovery.json`. Exactorphan schema was removed with publicpreservation check.
-25/10runA blockedresourcegate without startingload. RunB completed28160/0errors with worst10clientp95=248.101ms, but RAMsampled only Windowslauncher(~4MiB); it cannot establish API-RSSbudget. Runner was corrected to enumerate/monitor/stop the owned process tree;27/10fullrerun above supersedes resourceclaims.
-25/10finalgate had181PASS/3errors caused by PostgreSQLAdminShutdown duringsecurityfixture;27/10fullgate184PASS supersedes it. Only literal owned stale schemas were removed.
-Runner now retains report/resources even if DBcleanup fails; a synthetic regression verifies failedcleanup status and unknownpreservation instead of losing the originalerror.
-Original F4source copies: `output/final/f5/20261024/source-before`. `../20261025/final-source-revision.json` pins the four deliberate main/UI/translation/CSS changes, verifies originalsnapshots, and keeps F4receipt immutable. Servingcodepins/ML/bundles remain unchanged. `prepare_f5 --revision` and `run_f5 --revision` make this supersession explicit.

## Cleanup and next step

Both completed fullruns reported owned API/schema cleanup and publicpreservation. BrowserQA schema was removed on27/10; port8002 is closed. Finalruntime receipt records stopping only the developmentDB container, keeping volume and midtermDB. Sourceparent/frozenmidtermreport/ZIPs and realaccountdata are unchanged.

**Next bounded task:** diagnose the LCPoutlier with foreground traces/resource timing and repeat the same labworkload; retain negative results if external/networkvariance prevents the target. Full F5 is not accepted merely because API p95 passes. F6 freshinstall/backuprestore/CI, independentmachine/accessibility/securityreview and F7finaldeliverables remain open. Commands and limits: `docs/operations/f5-local.md`.
