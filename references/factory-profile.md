# Profile OpenCode cho Factory

> Tài liệu setup một lần cho cả máy: gán `model` (và `permissions` nếu cần) cho từng agent Factory qua profile OpenCode. Không phải checklist agent đọc khi chạy.

File profile mẫu: [`factory-opencode.jsonc`](factory-opencode.jsonc). File này là ví dụ; không sửa cấu hình đang dùng của máy khi chỉ chạy thử gói.

Mục `agents` trong profile chỉ merge `model` và `permissions` theo ID. Profile **không** nạp thân agent; phải cài 10 file Markdown vào thư mục agent của máy theo [`docs/09-new-machine.md`](../docs/09-new-machine.md) §3.

## Chuyển profile

1. Copy `factory-opencode.jsonc` ra một file riêng.
2. Thay `<abs-path>` bằng đường dẫn tuyệt đối tới gói `factory/`.
3. Thay `<provider>/<model>` bằng model có thật.
4. Khởi động phiên với file profile đó.

## Luật

- Chỉ nạp `factory/factory-use-case/skills` khi chạy Factory. Không nạp thêm `skills/` của kit vì hai cây có skill cùng chủ đề.
- Bốn ID skill lõi của ORI giữ tên: `factory-ori-consult`, `factory-ori-create-tasks`, `factory-ori-progress`, `factory-ori-open-primary-session`. Bốn ID skill lõi nằm trong `factory/factory-use-case/skills`. Không nạp cây skill khác có cùng ID.
- Không khai MCP hay kênh ngoài trong profile.
- Không có alias agent cũ.
- Thiếu agent nào trong bộ lifecycle của Jack (`factory-planner`, `factory-impl-reviewer`, `factory-test-engineer`, `factory-code-reviewer`, `factory-security-auditor`) thì dừng và báo Master, không bỏ bước soát.
