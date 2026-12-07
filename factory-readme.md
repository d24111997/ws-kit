# Factory Z — Hướng dẫn bảo trì

Tài liệu này dành cho người bảo trì Factory Z. Agent sử dụng các tích hợp đã cấu hình. Agent không thêm Harness, viết Adapter hoặc sửa skill trong khi vận hành.

## Bản đồ tài liệu

| Tài liệu | Nội dung |
|---|---|
| [Factory workflow](references/factory-workflow.md) | Thành phần, vai trò, trạng thái và cửa duyệt. |
| [Factory harness](references/factory-harness.md) | Năng lực và giới hạn mà agent phải kiểm tra khi dùng Adapter. |
| [Factory direction](skills/factory-direction/SKILL.md) | Các bước viết tư vấn và bản định hướng, trình CỬA 1. |
| [Factory create-orders](skills/factory-create-orders/SKILL.md) | Các bước tạo đơn và State ban đầu sau duyệt. |
| [Factory progress](skills/factory-progress/SKILL.md) | Các bước xét chuyển công đoạn, chặn và đóng đơn. |
| [Factory handoff](skills/factory-handoff/SKILL.md) | Các bước ORI thực hiện để mở và xác minh phiên giai đoạn. |

## Thêm Harness

1. Viết Adapter trong `skills/factory-handoff/scripts/`. Đáp ứng đủ `open`, `identify` và `inspect` theo [Factory harness](references/factory-harness.md).
2. Thêm tài liệu cho Harness trong `skills/factory-handoff/references/`. Khai cách gọi Adapter, định dạng Session ID và cách xác minh phiên. Nếu không thể lấy ID chính xác hoặc xác minh phiên, dùng `manual-required`.
3. Thêm liên kết đến tài liệu đó trong mục **Danh sách Adapter** của [Factory harness](references/factory-harness.md#danh-sách-adapter).
4. Giữ lệnh riêng của Harness trong Adapter hoặc tài liệu của Adapter. Không đưa lệnh đó vào quy trình bàn giao chung. Giữ nguyên `dispatch_ref`, mẫu Stage Brief và điều kiện dừng. Không thêm cờ bỏ qua kiểm tra.

## Thêm Stage

Stage là dữ liệu. Khi thêm Stage, đồng bộ danh sách `stage_token` trong [Factory workflow](references/factory-workflow.md#token-canonical-và-ví-dụ) và [`handoff.py`](skills/factory-handoff/scripts/handoff.py). Không cần đổi Adapter.

## Kiểm tra sau thay đổi

- Dùng `python3 scripts/kit-check.py --only handoff` và `python3 scripts/kit-check.py --self-test` để kiểm tra thay đổi handoff.

## Nạp tài liệu cho agent

Nối các reference sau vào `~/.config/opencode/references/`:

- `factory-workflow.md`
- `factory-harness.md`
- `workflow-stages.md`
- `direction-template.md`
- `order-template.md`

Xem cách nối reference trong [README của ws-kit](README.md#dùng-agent-của-kit).
