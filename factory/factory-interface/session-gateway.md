# Session Gateway

Session Gateway là interface quản lý cổng tới hệ thống phiên của [Harness](../factory-entity/harness.md) ở tầng Infra. Interface này mô tả việc gì tầng Infra phải làm cho Use Case quản lý [phiên](../factory-entity/session.md). Các Use Case cần Session Gateway gồm [skill mở phiên của ORI](../factory-use-case/skills/factory-ori-open-session/SKILL.md) và [skill quản lý phiên](../factory-use-case/skills/factory-session-management/SKILL.md) dùng chung cho ORI và Jack.

Factory yêu cầu Harness, qua Session Gateway, đáp ứng các năng lực sau. Tên dưới đây là tên năng lực, không phải tên lệnh bắt buộc.

## Năng lực

| Năng lực | Đầu vào | Session Gateway phải làm và đầu ra |
|---|---|---|
| `open` | Prompt mở phiên, agent yêu cầu và thư mục làm việc suy từ `repo` + `branch` của Task | Mở một phiên mới từ prompt, đúng agent và đúng thư mục làm việc. Đầu ra là kết quả mở phiên mới |
| `identify` | Kết quả mở phiên | Trả Session ID do Harness sinh kèm kết quả mở. Không nhận ID do bên gọi cung cấp |
| `inspect` | Session ID của phiên vừa mở | Đọc metadata của phiên vừa mở đúng một lần, chỉ đọc. Đối chiếu ID, agent và thư mục với lượt mở. Đầu ra là kết quả đối chiếu |
| `resume-session` | `session_id` do bên gọi đưa | Khôi phục đúng phiên có `session_id` đã đưa. Đầu ra là phiên đã khôi phục |

## Quy tắc bắt buộc

- Với `open`, `identify` và `inspect`, Session Gateway có thể gọi Harness nhiều lần bên trong, nhưng phải trả kết quả mở và đối chiếu trong cùng một lần gọi từ bên gọi Use Case.
- Session Gateway chỉ trả Session ID do Harness sinh. Session Gateway không nhận Session ID do bên gọi cung cấp khi mở phiên mới.
- Kết quả đối chiếu của `inspect` gồm ID, agent và thư mục của phiên vừa mở so với lượt mở.
