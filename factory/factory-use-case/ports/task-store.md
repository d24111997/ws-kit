# Task Store

Port này do [Factory ORI](../agents/factory-ori.md), [skill tạo danh sách Task](../skills/factory-ori-create-tasks/SKILL.md), [skill tiến độ Task](../skills/factory-ori-progress/SKILL.md) và các agent làm việc trên một Task cụ thể cần và sở hữu. Port này phục vụ [Task](../../factory-entity/task.md), artifact gắn với Task và lượt chạy test của Task. Artifact và lượt chạy test là dữ liệu gắn với Task nên thao tác với chúng đi qua port này; không có cổng riêng cho artifact hay lượt chạy test.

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
| Kiểm trùng lượt chạy test theo mã nội dung | Mã Task và mã nội dung của lượt chạy sắp chạy | Kết quả lượt chạy trùng theo mã nội dung nếu có |
| Ghi lượt chạy test mới | Mã Task và kết quả của lượt chạy gồm mã nội dung, phạm vi, kết quả, thời điểm chạy, thời lượng và tóm tắt | Lượt chạy đã ghi cho Task |
| Đọc các lượt chạy test gần nhất | Mã Task | Danh sách lượt chạy gần nhất của Task, lượt mới nhất đứng trước |

## Quy tắc phía bên gọi

- Bên gọi không tự đặt mã Task. Store cấp mã Task khi tạo Task.
- Mỗi lần sửa Task chỉ sửa đúng một trường.
- Người vừa hành động ghi phần việc của mình vào Task.
- Quyết định đã ghi giữ nguyên số thứ tự do store cấp.
- Bên gọi không tự đặt số phiên bản (`rev`) của artifact. Store cấp số phiên bản khi ghi artifact.
- Tên artifact giữ nguyên như tên sản phẩm của Task, ví dụ `plan.md`.
- Bên gọi kiểm trùng lượt chạy test theo mã nội dung trước khi chạy test.
- Lượt chạy trùng có kết quả `pass` cùng mã nội dung và phạm vi của lượt trùng bao phủ lượt sắp chạy thì bên gọi không chạy và không ghi lượt mới.
- Lượt chạy trùng có kết quả `fail` thì bên gọi không dùng kết quả trùng để bỏ qua lần chạy mới.
- Sau khi chạy test, bên gọi ghi lượt chạy mới ngay.
