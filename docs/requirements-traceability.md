# Requirements Traceability Matrix — TicketDesk

Nguồn: giáo trình lưu tại `reports/internship/00_KiemToan/Giao_trinh.txt`,
sử dụng nội dung giáo trình Full-stack Python/Django Rainscales 2026.

| Requirement ID | Tuần | Nội dung bắt buộc | Phân loại | Hiện trạng | Công việc cần làm | Minh chứng |
|---|---:|---|---|---|---|---|
| ENV-01 | 0/1 | Python 3.12, Git, Docker, PostgreSQL, Redis, VS Code | MUST | Một phần đã kiểm chứng | Ghi log Docker/PostgreSQL/Redis và tool | Compose/README |
| GIT-01 | 1 | Repo GitHub, branch, commit/PR theo quy trình | MUST | Đã có repo/branch/commit; review PR còn chờ | Tạo PR và bảo vệ main | GitHub |
| PY-01 | 1 | Python cơ bản, terminal, logging, exception | MUST | Cần xác minh quá trình học | Ghi thời gian và bài tập thực tế | Nhật ký |
| W2-01 | 2 | Stakeholder, user story, GWT, MoSCoW | MUST | Tài liệu cũ có GWT; artifact riêng còn thiếu | Tách User Story/MoSCoW/Use Case | reports |
| W3-01 | 3 | ERD, API spec, wireframe, ADR | MUST | Models/API có; ERD/wireframe/ADR chưa đầy đủ | Tạo artifact thiết kế | ERD/API |
| W4-01 | 4 | Custom User, Django model, migration, admin | MUST | Hoàn thành | Tests/models/migrations | 17 tests |
| W4-02 | 4 | CRUD Ticket, form, login/logout, RBAC | MUST | Hoàn thành mã nguồn; chuyển HTMX đang làm | HTMX template và browser test | Django templates |
| W5-01 | 5 | PostgreSQL, ORM, filter/aggregate | MUST | PostgreSQL và ORM hoạt động | Benchmark 10.000 và EXPLAIN | Cần thực hiện |
| W5-02 | 5 | N+1, index, transaction | MUST | Một phần triển khai | Đo before/after và ghi evidence | Cần thực hiện |
| W6-01 | 6 | DRF, JWT, permission, phân trang/filter | MUST | Hoàn thành code | Test JWT/IDOR | 17 tests + Swagger |
| W6-02 | 6 | Swagger/OpenAPI và collection API | MUST | Swagger đã có | Kiểm tra bộ test API/Postman/Bruno | docs/openapi |
| W7-01 | 7 | pytest/test, coverage, Ruff, review | MUST | 22 tests, coverage 84%, Ruff pass; independent review pending | Gửi PR và hoàn tất review độc lập | Coverage report, review checklist |
| W8-01 | 8 | Celery, Redis, retry, on_commit | MUST | Compose worker đã chạy và export/email thực | Chứng minh retry và log | Worker logs |
| W8-02 | 8 | Excel chạy nền | MUST | Hoàn thành kiểm chứng Compose | Giữ minh chứng task/file | Worker log/job |
| W8-03 | 8 | Celery Beat theo lịch | MUST | Đã chạy local/Compose; còn thiếu lịch SLA | Bổ sung lịch nhắc và test | Beat log |
| W8-04 | 8 | Dashboard cache/JSON logging | MUST | Hoàn thành code/test | Đo trước/sau cache PostgreSQL/Redis | Benchmark |
| W8-05 | 8 | File attachment 5 MB | MUST | Hoàn thành | Browser test | tests |
| W9-01 | 9 | Django template, HTMX thay SPA | MUST | Đang chuyển đổi | Hoàn thành toàn bộ giao diện chính thức | Templates |
| W10-01 | 10 | Docker Compose và CI/CD | SHOULD/MUST theo kỳ rút gọn | Compose/CI file có; CI GitHub cần check run | Chạy GitHub Actions | GitHub Actions |
| W11-01 | 11 | Deploy/VPS/Nginx/HTTPS/Sentry/backup | SHOULD nếu rút gọn 8 tuần | Chưa triển khai ngoài workspace | Hỏi quyền tài nguyên | Cần sinh viên |
| W12-01 | 12 | Demo production và bảo vệ | MUST | Demo local mới có | Public demo nếu được cấp | Local/Compose |
