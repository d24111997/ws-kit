# Session Gateway

Port này do [skill mở phiên của ORI](../skills/factory-ori-open-session/SKILL.md), [skill tạo phiên mới](../skills/factory-session-create-new/SKILL.md) và [skill khôi phục phiên](../skills/factory-session-resume/SKILL.md) cần và sở hữu. Port này phục vụ [Phiên](../../factory-entity/session.md) và [Task](../../factory-entity/task.md).

Use case gọi qua port này; tầng Adapter cài đặt port; binding cụ thể ở tầng Infra cung cấp cài đặt lúc wiring.

Việc nhận diện định danh và kiểm tra thông tin phiên là việc nội bộ của adapter, không phải thao tác riêng của port.

## Thao tác

| Thao tác | Đầu vào | Đầu ra |
|---|---|---|
| `open_session` | Prompt mở phiên, agent yêu cầu và thư mục làm việc suy từ `repo` + `branch` của Task | Session mới đúng agent và đúng thư mục làm việc, kèm định danh phiên do hệ thống phiên sinh và kết quả đối chiếu, trong một lần gọi |
| `resume_session` | `session_id` đã lưu trong bản ghi phiên | Phiên đã khôi phục đúng `session_id` đã đưa |

## Quy tắc phía bên gọi

- Bên gọi giữ `session_id` trong bản ghi phiên của Task.
- Bên gọi không tự đoán phiên.
