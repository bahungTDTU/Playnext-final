# Library controls and research comparisons — 21 October 2026

Extends `../MASTER.md`; keeps the existing charcoal/mint tokens, system fonts, SVG icon family and full Steam capsules. The master file and accepted October 12 UI evidence remain unchanged.

## Verified skill guidance

- `ux / filter clear results`: Web Search / No Results is a relevant match. Empty filtered collections must offer a clear-search action and useful next step. An initial gaming-specific search had no match and was retried once. Autocomplete was also returned, but is deferred: this revision preserves explicit form submission and avoids unnecessary API requests.
- `react / effect cleanup race`: Effects / Clean up effects and dependency guidance match async component loading. Apply ordinary effect cleanup and stale-response guards, compatible with the project's React19.1. Do not adopt 19.2-specific recommendations from the search dataset.
- `chart / model ranking comparison`: Compare Categories / Bar Chart matches ten or fewer recommendation models. Use sorted horizontal bars, direct model/value labels and an adjacent data table; no hover-only information or color-only meaning. Do not add a chart library for these simple comparisons.

## Product behavior

- Hidden games belong under Your taste, after the active preference selection. Restore means eligibility only, without inventing a like or modifying wishlist/history. Preserve unsaved game/tag drafts while managing hidden items. Pagination uses six compact rows; restore keeps useful keyboard focus.
- Hide feedback offers persistent Undo hide until dismissed or navigation. Other transient notices may time out; the undo control must remain available while someone decides or focuses it. The hidden library is the durable recovery path.
- Saved games have server-side title search and sort by recent/title/train-popularity. A search result count is separate from the entire saved-library count. Reset search does not remove saved games. Search/sort state is cleared at logout.
- Research controls choose a recorded run, cohort, support and metric. Never compare rows across mismatched contexts by implicitly joining them. Course-lab comparison uses its existing fixed context/seed controls. Empty cohorts show unmeasured values, not fabricated zeros.
- Chart lengths are relative within the current comparison and are not probabilities. Keep exact four-decimal values and the accessible table. No model scores or accepted reports are regenerated.

## Layout and interaction

Surfaces use existing 12–16px radii, 16–24px padding, visible native controls and 44px action height. Compact artwork rows do not crop the capsule. At narrow widths controls wrap vertically and tables scroll within a named region; the page itself must not overflow. Keep bottom navigation/save bars clear of focused controls. Only bar-width transitions are added, under `prefers-reduced-motion:no-preference`.

Verification: VI/EN/reload/drafts, 320/375/768/1440px and landscape; keyboard restore/undo and empty/error/retry; delayed responses across filter changes/logout; real API/private-schema checks and screenshot inspection. Native assistive-technology/user-study acceptance must be reported separately.
