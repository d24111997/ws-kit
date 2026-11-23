---
description: Tiếp tục thảo luận của task trên thread đang mở. Gõ /discuss-continue-task [T-n] — không kèm thì suy task từ thread cập nhật gần nhất (`thread_list`).
---

Dùng skill `discuss-continue-task`.

Người làm đã trả lời trên thread và tiếp tục thảo luận trong thread đó.

1. Xác định task: `$1` là `T-<n>` nếu có; không thì lấy `thread_list` (mới cập nhật trước) và suy task từ `tasks` của thread.
2. Đọc **toàn bộ thread** đang mở (`thread_get`); đọc task **từ store** bằng `task_get` + `decision_list`.
3. Phân loại từng comment của người làm (đã chốt · hỏi ngược · chưa rõ · ghi chú); mỗi câu đã chốt gọi `decision_record` (kèm `thread`) — store cấp `D-<k>`, rồi `comment_set_status(id,"answered")`.
4. Thêm comment con `Đã chốt T-<n>/D-<k>` dưới câu vừa chốt; còn ambiguity thì thêm comment cấp 1 `## Cụm <N+1>` + câu hỏi con (`topic` như cũ).
5. Không mở thread mới; không sửa comment đã gửi; chat 1–2 dòng.
