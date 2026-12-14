# Artifact Store

Artifact Store là interface quản lý artifact gắn với [Task](../factory-entity/task.md) ở tầng Infra. Interface này mô tả việc gì tầng Infra phải làm cho Use Case làm việc với artifact của Task. Các Use Case cần Artifact Store gồm [skill triển khai của Jack](../factory-use-case/skills/factory-jack-implement-task/SKILL.md), [skill lập plan](../factory-use-case/skills/factory-planner-plan/SKILL.md) và các skill soát trong phiên Jack.

## Thao tác

| Thao tác | Đầu vào | Đầu ra |
|---|---|---|
| Ghi artifact | Mã Task, tên artifact và nội dung artifact | Artifact đã ghi kèm số phiên bản (`rev`) do store cấp |
| Đọc artifact | Mã Task, tên artifact và số phiên bản cần đọc nếu có | Nội dung artifact và số phiên bản đã đọc; không chỉ định số phiên bản thì đọc bản mới nhất |
| Liệt kê artifact của Task | Mã Task | Danh sách artifact của Task theo tên và số phiên bản (`rev`) |

## Quy tắc bắt buộc

- Mỗi lần ghi artifact tạo một bản mới. Store giữ nguyên các bản cũ.
- Store cấp số phiên bản (`rev`). Bên gọi không tự đặt số phiên bản.
- Tên artifact giữ nguyên như tên sản phẩm của Task, ví dụ `plan.md`.
- Đọc artifact không chỉ định số phiên bản thì lấy bản mới nhất của tên đó.
