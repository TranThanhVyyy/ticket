# Tuần 09 — Frontend căn bản với Django Template + HTMX

## Phạm vi theo giáo trình

HTML ngữ nghĩa, Flexbox/Grid, template kế thừa, giao diện ticket, HTMX tìm kiếm/lọc động, JavaScript cơ bản và responsive. Đầu ra: layout chung, ba màn hình ticket, tìm kiếm động và năm màn hình dùng được.

## Đối chiếu và hoàn thiện thực tế

| Yêu cầu | Minh chứng | Trạng thái |
|---|---|---|
| Template kế thừa/include | `templates/base.html`, `templates/tickets/*.html`, partial table | Hoàn thành |
| Semantic HTML/responsive | `base.html`, `ticketdesk.css`, `meta viewport`, media queries | Hoàn thành |
| Danh sách, chi tiết, tạo ticket | `TicketListView`, `TicketDetailView`, `TicketCreateView` | Hoàn thành |
| HTMX search/filter/pagination | `ticket_list.html`, `ticket_table.html`, `TicketListView` | Hoàn thành, có test |
| Dashboard fetch | `templates/tickets/dashboard.html`, `static/tickets/js/app.js`, `/api/dashboard/` | Hoàn thành, có test |
| Menu mobile và bảng dạng card | `static/tickets/js/app.js`, CSS breakpoint 640px, `data-label` | Hoàn thành, có ảnh thật |
| Dữ liệu review | `management/commands/seed_demo.py` | Hoàn thành, idempotent |

## Kiểm thử

- 25/25 test PASS (22 baseline + 3 test frontend/seed).
- Coverage 85% trên workspace Windows Python 3.12; baseline Linux trước đó 84%.
- Ruff 0.17.6 PASS.
- Django check và migration check PASS.
- Docker PostgreSQL/Redis chạy được; `seed_demo` tạo tài khoản manager, agent, customer, category và ticket thật.

## Minh chứng trình duyệt thật

Playwright đã chụp từ server Django development đang chạy trên Docker PostgreSQL, không dùng ảnh của repository tham khảo:

- `reports/FINAL_SUBMISSION_CURRICULUM/Tuan_09/MinhChung/screenshots/01-ticket-list-desktop.png`
- `reports/FINAL_SUBMISSION_CURRICULUM/Tuan_09/MinhChung/screenshots/02-dashboard-desktop.png`
- `reports/FINAL_SUBMISSION_CURRICULUM/Tuan_09/MinhChung/screenshots/03-htmx-search-desktop.png`
- `reports/FINAL_SUBMISSION_CURRICULUM/Tuan_09/MinhChung/screenshots/04-ticket-list-mobile.png`
- `reports/FINAL_SUBMISSION_CURRICULUM/Tuan_09/MinhChung/screenshots/05-mobile-menu-open.png`

## Kết quả và bước tiếp theo

Commit triển khai: `dce26ca` trên `feat/week-09`. PR, GitHub Actions và mentor review/approval độc lập vẫn cần thực hiện trước khi merge. Tuần 10 dự kiến tập trung Docker và CI/CD.
