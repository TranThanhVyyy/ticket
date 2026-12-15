# Hướng dẫn đánh giá độc lập TicketDesk

## 1. Thông tin dự án

- Sinh viên: Trần Thanh Vỹ — RS183137
- Đề tài: TicketDesk — hệ thống quản lý yêu cầu hỗ trợ
- Repository: https://github.com/TranThanhVyyy/ticket
- Nhánh chính thức: `main`
- Commit nghiệm thu hiện tại: `5bcd6bb` (merge commit của PR #2)
- Giáo trình tham chiếu: Rainscales Full-stack Python/Django 2026, bản workspace tại `reports/FINAL_SUBMISSION_CURRICULUM/00_DoiChieuGiaoTrinh/`

## 2. Kiến trúc thực tế

Frontend chính thức là Django Template + HTMX. Backend dùng Django/DRF; PostgreSQL là database; Redis làm broker/cache; Celery Worker và Beat xử lý export, email, cleanup và SLA reminder. React chỉ còn trong lịch sử Git, không phải luồng khởi chạy chính thức.

## 3. Khởi chạy và kiểm tra

```powershell
Copy-Item .env.example .env
docker compose up -d --build
docker compose run --rm web python manage.py migrate
python -m pytest -q
python -m coverage report --show-missing
python -m ruff check .
docker compose config
docker compose ps
```

Local SMTP sandbox (không phải provider thật):

```powershell
docker compose -f docker-compose.yml -f docker-compose.smtp.yml up -d
```

Login: `http://127.0.0.1:8000/accounts/login/`; Swagger: `http://127.0.0.1:8000/api/docs/`; Mailpit: `http://127.0.0.1:8025/`.

## 4. Kết quả đã xác minh

- 22/22 pytest PASS trên test settings SQLite.
- Coverage: 84% tổng package `apps`.
- Ruff: PASS; Django check/migrations: PASS.
- Docker Compose: web, PostgreSQL, Redis, Worker, Beat chạy được.
- Mailpit sandbox: task email đã gửi thành công một message; SMTP provider thật chưa chạy.
- PostgreSQL benchmark: 10.000 ticket synthetic trong rollback transaction, EXPLAIN ANALYZE theo report.

## 5. Trạng thái 13 MUST

| ID | Trạng thái | Căn cứ |
|---|---|---|
| ENV-01 | PASS | Docker/DB/Redis/check |
| GIT-01 | PARTIAL | Branch/commit có; PR và review độc lập chưa có |
| W2-01 | PASS | `reports/FINAL_SUBMISSION_CURRICULUM/Tuan_02/Artifacts/Requirements_Analysis.md` |
| W3-01 | PASS | `reports/FINAL_SUBMISSION_CURRICULUM/Tuan_03/Artifacts/System_Design_Artifact.md` |
| W4-01 | PASS | Django models/migrations/tests |
| W4-02 | PASS | Session/RBAC/template tests |
| W5-01 | PASS | PostgreSQL benchmark artifact |
| W5-02 | PASS | Index migration, `select_related` regression test, benchmark |
| W6-01 | PASS | DRF/JWT/permission tests and OpenAPI |
| W7-01 | PARTIAL | Test/coverage/Ruff có; review độc lập còn chờ |
| W8-01 | PASS | Celery/Redis/on_commit/retry + Mailpit sandbox |
| W8-02 | PASS | Export task and Beat schedule |
| W9-01 | PASS | Django Template + HTMX partial/test |

Tỷ lệ theo RTM hiện tại: **11/13 MUST PASS = 84,62%**. Không chuyển GIT-01/W7-01 sang PASS khi chưa có review thật.

## 6. Giới hạn đánh giá

### Cập nhật tuần 9

Giáo trình tuần 9 yêu cầu frontend căn bản bằng Django Template + HTMX. Minh chứng trên nhánh `feat/week-09`:

- `docs/weekly/WEEK_09.md`
- `reports/FINAL_SUBMISSION_CURRICULUM/Tuan_09/Artifacts/WEEK_09_FRONTEND_TRACE.md`
- `reports/FINAL_SUBMISSION_CURRICULUM/Tuan_09/MinhChung/WEEK_09_TEST_EVIDENCE.md`
- `templates/base.html`, `templates/tickets/` và `apps/tickets/static/tickets/css/ticketdesk.css`

Các yêu cầu tuần 9 được đối chiếu từ mã nguồn hiện có; không tự nâng GIT-01 hoặc W7-01 khi chưa có review/approval độc lập.

## Cập nhật workspace tuần 9

Commit ứng viên hiện tại: `dce26ca` trên `feat/week-09`. Workspace đã có 25/25 test PASS, coverage 85% và Ruff 0.17.6 PASS. Minh chứng browser thật nằm trong `reports/FINAL_SUBMISSION_CURRICULUM/Tuan_09/MinhChung/screenshots/`; các ảnh được chụp từ server Django chạy với Docker PostgreSQL và dữ liệu `seed_demo`. PR và review mentor vẫn đang chờ, nên GIT-01/W7-01 giữ PARTIAL.

PR chưa tồn tại; GitHub API không báo PR nào cho cặp branch này. Nhánh mặc định repository hiện là `evidence-verification`, không phải `main`. Việc tạo PR, đổi default branch và approval cần quyền GitHub/mentor ngoài workspace.
