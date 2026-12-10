# Tuần 7 — Kiểm thử workflow và API

**Loại ghi nhận:** backfill đối chiếu mã nguồn hiện tại, lập ngày 10/12/2026. Đây
không phải snapshot lịch sử và không chứng minh các phần dưới đây đã được viết
trong tuần 7. Báo cáo ghi giai đoạn W4–W8 được thực hiện ngày 05/12/2026 theo
xác nhận của sinh viên.

## Bằng chứng kiểm thử hiện tại

Ngày 10/12/2026, chạy:

```powershell
.\.venv312\Scripts\python.exe manage.py test apps.tickets.tests --settings=config.settings.test
```

Kết quả: **16 test passed**, Django system check không có lỗi. Các test bao
gồm quyền xem ticket, gán và chuyển trạng thái, bình luận, giới hạn tệp,
lọc/phân trang, API session/CSRF, thông báo, cache dashboard và xuất Excel.

## Đối chiếu và giới hạn

Đây là kết quả chạy hiện tại, không phải bằng chứng kiểm thử đã diễn ra trong
tuần 7. Repo chưa có báo cáo coverage hoặc bằng chứng đạt ngưỡng coverage 70%;
không ghi nhận code review như một kết quả đã hoàn thành.

## Tham chiếu

- [Bộ test ticket và tác vụ tuần 8](../../apps/tickets/tests.py)
- [Cấu hình test SQLite](../../config/settings/test.py)
