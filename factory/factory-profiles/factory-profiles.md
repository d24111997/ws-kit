# Profile của gói Factory

> **Phạm vi: cài đặt của bản đang chạy — không sửa ở T-271. Xử lý ở T-270.**

Hai file profile là ví dụ. Không sửa cấu hình đang dùng của máy khi chỉ chạy thử gói.

Mục `agents` trong profile chỉ merge `model` và `permissions` theo ID. Profile **không** nạp thân agent. Phải cài 10 file Markdown vào `.opencode/agents/` của stage theo `factory-agents-install.md`.

## Cài agent

1. Tạo `<stage>/project/.opencode/agents`.
2. Copy hoặc symlink `factory/factory-agents/factory-*.md` vào đó.
3. Kiểm bằng `factory/factory-scripts/factory-install-check.py --package-root <abs> --stage-dir <stage> --mode copy`.

## Chuyển profile

1. Copy `factory-opencode.jsonc` ra một file riêng.
2. Thay `<abs-path>` bằng đường dẫn tuyệt đối tới gói `factory/`.
3. Thay `<provider>/<model>` bằng model có thật.
4. Khởi động phiên với file profile đó.

## Luật

- Chỉ nạp `factory/factory-skills`. Không nạp thêm `skills/` của kit.
- Sáu ID skill lõi giữ tên: `factory-ori-direction`, `factory-ori-create-orders`, `factory-ori-progress`, `factory-ori-handoff`, `factory-ori-verify-session`, `factory-ori-check-manual-evidence`. Sáu ID skill lõi nằm trong factory/factory-skills. Không nạp cây skill khác có cùng ID.
- Không khai MCP hay kênh ngoài trong profile.
- Không có alias agent cũ.
- Profile tối giản chỉ có ba agent. GĐ3 TO cần đủ `factory-planner`, `factory-impl-reviewer`, `factory-test-engineer`, `factory-code-reviewer` và `factory-security-auditor`. Thiếu role thì trả `blocked: agent-not-allowed`.

## Kiểm profile

```bash
python3 factory/factory-scripts/factory-check.py --root factory --group agents
```

Lệnh chỉ kiểm file agent trong gói: agent không được khai `model`/`tools`/`prompt` (chính sách override). Lệnh không đọc cấu hình máy.
