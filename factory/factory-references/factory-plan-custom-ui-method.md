# Phương pháp UI — nguyên tắc cho stage giao diện

> **Phạm vi: dùng trong skill `factory-plan-custom` và Rei. Tên gọi và phạm vi chốt ở T-271; nội dung rà soát ở T-270 cùng chủ sở hữu.**

> Factory Rei đọc file này. Đây là nguyên tắc, không phải skill bắt buộc.

## Component

- Mỗi component một trách nhiệm. Tách container và presentation khi component lớn.
- Dùng component có sẵn của repo trước khi viết mới.
- Props rõ ràng, không truyền object mơ hồ.
- Không để logic dữ liệu trong component trình bày.

## Layout

- Dùng design token của repo: màu, khoảng cách, bo góc, bóng, typography. Không hardcode giá trị.
- Layout theo hệ thống lưới của repo. Giữ nhịp khoảng cách nhất quán.
- Responsive theo breakpoint đã khai. Mobile kiểm ít nhất một lần.
- Không dùng màu hoặc hiệu ứng trang trí không có trong design system.

## State

- Có loading, empty và error state khi dữ liệu có thể chậm hoặc lỗi.
- Mock data phản ánh đúng shape API dự kiến.
- Không gọi API thật trong stage giao diện.
- Text hiển thị đi qua i18n của repo.

## Accessibility

- Mọi control có label hoặc tên truy cập.
- Điều hướng bằng bàn phím cho luồng chính.
- Tương phản đủ theo WCAG AA.
- Không dùng màu làm tín hiệu duy nhất.
- Ảnh có alt phù hợp. Icon-only button có tên truy cập.
- Đọc chi tiết ở `factory-rei-accessibility-checklist.md` khi có UI.

## Tránh

- Giao diện AI chung chung: gradient tím, bóng lớn, icon rời rạc.
- Bố cục sao chép nguyên một trang mẫu không khớp nghiệp vụ.
- Hiệu ứng chuyển động không cần thiết.
- Component khổng lồ trên 150 dòng.
