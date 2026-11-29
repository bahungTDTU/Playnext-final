# Playnext UI — 12/10/2026

Scope: toàn bộ giao diện web trong `cuoi-ki/frontend`; không sửa dữ liệu, nghiên cứu hoặc mô hình serving.

Đã dùng ui-ux-pro-max `search.py`: design system `game discovery immersive editorial web`, retry theo sản phẩm `gaming entertainment catalog dark`, React `responsive catalog forms`, UX `keyboard focus modal`. Kết quả gaming phù hợp nhóm sản phẩm; áp dụng phân cấp showcase, nền tối và ảnh game thật. Điều chỉnh đề xuất 3D/animation nặng thành surfaces tĩnh để phù hợp thư viện dữ liệu và tài nguyên máy. Giữ nhận diện xanh Playnext; không dùng purple/rose hay font Google từ kết quả vì không cần thêm request/dependency.

## Tokens

| Role | Value | Usage |
|---|---|---|
| Background | #111815 | Canvas |
| Surface | #1b2520 | Cards, forms, dialogs |
| Raised surface | #24312a | Feature shelf, hover |
| Text | #f1f5ee | Headings, body |
| Secondary text | #afbeb3 | Descriptions, metadata |
| Action | #b9ed8c | Primary CTA, selected state |
| On action | #172512 | Primary CTA text |
| Separator | #38493e | Decorative divisions |
| Control border | #738779 | Inputs, outline actions |
| Error | #ffc0b7 on #33201f | Inline error/alert |

Font: Segoe UI/system-ui; root/form inputs 16px, descriptions 13–16px tùy vùng nội dung, action 12–14px, game title 18px, page title 34–64px responsive. Compact labels 10–12px cho metadata/navigation mobile. Radius 8–20px; spacing 8/12/16/24/32/48px.

## Components and flows

- Fixed sidebar desktop; labeled bottom navigation ≤5 destinations mobile. Current page and counts use real session state. SVG icons share stroke/style.
- Editorial discovery hero; feature shelf comes from the first unfiltered catalog page, with real title/app ID. It is a library sample, not an extra recommendation model.
- Full Steam 460:215 capsules remain uncropped. Failed remote images retain a legible initial fallback. Images are decorative beside named interactive controls.
- One primary action per area. Saved, selected and disabled states use text/icons plus color. Like/hide/save retain separate meanings.
- Search submitted deliberately; tags remain source language. Empty/error states offer reset/retry. Skeletons announce loading without focusable fake content.
- Preferences retain drafts on locale switch, protect navigation and make unsaved state visible. Sticky save is above bottom navigation.
- Dialogs trap visible focusable controls, make background inert, support Escape and restore focus. Similar-game navigation retains the original opener.
- Authentication keeps native labels, autocomplete, confirmation mismatch and password visibility control. No external font or UI dependencies.
- Research metrics remain measured development results; registry summary is computed from the API, never invented. Tables scroll within their own region.

## Verification

Required: build, check_i18n, runtime regression, real browser interactions, viewport 375/768/1024/1440, VI/EN + reload, draft protection, modal keyboard, image fallback and reduced motion. Evidence lives in `output/final/ui-20261012/`; see `docs/testing/ui-refresh-20261012.md` for observed results and remaining limits.
