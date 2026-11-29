# Product features and UI/UX — 21 October 2026

Scope: an independently requested product/UX slice in `cuoi-ki`, based on the existing accepted models and UI. This does not launch F2, retrain or retune models, change candidates/protocols, or accept all of F4/F5/M5/M6. Parent sources, midterm snapshots and submitted report packages are preserved.

## Delivered behavior

1. **Hidden-game management:** Your taste now has a compact, paginated hidden library. Restore makes a game eligible again without adding a favorite, changing wishlist or rewriting old feedback events. Authenticated restore requires CSRF, locks the current user, and increments profile version only on an actual removal. Repeated restore is idempotent and cannot affect another account.
2. **Undo hide:** recommendations offer a persistent undo action. It remains available beyond the previous six-second notice timeout; closing it or navigating clears it. The hidden library remains the durable recovery path. Restoring while editing preferences preserves the unsaved draft and avoids refetching the main catalog.
3. **Saved-library search/sort:** server-side case-insensitive literal title search, escaped SQL wildcards, filtered totals and pagination; sort by recently saved, title or train popularity. Search is submitted deliberately. Clear search restores input focus, empty search results have a recovery action, loading does not announce a stale result count, and local search/sort state is cleared on logout.
4. **Measured research comparisons:** the admin course lab has sorted horizontal NDCG bars with direct values and the existing numeric table. The registry view now selects one run/cohort/support/metric instead of rendering every run's full table. Null or ineligible cohorts remain unmeasured rather than becoming zero bars. Run IDs, seed/protocol and the development-test limitation stay explicit.

No new runtime/UI dependency or database migration was needed. Vite received a targeted patch as described below; React, the Python stack, model code and serving pointers remain unchanged.

## Design skill applied

Read the user-requested `ui-ux-pro-max/SKILL.md` and existing `design-system/playnext/MASTER.md`. Preserve the master and add [page guidance](../../design-system/playnext/pages/product-ux.md).

- UX query `gaming library saved filters` returned no match; one retry `filter clear results` returned Web/Search/No Results, which matches empty filtered libraries. Autocomplete was returned too, but was not added because explicit submission fits the current request/architecture.
- React query was narrowed to `effect cleanup race`; Effects cleanup/dependency guidance matches loading and stale-response protection. Dataset recommendations marked React19.2 are not treated as permission to introduce APIs unavailable in React19.1.
- Chart query `model ranking comparison` returned Compare Categories/Bar Chart. Apply sorted bars, text values and a visible table; no chart library or hover-only information.

The existing charcoal/mint palette, system fonts, SVG icons and full Steam capsules continue throughout. New surfaces use existing tokens and responsive rows/forms. Reduced motion disables decorative animation; the added bar transition only runs when motion is allowed. The light toast uses inherited dark text for undo, with measured contrast above 4.5:1. This is not a claim of complete WCAG certification.

## Files and API

| File | Change |
|---|---|
| `backend/app/main.py` | `GET /api/me/hidden`, `DELETE /api/me/hidden/{game_id}`, wishlist `q`/`sort` and filtered pagination |
| `backend/tests/test_api.py` | Four integration tests for auth/isolation/CSRF/idempotency/profile semantics and search/sort/input bounds |
| `frontend/src/LibraryTools.tsx` | Hidden library, restore/retry/focus and saved-library controls |
| `frontend/src/ResearchExplorer.tsx` | Run/cohort/support/metric selection and reusable directly labelled bar comparison |
| `frontend/src/types.ts` | Shared game/page/run/metric types |
| `frontend/src/App.tsx`, `CourseLab.tsx` | Integrated controls/undo, session clearing and real metric charts |
| `frontend/src/product-ux.css`, `en.json` | Responsive tokens/layout and English strings |
| `scripts/check_i18n.cjs` | Check every TSX file rather than only three hardcoded component names |
| `frontend/package.json`, `package-lock.json` | Exact Vite6.4.5 patch; retain source-map-js1.2.2 override |

See the updated [API contract](../architecture/api-contract.md). Search and restore do not create new recommendation scores or experimental results.

## Verification

Fresh evidence is under `output/product-ux/20261021/`; browser screenshots and receipts are under `output/playwright/product-ux-20261021/`.

