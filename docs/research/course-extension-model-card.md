# Course extension: Apriori, clustering and uncertainty

Implemented and locally verified on 15 October 2026. Accepted run: `course-20261015-b`.

This extension adds the medium/high-priority course topics requested after the lecture audit: deeper EDA, error/ablation analysis, paired uncertainty, association-rule recommendation and catalog clustering. It uses the existing frozen M1 sample. It does not complete the expanded-data F2/F3 stage, M5/M6, or alter the midterm submission.

## Data and evaluation contract

- Historical Steam positive-review baskets, not purchase histories or a complete record of player activity. The sample has 20,000 users and 37,391 cleaned positive pairs. Missing interactions are not observed negative preferences.
- Reuse the accepted M4 catalogs, user-disjoint splits, nested 1/3/5 support, fixed queries and full candidates, separately for seeds 42/43/44. Existing M4 and semantic models/predictions are unchanged. Only Apriori is newly fitted; clustering is a separate metadata exploration task.
- Train user/item counts per seed are 14,000/2,235/26,174 pairs; 14,000/2,212/26,158; and 14,000/2,250/25,946. Catalog changes between seeds are inherited, not mixed within a comparison.
- Hyperparameters use validation only. Every seed selection is saved before new development-test scoring starts. The test has already been explored historically; this is development evaluation, not a new untouched final test or evidence about real-world inactive users.
- Zero known history uses a tested Popular fallback. Short-observed support5 is structurally unavailable; no zero-quality score is invented. Onboarding utility is not measured.

## Apriori and association recommendation

`ml/course_models.py` implements level-wise Apriori join/prune up to itemset size 3. Vertical transaction-ID sets accelerate counting; this is not claimed as ECLAT or FP-Growth. Each train user contributes a unique positive-game basket; empty baskets remain in the support denominator.

Predeclared grid: minimum counts 5/10/20, minimum confidence 0.1/0.3/0.5, strict lift > 1. Maximum candidates per level 200,000 and maximum rules 50,000; exceeding a budget raises an error rather than silently truncating. Mine once at minimum count 5 and filter exact counts for the higher thresholds. Rules have one consequent and at most two antecedents.

For a rule A -> B:

```text
support    = n(A union B) / n(train users)
confidence = n(A union B) / n(A)
lift       = confidence / support(B)
weight     = confidence * log2(lift)
```

Select by mean common-validation NDCG@10 across support1/3/5; ties retain the first configured grid entry. For each eligible game, take the maximum weight among rules whose antecedents are contained in the supplied support. Rank rule-supported games first; fill remaining positions by train popularity using negative utility `-1/(1+popularity)`. With no applicable rule or no known support, return the original Popular ranking. Exclude support/hidden games and break ties by the common catalog order.

Confidence is an empirical conditional frequency within the train review baskets. Neither confidence nor the combined ranking utility is a calibrated probability that the current user will like a game. Online explanations return the actual antecedent IDs, counts, support, confidence, lift and weight; the UI names the selected games that triggered the rule.

| Seed | Min count | Min confidence | Selected rules | Applicable-rule profiles at support1 / 3 / 5 |
|---|---:|---:|---:|---|
| 42 | 5 | 0.3 | 113 | 1.63% / 17.07% / 29.27% |
| 43 | 5 | 0.1 | 496 | 52.46% / 87.70% / 98.36% |
| 44 | 5 | 0.5 | 21 | 0.78% / 3.12% / 4.69% |

Coverage varies substantially across splits and selected thresholds. Because the recommender includes Popular backfill, its quality must be interpreted alongside rule applicability; similar aggregate quality alone does not establish a large contribution from mined rules.

At common support5, mean development-test NDCG@10 is **0.153811 for association + Popular backfill**, versus **0.155481 for Popular**, **0.147046 for fixed hybrid**, and **0.140432 for BPR**. No overall improvement over Popular or statistical significance is claimed. Full values and sample standard deviations are in the [measured report](../../experiments/course/course-20261015-b/report.md).

## Catalog clustering

K-means uses existing train-catalog L2-normalized TF-IDF tags/genres. It uses the Euclidean within-cluster SSE objective, Lloyd iterations, `n_init=10` and the current context seed. Try k=4/8/12; select maximum sampled Euclidean silhouette on up to 1,000 train-catalog items, tie smaller k. No query labels or recommendation metrics choose k. Empty feature rows would be excluded and counted; there are none in these runs.

All seeds select k=12, the largest value in the tested grid. Silhouette is approximately **0.0485/0.0500/0.0497**. This indicates substantial overlap; k=12 is only the best of this grid, not a demonstrated global optimum. Save centers, every assignment, weighted centroid features and nearest representatives. SSE and silhouette diagnostics are both available.

Initialization stability is measured by adjusted Rand index against independent seeds **101 and 102**, separate from primary seeds 42/43/44. Observed ARI ranges from about **0.574 to 0.682**. This assesses initialization sensitivity on the fixed feature space, not stability on independent datasets.

Clusters support an interactive research catalog explorer. They do not change recommendation candidates, rankings or the default model. No real-world user segmentation or ranking improvement is attributed to them.

