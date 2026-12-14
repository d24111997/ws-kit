# Test Run Store

Port này do [Factory Jack](../agents/factory-jack.md) và [Factory Developer](../agents/factory-developer.md) cần và sở hữu. Port này phục vụ lượt chạy test của [Task](../../factory-entity/task.md) và việc soát kết quả test của Task.

Use case gọi qua port này; adapter ở tầng Interface cài đặt port; binding cụ thể ở tầng Infra cung cấp cài đặt lúc wiring.

## Thao tác

| Thao tác | Đầu vào | Đầu ra |
|---|---|---|
| Kiểm trùng theo mã nội dung | Mã Task và mã nội dung của lượt chạy sắp chạy | Kết quả lượt chạy trùng theo mã nội dung nếu có |
| Ghi lượt chạy mới | Mã Task và kết quả của lượt chạy gồm mã nội dung, phạm vi, kết quả, thời điểm chạy, thời lượng và tóm tắt | Lượt chạy đã ghi cho Task |
| Đọc các lượt chạy gần nhất | Mã Task | Danh sách lượt chạy gần nhất của Task, lượt mới nhất đứng trước |

## Quy tắc phía bên gọi

- Bên gọi kiểm trùng theo mã nội dung trước khi chạy test.
- Lượt trùng có kết quả `pass` cùng mã nội dung và phạm vi của lượt trùng bao phủ lượt sắp chạy thì bên gọi không chạy và không ghi lượt mới.
- Lượt trùng có kết quả `fail` thì bên gọi không dùng kết quả trùng để bỏ qua lần chạy mới.
- Sau khi chạy test, bên gọi ghi lượt chạy mới ngay.
