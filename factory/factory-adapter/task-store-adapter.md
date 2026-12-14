# Task Store Adapter

Adapter này cài đặt port [Task Store](../factory-use-case/ports/task-store.md). Adapter này nối port đó với nơi lưu Task và artifact gắn với Task ở tầng Infra.

## Trách nhiệm của adapter

| Việc adapter làm | Đầu ra cho use case |
|---|---|
| Đổi dữ liệu của use case sang dạng lưu ngoài và đổi lại | Task với các trường của Task |
| Tạo Task | Task đã tạo kèm mã Task do store cấp |
| Sửa đúng một trường của Task thành một lần ghi | Task sau khi sửa |
| Ghi quyết định của Task | Quyết định đã ghi kèm số thứ tự do store cấp |
| Đọc quyết định của Task | Danh sách quyết định của Task |
| Ghi artifact của Task thành một bản mới và giữ các bản cũ | Artifact đã ghi kèm số phiên bản (`rev`) do store cấp |
| Đọc artifact của Task theo tên; không chỉ định `rev` thì lấy bản mới nhất | Nội dung artifact và số phiên bản đã đọc |
| Liệt kê artifact của Task theo tên và `rev` | Danh sách artifact của Task theo tên và số phiên bản (`rev`) |

## Quy tắc bắt buộc của adapter

- Adapter đổi DTO của use case sang dạng lưu ngoài và đổi lại, giữ đủ trường của Entity.
- Mã Task và số thứ tự quyết định do store cấp.
- Mỗi thao tác sửa đúng một trường thành một lần ghi.
- Adapter trả lỗi phía lưu trữ về mức use case. Adapter không tự sửa nội dung thay người hành động.
- Quyết định đã ghi giữ nguyên số thứ tự do store cấp.
- Mỗi lần ghi artifact tạo một bản mới và giữ các bản cũ. Số phiên bản (`rev`) do store cấp.
- Tên artifact giữ nguyên như tên sản phẩm của Task, ví dụ `plan.md`.
