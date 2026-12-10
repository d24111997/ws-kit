# Phương pháp phụ trợ

> **Phạm vi: chưa có chủ sở hữu dùng (file mồ côi). Xử lý ở T-270: gắn chủ sở hữu hoặc xoá.**

> Ghi ngắn các phương pháp không bắt buộc thành skill. Dùng khi cần.

## Debug

1. Tái hiện lỗi.
2. Đọc log, console và network.
3. So sánh thực tế với kỳ vọng.
4. Xác định tầng gây lỗi: dữ liệu, logic, giao diện hay cấu hình.
5. Viết test tái hiện trước khi sửa.
6. Sửa nguyên nhân gốc, không che triệu chứng.
7. Chạy lại test và kiểm hồi quy.

## Thiết kế API

- Tên tài nguyên rõ, ổn định.
- Request và response có schema.
- Lỗi có mã và thông điệp.
- Không trả dữ liệu thừa.
- Phân trang, lọc và sắp xếp nhất quán.
- Thay đổi phá vỡ tương thích thì tạo version.

## Spec trước khi code

- Ghi mục tiêu, phạm vi, AC.
- Ghi ví dụ đầu vào và đầu ra.
- Ghi điều không làm.
- Chốt với người làm trước khi build.

## Chia việc

- Mỗi việc một kết quả quan sát được.
- Việc nhỏ hơn một ngày.
- Việc sau không phụ thuộc việc chưa xong.
- Ghi rõ điều kiện hoàn thành.
