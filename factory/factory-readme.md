# Factory — gói độc lập

Gói này mô tả và chạy cách làm việc Factory theo Task. Khái niệm nằm trong `factory-domain/`. Cách làm việc chung nằm trong `factory-references/factory-workflow.md`. Gói không phụ thuộc kênh giao tiếp nào; tầng gọi chọn kênh. Gói không cần skill hay reference bên ngoài `factory/`.

## Mục tiêu

- Master đưa ý định thô. ORI chốt hướng với Master và tạo danh sách Task.
- Mỗi stage ứng với một Task. Một Task có thể chạy qua nhiều phiên.
- Bàn giao là đổi `assignee`. Người duyệt đóng Task.
- Copy riêng thư mục `factory/` vẫn đọc và kiểm được.

## Cây file

| Thư mục | Nội dung |
|---|---|
| `factory-agents/` | 10 agent Factory: ORI, Rei, Bard, Jack, Developer, Planner, Impl Reviewer, Test Engineer, Code Reviewer, Security Auditor. |
| `factory-domain/` | Khái niệm Factory: Task, stage, phiên, handover, approval, scenario. |
| `factory-example-workflows/` | Sáu luồng ví dụ theo trường hợp. |
| `factory-implementation/` | Chi tiết cài đặt: ánh xạ sang kho Task (TMS), harness và Adapter cùng script Adapter OpenCode, profile OpenCode. |
| `factory-references/` | Cách làm việc chung và phương pháp theo chủ sở hữu. |
| `factory-skills/` | 10 skill: 4 skill lõi của ORI, 6 skill phương pháp triển khai. |
| `factory-scripts/` | Script cài agent vào project. |
| `factory-tests/` | Test cho các script trong `factory-scripts/` và script Adapter trong `factory-implementation/`. |

## Đọc theo thứ tự

- `factory-domain/README.md` — khái niệm Task, stage, phiên, handover, approval, scenario.
- `factory-references/factory-workflow.md` — cách làm việc chung.
- `factory-example-workflows/README.md` — sáu trường hợp cụ thể.
- `factory-implementation/README.md` — chi tiết cài đặt nằm ở đâu.
- `factory-implementation/factory-data.md` — nối 14 trường Task vào kho TMS đang dùng.
- `factory-implementation/factory-harness.md` — mở và đối chiếu phiên qua Adapter.
- `factory-agents/factory-ori.md` và `factory-agents/factory-jack.md` — hai agent điều phối.

## Dùng profile

- `factory-implementation/factory-opencode.jsonc` là ví dụ merge model/permissions và chỉ trỏ `factory/factory-skills`. File này không nạp thân agent. Cài 10 file Markdown theo `factory-implementation/factory-agents-install.md`.
- `factory-implementation/factory-opencode-min.jsonc` chỉ có ORI, Jack và Developer. Profile này không đủ chạy lifecycle đầy đủ của Jack khi thiếu reviewer.
- Không nạp đồng thời `skills/` của kit và `factory/factory-skills/`. Chỉ nạp factory/factory-skills khi chạy Factory. Không nạp thêm cây skill khác có cùng ID. Xem `factory-implementation/factory-profiles.md`.

## Lệnh kiểm tĩnh

Chạy từ gốc repo chứa `factory/`:

```bash
python3 -m unittest discover -s factory/factory-tests -p 'test_*.py'
python3 -m py_compile factory/factory-implementation/factory-opencode-open.py factory/factory-scripts/*.py
```

## Giới hạn

- Tabletop chỉ là tài liệu. Sáu luồng chuẩn nằm trong `factory-example-workflows/`; `factory-walkthrough/` chỉ còn ba ca harness chạy trên bộ tool hiện có.
- Task do kho Task của tầng cài đặt lưu. Factory mô tả Task trong `factory-domain/`; cách lưu nằm ở `factory-implementation/factory-data.md`.
- Gói không đọc registry hay session cache của kit.
- Người duyệt nằm ở trường `approver` của Task. Assignee làm xong phần của mình thì bàn giao về người duyệt.
