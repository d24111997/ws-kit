---
description: Tiếp tục thảo luận của task tại một thread mới. Gõ /discuss-next-task [T-n] — không kèm thì suy task từ thread cập nhật gần nhất (`thread_list`).
---

Dùng skill `discuss-next-task`.

Người làm đã trả lời trên thread và cuộc chuyển sang thread mới.

1. Xác định task: `$1` là `T-<n>` nếu có; không thì lấy `thread_list` và suy task từ `tasks` của thread.
2. Đọc **toàn bộ thread** trước (`thread_get`); đọc task **từ store** bằng `task_get` + `decision_list`.
3. Phân loại từng comment của người làm (đã chốt · hỏi ngược · chưa rõ · ghi chú); mỗi câu đã chốt gọi `decision_record` (kèm `thread`) — store cấp `D-<k>`, rồi `comment_set_status(id,"answered")`.
4. Tạo thread mới bằng `thread_create(title, tasks=[T-<n>])` theo `discuss-open-thread`; comment đầu là **Nối tiếp** (phản hồi đã nhận · `T-n/D-k` đã khoá · chỗ còn treo · lý do mở thread).
5. Không sửa mục `Thảo luận` của task; thread mới khai `tasks` đúng task.
6. Không chép nội dung quyết định sang thread; không sửa comment thread cũ; không đổi status; chat 1–2 dòng.
