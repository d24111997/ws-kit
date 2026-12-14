# Artifact Store Adapter

Adapter này cài đặt port [Artifact Store](../factory-use-case/ports/artifact-store.md). Adapter này nối port đó với nơi lưu artifact ở tầng Infra.

## Trách nhiệm của adapter

| Việc adapter làm | Đầu ra cho use case |
|---|---|
| Ghi artifact thành một bản mới và giữ các bản cũ | Artifact đã ghi kèm số phiên bản (`rev`) do store cấp |
| Đọc artifact theo tên; không chỉ định `rev` thì lấy bản mới nhất | Nội dung artifact và số phiên bản đã đọc |
| Liệt kê artifact của Task theo tên và `rev` | Danh sách artifact của Task theo tên và số phiên bản (`rev`) |

## Quy tắc bắt buộc của adapter

- Mỗi lần ghi artifact tạo một bản mới và giữ các bản cũ.
- Số phiên bản (`rev`) do store cấp.
- Tên artifact giữ nguyên như tên sản phẩm của Task, ví dụ `plan.md`.
- Đọc artifact không chỉ định `rev` thì lấy bản mới nhất của tên đó.
- Liệt kê artifact theo tên và `rev`.
