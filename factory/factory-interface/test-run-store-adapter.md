# Test Run Store Adapter

Adapter này cài đặt port [Test Run Store](../factory-use-case/ports/test-run-store.md). Adapter này nối port đó với nơi lưu lượt chạy test ở tầng Infra.

## Trách nhiệm của adapter

| Việc adapter làm | Đầu ra cho use case |
|---|---|
| Tính hoặc kiểm mã nội dung theo nội dung thật của lượt sắp chạy, rồi kiểm trùng theo mã nội dung và phạm vi bao phủ | Kết quả lượt chạy trùng theo mã nội dung nếu có |
| Ghi lượt chạy thật thành lượt mới ngay | Lượt chạy đã ghi cho Task |
| Đọc các lượt chạy gần nhất của Task | Danh sách lượt chạy gần nhất, lượt mới nhất đứng trước |

## Quy tắc bắt buộc của adapter

- Adapter tính hoặc kiểm mã nội dung theo nội dung thật của lượt sắp chạy.
- Adapter kiểm trùng theo mã nội dung và phạm vi bao phủ trước khi use case quyết định chạy.
- Lượt trùng có kết quả `pass` cùng mã nội dung thì adapter báo trùng để use case không chạy và không ghi. Adapter không ghi lượt trùng.
- Lượt trùng có kết quả `fail` thì adapter không dùng kết quả trùng để bỏ qua lần chạy mới.
- Adapter ghi lượt chạy thật thành lượt mới ngay.
- Adapter ghi trùng y hệt lượt đã có thì không tạo bản mới.
- Danh sách lượt gần nhất có lượt mới nhất đứng trước.
