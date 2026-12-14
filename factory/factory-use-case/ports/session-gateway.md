# Session Gateway

Port này quy định các năng lực về quản lý session - [Phiên](../../factory-entity/session.md) - như mở session, resume 1 phiên đã có. 

## Thao tác

| Thao tác | Đầu vào | Đầu ra |
|---|---|---|
| `open_session` | Prompt mở phiên, agent yêu cầu và thư mục làm việc suy từ `repo` + `branch` của Task | Session mới đúng agent và đúng thư mục làm việc |
| `resume_session` | `session_id` đã lưu trong bản ghi phiên | Phiên đã khôi phục đúng `session_id` đã đưa |

## Quy tắc phía bên gọi

- Bên gọi giữ `session_id` trong bản ghi phiên của Task.
- Bên gọi không tự đoán phiên.