| Check | Result and scope |
|---|---|
| Final full gate | **98 tests PASS**, one existing Starlette/AnyIO deprecation warning; pip check, Alembic drift, frontend build and M1 audit all exit0. `runtime-vite645.json` |
| M1 audit | **PASS**, 3,138 cases, 9,414 prediction metrics, 36 summary rows. No new quality experiment or retuning |
| Main Chrome suite | **104 PASS / 0 FAIL**, real catalog/auth/preferences/wishlist, all eight methods at 0/1/3/5, feedback/exclusions, admin access, real dashboard values and new UX checks |
| Hidden pagination | **7 PASS / 0 FAIL**, separate `pagination.json`; includes six rows/page, automatic page retreat after removing the last row, full restore, empty state and keyboard focus. Main+pagination totals **111 checks** |
| Translation checks | **325 static translation calls PASS** across every TSX component; VI/EN, locale reload and draft preservation |
| Online npm audit | **PASS: zero known vulnerabilities at check time**, installed Vite6.4.5/source-map-js1.2.2 confirmed in `frontend-checks-final.json` |
| Preservation/cleanup | Final `verification.json`, scoped baseline `before.json` and `database-preservation.json`; accepted artifacts/model/configuration and public rows compared independently |

Commands executed from project root (final recorded variants):

```powershell
.venv/Scripts/python.exe -m scripts.check_m2 --output output/product-ux/20261021/runtime-vite645.json
node scripts/check_i18n.cjs
node output/product-ux/20261021/browser.cjs
node output/product-ux/20261021/pagination.cjs
```

Browser scripts use the preinstalled bundled Playwright library and installed Chrome, with a private QA schema/API8002. They are audit harnesses, not scripts to run against public production accounts. Normal rechecks should use a new output namespace; do not overwrite the saved evidence above.

New browser checks cover filtered/empty/recovered wishlist, alphabetical sorting, VI/EN drafts, an obsolete delayed response arriving after a newer query, persistent undo, numeric undo contrast, initial hidden-list503/retry, restore preserving an unsaved draft, focus clear of mobile fixed bars, zero catalog refetch on restore, real registry/chart values, null cohorts, 320/375/768/1440px, 812×375 landscape and reduced-motion emulation. Screenshots were inspected at legible sizes. User titles/tags remain source values; unavailable remote artwork uses the existing fallback.

## Failures found and resolved

- The first Chrome run could not locate select controls by a concise exact accessible name. Explicit translated aria labels were added to sort/run/cohort/support/metric selects.
- A draft assertion initially inspected a removable selection chip while catalog loading had temporarily removed the game card. The screenshot showed the four-game draft was preserved. The harness now scopes the actual card's selected state and waits for data.
- After avoiding unnecessary catalog reload, an older focus assertion ran during the hidden-list loading state, before the restored list/focus had settled. It now waits for the loaded list and the intended focus condition. No broad artificial delays were added; the only timed wait deliberately checks undo availability beyond six seconds.
- Online npm audit found a newly updated Vite/launch-editor advisory set after the earlier audit. Pin Vite6.4.3→6.4.5, verify Node22.14.0 compatibility, clean install from the lockfile and rerun the full gate/browser checks. Lock differences are the root devDependency pin and Vite entry only; source-map-js1.2.2 remains pinned. References: [Windows launch-editor advisory](https://github.com/advisories/GHSA-587h-7wmj-h5pm), [Vite6.4.5 release](https://github.com/vitejs/vite/releases/tag/v6.4.5). `frontend-checks.json` preserves the pre-patch finding; final result is in `frontend-checks-final.json`.

Intermediate browser attempts and the earlier successful100-check run are retained separately; only the final receipt is used for current acceptance. Historical accepted audit/UI/report files are not rewritten to erase a failed diagnostic or update old security claims.

## Performance and limits

Restore on Your taste no longer requests/replaces the main catalog. Search/sort/pagination stay on the server, stale responses are ignored, and the registry renders one selected result slice. These are observed request/rendering changes, not measurements of FPS, API-load capacity, field Web Vitals or general speedup. The production bundle is approximately272KB JavaScript/84KB gzip after the features, with no added UI/chart library; exact build output is in the final gate.

Full screen-reader/usability studies, native browser200% zoom, another browser/device, load testing, CI E2E on an independent machine and broad security certification are **NOT RUN**. Python dependency compatibility is not a vulnerability audit. F2 expanded context, F3 reruns and overall M5/M6/F7 acceptance remain separate, with the recorded authorization/resource gates. No frozen model, quality metric, formal report or submission package is modified by this product slice.
