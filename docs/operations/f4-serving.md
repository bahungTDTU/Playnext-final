# F4 local serving / activation

Run commands from `cuoi-ki/` with the locked backend `.venv`. PostgreSQL must be ready. Stop the API before pointer switches; each API process loads its context at startup. The CLI uses the default `configs/f4-serving.json`; do not override `F4_SERVING_POINTER` when validating that pointer.

## Accepted context

- Source: `output/final/f3/f3-20261023-b`, fixed demonstration seed42.
- Stage: `output/final/f4/f4-20261024-a`; bundle manifest SHA256 `ca5beeedee3638a8fe35ba336615dc5b3877a86092fb8d84e75f64c0b3aec973`.
- Parity: `output/final/f4/20261024/parity.json`,41020predictions across10models; not API latency.
- Final registry: `f3-20261023-b-seed42`. Product default stays legacy; choose Expanded explicitly.
- No migration/reset. Add missing games/tags only, preserve IDs and all existing metadata. Incompatible old preferences remain stored and are counted in the response/UI.

## Activation and rollback

Replace `NEW-RECEIPT` with a new directory name each time. Evidence directories and accepted stages must never be overwritten.

```powershell
# Import missing catalog rows, verify source integrity and parity anchor,
# verify registry/catalog and all model smoke tests, then atomically switch pointer.
.venv/Scripts/python.exe -m scripts.activate_f4 --stage output/final/f4/f4-20261024-a --parity output/final/f4/20261024/parity.json --output output/final/f4/NEW-RECEIPT
# Restart API after success.
.venv/Scripts/python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```

To roll back, stop the API, disable the expanded context and restart. This retains all imported catalog rows and account data; it does not rewind user actions. Legacy pointers remain unchanged.

```powershell
.venv/Scripts/python.exe -m scripts.activate_f4 --disable --output output/final/f4/NEW-ROLLBACK-RECEIPT
```

Reactivation uses the first command with another fresh receipt directory. The successful local drill is `activation-01` → `rollback-01` → `reactivation-01`; reactivation inserted0games. The previous pointer is saved with each receipt. Failed preflight/model health prevents pointer replacement; an already committed additive import may remain safely present. A leftover `.json.next` from an interrupted process must be inspected, never blindly overwritten. This tool targets the accepted current F3 stage; it is not a general multi-version deployment orchestrator.

## Read-only checks / gates

```powershell
.venv/Scripts/python.exe -m scripts.verify_f3 --run output/final/f3/f3-20261023-b
# Fresh receipt path, does not mutate accepted stage:
.venv/Scripts/python.exe -m scripts.verify_f4_stage --stage output/final/f4/f4-20261024-a --output output/final/f4/NEW-PARITY.json
$env:PYTEST_ADDOPTS='--basetemp=output/final/f4/NEW-TEST-TEMP'
.venv/Scripts/python.exe -m scripts.check_m2 --output output/final/f4/NEW-GATE.json
node scripts/check_i18n.cjs
```

The CLI checks the full source F3 acceptance before activation. Startup checks the trusted manifest/payload/code hashes, registry readiness/hash and complete source_id mapping. A missing/mismatched bundle disables only the expanded context. HTTP401 remains required for personalized endpoints. `/api/health` currently reports baseline readiness; expanded readiness is checked explicitly by the activation CLI and contract tests.

## Packaging / limits

`package_project.selected_files` excludes `configs/f4-serving.json` and the entire `output/final` tree. Do not ZIP the workspace or ship raw cases, historical identities, sessions, DB volumes or `.env`. The serving bundle has no training CSR, raw historical user IDs, support/query cases, predictions or encoder runtime. No fresh-machine package or external deployment was tested. Full backup/restore and operational CI belong to F6.
