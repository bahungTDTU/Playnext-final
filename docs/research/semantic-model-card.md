# Semantic embeddings — 30 September 2026

Rechecked 21 October 2026: all three encoder/ranking replays match; see the [theory audit](theory-algorithm-audit-20261021.md) and [fresh QA](../testing/project-audit-20261021.md). Frozen results, inputs and selection are unchanged.

Status: implemented, evaluated and audited; optional website demo enabled locally. This completes the semantic extension, not M5/M6 or the large-data stage.

## Data and method

The audit of 32,135 original metadata records found no description fields. Inputs therefore contain sorted, deduplicated lowercase tags and genres only, matching the information available to the TF-IDF baseline. Titles, reviews, query interactions and synthetic descriptions are excluded. Evidence: `experiments/preflight/20260929T025427Z/metadata-text.json`.

Encoder: `sentence-transformers/all-MiniLM-L6-v2`, Apache-2.0, revision `1110a243fdf4706b3f48f1d95db1a4f5529b4d41`. ONNX model and tokenizer hashes are pinned in `configs/semantic.json`. Local CPU inference uses maximum 256 tokens, batches of 16 and two threads, masked mean pooling followed by L2 normalization, producing 384-dimensional vectors. No remote code or fine-tuning is used. Reference: https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2 .

A user profile is the normalized sum of support item vectors; semantic ranking is cosine similarity. Hybrid ranking combines candidate-minmax semantic and BPR scores. BPR new-user fold-in uses support only with fixed item factors. Seen/hidden items are excluded; no known support falls back to Popular. Scores are not probabilities. Online explanations expose the actual weighted components.

## Protocol and evidence

Reuse immutable M4 train catalogs, user splits, support/query cases and candidates for seeds 42/43/44. Validation selects alpha from 0, .25, .5, .75, 1 before development-test evaluation; selected values are .5, .25, 0 respectively. Original TF-IDF features remain the common ILD space. M1/M4 artifacts are unchanged. Zero-history fallback is tested separately from the 1/3/5-support evaluation.

Runs: `20260930T035605426685Z-seed42`, `20260930T035640997230Z-seed43`, `20260930T035716397651Z-seed44`. Full replay audited 18,980 predictions and 72 new metric rows, including encoder vectors, validation choice, rankings, independent metrics and unchanged comparator rows. CPU encoding took 23.85, 24.07 and 21.57 seconds per catalog.

Mean development-test NDCG@10 across three seeds:

| Model | Support 1 | Support 3 | Support 5 |
|---|---:|---:|---:|
| Popular | .140181 | .149264 | .155481 |
| TF-IDF content | .030934 | .027635 | .032885 |
| M4 fixed hybrid | .106445 | .134209 | .147046 |
| Semantic | .027442 | .035942 | .030334 |
| Semantic + BPR | .104995 | .133861 | .141461 |

Semantic improves over TF-IDF only at support 3 in these means. Semantic hybrid does not beat fixed TF-IDF hybrid or Popular; seed 44 rejects the semantic branch entirely. Preserve these negative results and do not retune using test outcomes. Full mean/std, recall, coverage, ILD and chart: `experiments/semantic/summary-20260930T035716397651Z-seed44/report.md`.

## Limits and reproduction

This is pretrained representation inference, not training a language model. Pretraining overlap with game-related text cannot be fully audited. English tag quality does not establish multilingual performance. Three split seeds on one historical sample are not independent datasets or evidence of real-world inactive users. No significance, API load, user utility or isolated encoder peak RAM measurement is claimed. This semantic experiment does not use PySpark. Separate local F1 ETL/scale evidence was accepted in October; the expanded F2 model context remains NOT RUN.

Use the commands in README under Semantic extension. New machines must recreate/audit M4 first and set the corresponding parent IDs in `configs/semantic.json`. Keep old runs immutable. The API loads saved vectors using the main environment; only offline encoding needs `requirements-semantic.lock`.
