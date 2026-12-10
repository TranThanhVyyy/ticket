# Tuần 5 — ORM và tổng hợp dashboard

**Loại ghi nhận:** backfill đối chiếu mã nguồn hiện tại, lập ngày 10/12/2026. Đây
không phải snapshot lịch sử và không chứng minh các phần dưới đây đã được viết
trong tuần 5. Báo cáo ghi giai đoạn W4–W8 được thực hiện ngày 05/12/2026 theo
xác nhận của sinh viên.

## Bằng chứng trong mã nguồn hiện tại

- Truy vấn ticket dùng `select_related` cho các quan hệ đơn; API dùng thêm
  `prefetch_related` cho bình luận và tệp đính kèm.
- Dashboard tổng hợp tổng số ticket theo trạng thái và nhóm ticket theo người
  phụ trách bằng ORM aggregation.
- Cấu hình ứng dụng khai báo PostgreSQL làm cơ sở dữ liệu mặc định.

## Đối chiếu và giới hạn

Báo cáo tuần 8 có ghi phép đo cục bộ cache lạnh/nóng, nhưng chưa có kết quả
thô kèm môi trường để tái lập trong repo. Chưa có bằng chứng về bộ dữ liệu
10.000 ticket, `EXPLAIN` hoặc số lượng query trước–sau theo yêu cầu tuần 5.
Cấu hình PostgreSQL không tự chứng minh phép đo đã chạy trên PostgreSQL; bộ
test hiện tại dùng SQLite riêng.

## Tham chiếu

- [Queryset và lọc ticket](../../apps/tickets/views.py)
- [Queryset API và tối ưu quan hệ](../../apps/tickets/api/views.py)
- [Tổng hợp dashboard](../../apps/tickets/dashboard.py)
- [Cấu hình cơ sở dữ liệu](../../config/settings/base.py)
- [Công cụ đo cache dashboard](../../tools/benchmark_dashboard.py)