Revision `a` is retained. Revision `b` corrects the stability-seed design: the initial 43/44 alternates overlapped two primary seeds. All ranking grids, data, cases and candidates stayed unchanged; all aggregate ranking metrics are exactly identical between revisions. No test-driven ranking retuning occurred.

## Deeper EDA, error analysis and ablations

- Train history/popularity count, mean, sample SD, quartiles, median, IQR, P90/P95/P99 and descriptive IQR outlier flags. No users/items are removed because of these flags; rare tastes are not called noise.
- Train matrix sparsity, metadata missingness, feature dimensions, top tags, zero-positive users, cohort retention, popularity Gini, top-decile interaction share and a Lorenz plot. Seed42 sparsity is 99.916%; the top 10% of train games account for about 75.7% of train pairs.
- Query-popularity error buckets use thresholds computed from train popularity: tail <= train median, head >= train P90 after tail, and middle otherwise. Report macro recall over the targets in each bucket and the number of users with such targets; empty groups are null.
- Deterministic low/median/high outcome examples include real support, query and ranking game titles in offline evidence. They are post-evaluation analysis and never fed back into tuning. The web summary excludes user IDs and these individual queries.
- Ablation/comparison rows reuse saved Content/BPR/fixed/adaptive/MMR/semantic outcomes. MMR is compared with its selected base, rather than blindly with fixed hybrid; lambda=1 produces zero reranking effect. Association is compared with Popular. Semantic-hybrid versus fixed hybrid is a configuration comparison, not a claim that only representation changed while all weights stayed fixed.

## Paired uncertainty

Compute 2,000 paired-user percentile bootstrap resamples and 95% intervals for mean Recall@10/NDCG@10 differences, separately for each fixed seed/common/support cohort. Both models use identical users, support and query. Seven predeclared comparisons x three supports x two metrics x three seeds produce **126 intervals**.

The sampling unit is the user within a fixed seed/support cohort. Models are not retrained during resampling. These are exploratory conditional intervals, not estimates of training variability, causal effects, independent cross-seed uncertainty or population utility. There is no multiple-comparison adjustment, p-value or significance claim. Existing mean/sample-SD summaries remain explicitly distinct from these intervals.

## Implementation, serving and verification

- Offline: `ml/course_models.py`, `ml/course_analysis.py`, `ml/run_course.py`, `configs/course-study.json`.
- Audit/activation: `scripts/verify_course.py`, `scripts/enable_course.py`. Verification is read-only by default; `--record` creates canonical acceptance once and refuses overwrite. `--output` writes fresh evidence elsewhere.
- API: `backend/app/course_service.py`; optional `association` in `/api/me/recommendations`; admin-only `/api/admin/course-study`, with `Cache-Control: no-store`.
- Serving is opt-in through `configs/course-serving.json`, pinned to the accepted manifest and verification hash, demo seed42 and the live M1 catalog. Startup rejects changed/unaudited/incompatible files. No SQL registry rows, accounts or preferences are changed by activation; this extension has its own audited file registry. The default method remains unchanged.
- UI: `frontend/src/CourseLab.tsx`, `course-lab.css`, English translations and association explanations. Admin lab reads real saved metrics; regular users can try the association method from the existing comparison selector.

Independent audit verified **9,490 new predictions**, **126 intervals**, **6,697 cluster assignments** and preservation of **580 prior files**. It independently recounted itemsets/rules, checked validation selection/lock timing, replayed rankings, recomputed metrics/intervals and checked nearest centroids/SSE/silhouette. Local regression, browser and public-DB preservation evidence are indexed in [the implementation QA report](../testing/course-extension-20261015.md).

## Reproduction

Run from the final-term project root with the existing locked environments and accepted M1/M4/semantic parents. On another machine, first recreate/audit those parents and update their IDs/hashes in a new study config. Never overwrite the accepted `a`/`b` runs.

```powershell
$courseRunId = 'course-' + (Get-Date).ToUniversalTime().ToString('yyyyMMddTHHmmssfffZ')
.venv/Scripts/python.exe -m pytest tests/test_course.py -q
.venv/Scripts/python.exe -m ml.run_course --run-id $courseRunId
.venv/Scripts/python.exe -m scripts.verify_course --run-id $courseRunId --record
.venv/Scripts/python.exe -m scripts.enable_course --run-id $courseRunId
```

Restart the API after activation. To inspect the accepted run without changing it:

```powershell
.venv/Scripts/python.exe -m scripts.verify_course --run-id course-20261015-b
node scripts/check_i18n.cjs
```

No new package installation or Spark launch is required. The course CPU study has its own bounded workload gate; it does not lower or satisfy the separate F2/Spark gates.

References: user lectures on Apriori (Lec7-8 pp11-19), association measures (pp54-64), K-means (Lec13-14 pp13-18), silhouette (p67); [scikit-learn KMeans](https://scikit-learn.org/1.6/modules/generated/sklearn.cluster.KMeans.html), [silhouette](https://scikit-learn.org/1.6/modules/generated/sklearn.metrics.silhouette_score.html), [paired bootstrap reference](https://docs.scipy.org/doc/scipy-1.15.3/reference/generated/scipy.stats.bootstrap.html). The bootstrap implementation uses bounded NumPy percentile resampling, not SciPy's default BCa method.
