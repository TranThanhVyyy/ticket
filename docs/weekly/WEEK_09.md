# Tuần 09 — Frontend căn bản với Django Template + HTMX

## Phạm vi theo giáo trình

Tuần 9 yêu cầu HTML ngữ nghĩa, Flexbox/Grid, template kế thừa, giao diện ticket, HTMX cho tìm kiếm/lọc động, JavaScript cơ bản và responsive. Đầu ra là layout chung, ba màn hình ticket, tìm kiếm động và năm màn hình dùng được.

## Đối chiếu triển khai thực tế

| Yêu cầu | Minh chứng | Trạng thái |
|---|---|---|
| Template kế thừa/include | `templates/base.html`, `templates/tickets/*.html`, partial table | Đã hoàn thành |
| Layout ngữ nghĩa/responsive | `base.html`, `apps/tickets/static/tickets/css/ticketdesk.css` | Đã hoàn thành |
| Danh sách, chi tiết, tạo ticket | `TicketListView`, `TicketDetailView`, `TicketCreateView` và templates tương ứng | Đã hoàn thành |
| HTMX tìm kiếm/lọc/pagination | `ticket_list.html`, `partials/ticket_table.html`, `TicketListView.get_template_names()` | Đã hoàn thành, có test |
| CSRF cho HTMX | `base.html` bắt sự kiện `htmx:configRequest` | Đã hoàn thành |
| JavaScript cơ bản | cấu hình CSRF HTMX; API DRF sẵn có để gọi bằng fetch | Đã hoàn thành trong phạm vi template |
| Năm màn hình | login, list, detail, create/update form, dashboard | Đã hoàn thành |

## Kiểm thử và minh chứng

- Test suite: 25/25 PASS (22 baseline + 3 kiểm thử frontend/seed mới).
- Coverage: 85% trong môi trường Windows Python 3.12; pipeline Linux trước đó đạt 84% baseline.
- Ruff: 0.17.6 PASS.
- Test `test_htmx_filter_returns_ticket_table_partial_only` xác nhận request HTMX trả partial, không trả toàn bộ layout.
- Kiểm tra thủ công mã nguồn xác nhận `meta viewport`, media queries, Flexbox/Grid và semantic landmarks.
- Ảnh chụp thật từ server dev Docker với dữ liệu PostgreSQL đã seed: `reports/FINAL_SUBMISSION_CURRICULUM/Tuan_09/MinhChung/screenshots/` (desktop dashboard, danh sách, HTMX search và mobile menu).

## Kết quả, hạn chế và kế hoạch

Không phát sinh chức năng mới trong tuần này; tuần 9 ghi nhận và kiểm thử phần giao diện đã chuyển sang Template + HTMX từ các giai đoạn trước. Chưa có ảnh chụp trình duyệt độc lập trong workspace nên không bịa ảnh; reviewer có thể chạy `docker compose` và kiểm tra các URL trong `apps/tickets/urls.py`. Tuần 10 dự kiến tập trung Docker và CI/CD theo giáo trình.
