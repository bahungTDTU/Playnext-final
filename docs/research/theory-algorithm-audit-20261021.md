# Theory and algorithm audit — 21 October 2026

Scope: the current **final-term workspace** and its accepted M1/M4/semantic/course runs. This is a correctness and reproducibility audit, not a new quality experiment or acceptance of F2–F7/M5/M6. The midterm snapshots and submitted reports are preserved. Fresh machine-readable results are in `output/project-audit/20261021/`; [application QA](../testing/project-audit-20261021.md) records runtime checks and limitations.

## Outcome and evidence boundaries

No discrepancy requiring a change to the fitted algorithms, frozen data, selection protocol or recorded ranking metrics was found in the declared configurations. The BPR objective below clarifies a previously ambiguous **description** of regularization; implementation and results are unchanged. The website's all-hidden/tag-onboarding crash and unsafe audit output defaults were fixed separately from the ML core.

| Area | Code inspected | Fresh verification | Conclusion |
|---|---|---|---|
| Cleaning, sampling, split/cohorts | `scripts/survey_data.py`, `ml/data.py`, `ml/run.py` | M1 hashes/splits/candidates/9,414 prediction metrics; M4 replay | PASS within the frozen sample; no new raw-data survey |
| Popular, TF-IDF, ItemCF | `ml/models.py`, `ml/evaluation.py`, `ml/metrics.py` | M1 audit plus M4 full ranking replay across three seeds | PASS; weaker results are retained |
| BPR/fold-in/hybrids/MMR | `ml/advanced.py`, `ml/run_m4.py` | 66,430 saved predictions, 252 metric rows; exact train-factor replay; gradient/leakage tests | PASS; no retuning |
| Semantic vectors and fusion | `ml/semantic.py`, encoder and runner scripts | 18,980 predictions, 72 metric rows; full encoder replay with tolerance 1e-6 | PASS; no claim of superior quality |
| Apriori, K-means, EDA and uncertainty | `ml/course_models.py`, `ml/course_analysis.py`, `ml/run_course.py` | 9,490 association predictions, 126 intervals, 6,697 item assignments | PASS on the M1-sized context |
| PySpark F1 | F1 ETL, scale verifier and accepted run | Read-only historical hashes/parity/readback audit | PASS for recorded evidence; Spark execution NOT RUN in this audit |
| Expanded F2 contexts and later research | prepared F2 code/configuration | Fixture tests only in the regression suite | NOT RUN as a dataset/context build; no model comparison on expanded data |

These counts overlap across model families; they must not be added and presented as a number of independent users or experiments. Synthetic fixtures validate mathematics and edge cases; dashboard values come from accepted real-data artifacts.

## 1. Task, representation and preprocessing

The task is **top-K recommendation from sparse positive-review observations**. It is not purchase prediction, rating regression or supervised classification of every user–game pair. A cleaned positive is an explicit boolean `recommend=True` review joined to valid metadata. Unobserved pairs are unknown, not proven dislikes. Training may sample unobserved items as BPR negatives, an approximation with false-negative risk.

The original survey keeps the first valid metadata record for a duplicate ID, merges duplicate user records, deduplicates user–item pairs, removes pairs with conflicting recommendation flags and joins only games with metadata. It does not invent years for incomplete dates. Earliest complete dates are retained for positive duplicates when available; v1 evaluation is randomized rather than temporal. Missing genres/tags produce missing or zero feature vectors; game titles are presentation fields, not TF-IDF inputs.

Users are sampled uniformly from sorted raw user IDs with a fixed seed; all their cleaned joined positives are retained. Zero-positive users are preserved, rather than applying a k-core filter that would remove the sparse population of interest. Pseudonymous hashes are not claimed to provide irreversible anonymization. Hash validation establishes the identity of recorded inputs; this audit did not redownload or resurvey raw files.

## 2. Train/validation/test, support and query

`split_users` shuffles unique users deterministically and allocates 70%/15%/15%. No user appears in two partitions. The train catalog contains only games occurring in train positives. Popularity, vocabulary, IDF, co-occurrence, item factors and association rules are fitted only from the corresponding training context.

For the **common cohort**, a user needs at least six positives before catalog filtering. A deterministic shuffle reserves a five-game support pool; support levels 1, 3 and 5 use nested prefixes of this same pool. The query is the remaining history, intersected with the train catalog, and is identical at all three levels. The unused support-pool games are not silently moved to query for support 1 or 3. Admission requires all five pool games to be known and a nonempty query. This is selective retention; catalog filtering and post-filter cohort counts must be reported.

