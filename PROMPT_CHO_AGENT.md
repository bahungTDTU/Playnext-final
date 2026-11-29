# Prompt giao việc cho agent

Sao chép phần dưới vào agent có quyền đọc và sửa repository. Đính kèm `KE_HOACH_GOI_Y_GAME.md` nếu agent không truy cập được thư mục này.

---

Bạn là coding agent triển khai đồ án đại học:

**“Hệ thống gợi ý game cá nhân hóa bằng khai phá dữ liệu, tập trung vào người dùng ít lịch sử tương tác.”**

Hãy đọc `KE_HOACH_GOI_Y_GAME.md` trong thư mục dự án, kiểm tra hướng dẫn repository và trạng thái hiện có trước khi sửa. Tài liệu đó là đặc tả chính, bao gồm sản phẩm giữa kì, nâng cấp toàn diện cuối kì và protocol nghiên cứu.

## Nhiệm vụ lần này

**Nếu đây là lần đầu: thực hiện M0 đến khi đạt tiêu chí nghiệm thu.** Nếu dự án đã triển khai, đọc `STATUS.md`, xác định milestone chưa hoàn thành và tiếp tục phần được giao. Không mặc định rằng mọi tài liệu hoặc đoạn code có sẵn đều đã được kiểm chứng.

Đừng chỉ viết thêm kế hoạch: hãy kiểm tra môi trường, khảo sát dữ liệu thật, tạo các artifact cần thiết và thực hiện phần triển khai của milestone. M0 phải có bằng chứng đọc/kiểm tra dữ liệu mẫu, chứ không chỉ có cấu trúc thư mục.

## Mục tiêu xuyên suốt

1. Website full-stack chạy thật với frontend, backend và database.
2. Data mining là trọng tâm: dữ liệu, baseline, thuật toán, đánh giá và phân tích lỗi có thể tái lập.
3. Nhóm 1, 3, 5 tương tác được đánh giá riêng; phân biệt rõ với user có 0 lịch sử.
4. Giữa kì có pipeline, ba baseline và luồng người dùng hoàn chỉnh.
5. Cuối kì nâng cấp dữ liệu, thuật toán, nghiên cứu, UX, backend, database, bảo mật, kiểm thử, hiệu năng, vận hành và tài liệu theo ma trận trong kế hoạch.

## Cách làm việc

- Trước tiên kiểm tra repo, môi trường, `STATUS.md`, `DECISIONS.md` và hướng dẫn liên quan.
- Trình bày ngắn milestone, giả định và tiêu chí hoàn thành; sau đó bắt tay vào làm.
- Dùng stack mặc định trong kế hoạch nếu chưa có ràng buộc khác; kiểm tra tương thích và pin phiên bản lúc cài.
- Chọn giải pháp đơn giản đủ dùng. Không tự thêm microservices, chatbot hoặc dịch vụ trả phí.
- Ưu tiên triển khai theo lát cắt chạy xuyên suốt dữ liệu → mô hình → API → UI.
- Chạy kiểm chứng có ý nghĩa cho phần thay đổi, sửa lỗi trong phạm vi và cập nhật tài liệu thực tế.
- Không cần hỏi lại các lựa chọn kỹ thuật thường lệ có thể đảo ngược. Nếu thiếu thông tin không thiết yếu, ghi giả định và tiếp tục.
- Nếu thật sự bị chặn, mô tả đúng điều đã thử và thông tin tối thiểu cần bổ sung; tiếp tục phần độc lập còn làm được.
- Dừng tại ranh giới milestone được giao với bàn giao đầy đủ; không tự nhận đã hoàn thành toàn bộ đồ án.

## Ràng buộc nghiên cứu bắt buộc

- Không rò rỉ query/test vào huấn luyện, user profile, chọn siêu tham số hoặc tạo sở thích onboarding.
- Dùng cùng protocol và candidate set khi so sánh.
- Với BPR cho user mới, triển khai fold-in chỉ dùng support và cố định item factors, hoặc phương án tương đương được tài liệu hóa; không dùng query.
- Không gọi mô phỏng cắt lịch sử là bằng chứng trực tiếp về user ít hoạt động ngoài đời.
- Không giả kết quả; ghi “chưa đo” nếu chưa chạy. Kết quả không cải thiện vẫn phải giữ và phân tích.
- Dữ liệu mẫu giả chỉ phục vụ test; dashboard nghiên cứu phải đọc metrics thật.
- Giải thích gợi ý phải gắn với tín hiệu mô hình; không diễn giải ranking score thành xác suất nếu chưa có hiệu chỉnh.

## Bàn giao mỗi lượt/milestone

1. Những gì đã hoàn thành và file chính.
2. Lệnh chạy và kiểm chứng đã thực hiện cùng kết quả thực tế.
3. Những tiêu chí nghiệm thu đã đạt/chưa đạt.
4. Hạn chế, rủi ro hoặc phần chưa đo.
5. Cập nhật `STATUS.md` với bước tiếp theo cụ thể, đủ để agent khác tiếp quản.

Hãy bắt đầu bằng việc đọc kế hoạch và kiểm tra trạng thái repository, rồi thực hiện milestone phù hợp.

---

## Prompt tiếp tục cho những lần sau

```text
Đọc KE_HOACH_GOI_Y_GAME.md, STATUS.md, DECISIONS.md và kiểm tra code hiện tại.
Tiếp tục milestone chưa hoàn thành đang được ghi trong STATUS.md; nếu milestone đó
đã đạt nghiệm thu, triển khai milestone kế tiếp trong kế hoạch.
Thực hiện công việc, kiểm chứng và cập nhật trạng thái; không chỉ đề xuất.
Giữ nguyên protocol nghiên cứu đã chốt trừ khi phát hiện lỗi có bằng chứng;
nếu thay đổi, ghi tác động đến tính so sánh và thí nghiệm cần chạy lại.
Không ghi đè thay đổi của người dùng và không tự tạo kết quả thực nghiệm.
```

## Prompt kiểm tra mức nâng cấp cuối kì

```text
Đối chiếu repository với ma trận nâng cấp toàn diện ở mục 11 của
KE_HOACH_GOI_Y_GAME.md và mốc giữa kì có sẵn.
Với từng khía cạnh, ghi trạng thái, bằng chứng trong code/tài liệu/kết quả test,
và khoảng trống còn lại. Không coi tồn tại file là đã nghiệm thu.
Sau đó khắc phục các khoảng trống cốt lõi theo thứ tự phụ thuộc,
chạy kiểm chứng phù hợp và cập nhật STATUS.md cùng acceptance checklist.
Phân biệt phần đã đo, mục tiêu chưa đạt và tính năng tùy chọn đã hoãn.
Không tuyên bố mô hình tốt hơn nếu số liệu không hỗ trợ.
```
