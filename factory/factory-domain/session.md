# Phiên

Phiên là nơi làm việc. Một Task có thể có nhiều phiên.

Phiên giữ `task_id`. Task không giữ danh sách phiên.

Mở phiên chỉ cần mã Task. Người vào phiên đọc Task từ kho và đọc hướng dẫn của mình.

Đổi phiên không phải bàn giao. `assignee` giữ nguyên.

ORI mở phiên mới hoặc người làm tự mở phiên mới đều được. Phiên mới vẫn là phiên của assignee của Task.

Phiên sau đọc `note`, mô tả, `input`, `output`, `acceptance_criteria` và các sản phẩm đang có của Task. Giữa hai phiên của cùng một Task không có handover riêng. Handover chỉ ghi một lần ở cuối stage.
