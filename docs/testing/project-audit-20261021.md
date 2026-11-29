# Project and algorithm audit — 21 October 2026

Scope: `cuoi-ki` only. Review, reproducibility checks, fixes and local integration validation. No F2 context build, protocol change, retuning, model promotion, deployment, push or midterm-file update. Read the [theory audit](../research/theory-algorithm-audit-20261021.md) for formulas, implementation mappings and research limitations.

## Findings and fixes

| Finding | Reproduction/effect | Fix and validation |
|---|---|---|
| Tag onboarding crashes when every catalog game is hidden | Empty NumPy candidate array defaults to floating dtype; indexing raises `IndexError` | Explicit integer dtype in `backend/app/recommender.py`. Red unit reproduction, fixed unit test and real API test returning 200 with an empty list |
| M1/M4/semantic audit CLIs overwrite canonical acceptance | Original verifiers write `verification.json` on every replay, which can invalidate the serving pointer's pinned verification hash | Shared exclusive output helper; default no file write; opt-in `--record` creates acceptance once; external output refuses overwrites. Existing acceptance files preserved |
| Regression wrappers can overwrite accepted summaries or collide on child audit output | Legacy M1/M3 wrappers wrote historical summary paths; M2 reused `m1-audit.json` for every report in a directory | M1/M3 read-only output defaults with explicit record/output modes; M2 rejects existing report paths and gives its M1 child a report-specific filename. Focused safety tests fail before launching work when acceptance exists |
| Vulnerable frontend build dependency | Online npm audit identified one high-severity advisory in transitive `source-map-js` 1.2.1 | Exact override/lock to 1.2.2; npm ci, dependency-tree check, online audit and production build pass. Only this package's lock entry changed |
| Ambiguous or stale theory/status descriptions | BPR penalty scope ambiguous; old M4 no-CI and semantic no-PySpark statements became misleading after October extensions | Clarified per-triple regularization; dated the historical comparison scope and linked conditional course CIs/local F1 evidence. No fitted model or results changed |

