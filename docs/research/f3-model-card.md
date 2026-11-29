# F3 model card — full-V1 development context, 24 October 2026

Accepted local run: `output/final/f3/f3-20261023-b`. [Verification report](../testing/f3-offline-20261024.md), [measured tables and plots](../../output/final/f3/f3-20261023-b/report/report.md). This is offline research acceptance, not deployment or final untouched-test acceptance.

Ten models: Popular, TF-IDF Content, sparse cosine ItemCF, BPR with support-only fold-in, fixed/adaptive hybrids, MMR, pretrained semantic, semantic+BPR, bounded Apriori+Popular backfill. Same F2 train catalog and support/query/candidate contexts for seeds42/43/44. Historical train-user vectors are discarded; fixed item factors remain immutable during fold-in. Tags/genres only, no review/query/title/description feature; English encoder revision/license/hashes are inherited from the frozen semantic config.

Validation selects38trials per seed, with global lock for all seeds before development-test scoring. Model grids unchanged; a documented train-only capacity revision raises Apriori candidate enumeration cap200000→300000 because accepted F2 has up to270480pair candidates atmin_count5. Original failedrun and plan preserved. Memory/time caps remain fixed. No test-driven tuning.

## Main finding

Common development-test mean NDCG@10 atsupport5: Association0.185439, Popular0.177560, semantic hybrid0.155306, fixed hybrid0.152392, adaptive0.152079, BPR0.150420, MMR0.149278, ItemCF0.102326, Content0.029478, semantic0.024716. Popular leads atsupport1/3. Association's apparent mean gain atsupport5 is uncertain: the per-seed conditional intervals include zero; seed42 has zero paired difference. Do not claim general or statistically established superiority or switch serving defaults from this table.

Selected ItemCFneighbors100 in allseeds. BPR(dim,reg,epochs)=(32,.01,20)/(32,.1,40)/(16,.01,20); fixedalpha=.25/0/0, adaptivea=.5all, MMRlambda=.75/1/1, semanticalpha=.5/0/.25. Apriori(count,confidence)=(10,.5)/(5,.1)/(10,.1),1/594/218rules. Saved validation tradeoffs retain rejected settings and endpoints. Lambda1 means no diversity penalty; alpha0 means no content contribution.

## Evidence and limits

120980ranking replays,360independent aggregate rows,126paired-bootstrap rows, exact selected BPRrefit/encoderreplay/trainmatrices/rules reconstruction;61regression tests. Bootstrap is paired users conditional on each fixed fit/seed,2000resamples,95%, no cross-seed pooling or multiple-comparison adjustment. Seed SD is not CI. Zero-history is a separate fallback contract; short-observed support5 unavailable. Error buckets/cases are descriptive, not tuning inputs.

Three figures were visually inspected. Local inference has2700measuredcalls acrossseeds/models/support, first30validationusers, onepass, cacheclear; not API latency. Sampled peak workerRSS415.508MiB and502.260worker-seconds include different phases, not isolated model RAM or end-user latency. Trainhistory/retention and ETLscale figures stay in acceptedF2/F1 evidence; no newSpark. Existing K-means is not part of this new-context comparator study.

Serving pointers, database and web UI remain unchanged. Next: F4 versioned model/catalog compatibility and safe activation, followed by separate F5/F6/F7 checks. No multilingual utility, userstudy, productionquality, independent-machine or final-delivery claim.
