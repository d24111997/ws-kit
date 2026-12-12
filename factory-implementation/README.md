# Factory Implementation — chi tiết cài đặt

Folder này là detail implementation của Factory: cách nối các khái niệm trong [factory-domain](../factory/factory-domain/README.md) vào kho Task, harness và runtime cụ thể đang dùng.

Khái niệm và interface bằng lời nằm ở `factory/factory-domain/`. Cách làm việc chung và phương pháp theo chủ sở hữu nằm ở `factory/factory-references/`. Sáu luồng ví dụ nằm ở `factory/factory-example-workflows/`. Script và test nằm ở `factory/factory-scripts/`, `factory/factory-tests/`; riêng script Adapter OpenCode nằm ngay trong folder này cùng tài liệu của nó. Profile OpenCode nằm ngay trong folder này.

| File | Nội dung cài đặt |
|---|---|
| [factory-data.md](factory-data.md) | Ánh xạ 14 trường Task sang kho TMS đang dùng |
| [factory-harness.md](factory-harness.md) | Hợp đồng Adapter với harness và đường mở phiên thủ công |
| [factory-opencode-adapter.md](factory-opencode-adapter.md) | Cách gọi Adapter khi Harness là OpenCode |
| `factory-opencode-open.py` | Script Adapter OpenCode: mở phiên, lấy mã phiên và đối chiếu trong một lần gọi |
| [factory-profiles.md](factory-profiles.md) | Hai profile mẫu OpenCode và luật nạp |
| [factory-agents-install.md](factory-agents-install.md) | Cài thân agent vào project bằng `factory-install-agents.py` |
| `factory-opencode.jsonc`, `factory-opencode-min.jsonc` | Profile đầy đủ và tối giản |

Đổi kho Task hoặc harness thì sửa mapping ở folder này. Khái niệm trong `factory-domain/` không đổi theo.