For **short_observed**, observed history is between `support+1` and five. It is reported separately, with no support-5 cohort because the eligibility interval is empty. This is not proof of low real-world activity: incomplete observation can also create a short history. Common-cohort history truncation is a simulation of restricted input, not direct evidence about inactive players.

Zero-history is a separate cold-start fallback path. Explicit onboarding tags may inform the default website, but are not synthesized from held-out query games for an offline comparison. For all compared models in a seed, candidates are the full common train catalog minus the supplied support. There is no sampled-negative candidate shortcut. Website-hidden items are additionally removed online.

Validation selects the declared hyperparameters; trials and selection are saved before development-test evaluation. The M1 test has already been inspected. Replaying it does not make it an untouched final test. New data/protocols require new parent contexts, common candidates and all comparator runs; old and new dataset results are not directly interchangeable.

## 3. Most Popular

For binary train matrix X, `pop(i)=sum_u X[u,i]`. Games are ordered by descending count with a deterministic catalog-index tie break; supplied support and hidden games are excluded. Popular is a nonpersonalized baseline and a fallback, not a random recommendation. It is also a useful control for popularity bias and a skewed historical sample.

## 4. TF-IDF content recommendation

Each deduplicated tag or genre is an atomic, namespaced token, for example `tags:co-op`; multiword tags are not split into unrelated words. With N train-catalog documents, the fitted vectorizer uses smoothed IDF `idf(t)=log((1+N)/(1+df(t)))+1`, ordinary term frequency and item-wise L2 normalization. Because tokens are deduplicated, each token has document frequency-based weight rather than repeated tag counts.

The user profile is `p=normalize(sum_{j in known_support} x_j)`. Ranking uses `score(i)=x_i · p`, equivalent to cosine for nonzero normalized vectors. Unknown or empty content signals fall back to Popular. Explicit tag onboarding uses the same train-fitted vocabulary/IDF; it does not fit a fresh vectorizer from a request. The all-hidden bug was in the serving adapter's empty candidate array dtype, not this formula.

