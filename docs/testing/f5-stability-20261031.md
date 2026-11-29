# F5 LCP stability and report handoff

Measured 31 October 2026; document QA and handoff completed 1 November 2026.

## Frozen scope and actual result

Protocol: `output/final/f5/20261031-stability/protocol.json`, SHA256 `78238de08a6f73639d5d4084fdf1e15953686d4d2e12876f52bb599073e9360c`. Twenty navigations, ten desktop1440×900 and ten mobile390×844, alternating real server cache miss/hit. Clear browser HTTP cache before every navigation; four-second observation after load; passive Chrome traces; no added rAF loop and no concurrent heavy test suite. All twenty measured attempts retained; no replacement reruns.

| Group | LCP ms in repeat order |
|---|---|
| Desktop cache miss |316,4028,4028,4036,4024|
| Desktop cache hit |88,84,80,84,88|
| Mobile cache miss |48,48,48,40,44|
| Mobile cache hit |44,44,48,48,48|

**FAIL** target2500ms:4/20overall,4/10desktop,4/5desktopcachemiss. The affected image loadTime values are207.7–255.6ms; delay occurs after load, approximately3.8s. Not proof of root cause. Mobile LCP is not the same image comparison. Full F5 remains open; preserve all prior outliers3428/4028/4020ms too.

145RAM samples minimum4.11655GiB, above1.25GiBfloor. Document focus/visibility passed. Foreground-process detection returned unknown in sandbox: actual host window visibility/occlusion NOT VERIFIED. Browser tracing may affect scheduling; no production/field percentile claim. No application source/model change and no fresh fullregression/APIload test in this measurement.

Raw `batch-*-result.txt`, `trace-0.json` through `trace-3.json`, `metrics-*.json`, resources and summary retained in run namespace. QA/browser/API stopped, schema removed, public fingerprint unchanged, DB stopped volume preserved on31October. Source identity rechecked against prior acceptance on1November.

## Updated deliverables

`output/reports/final-progress-20261031/Playnext_Progress_EN_20261031.docx`:8-page English updated progress edition. Current F2/F3 results replace old sample claims for the new context; historical clustering is clearly separate. Includes local serving/security/API evidence and the failed stability gate.

`output/reports/final-progress-20261031/Playnext_Two_Speakers_15min_EN.docx`:6pages, complete English spoken script,10slots×90seconds. Proposed speakers Nguyễn Bá Hùng and Nguyễn Bảo Long;829/840spokenwords. Total1669words takes13.35minutes at125words/minute, leaving approximately99seconds for pauses/visuals. Runtime is an estimate, not a recorded rehearsal. No slide deck edit requested or claimed.

Both DOCX files rendered with the canonical render_docx.py using local LibreOffice and the bundled Python runtime. First sandbox temp attempt failed; task-local temp and reviewed native execution succeeded. Removed inherited title border and rerendered. All14finalpagePNGs inspected with no clipping/overlap/missing glyphs. PDFs/PNGs are internal QA; DOCX files are the deliverables. Original reports/midterm artifacts preserved. Sources and timing JSON remain alongside files.

## Next bounded action

Use the now-reproduced slow traces to correlate image decode/load-handler/style/commit/presentation and verify actual desktop window state outside sandbox. Fix only with evidence, then rerun the same finite protocol. Do not call the image cache a completed LCP fix or jump to F6.
