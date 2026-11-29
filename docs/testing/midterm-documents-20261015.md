# Midterm English reports and presentation — 15 October 2026

**PASS for the requested document revision.** Scope: M0–M3, English, Group 6, 10–12-minute presentation. The user selected midterm instead of final-term. This is not F7 or final-project acceptance.

## Outputs

Directory: [midterm-20261015](../../output/reports/midterm-20261015/README.md).

- TDTU-style Word report and PDF: 34 pages; assigned contribution appendix retained.
- IEEE report and PDF: 5 pages; editable LaTeX/class/four figures included.
- PowerPoint and PDF: 16 slides, 14 main and 2 backup; editable text, diagrams and two native charts with embedded data workbooks.
- English script in Word/PDF/Markdown: 7 Word/PDF pages, slide timing, handover, demo cues and concise Q&A.
- Document-only ZIP and SHA256 manifest. It contains no QA images, scripts, agent instructions, logs, project source, data or secrets.

Source: frozen `../submissions/midterm-20261004/project`, contribution report in the parent output directory and recorded 4 October review. New files reside only in the final-term workspace's output directory. Original report, frozen application ZIP and research inputs were checked read-only. No source application, model, serving pointer or database operation was performed.

## Changes and boundaries

The Word report has six intentional paragraph edits: cover month, two final-term scope statements, recorded review and two setup/reproduction clarifications for the clean source-only submission. Styles/fonts/media/relationships and assigned contribution table remain intact. Office also changed edit-session IDs, cached word/character counts and revision/modified metadata; XML comparison verifies that these differences do not change layout settings. The cached TOC was checked against the PDF rather than claiming a successful native Word field refresh.

The IEEE report adds the recorded review, assigned responsibilities and the final-term scope boundary. Ranking and benchmark numbers remain unchanged. Popular leads target recovery in the measured common/short cohorts; no invented improvements or final-term model scores were added. Zero history stays separate; limited history is not asserted to prove real-world inactivity. Scores remain ranking utilities, not probabilities. Local inference timings are distinguished from API latency and isolated model memory.

The slide deck prioritizes data, algorithms, split/support/query protocol, metrics and findings. Website integration appears near the end and uses the recorded midterm image. Sparse ItemCF scoring uses outgoing support-neighbor weights `CF[j,i]`, consistent with row-wise neighborhood pruning. Slides 8/9 contain native metric charts derived from the frozen metrics, rounded only for display/workbook precision. PowerPoint notes contain the script and provenance.

## Verification performed

Evidence: [verification.json](../../output/report-qa/midterm-20261015/verification.json), [presentation receipt](../../output/report-qa/midterm-20261015/presentation-validation-r2.json), [bundle receipt](../../output/report-qa/midterm-20261015/package-verification.json).

| Check | Actual outcome |
| --- | --- |
| Read-only document verifier | **119 PASS, 0 FAIL** |
| Word core ranking metrics | 39 cells match common/short-observed test rows to six decimals |
| Word ILD/popularity and benchmark table | All displayed entries match their frozen sources |
| IEEE tables and both report PDFs | Same 39 core values present; table structure checked in LaTeX |
| TOC and figure-list links | All 66 headings/captions appear on the stated printed pages |
| PowerPoint | 16 slides / 16 notes, chart values and 12 embedded workbook numeric cells match frozen metrics |
| First-party deck finalization | Package/layout/font/import/native-chart/workbook gates PASS |
| Word/IEEE/slide/script pagination | 34 / 5 / 16 / 7 |
| Visual review | Every final page/slide viewed at full size; no clipping, broken tables or missing glyphs observed |
| Preservation | Original contribution report and original clean submission ZIP hashes unchanged; evidence-data matches frozen metrics/data |
| Main talk duration | Planned 640 seconds = 10:40; no measured rehearsal |
| Document ZIP | 15 entries, 14 checksummed deliverables/dependencies; CRC, readback and allowlist PASS; 2,841,438 bytes |

Read-only verifier, from `cuoi-ki` with a Python environment containing the artifact libraries:

```powershell
python output/reports/midterm-20261015/source/verify_deliverables.py
```

For this task the bundled document Python runtime was used, without changing the project ML environment. IEEE compilation used the existing cached Tectonic installation with `--only-cached --keep-logs`; it succeeded with a five-page PDF and no overfull errors. The built-in compiler request timed out, so its response was not treated as successful compilation.

DOCX PDFs/images were produced with the packaged document renderer at 130 DPI. No bundled LibreOffice was available, so an official LibreOffice 26.2.6 administrative image was extracted under the workspace's temporary renderer directory after checksum verification. It did not replace a system Office installation. Provenance is retained locally in `tmp/report-renderer/provenance.json`. Native Word export attempts hung; they were not used as successful rendering evidence. The slides PDF uses the reviewed first-party renders, not a claimed native PowerPoint export.

## Open items and handoff

- Rehearse aloud once and record actual time; shorten explanations/demo if needed to stay within 10–12 minutes. Hùng: slides 1–5 and 14 (4:15 total). Long: slides 6–13 (6:25). Narrate website actions during the included 35-second action window in its 70-second slide slot.
- Confirm the frozen midterm API 8001 before class and prepare a private demo account. Never show passwords, reset data or use final-term API 8000 for this talk.
- Confirm any lecturer-specific Word template requirements. Existing TDTU-style layout has been preserved, not independently certified against a newly supplied official template.
- Native PowerPoint opening, independent-machine setup, live rehearsal, real-user benefit and production/API load were not run in this document task. Use the supplied PDF as a presentation fallback.
- No new unit/API/browser regression or model experiment was run. Recorded 4 October application checks and old M1/M3 findings retain their dates and scope.
- Final-term F2 context remains NOT RUN; F3–F7/M5/M6 and final submission remain open. Continue only within the existing resource/authorization gates; document work does not authorize launching F2.
