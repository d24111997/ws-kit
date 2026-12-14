# Task Store

Port này do [Factory ORI](../agents/factory-ori.md), [skill tạo danh sách Task](../skills/factory-ori-create-tasks/SKILL.md), [skill tiến độ Task](../skills/factory-ori-progress/SKILL.md) và các agent làm việc trên một Task cụ thể cần và sở hữu. Port này phục vụ [Task](../../factory-entity/task.md).

Use case gọi qua port này; adapter ở tầng Interface cài đặt port; binding cụ thể ở tầng Infra cung cấp cài đặt lúc wiring.

## Thao tác

| Thao tác | Đầu vào | Đầu ra |
|---|---|---|
| Đọc Task theo mã | Mã Task | Task với các trường của Task |
| Tạo Task | Nội dung Task mới gồm các trường của Task | Task đã tạo kèm mã Task do store cấp |
| Sửa một trường của Task | Mã Task, một trường cần sửa và giá trị mới của trường đó | Task sau khi sửa |
| Ghi quyết định | Mã Task và nội dung quyết định | Quyết định đã ghi kèm số thứ tự do store cấp |
| Đọc quyết định của Task | Mã Task | Danh sách quyết định của Task |

## Quy tắc phía bên gọi

- Bên gọi không tự đặt mã Task. Store cấp mã Task khi tạo Task.
- Mỗi lần sửa Task chỉ sửa đúng một trường.
- Người vừa hành động ghi phần việc của mình vào Task.
- Quyết định đã ghi giữ nguyên số thứ tự do store cấp.
