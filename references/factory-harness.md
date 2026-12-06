# Factory Z — Harness và Adapter

**Harness** là công cụ mở và chạy phiên. **Adapter** là lớp tích hợp mà Factory Z dùng để gọi Harness. ORI chỉ dùng Adapter đã cấu hình cho Harness đang chạy. Không tự tìm cách mở phiên ngoài Adapter.

## Năng lực bắt buộc

| Năng lực | Adapter phải làm | Không được làm |
|---|---|---|
| `open` | Mở một phiên độc lập từ Stage Brief, đúng agent và workspace. Gắn dấu hiệu neo `dispatch_ref` để đối chiếu. | Tự đổi agent hoặc Route, resume phiên cũ, hoặc mở thêm phiên. |
| `identify` | Lấy đúng một Session ID chính xác do Harness sinh. Không nhận ID do bên gọi cung cấp. | Đoán từ tiêu đề hoặc log. Chọn dòng đầu, phiên mới nhất hoặc cắt output để đoán ID. |
| `inspect` | Đọc metadata một lần, chỉ đọc. Đối chiếu ID, agent, workspace và dấu hiệu neo `dispatch_ref`. | Đọc transcript, messages hay output của tool. Gọi lần hai hoặc dùng đường đọc khác với đường đã khai báo. |

Chỉ dùng bàn giao tự động nếu Adapter có đủ ba năng lực trước khi mở phiên. Adapter có thể gọi Harness nhiều lần, nhưng phải trả kết quả mở và xác minh trong cùng một lần gọi từ ORI. `open`, `identify` và `inspect` là tên năng lực, không phải tên lệnh bắt buộc.

## Giới hạn khi vận hành

- Chạy ở foreground và giới hạn output. Không chạy nền, chuyển hướng output hoặc chờ cố định. Không poll hoặc wake sau dispatch.
- Không dùng cờ bỏ qua kiểm tra của Harness.
- Nếu biết trước thiếu bất kỳ năng lực nào, báo `manual-required`. Không gọi Adapter để mở phiên.
- Sau khi gọi, chỉ công nhận thành công nếu Adapter trả `session-verified` kèm đúng một Session ID. Thiếu ID, nhiều ID, phiên chưa sẵn sàng hoặc metadata lệch đều không phải thành công.
- Nếu không xác minh được, dừng. Không thử lại, mở thêm phiên hoặc tự đổi Route hay phạm vi. Chỉ đề nghị mở thủ công khi chắc chắn chưa có phiên.

## Danh sách Adapter

Danh sách này chỉ trỏ đến tài liệu trong kit. ORI vẫn phải kiểm tra năng lực của Adapter trên Harness đang chạy.

- [OpenCode](../skills/factory-handoff/references/opencode.md) — hướng dẫn gọi và đọc kết quả Adapter.
