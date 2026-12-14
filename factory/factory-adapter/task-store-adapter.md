# Task Store Adapter

Adapter này cài đặt port [Task Store](../factory-use-case/ports/task-store.md). Adapter này nối port đó với nơi lưu Task, artifact gắn với Task và lượt chạy test của Task ở tầng Infra.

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
| Tính hoặc kiểm mã nội dung theo nội dung thật của lượt sắp chạy, rồi kiểm trùng theo mã nội dung và phạm vi bao phủ | Kết quả lượt chạy trùng theo mã nội dung nếu có |
| Ghi lượt chạy test thật thành lượt mới ngay | Lượt chạy đã ghi cho Task |
| Đọc các lượt chạy test gần nhất của Task | Danh sách lượt chạy gần nhất, lượt mới nhất đứng trước |

## Quy tắc bắt buộc của adapter

- Adapter đổi DTO của use case sang dạng lưu ngoài và đổi lại, giữ đủ trường của Entity.
- Mã Task và số thứ tự quyết định do store cấp.
- Mỗi thao tác sửa đúng một trường thành một lần ghi.
- Adapter trả lỗi phía lưu trữ về mức use case. Adapter không tự sửa nội dung thay người hành động.
- Quyết định đã ghi giữ nguyên số thứ tự do store cấp.
- Mỗi lần ghi artifact tạo một bản mới và giữ các bản cũ. Số phiên bản (`rev`) do store cấp.
- Tên artifact giữ nguyên như tên sản phẩm của Task, ví dụ `plan.md`.
- Adapter tính hoặc kiểm mã nội dung theo nội dung thật của lượt sắp chạy. Adapter kiểm trùng theo mã nội dung và phạm vi bao phủ trước khi use case quyết định chạy.
- Lượt trùng có kết quả `pass` cùng mã nội dung thì adapter báo trùng để use case không chạy và không ghi. Adapter không ghi lượt trùng.
- Lượt trùng có kết quả `fail` thì adapter không dùng kết quả trùng để bỏ qua lần chạy mới.
- Adapter ghi lượt chạy thật thành lượt mới ngay. Adapter ghi trùng y hệt lượt đã có thì không tạo bản mới.
