# Tuần 4 — Nền tảng TicketDesk và luồng ticket

**Loại ghi nhận:** backfill đối chiếu mã nguồn hiện tại, lập ngày 10/12/2026. Đây
không phải snapshot lịch sử và không chứng minh các phần dưới đây đã được viết
trong tuần 4. Báo cáo ghi giai đoạn W4–W8 được thực hiện ngày 05/12/2026 theo
xác nhận của sinh viên.

## Bằng chứng trong mã nguồn hiện tại

- Mô hình người dùng có các vai trò khách hàng, nhân viên hỗ trợ và quản lý;
  các mô hình ticket, danh mục, bình luận và tệp đính kèm được định nghĩa.
- Giao diện backend có luồng tạo, xem, cập nhật, xóa, bình luận, đính kèm, gán,
  xử lý và đóng ticket; quyền thao tác được kiểm tra theo vai trò.
- Form đính kèm giới hạn định dạng và dung lượng tối đa 5 MB.

## Đối chiếu và giới hạn

Đây là bằng chứng về trạng thái mã nguồn hiện tại, không phải nhật ký làm việc
được tạo trong tuần 4. Không có snapshot hoặc commit lịch sử để xác minh thời
điểm tạo từng phần. Giao diện hiện có dùng React kết hợp backend Django/DRF;
đây là phần mở rộng khác với hướng Django template nếu giáo trình yêu cầu stack
đó.

## Tham chiếu

- [Mô hình ticket](../../apps/tickets/models.py)
- [Mô hình vai trò](../../apps/accounts/models.py)
- [Form nghiệp vụ và kiểm tra tệp](../../apps/tickets/forms.py)
- [Luồng xử lý ticket](../../apps/tickets/views.py)
