# Session Gateway Adapter

Adapter này nối port [Session Gateway](../factory-use-case/ports/session-gateway.md) với triển khai chi tiết của hệ thống phiên ở tầng Infra.

## Trách nhiệm của adapter

| Việc adapter làm | Đầu ra cho use case |
|---|---|
| Chuyển đổi dữ liệu hai chiều giữa use case và hệ thống phiên ngoài, đổi yêu cầu mở phiên sang cách gọi của hệ thống ngoài và đổi kết quả mở phiên thành Session | Session đúng các trường của Entity cho use case |
| Mở phiên mới từ prompt đúng agent và đúng thư mục làm việc | Session mới kèm định danh phiên do hệ thống phiên sinh |
| Khôi phục phiên theo `session_id` được đưa | Đúng phiên có `session_id` đã đưa |
