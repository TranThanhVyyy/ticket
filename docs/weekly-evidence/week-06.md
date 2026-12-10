# Tuần 6 — REST API và xác thực

**Loại ghi nhận:** backfill đối chiếu mã nguồn hiện tại, lập ngày 10/12/2026. Đây
không phải snapshot lịch sử và không chứng minh các phần dưới đây đã được viết
trong tuần 6. Báo cáo ghi giai đoạn W4–W8 được thực hiện ngày 05/12/2026 theo
xác nhận của sinh viên.

## Bằng chứng trong mã nguồn hiện tại

- API có các endpoint cho ticket, danh mục, nhân viên, dashboard và yêu cầu
  xuất Excel; ticket hỗ trợ lọc, phân trang, bình luận, đính kèm, gán và đổi
  trạng thái.
- Quyền API được giới hạn theo vai trò; khách hàng chỉ truy vấn ticket của
  chính mình.
- Đăng nhập API dùng session và CSRF, không dùng JWT. Bộ test hiện có kiểm tra
  cookie CSRF và quyền truy cập dữ liệu ticket.

## Đối chiếu và giới hạn

Frontend hiện tại là React gọi Django REST Framework. Đây là phần mở rộng khác
với hướng giao diện Django template nếu giáo trình yêu cầu. Repo hiện không có
Postman collection hoặc log chạy kiểm thử tích hợp độc lập; không suy diễn rằng
đã có các minh chứng đó.

## Tham chiếu

- [Định tuyến API](../../apps/tickets/api_urls.py)
- [ViewSet và endpoint API](../../apps/tickets/api/views.py)
- [Quyền theo vai trò](../../apps/tickets/api/permissions.py)
- [Đăng nhập session và CSRF](../../apps/accounts/api.py)
- [Bộ test workflow/API](../../apps/tickets/tests.py)
