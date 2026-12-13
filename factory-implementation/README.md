# Factory Implementation — chi tiết cài đặt

Folder này là detail implementation của Factory: cách nối các khái niệm trong [factory-domain](../factory/factory-domain/README.md) vào kho Task và harness cụ thể đang dùng.

| File | Nội dung cài đặt |
|---|---|
| [factory-opencode-adapter.md](factory-opencode-adapter.md) | Ánh xạ cac trường Task sang TMS; chính sách mở phiên, cách gọi Adapter OpenCode và đường mở phiên thủ công |
| `factory-opencode-open.py` | Script Adapter OpenCode: mở phiên, lấy mã phiên và đối chiếu trong một lần gọi |
| `registry` | Script luật chạy test: mã nội dung, kiểm trùng, ghi test run vào artifact `subagent-registry.json` của task trên TMS (REST) |
| [subagent-registry.md](subagent-registry.md) | Cấu trúc artifact `subagent-registry.json` trên task, vòng đời `status`, luật ba vòng, resume |
| [test-registry.md](test-registry.md) | `test.config`, ba lệnh `registry config\|check\|write` theo `<ref>`, quy ước `scope`, luật bỏ qua |

Cài agent vào máy là việc dựng máy, một lần cho cả máy — xem [`docs/09-new-machine.md`](../docs/09-new-machine.md). Profile mẫu và luật gán model — xem [`references/factory-profile.md`](../references/factory-profile.md).

Đổi kho Task hoặc harness thì sửa file trong folder này. Khái niệm trong `factory-domain/` không đổi theo.
