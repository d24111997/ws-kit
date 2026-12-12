# Factory — Harness và Adapter

Khái niệm Harness, Adapter và danh sách năng lực nằm ở [domain](../factory/factory-domain/harness.md). File này chỉ nêu cách nối sang Harness cụ thể.

Mở phiên chỉ cần mã Task. Prompt mở phiên chứa mã Task và yêu cầu người vào phiên đọc Task từ kho Task. Title phiên chứa mã Task để đối chiếu ngược. Không có file brief riêng và không có mã lượt giao.

## Giới hạn khi vận hành

- Chạy foreground và giới hạn output. Không chạy nền, không chuyển hướng output, không chờ cố định. Không poll hoặc đánh thức phiên sau khi mở.
- Không dùng cờ bỏ qua kiểm tra của Harness.
- Biết trước thiếu năng lực thì báo cần mở thủ công. Không gọi Adapter để mở phiên.
- Sau khi gọi, chỉ nhận thành công khi Adapter trả đúng một Session ID và metadata khớp agent, thư mục và title đã gửi. Thiếu ID, nhiều ID, phiên chưa sẵn sàng hoặc metadata lệch đều không phải thành công.
- Không xác minh được thì dừng. Không thử lại, không mở thêm phiên, không tự đổi agent hay thư mục. Chỉ đề nghị mở thủ công khi chắc chắn chưa có phiên.

## Khi không có Adapter

Harness không có Adapter thì Factory vẫn làm việc được bằng phiên Master tự mở:

1. ORI đưa cho Master ba thứ: agent của Task, thư mục làm việc suy từ `repo` + `branch`, và prompt chứa mã Task.
2. Master mở phiên mới bằng đúng agent và thư mục đó, dán prompt.
3. ORI dừng ở đây, không đối soát thêm.

Mở thủ công không phải đường vòng qua Adapter. Nó không có bước xác minh của ORI: tạo thất bại hay lệch agent/thư mục thì xử lý khi có ca thật, không thiết kế trước. Nó là cách mở phiên khi harness chưa có Adapter. Task vẫn giữ nguyên `assignee`; đổi phiên không đổi `assignee`.

## Adapter

- [Adapter OpenCode](factory-opencode-adapter.md) — cách gọi Adapter khi Harness là OpenCode.

ORI vẫn phải kiểm năng lực của Adapter trên Harness đang chạy trước khi mở phiên.
