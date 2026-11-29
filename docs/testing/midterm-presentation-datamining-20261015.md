# Midterm presentation: data-mining focus — 15 October 2026

**PASS for the requested presentation/script revision.** Current outputs: [midterm-20261015-datamining](../../output/reports/midterm-20261015-datamining/README.md).

## Requested changes

The user requested greater emphasis on data mining, algorithms and concepts, and instructions for running the web project and testing at the end of the script. The scope remains English midterm M0–M3 and a 10–12-minute talk. No application upgrade or new model experiment was requested.

The revision has 17 main slides and 3 backups, planned 680 seconds = 11:20. Data-mining slides 2–14 receive 590 seconds (86.8%); the web demo receives 35 seconds. Hùng presents 1–8 and 17 (5:55 total); Long presents 9–16 (5:25). Durations are plans, not a measured rehearsal.

Dedicated slides explain positive-only feedback and sparsity; cleaning/EDA; train-only pipeline; Popular; atomic tag/genre features, binary TF and smoothed IDF; L2/cosine profile scoring; sparse CSR ItemCF, block processing and outgoing support-neighbor aggregation; support/query and leakage; Recall/DCG/NDCG and macro averaging; and relevance/exposure/error interpretation. An editable toy table independently calculates scores for three illustrative games. It is not real-data evaluation. Two native charts retain frozen common-test NDCG and coverage values.

Terminology is clarified: recommend is an explicit binary review flag, converted to a positive-only implicit-feedback representation. False reviews are excluded; missing pairs remain unknown. This changes no positive-label, candidate, split, fitting or tuning policy. BPR/semantic/Spark and final-term results remain outside the midterm.

## Script appendix and command validation

The script is 12 Word/PDF pages: pages 1–7 main talk, page 8 concept Q&A, pages 9–12 operational appendices. The appendices are outside the main timed talk.

- A: separate extracted midterm copy; Python3.11/Node/Docker; lockfile installation; checksum-pinned download; `ml.run`; private `.env`; regenerated `MODEL_RUN_ID`.
- B: first startup via `start_local.ps1`; reopening an existing configured installation via Compose/uvicorn; correct `/api/health`; API8001/DB15433; stop without deleting volumes.
- C: `check_m2`, timestamped logs and individual dependency/schema/unit/API/build/M1 commands. Documents that wrappers/audits write verification files. API tests use a unique disposable schema.
- D: manual login/session, 0/1/3/5 support, wishlist, hide/positive feedback, permissions/mobile checks and troubleshooting.

Instructions were checked against the actual frozen scripts/API/test fixtures. Seven command blocks were parsed with the PowerShell AST parser, without executing their application/data/database operations. No CLI flags were invented. The guide requires a working copy and preserves frozen evidence. Prior 27-test review and M1 audit figures are explicitly historical, not fresh PASS evidence.

## Actual verification

Evidence: [revision checks](../../output/report-qa/midterm-20261015-datamining/verification.json), [command syntax](../../output/report-qa/midterm-20261015-datamining/command-syntax.json), [presentation finalization](../../output/report-qa/midterm-20261015-datamining/presentation-validation-r2.json), [bundle](../../output/report-qa/midterm-20261015-datamining/package-verification.json).

| Verification | Result |
| --- | --- |
| Revision verifier | **104 PASS / 0 FAIL** |
| Frozen metrics and reports | Inputs match frozen M1; Word/IEEE copies and prior deliverables have unchanged hashes |
| Speaker/script consistency | 20 notes/source sections; all 17 main scripts match the Word text |
| Worked examples | Popular/Content/ItemCF scores, unit vectors, density and rank-five Recall/NDCG independently recalculated |
| Native table/charts/workbooks | Table on9 and charts on12/13, cache/workbook values and first-party import gates PASS |
| PowerShell syntax | 7 blocks parse; referenced modules/files and health/port contract checked against source |
| Rendering/visual QA | Every one of20 slides and12 Word pages inspected at full size; no clipping or missing glyphs observed |
| Document bundle | 15 entries,14 payload checksums, CRC/readback PASS; 3,043,819 bytes |
| Preservation | Old document ZIP and original application ZIP SHA256 unchanged |

The PowerPoint finalizer initially encountered a sandbox realpath restriction and then a missing explicit native-table layout policy. The first was resolved with authorized workspace access; the second by adding the required table-owner check. A verifier initially used a root-relative XPath for individual table cells; changing it to descendant-relative XPath checked the correct values. These were authoring/QA issues, not application defects. Receipts are retained outside the deliverable folder.

The slide PDF uses reviewed first-party renders. The Word PDF uses the previously checksum-verified local LibreOffice renderer and packaged DOCX renderer. No project dependencies or source runtime were changed.

## Not run and next action

No fresh app installation, unit/API/browser regression, training, protocol change or database operation was performed. Native PowerPoint opening, independent-machine installation and actual rehearsal timing remain unverified. Frozen application/ZIP/GitHub sources, data/model artifacts and serving state were not modified.

Next: rehearse slides1–17 aloud, shorten if needed to stay within12minutes, open the deck on the presentation machine, and run the appendices in a separate midterm working copy before the live demo. Use PDF/recorded screenshot fallback when needed and identify it honestly. Final-term F2 context remains NOT RUN; this document task does not authorize a launch or complete F7/M5/M6.
