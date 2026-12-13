# References
!references
# Appendix A. Reproducing the study
## A.1 Evidence map
The paths below are relative to the final-term project directory. They distinguish the files defining a method from the artifacts showing what a particular run produced. Each numbered project reference in the text points to one of these evidence groups.
!table Project sources cited throughout the report
|ID|Source and contents|
|P1|docs/research/data-card-final.md and docs/testing/f1-scale-report.md. Input digests, label rules, eight parity groups, full-source cleaning counts and Parquet readback.|
|P2|output/final/f2/20261021-context/verification.json and retention.json in that directory. Dataset identity, split reproduction and admission by cohort.|
|P3|output/final/f3/f3-20261023-b/. The report/summary.json stores aggregate scores. Each seed’s train/ and evaluation/ contain trials, settings, rules, rankings, error buckets and intervals. Core implementation is in ml/models.py, ml/advanced.py, ml/semantic.py and ml/course_models.py.|
|P4|experiments/course/course-20261015-b/ and docs/research/course-extension-model-card.md. K-means trials, item assignments, cluster summaries and stability on the Course sample.|
|P5|docs/operations/f4-serving.md, backend/app/models.py and backend/app/main.py. Activation, model version and request schema. output/final/f4/20261024/parity.json contains adapter replay evidence.|
|P6|output/final-audit/20261128-01/rescore.json and course.json. Independent rescoring of stored lists, checks of algorithm output and the Course run.|
|P7|tmp/playnext_steam_mini_lab.py and the group’s Steam mini worked guide. Constructed histories and checkable baseline outputs. Actual full-size game vectors reside in the F3 seed42/train/embeddings.npy artifact.|
|P8|docs/testing/final-remediation-20261109.md, docs/operations/final-verification.md and output/final/f6/20261110-01/hosted-ci/latest-runs.json. Local serving, browser, restore and commit-specific hosted CI evidence.|
~ A.2 From a source snapshot to a locked result
Start from the final-term project root with the locked Python environments, accepted local model files and the two source snapshots identified in Section 2.1. Compare their byte counts and digests with [P1]. Select the full-source F1 plan, convert input records with their original positions, then run the local Spark cleaning and verify the Parquet readback with the independent cleaner. Retain the clean user inventory, catalog and interactions. The full cleaning comparison is available even when a fresh Spark run is impractical.
Use the F2 full-source plan to construct one context per split. Check that a user appears in only one partition, every case has an allowed support and the saved query is nonempty whenever a ranking score is defined. The F3 runner takes its inputs from the accepted context identified by the plan. It fits train-only components, scores validation candidates, locks all selections and finally writes development-test predictions, metric tables and audit receipts. A separate run ID preserves prior experiments.
!table Research entry points from the project root
|Purpose|Invocation or artifact|
|Verify accepted F2 context|python -m scripts.verify_f2 --run-dir output/final/f2/20261021-context|
|Fit the accepted F3 design into a new run directory|python -m scripts.run_f3 --run-id f3-study-replica --config configs/final/f3-r2.json|
|Verify saved F3 output|python -m scripts.verify_f3 --run output/final/f3/f3-20261023-b|
|Trace a single-user retrieval score|Open a seed’s evaluation/predictions.jsonl locally and recompute hits, DCG and ideal DCG as in Chapter 3.|
The fit command assumes the project’s locked ML and semantic environments and a previously unused run ID. The commands above document different operations. A successful verifier checks existing evidence. A new training run creates a new measured result. Retain the configuration, train catalog and seed alongside any new score.
~ A.3 Selected configurations by seed
!data configs
The selection criterion averages common-validation NDCG@10 over one, three and five supported games. Each split records 38 trials, totaling 114. The first configured entry breaks a tie. The three selections are locked together before development-test scoring. Rule enumeration at lower support needs a larger search budget: the recorded revision increased the train-only candidate cap from 200,000 to 300,000. This change accommodated the training workload while preserving the threshold grid and earlier failed attempt. [P3]
Seed 43 is a particularly clear example of how to read a selection table. Its fixed content weight and semantic fusion weight both equal zero. Any comparison with another seed must account for a different fitted BPR, catalog and set of evaluated users, as well as these weights. The values are observations from one prespecified selection process.
## A.4 Group presentation responsibilities
!table Planned presentation allocation, 15 minutes total
|Presenter|Allocation|Material|
|Nguyễn Bá Hùng · 523K0006|7 min 30 s · 50%|Research question, source and transformation, experimental design and model comparison. Slides 1–6.|
|Nguyễn Bảo Long · 523K0014|7 min 30 s · 50%|Interpret rules, clusters and exposure, deliver the 90-second app example, and present conclusions. Slides 7–12.|
# Appendix B. Terminology and defense answers
!table Terms used in the experiment
|Term|Meaning in Playnext|
|Implicit-feedback ranking|Learning how to order games from partial observations. Here the retained event is an explicit positive review, while missing pairs have unknown relevance.|
|Support / query|Games supplied to form a profile / hidden positives reserved for evaluation. In association mining, support instead means the fraction of baskets containing an itemset.|
|Candidate catalog|Training games eligible for ranking after removing supplied games and, in the application, hidden games.|
|Factor / embedding|A coordinate vector. BPR factors are learned from interaction triples. Semantic embeddings encode game metadata with a pretrained model.|
|Hyperparameter / seed|A setting chosen outside the fitted weights, such as neighbor count / a number controlling reproducible randomized operations.|
|Backfill / cold start|Filling leftover ranks from a baseline / producing a list when a user has little or no usable history.|
|Cohort / leakage|A group selected by a declared rule / information that reaches fitting, tuning or profiling from data reserved for scoring.|
|Train/test user vs. app account|A pseudonymous row in the historical study versus an account whose current preferences drive the live demo.|
## B.1 Selected oral-defense questions
Why does Popular change with support if its counts are fixed? Supplying more games removes more items from the eligible catalog. The next high-count game can enter the top ten. The query in the common cohort stays the same.
Why can a rule with lift above three change so few scores? Lift measures how strongly its consequent is enriched once the antecedent occurs. Its antecedent can be rare, or the recommended game can miss the hidden query. Coverage of users and a paired score comparison answer those separate questions.
Why use silhouette for K-means and NDCG for ranking? Clustering assigns catalog vectors to unlabeled groups, so silhouette compares distances. Retrieval supplies ordered lists and known hidden positives, so NDCG discounts relevant results by rank.
