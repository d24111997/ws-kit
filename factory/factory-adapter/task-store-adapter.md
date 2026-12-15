# Task Store Adapter

Adapter này cài đặt port [Task Store](../factory-use-case/ports/task-store.md). Adapter này nối port đó với nơi lưu Task, artifact gắn với Task và lượt chạy test của Task ở tầng Infra.

## Trách nhiệm của adapter

| Việc adapter làm | Đầu ra cho use case |
|---|---|
| Chuyển đổi dữ liệu hai chiều giữa use case và nơi lưu ngoài, đổi các trường của Entity sang dạng lưu ngoài và đổi lại | Mọi thao tác của port đều nhận và trả dữ liệu đúng các trường của Entity |
| Đọc Task theo mã | Task với các trường của Task |
| Tạo Task | Task đã tạo kèm mã Task do store cấp |
| Sửa một trường của Task | Task sau khi sửa |
| Ghi quyết định của Task | Quyết định đã ghi kèm số thứ tự do store cấp |
| Đọc quyết định của Task | Danh sách quyết định của Task |
| Ghi artifact của Task thành một bản mới và giữ các bản cũ | Artifact đã ghi kèm số phiên bản (`rev`) do store cấp |
| Đọc artifact của Task theo tên; không chỉ định `rev` thì lấy bản mới nhất | Nội dung artifact và số phiên bản đã đọc |
| Liệt kê artifact của Task theo tên và `rev` | Danh sách artifact của Task theo tên và số phiên bản (`rev`) |
| Kiểm trùng lượt chạy test theo mã nội dung và phạm vi bao phủ | Kết quả lượt chạy trùng theo mã nội dung nếu có |
| Ghi lượt chạy test thật thành lượt mới ngay | Lượt chạy đã ghi cho Task |
| Đọc các lượt chạy test gần nhất của Task | Danh sách lượt chạy gần nhất, lượt mới nhất đứng trước |
