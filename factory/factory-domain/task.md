# Task

Task là đơn vị công việc duy nhất của Factory.

## Trường

| Trường | Nghĩa |
|---|---|
| `id` | Mã Task, duy nhất trong một kho |
| `title` | Một dòng nói Task là gì |
| `description` | Ý định, bối cảnh, ràng buộc |
| `repo` | Các kho mã hoặc repo tài liệu Task làm việc trong đó; một Task có thể gắn nhiều repo |
| `branch` | Nhánh làm việc |
| `base` | Nhánh tách ra từ đâu |
| `assignee` | Người đang giữ Task. Đúng một người |
| `approver` | Người sẽ duyệt. Một người; được trống |
| `links` | Quan hệ với Task khác: cha–con, chặn |
| `input` | Tài liệu có thể làm thay đổi nội dung, cách làm hoặc `output`. Nhận `output` của Task trước khi có |
| `output` | Thứ Task trả lại |
| `artifact` | Các artifact gắn với Task (xem mục Artifact bên dưới) |
| `acceptance_criteria` | Điều kiện trên `output` |
| `status` | Trạng thái hiện tại; mặc định `todo` |
| `note` | Tình hình hiện tại. Ghi đè |

## Artifact

Task có các artifact gắn với Task. Artifact là sản phẩm làm việc có tên của Task.

Các loại artifact của stage triển khai:

- Artifact `plan-context.md` của Task
- Artifact `plan.md` của Task
- Artifact `impl-review-N.md` của Task
- Artifact `test-coverage-N.md` của Task
- Artifact `code-review-N.md` của Task
- Artifact `security-audit-N.md` của Task
- Artifact `subagent-registry.json` của Task

Artifact thuộc Task. Chỗ lưu, cách đọc/ghi và cơ chế phiên bản là việc của binding kho Task; domain không quy định.

## Trạng thái

| Trạng thái | Nghĩa |
|---|---|
| `todo` | Chưa bắt đầu |
| `doing` | Đã bắt đầu làm |
| `done` | Đã làm xong. `output` có thể rỗng |
| `cancelled` | Không làm nữa |

Task vẫn có thể `done` khi `output` rỗng, kể cả Task tìm hiểu.

## Quan hệ

**Cha–con.** Khai ở phía con. Một Task có đúng một cha, hoặc không có cha. Không giới hạn số tầng.

**Chặn.** `blocked_by` / `blocks`, khai ở phía bị chặn. Task bị chặn vẫn giữ `todo` hoặc `doing`.

## Chỗ làm việc

Chỗ làm việc gồm ba trường: `repo`, `branch`, `base`.
