# Kiến trúc M2

Đã triển khai và kiểm chứng với PostgreSQL thật; xem docs/testing/m2-report.md. M1 offline và tài khoản ứng dụng được tách biệt.

```mermaid
flowchart LR
  Raw[UCSD raw bất biến] --> CLI[Python offline CLI]
  CLI --> Artifacts[Features, models, metrics, manifest]
  Artifacts --> API[FastAPI RecommendationService]
  UI[React TypeScript Vite] --> API
  API --> DB[(PostgreSQL)]
```

Một backend modular monolith; không Redis, queue hoặc dịch vụ trả phí. SQLAlchemy + Alembic quản lý schema. PostgreSQL chứa tài khoản, catalog và tương tác của app; historical users chỉ nằm offline. Không train toàn cục trong request. Model artifacts có version, data/config hash; load khi start, không load pickle không tin cậy. Dependencies đã pin tại backend/requirements.lock và frontend/package-lock.json; root requirements.lock của M1 giữ nguyên.

## Schema đã migrate

Nguồn thực thi: `backend/app/models.py` và migration `49656c99f9e2_initial_schema.py` (operations cố định, không dùng metadata live để dựng lịch sử migration).

| Bảng | Ràng buộc chính |
|---|---|
| users | UUID dạng string PK, email unique, Argon2 hash, role user/admin, profile_version |
| sessions | SHA-256 token PK, user FK cascade, CSRF token, expiry; logout xóa session |
| games, tags, game_tags | integer PK; source_id/name unique; game-tag composite PK; genres JSON; train_popularity |
| user_preferences, user_tag_preferences | composite user/game hoặc user/tag PK, FK cascade |
| hidden_games | user/game composite PK; loại khỏi candidates online |
| interaction_events | UUID string PK; unique user/idempotency_key; check type like/dislike/click; timestamp |
| wishlist | user/game composite PK, timestamp, FK cascade |
| model_versions | run ID PK, relative artifact path, manifest hash, status |
| experiment_runs | run ID PK, model FK, seed, protocol, config/metrics/cohorts JSON |

Đây là schema đơn giản hóa thiết kế M0: JSON thay JSONB, run ID thay UUID cho model/experiment; provenance chi tiết nằm manifest được hash. Catalog chỉ chứa 2.235 train items. Description chưa nhập, API trả null; không dựng mô tả hoặc ảnh giả. Index hiện có trên email/source_id/name, tag_id, session/event user_id và composite PK. Chưa đo query plan/benchmark tải; backup/restore thuộc M5.

Frontend build do FastAPI phục vụ cùng origin 8000; hash routing, không cần server Node khi demo. Compose chạy PostgreSQL với named volume; local API dùng 127.0.0.1:55432. Vite 5173 dùng cho development.

## Auth và inference

Session cookie HttpOnly, SameSite=Lax, Secure khi HTTPS; mutating requests kiểm tra Origin/CSRF, CORS exact allowlist. Hash password bằng thư viện chuyên dụng được pin khi triển khai. Suy user từ session, backend kiểm tra admin; không cho client truyền role hay user_id. Logout thu hồi session.

user_preferences lưu support hiệu lực. PUT preferences thay toàn bộ support/tag atomically, bỏ hidden cho game được chọn lại; like thêm support và bỏ hidden; dislike gỡ support và thêm hidden. Events append-only để audit, không replay lại like cũ sau PUT. Click và wishlist không tự thêm positive. Mutations khóa user và refresh profile_version, chưa có cache.

RecommendationService trả item, ranking score (không xác suất), explanation theo feature đóng góp, model version và fallback reason. 0 support dùng popularity; tags chỉ từ khai báo độc lập. Thiếu model phải có trạng thái degraded/log, không giả score. Dashboard chỉ đọc run đã hoàn tất thật.

Adapter online dùng Content TF-IDF khi có support, Popular khi không có support/tín hiệu; tags khai báo độc lập có thể tạo content profile với train vocabulary. Đây là lựa chọn demo cá nhân hóa, chưa có bằng chứng tốt hơn Popular. Startup kiểm hash model/reports và registry DB; lỗi artifact trả degraded + popularity đã nhập, không báo model_loaded thành công. UI dashboard hiển thị 9 dòng common test từ 36 rows metrics thật đã lưu, không tự tính lại hoặc hard-code điểm.
