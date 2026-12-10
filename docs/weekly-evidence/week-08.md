# Tuần 8 — Tác vụ nền và tích hợp

**Loại ghi nhận:** backfill đối chiếu mã nguồn hiện tại, lập ngày 10/12/2026. Đây
không phải snapshot lịch sử và không chứng minh các phần dưới đây đã được viết
trong tuần 8. Báo cáo ghi giai đoạn W4–W8 được thực hiện ngày 05/12/2026 theo
xác nhận của sinh viên.

## Bằng chứng trong mã nguồn hiện tại

- Celery được cấu hình với Redis làm broker mặc định; email thay đổi ticket
  được đưa vào hàng đợi sau `transaction.on_commit`.
- Xuất Excel có job trạng thái, tạo file bằng task nền và endpoint tải xuống
  riêng; có lịch Celery Beat dọn các file xuất đã hết hạn.
- Dashboard có cache và invalidation sau commit; logging JSON ghi sự kiện tác
  vụ và kết quả xuất file.
- Bộ test hiện có kiểm tra callback sau commit và chạy task/export trực tiếp;
  các lời gọi hàng đợi được mock trong test.

## Đối chiếu và giới hạn

Chưa có bằng chứng worker Celery/Beat chạy end-to-end với Redis thật, email SMTP
thật. Báo cáo tuần 8 ghi nhận phép đo cục bộ sau khi làm nóng ứng dụng: cache
lạnh median 11,048 ms, cache nóng median 1,381 ms, giảm 87,5% với 10 lượt mỗi
chế độ. Chưa tái chạy phép đo trong lần xác minh này và không có log thô kèm
điều kiện môi trường để kiểm chứng độc lập. Mặc định email là console backend;
cache dùng local memory nếu không cấu hình Redis. Chưa thấy SLA reminder trong
mã nguồn. Không xem các số liệu cục bộ là cam kết production hoặc bằng chứng
worker/Beat đã chạy end-to-end.

## Tham chiếu

- [Tác vụ email, Excel và dọn file](../../apps/tickets/tasks.py)
- [Đưa email vào hàng đợi sau commit](../../apps/tickets/services.py)
- [Cache và tổng hợp dashboard](../../apps/tickets/dashboard.py)
- [Invalidation cache sau commit](../../apps/tickets/signals.py)
- [Cấu hình Celery, Beat, cache và logging](../../config/settings/base.py)
- [Kiểm thử tác vụ tuần 8](../../apps/tickets/tests.py)
