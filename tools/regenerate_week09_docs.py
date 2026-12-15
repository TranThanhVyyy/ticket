from pathlib import Path

from docx import Document

root = Path("reports/FINAL_SUBMISSION_CURRICULUM/Tuan_09")


def write_doc(path, title, sections):
    document = Document()
    document.add_heading(title, 0)
    document.add_paragraph("Sinh viên: Trần Thanh Vỹ | Mã thực tập: RS183137 | Đề tài: TicketDesk")
    for heading, text in sections:
        document.add_heading(heading, 1)
        document.add_paragraph(text)
    document.save(root / path)


write_doc(
    "TranThanhVy - Bao cao - Tuan 09.docx",
    "BÁO CÁO THỰC TẬP — TUẦN 09",
    [
        ("1. Chủ đề và mục tiêu", "Frontend căn bản theo giáo trình: giao diện dùng Django Template + HTMX, không dùng SPA."),
        ("2. Kiến thức và thực hành", "HTML ngữ nghĩa, template kế thừa/include, Flexbox/Grid, responsive CSS, HTMX search/filter/partial, CSRF và JavaScript fetch."),
        ("3. Công việc thực tế", "Bổ sung seed_demo idempotent, dashboard fetch cập nhật số liệu, menu mobile, bảng ticket dạng card trên điện thoại, custom template utilities và kiểm thử frontend."),
        ("4. Kiểm thử", "25/25 test PASS; coverage 85% trên workspace Windows Python 3.12; Ruff 0.17.6 PASS; Django check PASS; migration check PASS."),
        ("5. Minh chứng thật", "Đã chạy server Django development trong Docker với PostgreSQL và dữ liệu seed thực tế. Playwright đã chụp 5 ảnh tại MinhChung/screenshots: danh sách desktop, dashboard, HTMX search, danh sách mobile và menu mobile mở."),
        ("6. Sản phẩm và đánh giá", "Commit 606fe87 trên nhánh feat/week-09. Các yêu cầu tuần 9 được đối chiếu bằng mã nguồn, test và ảnh chụp thật; không dùng ảnh demo từ repository tham khảo."),
        ("7. Khó khăn và kế hoạch", "Sửa khác biệt responsive và bổ sung fetch sau khi đối chiếu repository tham khảo. Tuần 10 tiếp tục Docker và CI/CD; PR và review độc lập vẫn cần mentor thực hiện."),
    ],
)

write_doc(
    "TranThanhVy - NKCV - Tuan 09.docx",
    "NHẬT KÝ CÔNG VIỆC — TUẦN 09",
    [
        ("Công việc", "Đọc yêu cầu tuần 9, đối chiếu repository tham khảo, kiểm tra các màn hình TicketDesk và xác định thiếu seed data, fetch dashboard, mobile interaction và test."),
        ("Thực hiện", "Triển khai các phần còn thiếu trên nhánh feat/week-09; chạy Docker PostgreSQL, migrate, seed_demo và server development."),
        ("Minh chứng", "25/25 test PASS, coverage 85%, Ruff 0.17.6 PASS; 5 ảnh Playwright được lưu trong reports/FINAL_SUBMISSION_CURRICULUM/Tuan_09/MinhChung/screenshots/."),
        ("Kết quả", "Commit 606fe87 đã push lên GitHub. Không giả mạo review, approval hoặc ảnh chụp."),
        ("Tiếp theo", "Tạo PR vào main, chờ CI và mentor review độc lập trước khi tích hợp."),
    ],
)
