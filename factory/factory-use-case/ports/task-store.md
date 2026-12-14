# Task Store

Port này do [Factory ORI](../agents/factory-ori.md), [skill tạo danh sách Task](../skills/factory-ori-create-tasks/SKILL.md), [skill tiến độ Task](../skills/factory-ori-progress/SKILL.md) và các agent làm việc trên một Task cụ thể cần và sở hữu. Port này phục vụ [Task](../../factory-entity/task.md) và artifact gắn với Task. Artifact là một trường của Task nên thao tác với artifact đi qua port này; không có cổng riêng cho artifact.

Use case gọi qua port này; tầng Adapter cài đặt port; binding cụ thể ở tầng Infra cung cấp cài đặt lúc wiring.

## Thao tác

| Thao tác | Đầu vào | Đầu ra |
|---|---|---|
| Đọc Task theo mã | Mã Task | Task với các trường của Task |
| Tạo Task | Nội dung Task mới gồm các trường của Task | Task đã tạo kèm mã Task do store cấp |
| Sửa một trường của Task | Mã Task, một trường cần sửa và giá trị mới của trường đó | Task sau khi sửa |
| Ghi quyết định | Mã Task và nội dung quyết định | Quyết định đã ghi kèm số thứ tự do store cấp |
| Đọc quyết định của Task | Mã Task | Danh sách quyết định của Task |
| Ghi artifact của Task | Mã Task, tên artifact và nội dung artifact | Artifact đã ghi kèm số phiên bản (`rev`) do store cấp; mỗi lần ghi tạo một bản mới |
| Đọc artifact của Task | Mã Task, tên artifact và số phiên bản cần đọc nếu có | Nội dung artifact và số phiên bản đã đọc; không chỉ định số phiên bản thì đọc bản mới nhất |
| Liệt kê artifact của Task | Mã Task | Danh sách artifact của Task theo tên và số phiên bản (`rev`) |

## Quy tắc phía bên gọi

- Bên gọi không tự đặt mã Task. Store cấp mã Task khi tạo Task.
- Mỗi lần sửa Task chỉ sửa đúng một trường.
- Người vừa hành động ghi phần việc của mình vào Task.
- Quyết định đã ghi giữ nguyên số thứ tự do store cấp.
- Bên gọi không tự đặt số phiên bản (`rev`) của artifact. Store cấp số phiên bản khi ghi artifact.
- Tên artifact giữ nguyên như tên sản phẩm của Task, ví dụ `plan.md`.