The dependency finding is [GHSA-68fv-2mgg-jv7q](https://github.com/advisories/GHSA-68fv-2mgg-jv7q), affecting source-map processing. This is a build/development dependency finding, not evidence of a successful attack on the API. The live audit after the patch reports zero known npm vulnerabilities at the time checked. An offline-cache audit initially reported zero before the online check; that offline result is **not** accepted as a current security result.

## Fresh checks

Evidence root: `output/project-audit/20261021/`. Browser evidence: `output/playwright/project-audit-20261021/`.

| Check | Result | Evidence |
|---|---|---|
| Final dependency compatibility, Alembic drift, pytest, frontend build, M1 audit | **PASS: 94 tests**, one deprecation warning, all five gate commands exit 0 | `regression-closure.json` |
| M1 hashes, user-disjoint splits, train-only catalog, common cases/candidates and independent metrics | **PASS**, 3,138 cases, 9,414 prediction rows, 36 aggregate rows; inference spot checks in M1 verifier | `regression-closure-m1-audit.json` |
| M4 three-seed exact train-factor reconstruction and every saved ranking/aggregate replay | **PASS**, 66,430 predictions, 252 metric rows | `m4/*.json` |
| Semantic three-seed full encoder/ranking replay | **PASS**, 18,980 predictions, 72 metric rows; vectors within 1e-6 tolerance | `semantic/*.json` |
| Independent course audit | **PASS**, 9,490 predictions, 126 paired intervals, 6,697 cluster assignments | `course.json` |
| F1-scale historical acceptance | **PASS read-only** on `output/final/f1-scale/20261004T145500Z`; no fresh Spark execution | `f1-readonly.json` |
| VI/EN static checks | **PASS**, 284 static translation calls | `security-i18n.json` |
| npm online audit / installed dependency tree | **PASS**, zero known vulnerabilities; patched dependency 1.2.2 | `security-i18n.json` |
| Real Chrome integration | **73 PASS / 0 FAIL**, no uncaught page errors | browser `verification.json`, screenshots |
| Immutable artifacts, configs, ML source and submitted-report preservation | **PASS**, 511 protected files, 15 ML source files and 14 configuration/pointer files unchanged | `verification.json`, `before.json` |
| Public database rows, QA cleanup and runtime restoration | Public fingerprints match; disposable schema/API removed; project DB stopped with its volume retained | `database-preservation.json`, final `runtime-cleanup.json`, `verification.json` |

Browser checks cover real UI registration with mismatched/matching password confirmation, three-game onboarding, authenticated session reload, wishlist save/reload/remove, all eight serving choices with 0/1/3/5 support, seen/hidden exclusions, finite scores, zero-history Popular fallback, feedback idempotency, non-admin denial, QA admin research access, nine dashboard seed/support comparisons against real API metrics, all five course tabs, mobile 390px overflow and locale persistence. Desktop viewport is 1440px; screenshots were inspected. Image placeholders for unavailable/lazy external artwork are not treated as recommendation failures.

## Diagnostic failures retained

- Initial sandbox pytest had Windows temporary-file rename permission failures. The baseline outside the sandbox passed 66 offline tests; subsequent full database suites ran outside it. No application check was weakened.
- A CLI `--help` smoke check caught a missing `Path` import during implementation; fixed before the full regression.
- `regression-final.json` records a failed M1 child output collision after overwrite protection was introduced. The wrapper was fixed; successful later runs use unique child paths. The failed report remains available.
- Playwright CLI was absent. No new browser dependency was installed; the existing bundled Playwright library drove installed Chrome. The first sandbox QA server was unreachable from the external Chrome process; it was stopped and replaced by an owned QA server in the same execution context.
- Browser attempt 1 passed 52 checks, then stopped on a wrong harness expectation that repeated feedback returns HTTP 200. The declared existing API returns **201 with the same event ID**. The harness assertion was corrected; no application change was needed. The final 73 checks pass; `attempt-1.json` is retained.
- The first lockfile command resolved the wrong working directory and failed with ENOENT. It made no root lockfile. Running in `frontend/` completed the targeted update and clean install.

## Database and process handling

Live inspection found Docker Desktop already running before this audit, despite the historical 16 October shutdown note. The existing final-term database container was stopped. Only that existing DB/volume was temporarily started for meaningful API tests; the midterm DB was not used. Tests used private schemas. The browser used a separately migrated disposable QA schema with copied catalog/registry only, a temporary account and role promotion restricted to that account.

The owned API on 8002 and all QA user/schema data were removed. Public-table fingerprints match before/after. The final-term DB is stopped again, with no QA8002/DB15432 listener. Docker Desktop remains in its initially running state; no unrelated service or volume was removed. The audit does not leave an API8000 server running.

## Repeat safely

Run from the current project root, with the existing configured DB ready for the full regression. Reuse existing artifacts; do not train or seed merely to verify them. Replace the timestamp output with a fresh namespace each time:

```powershell
$qaRun = Get-Date -Format 'yyyyMMdd-HHmmss-fff'
.venv/Scripts/python.exe -m scripts.check_m2 --output "output/audits/$qaRun/runtime.json"
.venv/Scripts/python.exe -m scripts.verify_m1 --output "output/audits/$qaRun/m1.json"
.venv/Scripts/python.exe -m scripts.verify_m4 --output-dir "output/audits/$qaRun/m4"
.venv-semantic/Scripts/python.exe -m scripts.verify_semantic --output-dir "output/audits/$qaRun/semantic"
.venv/Scripts/python.exe -m scripts.verify_course --run-id course-20261015-b --output "output/audits/$qaRun/course.json"
node scripts/check_i18n.cjs
Push-Location frontend
try { npm.cmd audit; npm.cmd run build } finally { Pop-Location }
```

Bare `verify_m1`, `verify_m4`, `verify_semantic`, `check_m1` and `check_m3` execute their checks without writing an acceptance file. The regression wrappers can still run tests/install dependencies; “read-only” here describes **evidence output**, not every process side effect. Use `--record` only for a new, unaccepted run/summary. Existing acceptance is rejected before work starts. M1/M4/semantic first-time pipelines in README now explicitly record acceptance before serving/seed. Do not regenerate historical reports just to change their printed command examples.

## Limits and next handoff

The accepted configurations and recorded data pass these checks; this is not proof that arbitrary inputs, every environment or every deployment are defect-free. One existing Starlette TestClient/AnyIO alias deprecation warning remains; compatibility checks pass. Python dependencies were checked for compatibility, not audited against a complete vulnerability database. Penetration testing, screen readers, independent hardware/browser installation, API load, real-user usability, isolated per-model peak RAM and untouched final evaluation are **NOT RUN**.

No changed model, hyperparameter or protocol needs a replacement research experiment because none was introduced. Existing scores and negative results stay valid within their stated scope. F2-L context remains **NOT RUN** and needs the prior authorization/resource gates, followed by common-context reruns and later acceptance. Formal Word/IEEE/slide/submission files are unchanged; use the new theory review for current explanations. The hash snapshot is a scoped audit backup, not a complete project or database backup.
