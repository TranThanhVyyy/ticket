# TicketDesk

TicketDesk là hệ thống quản lý yêu cầu hỗ trợ nội bộ dùng Django Template + HTMX.

## Công nghệ

- Python 3.12
- Django 5.2
- Django REST Framework 3.16
- PostgreSQL 16
- Redis 7
- Celery Worker và Celery Beat
- HTMX và HTML/CSS/JavaScript tối thiểu
- Docker Compose
- JWT access/refresh để hỗ trợ REST API

## Chức năng

- Đăng nhập/đăng xuất bằng Django Session.
- Ba vai trò Customer, Agent và Manager.
- Tạo, xem, sửa, xóa, tìm kiếm, lọc và phân trang ticket.
- Gán ticket, chuyển trạng thái, đóng ticket.
- Bình luận và đính kèm tệp tối đa 5 MB.
- Dashboard thống kê.
- Xuất Excel chạy nền.
- Email thông báo khi ticket thay đổi.
- SLA reminder quét ticket mới quá 3 ngày mỗi ngày.
- Cache dashboard và JSON logging.

## Khởi chạy local

```powershell
py -3.12 -m venv .venv312
.\.venv312\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python manage.py migrate
python manage.py runserver
```

Mở `http://127.0.0.1:8000/accounts/login/`.

## Khởi chạy Docker Compose

```powershell
Copy-Item .env.example .env
docker compose up -d --build
docker compose run --rm web python manage.py migrate
```

Các service:

- web: `http://127.0.0.1:8000`
- db: PostgreSQL 16
- redis: Redis 7
- worker: Celery worker
- beat: Celery Beat

## Kiểm thử

```powershell
python manage.py test apps.tickets.tests --settings=config.settings.test
coverage run --source=apps manage.py test apps.tickets.tests --settings=config.settings.test
coverage report --show-missing
ruff check .
docker compose config
docker compose ps
```

API Swagger: `http://127.0.0.1:8000/api/docs/`

## Cấu trúc chính

- `apps/accounts/`: tài khoản, vai trò, đăng nhập.
- `apps/tickets/`: model, view, API, task, dashboard, test.
- `templates/`: Django Template server-rendered.
- `apps/tickets/static/tickets/`: CSS tĩnh.
- `tools/benchmark_postgresql.py`: benchmark PostgreSQL 10.000 ticket bằng rollback.

## React và lịch sử kiến trúc

Phiên bản trước từng có React frontend. React đã được loại khỏi luồng chính thức
theo yêu cầu Django Template + HTMX. Không xóa lịch sử Git; các commit React
vẫn có thể xem trong lịch sử repository.

## Cấu hình bảo mật

Không commit `.env`, token, mật khẩu SMTP hoặc khóa bí mật. Chỉ commit
`.env.example` với giá trị giả. `SECRET_KEY`, database và Redis đều lấy qua biến
môi trường.
