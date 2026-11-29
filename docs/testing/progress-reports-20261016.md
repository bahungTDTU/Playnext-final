# Kiểm chứng báo cáo tiến độ và Docker dừng — 16/10/2026

**PASS trong phạm vi tài liệu:** Word/PDF26trang, IEEE/LaTeX/PDF6trang;148checksPASS/0FAIL. Không thay báo cáo giữa kì hoặc source ứng dụng. Dữ liệu đếncourse15/10; không tuyên bố hoàn tất cuối kì. [Bộ tài liệu](../../output/reports/final-progress-20261015/README.md), [verification](../../output/report-qa/final-progress-20261015/verification.json).

## Runtime

Đã thực hiện `docker desktop stop --timeout 30`: exit0, xác nhận Stopping Docker Desktop. Kiểm cuối không có tiến trình Docker Desktop/com.docker.backend/com.docker.build, không có listener15432. `docker desktop status` không truy cập được Desktop đã tắt (exit1), không được diễn giải riêng exit1 thành bằng chứng thành công; process/port và kết quả stop là bằng chứng kết hợp. [Runtime JSON](../../output/report-qa/final-progress-20261015/runtime-stopped.json). Không xóa volumes, không restart Docker để render, không reset hoặc seed database. API process có thể còn nhưng không phục vụ đầy đủ luồng DB khi DB tắt.

## Thay đổi tài liệu

Tạo bản tiến độ riêng trongcuoi-ki, giữ các bộ midterm15/10, slide/script và ZIP application bất biến. Word giữ style/section A4/Times New Roman, bìa/identity, cập nhật toàn narrative theo phạm vi đã triển khai,5figures/10equation images/10tables, TOC và contribution phân công. IEEE6trang có4figures, bảng10models và7equations; biểu đồ nhiều panel dùng2cột để đọc rõ. Website ở phần cuối; maintext tập trungdata mining.

Giải thích BPR/fold-in, optimizer thực, hybrid weights/MMRlambda1; semantic chỉ tags/genres/frozen encoder, giữ kết quả âm. Thêm Apriori/backfill/applicability, k-means/SSE/silhouette/ARI, pairedCIconditional và errorbuckets. F1 L25.485users/47.492pairs là ETL khác M1sample20k/37.391; không gọi M1metrics là F2/F3. Không query leakage hoặc thay protocol/thí nghiệm.

## Lệnh kiểm đã thực hiện

Các script trong `output/reports/final-progress-20261015/source/` là công cụ authoring/QA nội bộ, không nằm trong ZIP tài liệu. Dùng Python/Node bundled theo workspace dependency loader, nativeWord chạyẩn, portableLibreOffice và Tectonic đã có. Không cài package vào môi trường ứng dụng.

1. `make_equations.py`:10equations qua LaTeX→PDF→PNG; cacheTeX chép vào namespaceQA riêng. Runtime thiếuMathJax/matplotlib nên dùng rendererLaTeX hiện có; tải thêm duy nhất fontTeXcmr5.pfb31.809bytes từrangebundle đã cóindex, không tải dữ liệu nghiên cứu. Những lần lookupcache thất bại được sửa bằng cache riêng, không đổi lockeddeps.
2. `build_reports.py`, `finish_ieee.py`: tạo copy Word/LaTeX; fulltext/data table đọcsummary thật. NativeWord `export_progress.ps1` refresh fields/TOC và export26pages. IEEE Tectonic `--only-cached --keep-logs` compile thành công6pages. Còn warning fontconfig lookup và TeX underfull/overfullvbox1,85pt; font thực được nhúng, kiểm trang không thấy clipping/missingglyph. Không gọi log hoàn toàn sạch.
3. `render_docx.py` qua wrapperWindows:26PNGs/PDF exit0. Lỗi ban đầu nằm ở cleanupLibreOfficeprofile/longpath sau khi đã render, không lỗi DOCX. Wrapper giữ đúng profile task trongQA và giữ nguyên renderer; không xóa hay đụng profile người dùng. Đã xem mọi26trang nativeWord và26trang cross-render,6trang IEEE. Sửa bìa dài, abbreviation justification, chú thích không đúng panel và scope của regularization trong công thứcBPR. Không còn overlap/clipping/blankpage.
4. `verify_reports.py`:**148PASS/0FAIL**. Đối chiếu30rows×Recall/NDCG(mean/SD) trực tiếpJSON,40IEEEvalues, lựa chọn rules/clustering/ARI/CI/errorbuckets, identity/scope, pagecount,14TOCbodyentries với nativePDF, section/style/theme/numbering, khôngplaceholder/replacementglyph/off-page text; kiểm278files cũ không đổi. Đây là reportassertions, không80app tests mới.
5. `package_reports.py`: ZIP tài liệu10entries,2.306.534bytes; CRC, exactallowlist và từng SHA256 sau đọc lại đềuPASS. Chỉ DOCX/PDF/LaTeX/class/4figures/checksums; không sourceauthoring/agentinstructions/QA/README tronggói. [Package evidence](../../output/report-qa/final-progress-20261015/package-verification.json).

## Acceptance và giới hạn

- Đạt: dừngDocker; báo cáo tiếngAnh cập nhật đủ phạm vi đãkiểm; file chỉnhđược+PDF; số liệu/TOC/biểuđồ kiểm trực quan; phâncông rõ; bảo toàn tài liệu giữa kì và research inputs.
- Chưa chạy: model training/retuning; app/API/browserregression hoặc liveDB checks; F2context/F3rerun; load/WebVitals; independent-machine install; template riêng giảng viên. Số80tests/28browserchecks/17integrationchecks là lịch sử15/10.
- Word26trang là độ dài thực, không épđủ30 bằng khoảngtrống. Công thứcWord làảnh, khôngeditablemath. NativeWord PDF là bản trình bày chính; cross-renderLibreOffice dùng đểQA. BảnIEEE có thể cầnfont tươngthích khicompilemáykhác.
- Phâncông là ownership đượcgiao, khôngchứngnhận effort percentages. F7/M5/M6/toànđồánchưađạt; khônglaunchSpark/F2 từyêucầunày.

Tiếp theo: đọc/review bản mới với giảng viên; nếu cần tiếpnghiêncứu thìresourcepreflight vàF2namespace/audit mới trướcF3. Lệnh khởi động cũ chỉ thực hiện khi cần chạy dự án trở lại; hiện giữDocker tắt.
