# API contract M2 — server đã triển khai

JSON UTF-8, prefix `/api`. Auth dùng cookie session (xem overview). Error envelope `{ "error": { "code": "...", "message": "..." }, "request_id": "..." }`. 401 chưa login, 403 thiếu role/CSRF, 404 không tồn tại, 409 conflict, 422 validation, 503 thiếu tài nguyên. Không trả password_hash/session token.

| Method/path | Input | Output / policy |
|---|---|---|
| POST /auth/register | email, password (8–128 ký tự) | 201 {id,email,role}; role luôn user, email trùng 409 |
| POST /auth/login | email,password | 200 {id,email,role,csrf_token}; set session cookie; sai 401 |
| POST /auth/logout | CSRF header | 204, revoke và clear cookie |
| GET /auth/me | session | {id,email,role,csrf_token} |
| GET /tags | public | [{id,name}] |
| GET /games | q max 100 chars, tag, page>=1, page_size 1–100 | 200 {items:[{id,title,tags}],page,page_size,total} |
| GET /games/{id} | positive integer | {id,title,tags,genres,description,source,similar_games} |
| GET /me/preferences | session | {game_ids,tag_ids,hidden_ids,games,profile_version} |
| PUT /me/preferences | game_ids unique max 100, tag_ids unique max 50 | thay toàn bộ atomic; IDs lạ 422; trả profile mới |
| GET /me/recommendations | k 1–50 default 10 | {items:[{game,score,explanation:{type,reference_source_ids,shared_tags,text}}],model_version,profile_version,fallback_reason,method,support_count} |
| POST /me/feedback | game_id, type like/dislike/click, idempotency_key UUID | 201 {event_id,profile_version}; cùng key cùng payload trả event cũ, khác payload 409 |
| GET /me/wishlist | page,page_size; q max200; sort recent/title/popular (default recent) | filtered/paginated games, total after search; case-insensitive literal title matching, wildcard characters escaped; account-local |
| POST /me/wishlist | game_id | 201 khi mới, 200 nếu đã có |
| DELETE /me/wishlist/{game_id} | session | 204 idempotent |
| GET /me/hidden | session; page>=1, page_size1–100 (default12) | paginated account-local games, alphabetical title/ID order |
| DELETE /me/hidden/{game_id} | session + CSRF | 204 idempotent; remove active hide and increment profile_version only when removed; no like, wishlist edit or historical event rewrite |
| GET /admin/experiments | admin, page,page_size | {items:[{id,seed,protocol,metrics,cohorts,config}],total}; metric fields null nếu chưa đo |
| GET /health | public | {status,model_loaded}; không tiết lộ credentials/paths |

OpenAPI thực thi tại `/docs` và `/openapi.json`; backend/tests/test_api.py kiểm hợp đồng và authorization. Login/register cần Origin hợp lệ; mọi mutation đã xác thực còn cần X-CSRF-Token lấy từ login/auth-me. Register chưa tạo session; UI gọi login tiếp. Cookie game_session có tuổi thọ 7 ngày. Logout xóa session DB. Description hiện null, related games chỉ trả khi có score content dương. `game.id` là ID app; adapter map source_id sang artifact ID. User chỉ đọc/sửa dữ liệu của session; thiếu query trong recommendation payload theo thiết kế.
