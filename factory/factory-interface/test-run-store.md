# Test Run Store

Test Run Store là interface quản lý lượt chạy test của [Task](../factory-entity/task.md) ở tầng Infra. Interface này mô tả việc gì tầng Infra phải làm cho Use Case chạy test và soát kết quả test. Các Use Case cần Test Run Store gồm [Factory Jack](../factory-use-case/agents/factory-jack.md) và [Factory Developer](../factory-use-case/agents/factory-developer.md).

## Thao tác

| Thao tác | Đầu vào | Đầu ra |
|---|---|---|
| Ghi lượt chạy mới | Mã Task và kết quả của lượt chạy gồm mã nội dung, phạm vi, kết quả, thời điểm chạy, thời lượng và tóm tắt | Lượt chạy đã ghi cho Task |
| Đọc các lượt chạy gần nhất | Mã Task | Danh sách lượt chạy gần nhất của Task, lượt mới nhất đứng trước |
| Kiểm trùng theo mã nội dung | Mã Task và mã nội dung của lượt chạy sắp chạy | Kết quả lượt chạy trùng theo mã nội dung nếu có |

## Quy tắc bắt buộc

- Bên gọi kiểm trùng theo mã nội dung trước khi chạy test.
- Lượt chạy đã trùng theo mã nội dung thì không chạy lại và không ghi lượt mới.
- Lượt chạy trùng có kết quả `fail` thì không dùng kết quả trùng để bỏ qua lần chạy mới.
- Sau khi chạy test, bên gọi ghi lượt chạy mới ngay.
