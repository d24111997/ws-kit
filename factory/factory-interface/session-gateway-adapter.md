# Session Gateway Adapter

Adapter này cài đặt port [Session Gateway](../factory-use-case/ports/session-gateway.md). Adapter này nối port đó với hệ thống phiên ngoài ở tầng Infra.

## Trách nhiệm của adapter

| Việc adapter làm | Đầu ra cho use case |
|---|---|
| Mở phiên mới từ prompt đúng agent và đúng thư mục làm việc | Session mới kèm định danh phiên do hệ thống phiên ngoài sinh |
| Nhận diện định danh của phiên vừa mở | Đúng một định danh phiên kèm kết quả mở |
| Đọc thông tin phiên vừa mở đúng một lần, chỉ đọc, và đối chiếu định danh, agent và thư mục với lượt mở | Kết quả đối chiếu |
| Trả kết quả mở và đối chiếu trong cùng một lần gọi của use case | Session kèm định danh phiên và kết quả đối chiếu trong một lần gọi |
| Khôi phục phiên theo `session_id` được đưa | Đúng phiên có `session_id` đã đưa |

## Quy tắc bắt buộc của adapter

- Bên trong adapter gồm các bước mở phiên mới từ prompt đúng agent và thư mục làm việc.
- Nhận diện định danh: adapter chỉ trả định danh do hệ thống phiên ngoài sinh kèm kết quả mở. Adapter không nhận định danh do bên gọi cấp khi mở phiên mới. Adapter cần đúng một định danh. Adapter không đoán định danh từ title hay log. Adapter không chọn dòng đầu hay phiên mới nhất.
- Kiểm tra: adapter đọc thông tin phiên vừa mở đúng một lần, chỉ đọc. Adapter đối chiếu định danh, agent và thư mục với lượt mở.
- Adapter trả kết quả mở và đối chiếu trong cùng một lần gọi của use case.
- Adapter chưa xác minh được phiên thì trả trạng thái chưa xác minh. Adapter không tự mở thêm phiên. Adapter không thay bằng phiên khác.
- Khôi phục chỉ đúng `session_id` được đưa. Adapter không trộn phiên giữa các Task.
