<!-- factory-bootstrap:start -->
## Factory trên máy này

Factory đang hoạt động trên máy này.
Harness đọc block này là {harness_name}.
Kho Task của máy này là TMS; đọc và ghi Task qua MCP `tms`.

Trước khi làm việc Factory, đọc binding của máy này:

- `{clone_kit}/factory-implementation/README.md` — cách nối Factory vào kho Task và harness.
- `{clone_kit}/factory-implementation/factory-opencode-adapter.md` — map các trường Task sang TMS, chính sách mở phiên, registry test.

Đọc thêm khi cần nền:

- `{clone_kit}/factory/factory-domain/README.md` — khái niệm Factory.
- `{clone_kit}/factory/factory-references/factory-workflow.md` — luồng làm việc.

Chạy test trong task bằng `~/.config/opencode/bin/registry`; script này là nguồn duy nhất của luật chạy test.

Dùng đúng đường dẫn tuyệt đối ở trên; trên máy này không dùng đường dẫn tương đối cho tài liệu Factory.
<!-- factory-bootstrap:end -->
