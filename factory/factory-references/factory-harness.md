# Factory — Harness và Adapter

> **Phạm vi: phần năng lực bắt buộc là hợp đồng với harness. Phần adapter là cài đặt của bản đang chạy — thay ở T-270.**

**Harness** là công cụ mở và chạy phiên. **Adapter** là lớp tích hợp để Factory gọi Harness. ORI chỉ dùng Adapter đã cấu hình cho Harness đang chạy. Không tự tìm cách mở phiên ngoài Adapter.

## Năng lực bắt buộc

| Năng lực | Adapter phải làm | Không được làm |
|---|---|---|
| `open` | Mở một phiên độc lập từ Stage Brief, đúng agent và workspace. Gắn `dispatch_ref` để đối chiếu. | Tự đổi agent hoặc route, resume phiên cũ, mở thêm phiên. |
| `identify` | Lấy đúng một Session ID do Harness sinh. Không nhận ID do bên gọi cung cấp. | Đoán từ tiêu đề hoặc log. Chọn dòng đầu, phiên mới nhất hoặc cắt output để đoán ID. |
| `inspect` | Đọc metadata một lần, chỉ đọc. Đối chiếu ID, agent, workspace và `dispatch_ref`. | Đọc transcript, messages hay output của tool. Gọi lần hai hoặc dùng đường đọc khác. |

Chỉ dùng bàn giao tự động khi Adapter có đủ ba năng lực trước khi mở phiên. Adapter có thể gọi Harness nhiều lần, nhưng phải trả kết quả mở và xác minh trong cùng một lần gọi từ ORI. Ba tên trên là năng lực, không phải tên lệnh bắt buộc.

## Giới hạn khi vận hành

- Chạy foreground và giới hạn output. Không chạy nền, không chuyển hướng output, không chờ cố định. Không poll hoặc wake sau dispatch.
- Không dùng cờ bỏ qua kiểm tra của Harness.
- Biết trước thiếu năng lực thì báo `manual-required`. Không gọi Adapter để mở phiên.
- Sau khi gọi, chỉ công nhận thành công nếu Adapter trả `session-verified` kèm đúng một Session ID. Thiếu ID, nhiều ID, phiên chưa sẵn sàng hoặc metadata lệch đều không phải thành công.
- Không xác minh được thì dừng. Không thử lại, không mở thêm phiên, không tự đổi route hay phạm vi. Chỉ đề nghị mở thủ công khi chắc chắn chưa có phiên.

## Adapter

- [Adapter OpenCode](../factory-skills/factory-ori-handoff/factory-references/factory-opencode-adapter.md) — hướng dẫn gọi và đọc kết quả.

ORI vẫn phải kiểm năng lực của Adapter trên Harness đang chạy.
