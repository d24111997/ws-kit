# Profile của gói Factory

Hai file profile là ví dụ. Không sửa cấu hình đang dùng của máy khi chỉ chạy thử gói.

Mục `agents` trong profile chỉ merge `model` và `permissions` theo ID. Profile **không** nạp thân agent. Phải cài 10 file Markdown vào thư mục project của Task theo `factory-agents-install.md`.

## Cài agent

1. Tạo thư mục `<project>/.opencode/agents` trong thư mục project của Task (thường là worktree suy từ `repo` + `branch` của Task).
2. Copy hoặc symlink `factory/factory-agents/factory-*.md` vào đó.
3. Cài và kiểm bằng `factory/factory-scripts/factory-install-agents.py --package-root <abs> --target-dir <project> --mode copy`. Script chép/symlink 10 file agent vào `<project>/.opencode/agents/` (file trùng tên bị thay) rồi kiểm lại cấu trúc; không cài vào cấu hình máy.

## Chuyển profile

1. Copy `factory-opencode.jsonc` ra một file riêng.
2. Thay `<abs-path>` bằng đường dẫn tuyệt đối tới gói `factory/`.
3. Thay `<provider>/<model>` bằng model có thật.
4. Khởi động phiên với file profile đó.

## Luật

- Chỉ nạp `factory/factory-skills`. Không nạp thêm `skills/` của kit.
- Bốn ID skill lõi của ORI giữ tên: `factory-ori-consult`, `factory-ori-create-tasks`, `factory-ori-progress`, `factory-ori-open-session`. Bốn ID skill lõi nằm trong factory/factory-skills. Không nạp cây skill khác có cùng ID.
- Không khai MCP hay kênh ngoài trong profile.
- Không có alias agent cũ.
- Profile tối giản chỉ có ba agent. Chạy lifecycle đầy đủ của Jack cần đủ `factory-planner`, `factory-impl-reviewer`, `factory-test-engineer`, `factory-code-reviewer` và `factory-security-auditor`. Thiếu agent nào thì dừng và báo Master, không bỏ bước soát.