Explanations list actual positive feature products `x_i[t]*p[t]` and similar support items. A displayed top-four subset is not necessarily the whole score. These are model similarities, not probabilities. See the [scikit-learn TF-IDF API](https://scikit-learn.org/1.6/modules/generated/sklearn.feature_extraction.text.TfidfVectorizer.html).

## 5. Item-based collaborative filtering

For binary item-user columns, cosine is `sim(i,j)=co_count(i,j)/sqrt(pop(i)*pop(j))`. The implementation normalizes item-user rows, multiplies sparse blocks, removes self-similarity, retains positive values and keeps the validation-selected top-N neighbours per source item. Row-wise truncation can make the stored neighbour graph asymmetric even though the underlying full cosine is symmetric.

Candidate utility is the sum of retained neighbour similarities from known support games. It is not a mean-centered Pearson rating predictor or a separately normalized weighted rating average. No nonpositive or zero-signal recommendation is mislabeled as strong collaborative evidence; no known support or no collaborative signal falls back to Popular.

## 6. BPR and new-user fold-in

For sampled train triples (u,i,j), define `z=p_u · (q_i-q_j)` and maximize the implemented sampled objective

`J = sum_(u,i,j) [log sigmoid(z) - (lambda/2)*(||p_u||² + ||q_i||² + ||q_j||²)]`.

The penalty is **inside the per-triple sum**, matching `triplet_gradients`. For `g=sigmoid(-z)`, the ascent gradients are `g*(q_i-q_j)-lambda*p_u`, `g*p_u-lambda*q_i`, and `-g*p_u-lambda*q_j`. Finite-difference tests check all three. Uniform bootstrap samples observed train pairs; negatives are uniform over unobserved catalog items for that train user. Users covering the entire catalog cannot contribute a valid negative triple.

Batch updates use factor snapshots and **sum** repeated-index gradients with `np.add.at`; this is the documented mini-batch variant, not an exact reproduction of sequential SGD from the [original BPR paper](https://arxiv.org/abs/1205.2618). Sampled log-loss history excludes L2 and is not a validation metric.

Train-user vectors are discarded from serving artifacts. A new profile starts with vector zero and performs 40 support-only gradient steps, with 16 negatives per positive per step and mean pair gradient, while item factors remain fixed. Its deterministic seed depends on the run seed and sorted unique known support. Negative sampling excludes only observed support; excluding query would itself leak held-out knowledge. A query item can therefore be sampled as an unobserved negative, a stated implicit-feedback limitation.

The validation grid selects dimension/regularization/epochs. Fold-in constants were fixed in advance and have not received a separate ablation. Passing replay and gradient tests verifies the implemented variant; it does not establish convergence to a global optimum or real-world usefulness.

## 7. Fixed/adaptive hybrid and MMR

Each branch is min-max scaled **over eligible candidates only**: `(s-min)/(max-min)`, with a flat range mapped to zero. No query relevance is used for scaling. Fixed fusion is `alpha*content+(1-alpha)*BPR`; adaptive fusion sets `alpha=a/(a+n_known_unique_support)`. Validation selects the declared grids. Alpha zero/one trials form branch-removal controls and are retained even if they reject a proposed signal.

MMR greedily selects `lambda*base_relevance(i) - (1-lambda)*max_selected cosine(x_i,x_j)` from the base ranking shortlist, normally 50 items (at least requested K). The first selection has zero redundancy penalty; exclusions occur before shortlist construction. Returned scores remain **base relevance**, while the ordering can additionally depend on redundancy. See [Carbonell and Goldstein's MMR paper](https://www.cs.cmu.edu/afs/cs/Web/People/jgc/publication/MMR_DiversityBased_Reranking_SIGIR_1998.pdf).

All accepted seeds selected lambda=1, so the selected reranking has **no diversity penalty**. Aggregate differences from fixed hybrid can come from the chosen adaptive base at seed 43, not an observed benefit from diversification. Smaller-lambda validation trials remain available; no test-driven switch was made.

## 8. Semantic embeddings

The pinned `all-MiniLM-L6-v2` revision encodes sorted, deduplicated lowercase tags and genres. Original metadata had no description fields; no synthetic descriptions, titles or review text are added as model inputs. Masked mean pooling and L2 normalization produce 384-dimensional vectors using local ONNX inference. The [encoder model card](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) describes the pretrained representation; this project does not train a language model.

A profile is the normalized sum of known support vectors. Semantic ranking uses cosine; semantic+BPR uses eligible-candidate min-max fusion and validation-selected alpha. TF-IDF remains the common ILD space so diversity numbers are comparable. The full encoder/ranking replay matches saved vectors within stated tolerance.

Semantic only exceeds TF-IDF's mean NDCG at support 3 in these recorded results; the semantic hybrid does not exceed Popular or fixed TF-IDF hybrid. Pretraining overlap cannot be fully audited, and English tag inputs do not establish multilingual recommendation quality. VI/EN website translation is a separate UI feature.

## 9. Apriori and association recommendation

Train users are positive-game baskets, including empty baskets in denominator N. Apriori generates frequent singleton sets, joins common prefixes, prunes candidates whose subsets are not frequent and counts with vertical transaction-ID intersections. Maximum itemset length is **three**, so this does not enumerate arbitrary-length patterns or implement FP-growth/ECLAT search. Candidate/rule budget violations fail rather than silently truncating learned rules. These are bounded adaptations of [Apriori](https://vldb.org/conf/1994/P487.PDF).

For disjoint antecedent A and singleton consequent b:

- `support(A=>b)=count(A union {b})/N`;
- `confidence=count(A union {b})/count(A)`;
- `lift=confidence/(count({b})/N)`.

Rules require the selected minimum count/confidence and **strict lift > 1**. Common validation NDCG at support 1/3/5 selects the declared threshold grid before test. A matching candidate receives the maximum `confidence*log2(lift)` among applicable support-subset rules. This is not a calibrated probability of a new user's preference. Backfill receives `-1/(1+popularity)`, so rule-supported candidates precede Popular fillers; fallback explanations distinguish them.

Tests recount itemsets and rules by hand, verify strict lift, duplicate/empty baskets, support-only use, budgets, exclusions and backfill. Independent replay recounts every saved rule and reconstructs all rankings. Results belong to **Apriori plus Popular backfill**, not a pure rule-only recommender; applicability/fallback rates must accompany quality claims.

## 10. K-means catalog exploration

K-means minimizes Euclidean SSE `sum_i ||x_i-mu_cluster(i)||²` over nonempty **train-catalog TF-IDF** vectors. Assignment is to the nearest centroid; centroids are arithmetic means. Item L2 normalization does not turn this into spherical K-means because centroids are not renormalized.

The implementation uses Lloyd iterations, ten initializations and k in {4,8,12}. Maximum sampled Euclidean silhouette selects k intrinsically, with a smaller-k tie break; query relevance is not a selection label. For item i, silhouette is `(b(i)-a(i))/max(a(i),b(i))`, comparing within-cluster and closest other-cluster average distances. SSE and sampled silhouette answer different questions; lower SSE alone favors larger k. See [KMeans](https://scikit-learn.org/1.6/modules/generated/sklearn.cluster.KMeans.html) and [silhouette](https://scikit-learn.org/1.6/modules/generated/sklearn.metrics.silhouette_score.html) documentation.

ARI compares partitions across independent initialization seeds 101/102; it is not classification accuracy against ground-truth user groups. Saved k=12 and silhouette around 0.05 indicate overlapping metadata clusters. Top centroid features and nearby games support exploration only: clusters neither filter recommendation candidates nor demonstrate a ranking gain.

## 11. EDA and error analysis

Train-only summaries include quartiles/IQR/percentiles, matrix sparsity `1-nnz/(users*items)`, popularity Gini/Lorenz concentration, missing metadata, feature dimensions and zero-positive users. IQR fences are descriptive flags; rare interests and heavy users are not removed as presumed errors. Correlation or causation is not inferred from popularity concentration.

Tail/middle/head error buckets use train-popularity median/P90 thresholds. Per-bucket recall uses only query targets in that bucket, with users-with-target counts. These counts can differ, so the rows are not interchangeable with overall recall. Low/median/high cases are post-evaluation inspection, never inputs for retuning, onboarding or selection. API research summaries do not expose historical user IDs or full held-out histories.

## 12. Evaluation and uncertainty

For each user, binary `Recall@10=hits/|query|`; `DCG@10=sum_(r=1..10) rel_r/log2(r+1)` and `NDCG@10=DCG/IDCG`, where IDCG has `min(10,|query|)` ideal hits. Macro averaging weights eligible users equally. Empty queries are counted/excluded, not assigned fabricated zero scores. Duplicate rankings fail validation. The [NDCG API reference](https://scikit-learn.org/1.6/modules/generated/sklearn.metrics.ndcg_score.html) explains discounted ranking relevance.

Coverage is the distinct recommended items divided by train-catalog size. ILD averages pairwise `1-cosine` in the same TF-IDF space; users with fewer than two nonempty vectors are excluded from ILD and counted separately. Average recommendation popularity is descriptive, not a fairness, novelty or user-satisfaction guarantee. No single metric establishes success for all users.

Course intervals use 2,000 paired-user bootstrap resamples of per-user metric differences, 95% percentile bounds, separately for each fixed seed/support/common cohort. Left-minus-right direction is explicit. The same user indices are resampled for both models; unpaired sampling would lose the paired comparison. See the [paired bootstrap reference](https://docs.scipy.org/doc/scipy-1.15.3/reference/generated/scipy.stats.bootstrap.html); this project's implementation is local percentile resampling, not SciPy's default BCa.

These intervals are conditional on already fitted models and fixed cases, with no multiple-comparison adjustment or cross-seed pooling. They do not include all training/data uncertainty, prove statistical significance, or establish a causal improvement. Earlier cross-seed **sample SD is not a confidence interval**. The later course extension adds conditional CIs without rewriting the historical M4 results.

## 13. Data engineering, AI and scope of lecture coverage

The current project combines sparse recommendation/optimization (ML), pretrained representation inference (AI) and reproducible local PySpark ETL/Parquet checks (data engineering). Local F1 execution is not evidence of distributed-cluster speedup, millions of users, an expanded-context model comparison or completed M5/M6. F2 fixture tests do not replace the unrun F2 context build and independent replay.

The [15 October lecture alignment](course-alignment-20261015.md) records a pre-extension reading of all seven lecture PDFs. Its original missing-Aprori/clustering conclusions describe the state **before** the subsequent course extension. Current coverage includes KDD, data understanding, preprocessing, pattern mining, descriptive clustering and evaluation. Supervised classification chapters, PCA/discretization, advanced pattern miners and arbitrary cluster methods are **not implemented**; they are not necessary merely to claim coverage of every lecture. A classifier would require a justified label/sampling/evaluation task, rather than treating all unobserved games as dislikes.

This audit reviewed the current mapping, formulas, implementation, tests and accepted outputs. It did **not** perform a second fresh visual scan of all 513 lecture pages or certify a lecturer-specific marking rubric.

## Remaining work

Preserve the accepted negative results and existing protocol. Expanded-data F2/F3 comparisons need the recorded authorization/resource gates and a new common context for every model. Final untouched evaluation, cold-item testing, independent-machine installation, real-user usability, API load/peak-memory measurements, broader security review and final-term acceptance remain separate work. No acceptance percentage or model-quality improvement is inferred from file existence or this audit.
