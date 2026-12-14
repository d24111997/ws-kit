# Artifact Store

Port này do [skill triển khai của Jack](../skills/factory-jack-implement-task/SKILL.md), [skill lập plan](../skills/factory-planner-plan/SKILL.md) và các skill soát trong phiên Jack cần và sở hữu. Port này phục vụ artifact gắn với [Task](../../factory-entity/task.md).

Use case gọi qua port này; adapter ở tầng Interface cài đặt port; binding cụ thể ở tầng Infra cung cấp cài đặt lúc wiring.

## Thao tác

| Thao tác | Đầu vào | Đầu ra |
|---|---|---|
| Ghi artifact | Mã Task, tên artifact và nội dung artifact | Artifact đã ghi kèm số phiên bản (`rev`) do store cấp; mỗi lần ghi tạo một bản mới |
| Đọc artifact | Mã Task, tên artifact và số phiên bản cần đọc nếu có | Nội dung artifact và số phiên bản đã đọc; không chỉ định số phiên bản thì đọc bản mới nhất |
| Liệt kê artifact của Task | Mã Task | Danh sách artifact của Task theo tên và số phiên bản (`rev`) |

## Quy tắc phía bên gọi

- Bên gọi không tự đặt số phiên bản (`rev`). Store cấp số phiên bản khi ghi artifact.
- Tên artifact giữ nguyên như tên sản phẩm của Task, ví dụ `plan.md`.
- Đọc artifact không chỉ định số phiên bản thì lấy bản mới nhất của tên đó.
